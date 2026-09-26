from pathlib import Path

from fastapi.testclient import TestClient

from dentrecon.agents.zeta import Pipeline
from dentrecon.api.app import create_app
from dentrecon.core.audit import AuditLog


def test_pipeline_halts_at_unimplemented_beta(tmp_path: Path, sphere_stl: Path) -> None:
    audit = AuditLog(tmp_path / "audit.jsonl")
    run = Pipeline(audit).run(
        "case-1", {"scan_files": [str(sphere_stl)], "scanner_metadata": {"units": "mm"}}
    )
    assert run.halted_at == "beta-diagnosis"
    assert run.results["beta-diagnosis"].errors[0].startswith("NOT_IMPLEMENTED")
    assert audit.verify()


def test_api_flow(tmp_path: Path, sphere_stl: Path) -> None:
    client = TestClient(create_app(tmp_path / "audit.jsonl"))
    resp = client.post("/api/v1/reconstruction", json={"scan_files": [str(sphere_stl)]})
    assert resp.status_code == 201
    case_id = resp.json()["caseId"]

    assert client.get(f"/api/v1/reconstruction/{case_id}").status_code == 200
    assert client.get(f"/api/v1/reconstruction/{case_id}/validation").status_code == 409

    review = {"reviewer_id": "dr-1", "role": "prosthodontist"}
    assert client.post(f"/api/v1/reconstruction/{case_id}/approve", json=review).status_code == 409
    rejected = client.post(f"/api/v1/reconstruction/{case_id}/reject", json=review)
    assert rejected.json()["reviews"][0]["decision"] == "REJECT"

    assert client.get("/api/v1/reconstruction/nope").status_code == 404
