"""Agent Gamma — reference retrieval, registration and deviation analysis (SRS §3.3-3.4, §6).

Registration order: landmark/centroid coarse alignment → Procrustes → ICP/CPD refinement.
Output regions: preserved / partially_degraded / fully_degraded / missing (FR-CA-004).
Demographic metadata may weight candidate retrieval but is never the sole anatomical
determinant (CSR-001); reference data are priors, never direct templates.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Any

from dentrecon.agents.base import AgentOutput, BaseAgent


class RegionClass(StrEnum):
    PRESERVED = "preserved"
    PARTIALLY_DEGRADED = "partially_degraded"
    FULLY_DEGRADED = "fully_degraded"
    MISSING = "missing"


class GammaAgent(BaseAgent):
    agent_id = "gamma-matching"

    def _execute(self, case_id: str, inputs: dict[str, Any]) -> AgentOutput:
        raise NotImplementedError(
            "reference retrieval (DR-305), registration (DR-401..403), deviation field (DR-404)"
        )
