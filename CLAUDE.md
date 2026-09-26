# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

Python 3.12 managed by `uv` (package `dentrecon`, src layout).

```bash
make install                      # uv sync
make check                        # ruff format --check + ruff check + mypy + pytest
make fmt                          # auto-format + autofix lint
uv run pytest tests/unit/test_mesh.py::test_surface_distance_offset   # single test
uv run pytest -m "not clinical"   # default; `clinical` marker = locked clinical data, never in CI
uv run dentrecon ingest scan.stl --units mm   # run Agent Alpha, print JSON summary
make demo                         # end-to-end smoke run on a synthetic mesh → per-agent status, audit check, gate table (writes var/demo/)
make serve                        # FastAPI via uvicorn factory: dentrecon.api.app:create_app
```

Heavy ML deps live in optional extras (`uv sync --extra ml`, `--extra dicom`); keep the core install light.

## Project status and workflow

Backlog: `task_tracker.md` (Jira-style, keys `DR-<epic><nn>`, SRS refs per ticket). Code docstrings cite tracker keys for deferred work; keep them in sync when closing tickets. Implemented: Alpha ingestion/integrity/normalization, surface metrics, fail-closed gate framework + `authorize_manufacturing`, Zeta pipeline + conflict step 1, hash-chained audit log, REST skeleton. Beta/Gamma/Delta raise `NotImplementedError`, so the pipeline currently halts at Beta by design.

Claude Code setup in `.claude/`:
- Commands: `/next-task`, `/task DR-xxx`, `/new-ticket`, `/check`, `/safety-review`, `/trace`.
- Subagents: one per pipeline agent (`alpha-preprocessing` … `zeta-integration`) plus read-only `clinical-safety-reviewer` and `traceability-auditor`. Tracker "Owner" column names the subagent; `human:*` owners are not for Claude.
- Hooks: PreToolUse `protect_paths.sh` denies writes to `datasets/raw/` and model weights, asks before editing the SRS; PostToolUse `python_quality.sh` runs ruff on edited `.py` files; SessionStart prints active tickets.
- `datasets/*` contents and `var/` (local audit logs) are git-ignored — scan data may contain PHI.

## Code map (big picture)

- `core/contracts.py` `AgentResult` = SRS §14 envelope. `agents/base.py` `BaseAgent.run` deep-copies inputs, times, and maps exceptions → status (`CorruptInput/UnsupportedFormat` → REJECTED, `NotImplementedError` → FAILED with `NOT_IMPLEMENTED:` prefix). New agents subclass it and implement `_execute` returning `AgentOutput`.
- `agents/zeta.py` `Pipeline` passes `{**case_inputs, "upstream": {agent_id: AgentResult}}` to each agent, halts on any status other than SUCCESS/WARNING, audits every step.
- `safety/gates.py` is the only release path. `GateResult.passed=None` means UNKNOWN and blocks exactly like False; `MANDATORY_GATES` missing from an outcome also block. Epsilon (`agents/epsilon.py`) reports unimplemented gates as UNKNOWN, so everything currently FAILs — intended until DR-604/606/607 land.
- `mesh/integrity.py` analyses topology on a vertex-merged copy (STL stores per-face vertices; duplicates are only penalised for non-STL). Quality score is a heuristic placeholder (DR-104).
- `mesh/metrics.py` surface distances are sampled KD-tree estimates, not exact point-to-triangle.

## What the system is

AI-driven reconstruction of worn/fractured/missing dentition (primarily elderly patients) from 3D scans into clinician-reviewable, CAD/CAM-ready restoration meshes. It is a **constrained anatomical reconstruction** system, not free-form mesh generation, and is scoped as potential medical-device software (ISO 13485 / ISO 14971 / IEC 62304, FDA/EU MDR).

## Architecture (SRS §2.1, §6, §14)

Six-agent sequential pipeline, each independently versionable and rollback-able:

