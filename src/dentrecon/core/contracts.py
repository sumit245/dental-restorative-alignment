"""Agent contract envelope (SRS §14).

Every agent returns an ``AgentResult``. Results are frozen; downstream agents receive deep
copies of upstream results so no agent can quietly modify another agent's output.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class AgentStatus(StrEnum):
    SUCCESS = "SUCCESS"
    WARNING = "WARNING"
    NEEDS_REVIEW = "NEEDS_REVIEW"
    REJECTED = "REJECTED"
    FAILED = "FAILED"

    @property
    def allows_continuation(self) -> bool:
        return self in (AgentStatus.SUCCESS, AgentStatus.WARNING)


class AgentResult(BaseModel):
    model_config = ConfigDict(frozen=True, arbitrary_types_allowed=True)

    agent_id: str
    agent_version: str
    input_schema_version: str
    output_schema_version: str
    case_id: str
    status: AgentStatus
    confidence: float | None = Field(default=None, ge=0.0, le=1.0)
    warnings: tuple[str, ...] = ()
    errors: tuple[str, ...] = ()
    processing_time_ms: int = Field(ge=0)
    model_version: str | None = None
    provenance: dict[str, Any] = Field(default_factory=dict)
    payload: dict[str, Any] = Field(default_factory=dict)

    def summary(self) -> dict[str, Any]:
        """JSON-safe view without the (possibly non-serializable) payload."""
        return self.model_dump(mode="json", exclude={"payload"})
