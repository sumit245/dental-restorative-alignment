"""Validation outcome model and manufacturing release control.

Gates fail closed: a gate whose check is not implemented or could not run reports
``passed=None`` (UNKNOWN), and UNKNOWN blocks release exactly like a failure.
"""

from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from dentrecon.core.confidence import ConfidenceBand
from dentrecon.core.errors import ReleaseBlockedError

MANDATORY_GATES: tuple[str, ...] = (
    "watertight",
    "no_self_intersection",
    "single_component",
    "no_degenerate_faces",
    "min_thickness",
    "occlusal_interference",
    "tooth_penetration",
)


class OverallStatus(StrEnum):
    PASS_FOR_CLINICAL_REVIEW = "PASS_FOR_CLINICAL_REVIEW"
    FAIL = "FAIL"
    REJECTED_LOW_CONFIDENCE = "REJECTED_LOW_CONFIDENCE"


class GateResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    name: str
    passed: bool | None  # None = UNKNOWN (not implemented / could not evaluate)
    detail: str = ""


class ValidationOutcome(BaseModel):
    model_config = ConfigDict(frozen=True)

    gates: tuple[GateResult, ...]
    confidence_band: ConfidenceBand
    overall_status: OverallStatus
    clinical_review_required: Literal[True] = True

    def gate(self, name: str) -> GateResult | None:
        return next((g for g in self.gates if g.name == name), None)

    @property
    def blocking_gates(self) -> list[GateResult]:
        blocking = [g for g in self.gates if g.passed is not True]
        present = {g.name for g in self.gates}
        blocking += [
            GateResult(name=n, passed=None, detail="gate missing")
            for n in MANDATORY_GATES
            if n not in present
        ]
        return blocking


def decide_overall(gates: tuple[GateResult, ...], band: ConfidenceBand) -> OverallStatus:
    if band is ConfidenceBand.VERY_LOW:
        return OverallStatus.REJECTED_LOW_CONFIDENCE
    names = {g.name for g in gates}
    if any(n not in names for n in MANDATORY_GATES):
        return OverallStatus.FAIL
    if all(g.passed is True for g in gates):
        return OverallStatus.PASS_FOR_CLINICAL_REVIEW
    return OverallStatus.FAIL


class ClinicianApproval(BaseModel):
    model_config = ConfigDict(frozen=True)

    reviewer_id: str = Field(min_length=1)
    role: str = Field(min_length=1)
    decision: Literal["APPROVE", "MODIFY", "REJECT"]
    reason: str = ""
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))


def authorize_manufacturing(outcome: ValidationOutcome, approval: ClinicianApproval | None) -> None:
    """Raise ``ReleaseBlockedError`` unless every safety layer has passed (SRS §11).

    Layer 1 (confidence) and Layer 2 (geometry) are both in ``outcome``; Layer 3 is the
    recorded clinician approval. High confidence never bypasses layers 2 or 3.
    """
    if outcome.overall_status is not OverallStatus.PASS_FOR_CLINICAL_REVIEW:
        raise ReleaseBlockedError(f"validation status is {outcome.overall_status}")
    blocking = outcome.blocking_gates
    if blocking:
        raise ReleaseBlockedError(
            "gates not passed: " + ", ".join(f"{g.name}={g.passed}" for g in blocking)
        )
    if approval is None:
        raise ReleaseBlockedError("no clinician approval recorded")
    if approval.decision != "APPROVE":
        raise ReleaseBlockedError(f"clinician decision is {approval.decision}")
