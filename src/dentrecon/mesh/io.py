"""Read-only mesh loading (SRS FR-AQ-001, FR-AQ-006).

Source files are never written. The SHA-256 is recorded before and re-checked after
loading so provenance can prove the evidence was untouched.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path

import trimesh

from dentrecon.core.errors import CorruptInputError, UnsupportedFormatError

SUPPORTED_MESH_FORMATS = frozenset({".stl", ".obj", ".ply"})


@dataclass(frozen=True)
class LoadedMesh:
    mesh: trimesh.Trimesh
    source_path: Path
    source_sha256: str
    format: str


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_mesh(path: Path) -> LoadedMesh:
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix not in SUPPORTED_MESH_FORMATS:
        raise UnsupportedFormatError(f"{path.name}: unsupported mesh format {suffix!r}")
    if not path.is_file():
        raise CorruptInputError(f"{path}: file does not exist")

    digest = sha256_file(path)
    try:
        # process=False keeps duplicates/degenerates so integrity checks can see them.
        mesh = trimesh.load(path, force="mesh", process=False)
    except Exception as exc:
        raise CorruptInputError(f"{path.name}: failed to parse ({exc})") from exc

    if not isinstance(mesh, trimesh.Trimesh) or len(mesh.faces) == 0:
        raise CorruptInputError(f"{path.name}: no triangle geometry found")
    if sha256_file(path) != digest:
        raise CorruptInputError(f"{path.name}: source changed while loading")

    return LoadedMesh(mesh=mesh, source_path=path, source_sha256=digest, format=suffix[1:].upper())
