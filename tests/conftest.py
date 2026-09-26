from __future__ import annotations

from pathlib import Path

import pytest
import trimesh


@pytest.fixture
def sphere() -> trimesh.Trimesh:
    return trimesh.creation.icosphere(subdivisions=3, radius=5.0)


@pytest.fixture
def sphere_stl(tmp_path: Path, sphere: trimesh.Trimesh) -> Path:
    path = tmp_path / "sphere.stl"
    sphere.export(path)
    return path


@pytest.fixture
def open_mesh() -> trimesh.Trimesh:
    """Sphere with a few faces removed: open surface with one boundary loop."""
    mesh = trimesh.creation.icosphere(subdivisions=3, radius=5.0)
    return trimesh.Trimesh(mesh.vertices, mesh.faces[5:], process=False)
