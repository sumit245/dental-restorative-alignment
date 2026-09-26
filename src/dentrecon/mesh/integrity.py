"""Mesh integrity detection and input-quality score (SRS FR-AQ-003, FR-AQ-004).

Intraoral scans are normally open surfaces (bounded at the gingiva), so a single boundary
loop is expected; extra loops are counted as holes. Topology is analysed on a vertex-merged
copy; STL stores vertices per face, so duplicates there are format-inherent, not a defect.

The quality score is a heuristic placeholder until calibrated against labelled scans (DR-104).
Not yet detected: self-intersections and scanner artifacts (DR-103).
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import trimesh

MAX_FACES = 2_000_000
MIN_FACES = 1_000
DEGENERATE_AREA_EPS = 1e-12


@dataclass(frozen=True)
class IntegrityReport:
    n_vertices: int
    n_faces: int
    duplicate_vertices: int
    degenerate_faces: int
    non_manifold_edges: int
    boundary_loops: int
    holes: int
    n_components: int
    is_watertight: bool
    is_winding_consistent: bool
    inverted_normals: bool
    density_flag: str | None
    quality_score: int
    issues: tuple[str, ...] = field(default=())


def _boundary_loop_count(boundary_edges: np.ndarray) -> int:
    if len(boundary_edges) == 0:
        return 0
    return len(trimesh.graph.connected_components(boundary_edges, min_len=1))


def check_mesh(mesh: trimesh.Trimesh, penalize_duplicates: bool = True) -> IntegrityReport:
    raw_vertices = np.asarray(mesh.vertices)
    duplicate_vertices = len(raw_vertices) - len(np.unique(np.round(raw_vertices, 9), axis=0))

    mesh = mesh.copy()
    mesh.merge_vertices()
    vertices = np.asarray(mesh.vertices)
    faces = np.asarray(mesh.faces)
    degenerate_faces = int(np.count_nonzero(mesh.area_faces < DEGENERATE_AREA_EPS))

    edges, counts = np.unique(mesh.edges_sorted, axis=0, return_counts=True)
    boundary_edges = edges[counts == 1]
    non_manifold_edges = int(np.count_nonzero(counts > 2))
    boundary_loops = _boundary_loop_count(boundary_edges)
    holes = max(boundary_loops - 1, 0)

    n_components = len(
        trimesh.graph.connected_components(
            mesh.face_adjacency, nodes=np.arange(len(faces)), min_len=1
        )
    )

    is_watertight = bool(mesh.is_watertight)
    is_winding_consistent = bool(mesh.is_winding_consistent)
    inverted_normals = bool(is_watertight and mesh.volume < 0)

    density_flag = None
    if len(faces) > MAX_FACES:
        density_flag = "EXTREME_HIGH"
    elif len(faces) < MIN_FACES:
        density_flag = "EXTREME_LOW"

    issues: list[str] = []
    score = 100
    if duplicate_vertices and penalize_duplicates:
        issues.append(f"{duplicate_vertices} duplicate vertices")
        score -= 5
    if degenerate_faces:
        issues.append(f"{degenerate_faces} degenerate faces")
        score -= 10
    if non_manifold_edges:
        issues.append(f"{non_manifold_edges} non-manifold edges")
        score -= 20
    if holes:
        issues.append(f"{holes} holes")
        score -= min(5 * holes, 25)
    if n_components > 1:
        issues.append(f"{n_components} disconnected components")
        score -= 10
    if not is_winding_consistent:
        issues.append("inconsistent face winding")
        score -= 10
    if inverted_normals:
        issues.append("inverted normals")
        score -= 15
    if density_flag:
        issues.append(f"mesh density {density_flag}")
        score -= 10

    return IntegrityReport(
        n_vertices=len(vertices),
        n_faces=len(faces),
        duplicate_vertices=duplicate_vertices,
        degenerate_faces=degenerate_faces,
        non_manifold_edges=non_manifold_edges,
        boundary_loops=boundary_loops,
        holes=holes,
        n_components=n_components,
        is_watertight=is_watertight,
        is_winding_consistent=is_winding_consistent,
        inverted_normals=inverted_normals,
        density_flag=density_flag,
        quality_score=max(score, 0),
        issues=tuple(issues),
    )
