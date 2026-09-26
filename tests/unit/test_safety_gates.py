import pytest
import trimesh

from dentrecon.agents.epsilon import evaluate
from dentrecon.core.confidence import ConfidenceBand
from dentrecon.core.errors import ReleaseBlockedError
from dentrecon.safety.gates import (
    MANDATORY_GATES,
    ClinicianApproval,
    GateResult,
    OverallStatus,
    ValidationOutcome,
    authorize_manufacturing,
    decide_overall,
)


def _all_pass() -> tuple[GateResult, ...]:
    return tuple(GateResult(name=n, passed=True) for n in MANDATORY_GATES)


def _approval(decision: str = "APPROVE") -> ClinicianApproval:
    return ClinicianApproval(reviewer_id="dr-1", role="prosthodontist", decision=decision)


def test_unknown_gate_fails_closed() -> None:
    gates = (*_all_pass()[:-1], GateResult(name=MANDATORY_GATES[-1], passed=None))
    assert decide_overall(gates, ConfidenceBand.HIGH) is OverallStatus.FAIL


def test_missing_gate_fails_closed() -> None:
    assert decide_overall(_all_pass()[:-1], ConfidenceBand.HIGH) is OverallStatus.FAIL


def test_very_low_confidence_rejected_even_if_geometry_passes() -> None:
    assert decide_overall(_all_pass(), ConfidenceBand.VERY_LOW) is (
        OverallStatus.REJECTED_LOW_CONFIDENCE
    )


def test_release_requires_clinician_approval() -> None:
    outcome = ValidationOutcome(
        gates=_all_pass(),
        confidence_band=ConfidenceBand.HIGH,
        overall_status=OverallStatus.PASS_FOR_CLINICAL_REVIEW,
    )
    with pytest.raises(ReleaseBlockedError):
        authorize_manufacturing(outcome, None)
    with pytest.raises(ReleaseBlockedError):
        authorize_manufacturing(outcome, _approval("MODIFY"))
    authorize_manufacturing(outcome, _approval())


def test_release_blocked_on_failed_gate_despite_forged_status() -> None:
    gates = (*_all_pass()[:-1], GateResult(name=MANDATORY_GATES[-1], passed=False))
    outcome = ValidationOutcome(
        gates=gates,
        confidence_band=ConfidenceBand.HIGH,
        overall_status=OverallStatus.PASS_FOR_CLINICAL_REVIEW,
    )
    with pytest.raises(ReleaseBlockedError):
        authorize_manufacturing(outcome, _approval())


def test_epsilon_currently_fails_closed(sphere: trimesh.Trimesh) -> None:
    outcome = evaluate(sphere, 0.99)
    assert outcome.gate("watertight").passed is True
    assert outcome.overall_status is OverallStatus.FAIL
    assert outcome.clinical_review_required is True
