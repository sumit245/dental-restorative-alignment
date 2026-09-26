"""Agent base class enforcing the SRS §14 contract.

``run`` deep-copies inputs before handing them to ``_execute`` so an agent can never mutate
upstream results, times execution, and maps exceptions to contract statuses.
"""

from __future__ import annotations

import copy
import time
from abc import ABC, abstractmethod
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any, ClassVar

from dentrecon.core.contracts import AgentResult, AgentStatus
from dentrecon.core.errors import CorruptInputError, UnsupportedFormatError


@dataclass
class AgentOutput:
    status: AgentStatus
    payload: dict[str, Any] = field(default_factory=dict)
    confidence: float | None = None
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    model_version: str | None = None
    provenance: dict[str, Any] = field(default_factory=dict)


class BaseAgent(ABC):
    agent_id: ClassVar[str]
    agent_version: ClassVar[str] = "0.1.0"
    input_schema_version: ClassVar[str] = "1.0"
    output_schema_version: ClassVar[str] = "1.0"

    def run(self, case_id: str, inputs: Mapping[str, Any]) -> AgentResult:
        start = time.perf_counter()
        isolated = copy.deepcopy(dict(inputs))
        try:
            out = self._execute(case_id, isolated)
        except (CorruptInputError, UnsupportedFormatError) as exc:
            out = AgentOutput(status=AgentStatus.REJECTED, errors=[str(exc)])
        except NotImplementedError as exc:
            out = AgentOutput(status=AgentStatus.FAILED, errors=[f"NOT_IMPLEMENTED: {exc}"])
        except Exception as exc:
            out = AgentOutput(status=AgentStatus.FAILED, errors=[f"{type(exc).__name__}: {exc}"])
        elapsed_ms = int((time.perf_counter() - start) * 1000)
        return AgentResult(
            agent_id=self.agent_id,
            agent_version=self.agent_version,
            input_schema_version=self.input_schema_version,
            output_schema_version=self.output_schema_version,
            case_id=case_id,
            status=out.status,
            confidence=out.confidence,
            warnings=tuple(out.warnings),
            errors=tuple(out.errors),
            processing_time_ms=elapsed_ms,
            model_version=out.model_version,
            provenance=out.provenance,
            payload=out.payload,
        )

    @abstractmethod
    def _execute(self, case_id: str, inputs: dict[str, Any]) -> AgentOutput: ...
