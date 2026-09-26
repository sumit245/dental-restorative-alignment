# DentRecon

This project is an AI-driven pipeline for 3D dental restoration and denture reconstruction. It reconstructs dentition that is worn, fractured or missing from intraoral and CBCT scans. The output is a restoration model that a clinician reviews and that is ready for CAD/CAM. The requirements baseline is [`docs/software_requirement_specification.md`](docs/software_requirement_specification.md) (SRS-AIDR-001). The backlog is [`task_tracker.md`](task_tracker.md).

> Engineering prototype. This is not a medical device and is not cleared for clinical use. Every output needs a qualified clinician's approval.

## Quick start

```bash
make install        # uv sync (Python 3.12, creates .venv)
make check          # ruff + mypy + pytest
make demo           # end-to-end run on a synthetic mesh: which agents are live vs pending
uv run dentrecon ingest path/to/scan.stl --units mm
make serve          # REST API on http://127.0.0.1:8000/docs
```

## Pipeline

Alpha (ingest/preprocess) → Beta (segment/diagnose) → Gamma (reference matching) → Delta (reconstruction) → Epsilon (deterministic validation) → Zeta (orchestration/audit) → clinician approval → CAD/CAM export.

Status: Alpha ingestion, the validation gate framework (it fails closed), orchestration, the audit log and the API skeleton are implemented. Beta, Gamma and Delta are stubs, so the pipeline currently halts at Beta. See `task_tracker.md` for details.
