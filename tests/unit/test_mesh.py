from pathlib import Path

import pytest
import trimesh

from dentrecon.core.errors import CorruptInputError, UnsupportedFormatError
from dentrecon.mesh.integrity import check_mesh
from dentrecon.mesh.io import load_mesh, sha256_file
from dentrecon.mesh.metrics import surface_distance


def test_load_preserves_source(sphere_stl: Path) -> None:
    before = sha256_file(sphere_stl)
    loaded = load_mesh(sphere_stl)
    assert loaded.source_sha256 == before == sha256_file(sphere_stl)
    assert loaded.format == "STL"


def test_load_rejects_garbage(tmp_path: Path) -> None:
    bad = tmp_path / "bad.stl"
    bad.write_bytes(b"not a mesh")
    with pytest.raises(CorruptInputError):
        load_mesh(bad)


def test_load_rejects_unsupported(tmp_path: Path) -> None:
    f = tmp_path / "scan.dcm"
    f.write_bytes(b"x")
    with pytest.raises(UnsupportedFormatError):
        load_mesh(f)


def test_clean_closed_mesh(sphere: trimesh.Trimesh) -> None:
    r = check_mesh(sphere)
    assert r.is_watertight
    assert r.n_components == 1
    assert r.boundary_loops == 0
    assert r.non_manifold_edges == 0
    assert not r.inverted_normals


def test_open_mesh_boundary(open_mesh: trimesh.Trimesh) -> None:
    r = check_mesh(open_mesh)
    assert not r.is_watertight
    assert r.boundary_loops >= 1


def test_inverted_normals_detected(sphere: trimesh.Trimesh) -> None:
    flipped = trimesh.Trimesh(sphere.vertices, sphere.faces[:, ::-1], process=False)
    assert check_mesh(flipped).inverted_normals


def test_disconnected_components(sphere: trimesh.Trimesh) -> None:
    other = sphere.copy()
    other.apply_translation([20, 0, 0])
    r = check_mesh(trimesh.util.concatenate([sphere, other]))
    assert r.n_components == 2
    assert r.quality_score < 100


def test_surface_distance_identity(sphere: trimesh.Trimesh) -> None:
    d = surface_distance(sphere, sphere, n_samples=5000)
    assert d.hausdorff == pytest.approx(0.0, abs=1e-9)


def test_surface_distance_offset() -> None:
    a = trimesh.creation.icosphere(subdivisions=4, radius=5.0)
    b = trimesh.creation.icosphere(subdivisions=4, radius=5.1)
    d = surface_distance(a, b, n_samples=20000)
    assert 0.09 < d.mean < 0.2
    assert d.hausdorff >= d.hausdorff_95 >= d.mean * 0.5
