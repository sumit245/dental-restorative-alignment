"""Agent Epsilon — deterministic validation (SRS §3.6, §6, NFR-REL-001).

Fails closed: gates without an implementation report UNKNOWN, which blocks release.
Clinical review is always required regardless of outcome.
"""

from __future__ import annotations

from typing import Any

import trimesh

from dentrecon.agents.base import AgentOutput, BaseAgent
from dentrecon.core.confidence import ConfidenceBand, classify_confidence
from dentrecon.core.contracts import AgentStatus
from dentrecon.mesh.integrity import check_mesh
from dentrecon.safety.gates import GateResult, OverallStatus, ValidationOutcome, decide_overall


def evaluate(mesh: trimesh.Trimesh, confidence: float | None) -> ValidationOutcome:
    report = check_mesh(mesh)
    gates = (
        GateResult(name="watertight", passed=report.is_watertight),
        GateResult(
            name="single_component",
            passed=report.n_components == 1,
            detail=f"{report.n_components} components",
        ),
        GateResult(
            name="no_degenerate_faces",
            passed=report.degenerate_faces == 0,
            detail=f"{report.degenerate_faces} degenerate faces",
        ),
        GateResult(name="no_self_intersection", passed=None, detail="not implemented (DR-604)"),
        GateResult(name="min_thickness", passed=None, detail="not implemented (DR-606)"),
        GateResult(name="occlusal_interference", passed=None, detail="not implemented (DR-607)"),
        GateResult(name="tooth_penetration", passed=None, detail="not implemented (DR-607)"),
    )
    band = ConfidenceBand.VERY_LOW if confidence is None else classify_confidence(confidence)
    return ValidationOutcome(
        gates=gates, confidence_band=band, overall_status=decide_overall(gates, band)
    )


class EpsilonAgent(BaseAgent):
    agent_id = "epsilon-validation"

    def _execute(self, case_id: str, inputs: dict[str, Any]) -> AgentOutput:
        delta = inputs.get("upstream", {}).get("delta-reconstruction")
        if delta is None:
            return AgentOutput(status=AgentStatus.FAILED, errors=["no Delta output to validate"])
        mesh = delta.payload.get("restoration_mesh")
        confidence = delta.payload.get("reconstruction_confidence")
        if mesh is None:
            return AgentOutput(status=AgentStatus.FAILED, errors=["Delta output has no mesh"])

        outcome = evaluate(mesh, confidence)
        errors = [] if confidence is not None else ["reconstruction_confidence missing"]
        status = (
            AgentStatus.SUCCESS
            if outcome.overall_status is OverallStatus.PASS_FOR_CLINICAL_REVIEW
            else AgentStatus.REJECTED
        )
        return AgentOutput(
            status=status,
            errors=errors,
            warnings=[f"gate {g.name}: {g.passed} {g.detail}" for g in outcome.blocking_gates],
            payload={"validation": outcome.model_dump(mode="json")},
        )
