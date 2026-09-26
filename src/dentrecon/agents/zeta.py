"""Agent Zeta — orchestration, conflict resolution, audit (SRS §6).

The pipeline runs agents in order, passes each a deep copy of all upstream results, stops at
the first result that does not allow continuation, and audits every step.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any

from dentrecon.agents.alpha import AlphaAgent
from dentrecon.agents.base import BaseAgent
from dentrecon.agents.beta import BetaAgent
from dentrecon.agents.delta import DeltaAgent
from dentrecon.agents.epsilon import EpsilonAgent
from dentrecon.agents.gamma import GammaAgent
from dentrecon.core.audit import AuditLog
from dentrecon.core.contracts import AgentResult


def default_agents() -> list[BaseAgent]:
    return [AlphaAgent(), BetaAgent(), GammaAgent(), DeltaAgent(), EpsilonAgent()]


@dataclass
class CaseRun:
    case_id: str
    results: dict[str, AgentResult] = field(default_factory=dict)
    halted_at: str | None = None

    @property
    def completed(self) -> bool:
        return self.halted_at is None


class Pipeline:
    agent_id = "zeta-integration"

    def __init__(self, audit: AuditLog, agents: Sequence[BaseAgent] | None = None) -> None:
        self.audit = audit
        self.agents = list(agents) if agents is not None else default_agents()

    def run(self, case_id: str, case_inputs: dict[str, Any]) -> CaseRun:
        run = CaseRun(case_id=case_id)
        self.audit.append(case_id, self.agent_id, "case_started", {"agents": self._ids()})
        for agent in self.agents:
            result = agent.run(case_id, {**case_inputs, "upstream": dict(run.results)})
            run.results[agent.agent_id] = result
            self.audit.append(case_id, agent.agent_id, "agent_completed", result.summary())
            if not result.status.allows_continuation:
                run.halted_at = agent.agent_id
                self.audit.append(
                    case_id,
                    self.agent_id,
                    "case_halted",
                    {"at": agent.agent_id, "status": result.status, "errors": result.errors},
                )
                break
        return run

    def _ids(self) -> list[str]:
        return [a.agent_id for a in self.agents]


class ResolutionDecision(StrEnum):
    ACCEPT = "ACCEPT"
    HUMAN_REVIEW = "HUMAN_REVIEW"


@dataclass(frozen=True)
class Candidate:
    agent_id: str
    value: Any
    confidence: float


@dataclass(frozen=True)
class Resolution:
    decision: ResolutionDecision
    chosen: Candidate | None
    reason: str


def resolve_conflict(candidates: Sequence[Candidate], margin: float = 0.05) -> Resolution:
    """Deterministic conflict policy (SRS §6 Zeta). Never random.

    Step 1 (confidence comparison) is implemented. Geometric consistency, clinical safety
    rule and reprocessing steps are pending (DR-702); until then unresolved cases escalate.
    """
    if not candidates:
        return Resolution(ResolutionDecision.HUMAN_REVIEW, None, "no candidates")
    ranked = sorted(candidates, key=lambda c: c.confidence, reverse=True)
    if len(ranked) == 1:
        return Resolution(ResolutionDecision.ACCEPT, ranked[0], "single candidate")
    lead = ranked[0].confidence - ranked[1].confidence
    if lead >= margin:
        return Resolution(
            ResolutionDecision.ACCEPT, ranked[0], f"confidence lead {lead:.3f} >= {margin}"
        )
    return Resolution(
        ResolutionDecision.HUMAN_REVIEW, None, f"confidence lead {lead:.3f} < {margin}"
    )
