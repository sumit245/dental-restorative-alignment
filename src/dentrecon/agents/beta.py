"""Agent Beta — segmentation, numbering and degradation diagnosis (SRS §3.2, §6).

Contract (per tooth): id (FDI via ``ToothId``), type, conditions, affected_surface, severity,
confidence, model_version, evidence_region. AI wear scores (TWI/BEWE) must be tagged
``Evidence.INFERRED`` and never presented as clinician-confirmed (FR-AD-006).
Safety-critical ambiguity routes to NEEDS_REVIEW.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Any

from dentrecon.agents.base import AgentOutput, BaseAgent


class Condition(StrEnum):
    ATTRITION = "attrition"
    ABRASION = "abrasion"
    EROSION = "erosion"
    ABFRACTION = "abfraction"
    CARIES_SURFACE_LOSS = "caries_surface_loss"
    FRACTURE = "fracture"
    MISSING = "missing"
    RESTORATION = "restoration"
    IMPLANT_COMPONENT = "implant_component"


class BetaAgent(BaseAgent):
    agent_id = "beta-diagnosis"

    def _execute(self, case_id: str, inputs: dict[str, Any]) -> AgentOutput:
        raise NotImplementedError(
            "tooth segmentation (DR-201), numbering (DR-202), classification (DR-203)"
        )
