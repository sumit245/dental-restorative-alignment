"""Evidence tagging and scan provenance (SRS FR-AQ-008, CSR-004, CSR-005)."""

from __future__ import annotations

from enum import StrEnum
from typing import Final, Generic, TypeVar

from pydantic import BaseModel, ConfigDict

UNKNOWN: Final = "UNKNOWN"
"""Sentinel for missing clinical information. Never guess a value instead (CSR-004)."""

T = TypeVar("T")


class Evidence(StrEnum):
    """Epistemic status of every fact and geometry region (CSR-005)."""

    OBSERVED = "OBSERVED"
    INFERRED = "INFERRED"
    GENERATED = "GENERATED"
    CLINICIAN_CONFIRMED = "CLINICIAN_CONFIRMED"


class Tagged(BaseModel, Generic[T]):
    """A value paired with how we know it."""

    model_config = ConfigDict(frozen=True)

    value: T
    evidence: Evidence
    source: str


class ScanProvenance(BaseModel):
    model_config = ConfigDict(frozen=True)

    source_path: str
    source_sha256: str
    format: str
    scanner: str = UNKNOWN
    units: str = UNKNOWN
    source_resolution: str = UNKNOWN
    coordinate_system: str = UNKNOWN
    acquisition_timestamp: str = UNKNOWN
