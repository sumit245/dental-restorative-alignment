"""Reconstruction confidence classification (SRS §12).

Thresholds are starting engineering values, not clinically proven. They must be confirmed
or adjusted through validation (tracker DR-605).
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class ConfidenceBand(StrEnum):
    HIGH = "HIGH"
    MODERATE = "MODERATE"
    LOW = "LOW"
    VERY_LOW = "VERY_LOW"


BAND_ACTION: dict[ConfidenceBand, str] = {
    ConfidenceBand.HIGH: "Automated validation + clinical review",
    ConfidenceBand.MODERATE: "Enhanced clinical review",
    ConfidenceBand.LOW: "Mandatory manual reconstruction/review",
    ConfidenceBand.VERY_LOW: "AI reconstruction rejected",
}


@dataclass(frozen=True)
class ConfidenceThresholds:
    high: float = 0.95
    moderate: float = 0.85
    low: float = 0.70

    def __post_init__(self) -> None:
        if not 0.0 <= self.low <= self.moderate <= self.high <= 1.0:
            raise ValueError("thresholds must satisfy 0 <= low <= moderate <= high <= 1")


DEFAULT_THRESHOLDS = ConfidenceThresholds()


def classify_confidence(
    score: float, thresholds: ConfidenceThresholds = DEFAULT_THRESHOLDS
) -> ConfidenceBand:
    if not 0.0 <= score <= 1.0:
        raise ValueError(f"confidence must be within [0, 1], got {score}")
    if score >= thresholds.high:
        return ConfidenceBand.HIGH
    if score >= thresholds.moderate:
        return ConfidenceBand.MODERATE
    if score >= thresholds.low:
        return ConfidenceBand.LOW
    return ConfidenceBand.VERY_LOW