| Agent | Role | Key outputs |
|---|---|---|
| Alpha | Ingest STL/OBJ/PLY + DICOM CBCT, integrity checks, normalize units/orientation/scale, provenance | normalized mesh, quality score 0–100, missing regions |
| Beta | Tooth segmentation, numbering (FDI/Universal/Palmer + internal canonical ID), wear/damage classification | per-tooth conditions, severity, confidence, degradation heatmap |
| Gamma | Reference-DB retrieval, registration (landmark coarse → Procrustes/ICP/CPD), SSM priors, deviation field | preserved / partially degraded / fully degraded / missing region labels |
| Delta | Generative reconstruction (preferred hybrid: SSM prior + patient mesh + conditional generative model + geometric constraints + occlusal optimizer) | candidate mesh, confidence map, uncertainty map |
| Epsilon | Deterministic validation: surface metrics (mean/RMS/Hausdorff/HD95), occlusion sim, optional FEA, manufacturability | PASS_FOR_CLINICAL_REVIEW / reject |
| Zeta | Orchestration, conflict resolution, checkpointing, audit logging | — |

Every agent emits the common contract envelope (`agent_id`, `agent_version`, `input_schema_version`, `output_schema_version`, `case_id`, `status`, `confidence`, `warnings`, `errors`, `processing_time_ms`, `model_version`, `provenance`). An agent must never silently modify another agent's output. Zeta resolves conflicts in order: confidence → geometric consistency → clinical safety rule → reprocessing → human review.

Fallback when the generative model fails: patient geometry → SSM reconstruction → template morphing → deterministic mesh repair → validation.

APIs: REST (`/api/v1/reconstruction`, `/{caseId}`, `/{caseId}/validation`, `/{caseId}/approve`, `/{caseId}/reject`) plus WebSocket for review/job/agent events.

## Invariants that code must enforce (SRS §17, §11, §12)

- Original scan files are immutable source evidence; coordinate transforms must be reversible.
- Patient preserved geometry outranks population priors (unless an authorised user overrides). Healthy/young teeth are statistical priors, never direct templates. Demographics (incl. ethnicity) are never the sole anatomical determinant.
- Data model must tag geometry and facts as `Observed` / `Inferred` / `Generated` / `Clinician-confirmed`. Missing clinical info is recorded as `UNKNOWN`, not guessed. AI-estimated scores (TWI/BEWE) are kept distinct from clinician-confirmed scores.
- Uncertainty must increase with synthetic-geometry ratio. Every generated region reports `reconstruction_confidence`, `preserved_geometry_ratio`, `synthetic_geometry_ratio`, `model_version`, `uncertainty_map`.
- No root anatomy generation without CBCT or equivalent evidence.
- Three independent safety layers (model confidence, deterministic geometry validation, clinician approval); high confidence never skips layers 2 or 3. Nothing reaches manufacturing without all mandatory gates and recorded clinician approval.
- Confidence bands (starting thresholds, to be validated): ≥0.95 high; 0.85–0.95 enhanced review; 0.70–0.85 mandatory manual review; <0.70 reject.
- Auto-reject: self-intersections, open/non-manifold surfaces, disconnected components, tooth penetration, excessive occlusal interference, invalid thickness.
- Dataset partitions (train/val/test/clinical-eval) are patient-disjoint. Never train on synthetic degradation alone.
- Every model carries governance metadata (ID, version, training/validation dataset versions, architecture, hyperparameters, metrics, limitations, approved use, regulatory status).

## Engineering targets (not clinical claims)

<100 µm deviation in evaluable regions; <15 min per full arch reconstruction; segmentation and matching <60 s each; validation <3 min excluding FEA; segmentation Dice ≥0.95; tooth ID accuracy ≥98%.

## Traceability

Requirement IDs (`FR-AQ-*`, `FR-AD-*`, `FR-RD-*`, `FR-CA-*`, `FR-GEN-*`, `FR-VR-*`, `FR-INT-*`, `NFR-*`, `CSR-*`) are mapped to agents and verification types in SRS §9.1. Reference these IDs in code, tests, and commits so traceability (IEC 62304) holds.
