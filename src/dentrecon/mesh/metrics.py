"""Surface-distance metrics (SRS FR-VR-001).

Distances are estimated from dense surface samples via KD-tree nearest neighbours, so the
result carries a sampling error on the order of the mean sample spacing. Units follow the
mesh (mm after normalization). Curvature, cusp-position and occlusal-contact deviation are
tracked separately (DR-602, DR-603).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import trimesh
from scipy.spatial import cKDTree


@dataclass(frozen=True)
class SurfaceDistance:
    mean: float
    rms: float
    hausdorff: float
    hausdorff_95: float
    n_samples: int


def _sample(mesh: trimesh.Trimesh, n: int, seed: int) -> np.ndarray:
    points, _ = trimesh.sample.sample_surface(mesh, n, seed=seed)
    return np.asarray(points)


def surface_distance(
    a: trimesh.Trimesh, b: trimesh.Trimesh, n_samples: int = 20_000, seed: int = 0
) -> SurfaceDistance:
    """Symmetric surface distance between meshes ``a`` and ``b``."""
    pa = _sample(a, n_samples, seed)
    pb = _sample(b, n_samples, seed)
    d_ab, _ = cKDTree(pb).query(pa)
    d_ba, _ = cKDTree(pa).query(pb)
    d = np.concatenate([d_ab, d_ba])
    return SurfaceDistance(
        mean=float(d.mean()),
        rms=float(np.sqrt(np.mean(d**2))),
        hausdorff=float(max(d_ab.max(), d_ba.max())),
        hausdorff_95=float(max(np.percentile(d_ab, 95), np.percentile(d_ba, 95))),
        n_samples=n_samples,
    )
