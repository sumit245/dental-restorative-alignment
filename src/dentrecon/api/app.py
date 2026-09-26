"""REST API (SRS §4.4).

Development skeleton: in-memory case store, synchronous pipeline execution, no auth.
Persistent store, GPU job queue, WebSocket events, RBAC/MFA are tracked (DR-801..806, DR-1001).
"""

from __future__ import annotations

import os
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from dentrecon.agents.zeta import CaseRun, Pipeline
from dentrecon.core.audit import AuditLog
from dentrecon.safety.gates import ClinicianApproval, OverallStatus, ValidationOutcome

DEFAULT_AUDIT_PATH = Path("var/audit/audit.jsonl")


class ReconstructionRequest(BaseModel):
    scan_files: list[str] = Field(min_length=1)
    scanner_metadata: dict[str, Any] = Field(default_factory=dict)


class ReviewRequest(BaseModel):
    reviewer_id: str = Field(min_length=1)
    role: str = Field(min_length=1)
    reason: str = ""


@dataclass
class CaseRecord:
    run: CaseRun
    reviews: list[ClinicianApproval] = field(default_factory=list)

    @property
    def validation(self) -> ValidationOutcome | None:
        eps = self.run.results.get("epsilon-validation")
        if eps is None or "validation" not in eps.payload:
            return None
        return ValidationOutcome.model_validate(eps.payload["validation"])

    def view(self) -> dict[str, Any]:
        return {
            "caseId": self.run.case_id,
            "completed": self.run.completed,
            "haltedAt": self.run.halted_at,
            "agents": {k: r.summary() for k, r in self.run.results.items()},
            "reviews": [r.model_dump(mode="json") for r in self.reviews],
        }


def create_app(audit_path: Path | None = None) -> FastAPI:
    audit = AuditLog(audit_path or Path(os.environ.get("DENTRECON_AUDIT_LOG", DEFAULT_AUDIT_PATH)))
    pipeline = Pipeline(audit)
    cases: dict[str, CaseRecord] = {}
    app = FastAPI(title="DentRecon", version="0.1.0")

    def get_case(case_id: str) -> CaseRecord:
        if case_id not in cases:
            raise HTTPException(status_code=404, detail="case not found")
        return cases[case_id]

    @app.post("/api/v1/reconstruction", status_code=201)
    def create_reconstruction(req: ReconstructionRequest) -> dict[str, Any]:
        case_id = str(uuid.uuid4())
        run = pipeline.run(case_id, req.model_dump())
        cases[case_id] = CaseRecord(run=run)
        return cases[case_id].view()

    @app.get("/api/v1/reconstruction/{case_id}")
    def read_reconstruction(case_id: str) -> dict[str, Any]:
        return get_case(case_id).view()

    @app.get("/api/v1/reconstruction/{case_id}/validation")
    def read_validation(case_id: str) -> dict[str, Any]:
        outcome = get_case(case_id).validation
        if outcome is None:
            raise HTTPException(status_code=409, detail="case has not reached validation")
        return outcome.model_dump(mode="json")

    @app.post("/api/v1/reconstruction/{case_id}/approve")
    def approve(case_id: str, req: ReviewRequest) -> dict[str, Any]:
        record = get_case(case_id)
        outcome = record.validation
        if outcome is None or outcome.overall_status is not OverallStatus.PASS_FOR_CLINICAL_REVIEW:
            raise HTTPException(
                status_code=409, detail="approval requires PASS_FOR_CLINICAL_REVIEW validation"
            )
        return _review(record, audit, req, "APPROVE")

    @app.post("/api/v1/reconstruction/{case_id}/reject")
    def reject(case_id: str, req: ReviewRequest) -> dict[str, Any]:
        return _review(get_case(case_id), audit, req, "REJECT")

    return app


def _review(
    record: CaseRecord,
    audit: AuditLog,
    req: ReviewRequest,
    decision: Literal["APPROVE", "REJECT"],
) -> dict[str, Any]:
    approval = ClinicianApproval(
        reviewer_id=req.reviewer_id, role=req.role, decision=decision, reason=req.reason
    )
    record.reviews.append(approval)
    audit.append(
        record.run.case_id, req.reviewer_id, "clinical_review", approval.model_dump(mode="json")
    )
    return record.view()
