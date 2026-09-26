"""Agent Delta — constrained anatomical reconstruction (SRS §3.5, §6).

Preferred hybrid: SSM prior + patient mesh + conditional generator + geometric constraints
+ occlusal optimizer, always followed by Epsilon's deterministic validator.

Every generated region must report (SRS §3.5.4): tooth_id, reconstruction_confidence,
reference_population, preserved_geometry_ratio, synthetic_geometry_ratio, model_version,
uncertainty_map. Uncertainty must grow with synthetic ratio (CSR-003). Preserved patient
geometry outranks priors (CSR-002). No root geometry without CBCT evidence (CSR-006).

Fallback when the generator fails (NFR-REL-002): patient geometry → SSM reconstruction →
template morphing → deterministic mesh repair.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Any

from dentrecon.agents.base import AgentOutput, BaseAgent


class RestorationTarget(StrEnum):
    PATIENT_PRESERVING = "patient_preserving"
    POPULATION_NORMALIZED = "population_normalized"
    AGE_ADJUSTED = "age_adjusted"
    AESTHETIC_BIASED = "aesthetic_biased"
    FUNCTIONAL_BIASED = "functional_biased"


class DeltaAgent(BaseAgent):
    agent_id = "delta-reconstruction"

    def _execute(self, case_id: str, inputs: dict[str, Any]) -> AgentOutput:
        raise NotImplementedError(
            "SSM baseline (DR-501), generator (DR-503), fallback chain (DR-507)"
        )
