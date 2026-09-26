"""Agent Alpha — acquisition and preprocessing (SRS §3.1, §6).

Implemented: STL/OBJ/PLY ingestion, integrity report, quality score, reversible
normalization (unit scaling + centroid translation), provenance.
Not yet: DICOM (DR-102), noise/artifact removal (DR-106), orientation normalization
(DR-107), missing-region detection (DR-105), segmentation candidates (DR-108).
"""

from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Any

import numpy as np

from dentrecon.agents.base import AgentOutput, BaseAgent
from dentrecon.core.contracts import AgentStatus
from dentrecon.core.errors import CorruptInputError, UnsupportedFormatError
from dentrecon.core.provenance import UNKNOWN, ScanProvenance
from dentrecon.mesh.integrity import check_mesh
from dentrecon.mesh.io import load_mesh

UNIT_TO_MM: dict[str, float] = {"mm": 1.0, "cm": 10.0, "m": 1000.0, "um": 1e-3, "µm": 1e-3}
QUALITY_REVIEW_THRESHOLD = 60  # placeholder until calibrated (DR-104)


def normalization_transform(centroid: np.ndarray, scale: float) -> np.ndarray:
    """4x4 transform: translate centroid to origin, then scale to millimetres."""
    t = np.eye(4)
    t[:3, 3] = -centroid
    s = np.diag([scale, scale, scale, 1.0])
    return s @ t


class AlphaAgent(BaseAgent):
    agent_id = "alpha-preprocessing"

    def _execute(self, case_id: str, inputs: dict[str, Any]) -> AgentOutput:
        files = [Path(p) for p in inputs.get("scan_files", [])]
        meta: dict[str, Any] = inputs.get("scanner_metadata", {}) or {}
        if not files:
            return AgentOutput(status=AgentStatus.REJECTED, errors=["no scan files supplied"])

        warnings: list[str] = []
        errors: list[str] = []
        scans: list[dict[str, Any]] = []

        units = str(meta.get("units", UNKNOWN))
        scale = UNIT_TO_MM.get(units)
        if scale is None:
            warnings.append(f"units {units}: scale not validated, geometry left unscaled")
            scale = 1.0

        for path in files:
            if path.suffix.lower() == ".dcm":
                errors.append(f"{path.name}: DICOM ingestion not implemented (DR-102)")
                continue
            try:
                loaded = load_mesh(path)
            except (CorruptInputError, UnsupportedFormatError) as exc:
                errors.append(str(exc))
                continue

            report = check_mesh(loaded.mesh, penalize_duplicates=loaded.format != "STL")
            normalized = loaded.mesh.copy()
            normalized.merge_vertices()
            transform = normalization_transform(np.asarray(normalized.centroid), scale)
            normalized.apply_transform(transform)

            provenance = ScanProvenance(
                source_path=str(loaded.source_path),
                source_sha256=loaded.source_sha256,
                format=loaded.format,
                scanner=str(meta.get("scanner", UNKNOWN)),
                units=units,
                source_resolution=str(meta.get("source_resolution", UNKNOWN)),
                coordinate_system=str(meta.get("coordinate_system", UNKNOWN)),
                acquisition_timestamp=str(meta.get("acquisition_timestamp", UNKNOWN)),
            )
            warnings.extend(f"{path.name}: {issue}" for issue in report.issues)
            scans.append(
                {
                    "provenance": provenance.model_dump(),
                    "integrity": asdict(report),
                    "normalized_mesh": normalized,
                    "transform": transform.tolist(),
                    "inverse_transform": np.linalg.inv(transform).tolist(),
                }
            )

        if errors:
            # Failure Type A: reject, explain, request rescanning. Never partially process.
            return AgentOutput(
                status=AgentStatus.REJECTED,
                errors=[*errors, "request rescan or corrected export"],
                warnings=warnings,
            )

        quality_score = min(s["integrity"]["quality_score"] for s in scans)
        if quality_score < QUALITY_REVIEW_THRESHOLD:
            status = AgentStatus.NEEDS_REVIEW
        elif warnings:
            status = AgentStatus.WARNING
        else:
            status = AgentStatus.SUCCESS

        return AgentOutput(
            status=status,
            warnings=warnings,
            payload={
                "scans": scans,
                "quality_score": quality_score,
                "missing_regions": UNKNOWN,  # DR-105
                "segmentation_candidates": UNKNOWN,  # DR-108
            },
            provenance={"scans": [s["provenance"] for s in scans]},
        )
