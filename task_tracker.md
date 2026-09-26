# Task Tracker — DentRecon (SRS-AIDR-001)

Jira-style backlog derived from `docs/software_requirement_specification.md`. One row per ticket. Keep the column layout intact: the `SessionStart` hook and the `/task`, `/next-task` and `/new-ticket` commands parse it.

**Key:** `DR-<epic><nn>`  **Types:** Story · Task · Spike · Bug
**Priority:** P0 safety-critical / mandatory gate · P1 mandatory (SRS "M") · P2 desirable ("D") · P3 future ("F")
**Status:** TODO · IN PROGRESS · IN REVIEW · BLOCKED · DONE
**Owner:** subagent in `.claude/agents/`, or `human:<role>` for work only people can do (clinical, regulatory, data access)

## Workflow

`/next-task` → `/task DR-xxx` → tests first → `make check` → `/safety-review` (for agent, gate, API or data changes) → status `IN REVIEW` → a person reviews and sets `DONE`. `/trace` reports how requirements map to code, tests and tickets.

## Sprint plan

| Sprint | Goal | Tickets |
|---|---|---|
| S0 — Foundation | Scaffold, contracts, safety primitives, Alpha ingestion | DR-001–007, DR-101, DR-601, DR-609, DR-701, DR-806 |
| S1 — Hardening + decisions | CI, test fixtures, stack decision, integrity gaps, regulatory framing | DR-008, DR-009, DR-010, DR-103, DR-107, DR-604, DR-1101, DR-1103, DR-302 |
| S2 — Geometry core | Registration, deterministic gates, SSM prerequisites | DR-401, DR-402, DR-403, DR-606, DR-304, DR-306, DR-303 |
| S3 — First end-to-end | Segmentation baseline, SSM reconstruction, full gate set | DR-201, DR-202, DR-307, DR-501, DR-502, DR-607 |

---

## E00 — Project Foundation

| Key | Type | Summary | Priority | Status | Owner | SRS | Depends | Acceptance |
|---|---|---|---|---|---|---|---|---|
| DR-001 | Task | Project scaffold: uv, ruff, mypy, pytest, Makefile, src layout | P1 | DONE | zeta-integration | §8.4 | — | `make check` green |
| DR-002 | Story | Agent contract envelope + BaseAgent input isolation | P0 | DONE | zeta-integration | §14 | DR-001 | Agent cannot mutate upstream (test) |
| DR-003 | Story | Evidence tags, UNKNOWN sentinel, ScanProvenance | P0 | DONE | zeta-integration | CSR-004, CSR-005, FR-AQ-008 | DR-001 | Enum + model in `core/provenance.py` |
| DR-004 | Story | Confidence band classifier with starting thresholds | P0 | DONE | epsilon-validation | §12 | DR-001 | Boundary tests at 0.95/0.85/0.70 |
| DR-005 | Story | Tooth ID conversion FDI ↔ Universal ↔ Palmer ↔ canonical | P1 | DONE | beta-diagnosis | FR-AD-002 | DR-001 | All 32 permanent teeth round-trip |
| DR-006 | Story | Hash-chained append-only audit log | P0 | DONE | zeta-integration | NFR-SEC-002 | DR-001 | Tamper + deletion detected (WORM storage → DR-704) |
| DR-007 | Task | Claude Code agents, hooks, commands, rules | P2 | DONE | zeta-integration | §6, §21 | — | `.claude/` populated; hooks smoke-tested |
| DR-008 | Task | CI pipeline: lint, mypy, tests on every push | P1 | TODO | zeta-integration | §8.4 | DR-001 | CI blocks merge on failure |
| DR-009 | Task | Synthetic dental-like fixture generator (arches, worn cusps, holes, noise) | P1 | TODO | alpha-preprocessing | §7.5, FR-AQ-003 | DR-001 | Seeded, deterministic fixtures used by tests |
| DR-010 | Spike | Choose geometry/ML stack and representation (mesh vs point vs implicit; PyTorch3D/Open3D/Kaolin) | P1 | TODO | delta-reconstruction | §3.5.1 | — | ADR written with trade-offs |
| DR-011 | Task | ADR folder `docs/adr/` + ADR-0001 (Python/uv/trimesh baseline) | P2 | TODO | zeta-integration | §8.4 | — | ADR merged |

## E01 — Acquisition & Preprocessing (Agent Alpha)

| Key | Type | Summary | Priority | Status | Owner | SRS | Depends | Acceptance |
|---|---|---|---|---|---|---|---|---|
| DR-101 | Story | STL/OBJ/PLY ingestion with source SHA-256, read-only | P1 | DONE | alpha-preprocessing | FR-AQ-001, FR-AQ-006 | DR-002 | Source hash unchanged after run (test) |
| DR-102 | Story | DICOM CBCT ingestion (pydicom, series → volume + metadata) | P1 | TODO | alpha-preprocessing | FR-AQ-002 | DR-101 | Loads a sample series; spacing/orientation recorded |
| DR-103 | Story | Mesh integrity detection — remaining: self-intersections, scanner artifacts, corrupted-file variants | P0 | IN PROGRESS | alpha-preprocessing | FR-AQ-003 | DR-101 | Done: duplicates, degenerate, non-manifold, holes, components, winding, inverted normals, density |
| DR-104 | Story | Calibrate 0–100 input-quality score against labelled scans | P1 | TODO | alpha-preprocessing | FR-AQ-004 | DR-103, DR-303 | Score correlates with expert rating; threshold justified |
| DR-105 | Story | Missing anatomical region detection | P1 | TODO | alpha-preprocessing | FR-AQ-005 | DR-201 | Missing regions explicitly marked (not UNKNOWN) |
| DR-106 | Story | Noise/artifact removal (non-clinical repair only, every change logged) | P1 | TODO | alpha-preprocessing | §6 Alpha | DR-103 | Repairs listed in provenance; no clinical geometry altered |
| DR-107 | Story | Orientation/coordinate normalization (occlusal-plane frame, reversible) | P1 | TODO | alpha-preprocessing | FR-AQ-007 | DR-101 | Transform + inverse stored; round-trip error < 1e-6 mm |
| DR-108 | Story | Candidate anatomical regions (tooth vs gingiva) | P2 | TODO | alpha-preprocessing | §6 Alpha | DR-107 | Candidates emitted in payload |
| DR-109 | Story | Mesh density normalization (remesh, reversible vertex mapping) | P2 | TODO | alpha-preprocessing | FR-AQ-007 | DR-103 | Target edge length met; mapping to source kept |
| DR-110 | Story | Scanner vendor abstraction (3Shape, Dentsply Sirona, iTero, generic) | P2 | TODO | alpha-preprocessing | §4.1 | DR-101 | Only documented/authorised interfaces used |
| DR-111 | Task | Acquisition acceptance suite (≥99.5% ingest, scale error <0.1%) | P1 | TODO | alpha-preprocessing | §3.1 AC | DR-009 | Suite runs in CI and reports pass rates |

## E02 — Segmentation & Diagnosis (Agent Beta)

| Key | Type | Summary | Priority | Status | Owner | SRS | Depends | Acceptance |
|---|---|---|---|---|---|---|---|---|
| DR-201 | Story | Tooth instance segmentation baseline model | P0 | TODO | beta-diagnosis | FR-AD-001 | DR-010, DR-302 | Dice ≥0.95 on locked set (routine cases) |
| DR-202 | Story | FDI numbering of segmented teeth | P0 | TODO | beta-diagnosis | FR-AD-002 | DR-201, DR-005 | ID accuracy ≥98% |
| DR-203 | Story | Wear/damage classifier (9 condition classes) | P0 | TODO | beta-diagnosis | FR-AD-003 | DR-201 | Sensitivity ≥90% per target class |
| DR-204 | Story | Per-classification record: condition, confidence, surface, severity, model_version, evidence_region | P1 | TODO | beta-diagnosis | FR-AD-004 | DR-203 | Schema enforced by pydantic model |
| DR-205 | Story | 3D degradation heatmap (5-level scale) | P2 | TODO | beta-diagnosis | FR-AD-005 | DR-404 | Per-vertex scalar exported with legend |
| DR-206 | Story | TWI/BEWE estimates tagged INFERRED, kept separate from clinician scores | P1 | TODO | beta-diagnosis | FR-AD-006, CSR-005 | DR-203 | Test: AI score never CLINICIAN_CONFIRMED |
| DR-207 | Story | Confidence calibration + below-threshold routing to review | P0 | TODO | beta-diagnosis | FR-AD-004, §3.2 AC | DR-203 | ECE within agreed threshold; NEEDS_REVIEW path tested |
| DR-208 | Story | Segmentation failure: retry alternate model → manual review | P1 | TODO | beta-diagnosis | §15 (B) | DR-201 | Routing tested |
| DR-209 | Story | Anatomical landmark detection (cusps, fossae, ridges, CEJ, contacts) | P1 | TODO | beta-diagnosis | §1.3, §7.3 | DR-201, DR-303 | Landmark error reported per class |

## E03 — Reference Database & Data Governance

| Key | Type | Summary | Priority | Status | Owner | SRS | Depends | Acceptance |
|---|---|---|---|---|---|---|---|---|
| DR-301 | Story | Reference DB schema: age strata A–D, metadata, provenance | P1 | TODO | gamma-matching | §3.3, FR-RD-001 | DR-003 | Schema + migration; provenance required |
| DR-302 | Task | Data acquisition plan, DUAs/ethics approval (target ≥2,000 arches) | P0 | TODO | human:data-lead | §7.1, §7.2 | — | Approved protocol on file |
| DR-303 | Task | Annotation standard + tooling (landmarks, annotator, version, adjudication) | P1 | TODO | gamma-matching | §7.3, §7.4 | DR-302 | Annotation JSON schema + validator |
| DR-304 | Story | De-identification / pseudonymisation pipeline | P0 | TODO | gamma-matching | FR-RD-002 | DR-301 | No direct identifiers survive (test corpus) |
| DR-305 | Story | Reference candidate retrieval (demographics weight, never determine) | P1 | TODO | gamma-matching | CSR-001, §6 Gamma | DR-301, DR-307 | Test: removing demographics still yields candidates |
| DR-306 | Story | Patient-disjoint partitioning + leakage check | P0 | TODO | gamma-matching | FR-RD-003, FR-RD-004 | DR-301 | Check fails CI on any overlap |
| DR-307 | Story | Per-tooth-class statistical shape models | P1 | TODO | gamma-matching | FR-RD-005 | DR-303, DR-401 | SSM per class with explained-variance report |
| DR-308 | Story | Synthetic degradation augmentation (wear, cusp loss, fractures, holes, noise) | P1 | TODO | gamma-matching | §7.5 | DR-009 | Never used alone for training (guard) |
| DR-309 | Task | Dataset diversity/stratification report | P2 | TODO | gamma-matching | §7.2 | DR-301 | Report per age, sex, scanner, site |

## E04 — Comparative Analysis (Agent Gamma)

| Key | Type | Summary | Priority | Status | Owner | SRS | Depends | Acceptance |
|---|---|---|---|---|---|---|---|---|
| DR-401 | Story | Coarse registration from landmarks, arch geometry, centroids | P1 | TODO | gamma-matching | FR-CA-001 | DR-107 | Recovers known rigid transform on synthetic data |
| DR-402 | Story | Procrustes alignment | P1 | TODO | gamma-matching | FR-CA-002 | DR-401 | Closed-form test vs ground truth |
| DR-403 | Story | ICP + CPD refinement | P1 | TODO | gamma-matching | FR-CA-002 | DR-402 | Converges; registration error reported |
| DR-404 | Story | Deviation field (reference − patient) | P1 | TODO | gamma-matching | FR-CA-003 | DR-403 | Signed per-vertex field |
| DR-405 | Story | Region classification: preserved / partial / full / missing | P0 | TODO | gamma-matching | FR-CA-004 | DR-404 | No false "preserved" in safety-critical regions (test set) |
| DR-406 | Story | Poor-match fallback: expand search → population SSM → raise uncertainty → review | P1 | TODO | gamma-matching | §15 (C) | DR-305 | Routing tested |
| DR-407 | Task | Matching reproducibility and <60 s/full-arch benchmark | P2 | TODO | gamma-matching | NFR-PERF-003 | DR-403 | Deterministic re-run; timing recorded |

## E05 — AI Reconstruction (Agent Delta)

| Key | Type | Summary | Priority | Status | Owner | SRS | Depends | Acceptance |
|---|---|---|---|---|---|---|---|---|
| DR-501 | Story | Deterministic SSM/template-morphing reconstruction baseline | P0 | TODO | delta-reconstruction | FR-GEN-001, NFR-REL-002 | DR-307, DR-405 | Watertight output on synthetic worn molars |
| DR-502 | Story | Preserve patient geometry in preserved regions | P0 | TODO | delta-reconstruction | FR-GEN-002, CSR-002 | DR-501 | Preserved vertices within tolerance of input |
| DR-503 | Story | Conditional generative model prototype (diffusion first) | P1 | TODO | delta-reconstruction | FR-GEN-001, §3.5.1 | DR-010, DR-501 | Beats SSM baseline on held-out set |
| DR-504 | Story | Anatomical constraints: occlusal plane, Curves of Spee/Wilson, arch width/length | P0 | TODO | delta-reconstruction | FR-GEN-003, §3.5.2 | DR-501 | Constraint violations reported and rejected |
| DR-505 | Story | Uncertainty map; uncertainty increases with synthetic ratio | P0 | TODO | delta-reconstruction | FR-GEN-004, CSR-003, NFR-ACC-002 | DR-501 | Property test for monotonicity |
| DR-506 | Story | Per-region output record (§3.5.4 fields) | P0 | TODO | delta-reconstruction | §3.5.4, §5.6 | DR-501 | Pydantic model; all fields required |
| DR-507 | Story | Generator failure fallback chain | P0 | TODO | delta-reconstruction | NFR-REL-002, §15 (D) | DR-501, DR-503 | Injected failure → SSM path → Epsilon |
| DR-508 | Story | User controls: restoration target, morphological age, manufacturing params | P2 | TODO | delta-reconstruction | FR-GEN-005, §3.5.3 | DR-501 | Parameters recorded in provenance |
| DR-509 | Story | Occlusal optimizer | P1 | TODO | delta-reconstruction | §3.5.1 | DR-607 | Reduces interference without breaking preserved regions |
| DR-510 | Story | Root reconstruction gated on CBCT evidence | P0 | TODO | delta-reconstruction | CSR-006 | DR-102 | Test: no CBCT → no root geometry |
| DR-511 | Story | Soft-tissue interfaces (gingival margin, papilla, emergence, pontic contact) | P2 | TODO | delta-reconstruction | §3.5.2 | DR-501 | Only when soft-tissue geometry available |
| DR-512 | Task | Per-class accuracy report (incisor/canine/premolar/molar; partial/complete/missing) | P1 | TODO | delta-reconstruction | NFR-ACC-001, NFR-ACC-003 | DR-501, DR-601 | Report generated from eval run |

## E06 — Validation & Safety Gates (Agent Epsilon)

| Key | Type | Summary | Priority | Status | Owner | SRS | Depends | Acceptance |
|---|---|---|---|---|---|---|---|---|
| DR-601 | Story | Surface metrics: mean, RMS, Hausdorff, HD95 | P1 | DONE | epsilon-validation | FR-VR-001 | DR-001 | Identity = 0; known offset recovered |
| DR-602 | Story | Curvature deviation metric | P1 | TODO | epsilon-validation | FR-VR-001 | DR-601 | Tested on analytic surfaces |
| DR-603 | Story | Cusp-position and occlusal-contact deviation | P1 | TODO | epsilon-validation | FR-VR-001 | DR-209, DR-607 | Per-cusp deviation reported |
| DR-604 | Story | Self-intersection gate | P0 | TODO | epsilon-validation | FR-VR-004 | DR-609 | Replaces UNKNOWN; fail + pass + fail-closed tests |
| DR-605 | Task | Validate or tune confidence thresholds | P1 | TODO | epsilon-validation | §12 | DR-207, DR-1201 | Evidence recorded; thresholds updated via change control |
| DR-606 | Story | Minimum thickness gate (material-specific) | P0 | TODO | epsilon-validation | FR-VR-004, §3.5.3 | DR-609 | Replaces UNKNOWN; tested per material |
| DR-607 | Story | Occlusal contact simulation + interference/penetration gates | P0 | TODO | epsilon-validation | FR-VR-002, FR-VR-004 | DR-609 | Replaces 2 UNKNOWN gates |
| DR-608 | Story | FEA with validated material/loading models | P2 | TODO | epsilon-validation | FR-VR-003 | DR-607 | Stress/strain/displacement output |
| DR-609 | Story | Fail-closed gate framework + `authorize_manufacturing` | P0 | DONE | epsilon-validation | NFR-REL-001, CSR-007, §11 | DR-004 | UNKNOWN/missing gate blocks; approval required |
| DR-610 | Task | Validation <3 min/full-arch benchmark (excl. FEA) | P2 | TODO | epsilon-validation | NFR-PERF-004 | DR-607 | Timing recorded |

## E07 — Orchestration, Audit & Model Governance (Agent Zeta)

| Key | Type | Summary | Priority | Status | Owner | SRS | Depends | Acceptance |
|---|---|---|---|---|---|---|---|---|
| DR-701 | Story | Sequential pipeline with halt-on-failure and per-step audit | P1 | DONE | zeta-integration | FR-INT-001 | DR-002, DR-006 | Halts at first blocking status (test) |
| DR-702 | Story | Full conflict policy: geometric consistency, safety rule, reprocessing | P1 | IN PROGRESS | zeta-integration | FR-INT-002 | DR-701 | Step 1 (confidence margin) done; others escalate |
| DR-703 | Story | Version checkpointing of case artifacts | P1 | TODO | zeta-integration | FR-INT-003 | DR-706 | Every proposal/approval is a retrievable version |
| DR-704 | Story | Immutable (WORM) audit storage | P0 | TODO | zeta-integration | NFR-SEC-002 | DR-006 | Stored entries cannot be modified |
| DR-705 | Story | Model registry with governance metadata | P1 | TODO | zeta-integration | §13 | DR-010 | Unregistered model cannot run |
| DR-706 | Story | Content-addressed artifact store for meshes | P1 | TODO | zeta-integration | FR-INT-003 | DR-701 | Payload meshes stored by hash, not in memory |
| DR-707 | Story | Failure-type routing A–E | P1 | TODO | zeta-integration | §15 | DR-701 | Each type routed as specified (tests) |

## E08 — API & Clinician Review

| Key | Type | Summary | Priority | Status | Owner | SRS | Depends | Acceptance |
|---|---|---|---|---|---|---|---|---|
| DR-806 | Story | REST skeleton: create/get/validation/approve/reject | P1 | DONE | zeta-integration | §4.4 | DR-701 | Approve refused unless PASS_FOR_CLINICAL_REVIEW |
| DR-801 | Story | Persistent case store | P1 | TODO | zeta-integration | §4.4 | DR-806 | Cases survive restart |
| DR-802 | Story | Async job queue + GPU-aware scheduling | P1 | TODO | zeta-integration | §5.4, NFR-SCAL-001 | DR-801 | 10 concurrent cases |
| DR-803 | Story | WebSocket events (job status, agent events, annotations) | P2 | TODO | zeta-integration | §4.4 | DR-802 | Events delivered in order |
| DR-804 | Story | Review workflow approve / modify / reject with version checkpoint | P0 | TODO | zeta-integration | Human-in-the-Loop, §20 Clinical | DR-703, DR-1001 | Reviewer identity + role recorded; modify creates version |
| DR-805 | Story | Explainability payload per region | P1 | TODO | zeta-integration | §5.6 | DR-506 | All §5.6 fields exposed |
| DR-807 | Story | Clinician review web UI (`frontend/`): 3D viewer, heatmap, overlays | P1 | TODO | zeta-integration | UC-01, UC-02, §5.6 | DR-805 | Usability review with clinicians |
| DR-808 | Story | Operator console: jobs, failures, model versions, conflicts | P2 | TODO | zeta-integration | UC-03 | DR-802 | — |

## E09 — CAD/CAM Export & Integration

| Key | Type | Summary | Priority | Status | Owner | SRS | Depends | Acceptance |
|---|---|---|---|---|---|---|---|---|
| DR-901 | Story | STL/OBJ/PLY export with metadata sidecar | P1 | TODO | zeta-integration | §4.2, §4.3 | DR-506 | Units, frame, tooth IDs, model version, validation status preserved |
| DR-902 | Story | Export gated by `authorize_manufacturing` | P0 | TODO | zeta-integration | CSR-007 | DR-901, DR-609 | Export impossible without gates + approval |
| DR-903 | Story | STEP/ISO 10303 export where the workflow supports it | P3 | TODO | zeta-integration | §4.2 | DR-901 | — |
| DR-904 | Task | Interoperability tests: exocad, Dental Wings, Blender | P1 | TODO | zeta-integration | §4.3, §20 Manufacturing | DR-901 | Files open in each target |
| DR-905 | Story | Manufacturing params: cement gap, milling offset, printer compensation | P2 | TODO | delta-reconstruction | §3.5.3 | DR-901 | Applied and recorded |

## E10 — Security & Privacy

| Key | Type | Summary | Priority | Status | Owner | SRS | Depends | Acceptance |
|---|---|---|---|---|---|---|---|---|
| DR-1001 | Story | AuthN/AuthZ: RBAC + MFA for privileged roles | P0 | TODO | zeta-integration | §5.3 | DR-806 | Only prosthodontist role can approve |
| DR-1002 | Story | TLS 1.3 in transit, encryption at rest | P0 | TODO | zeta-integration | NFR-SEC-001 | DR-801 | Verified config |
| DR-1003 | Story | Key management + secret handling | P1 | TODO | zeta-integration | §5.3 | DR-1002 | No secrets in repo/env dumps |
| DR-1004 | Story | Data retention + secure deletion | P1 | TODO | zeta-integration | §5.3 | DR-801 | Policy implemented + tested |
| DR-1005 | Task | SBOM + dependency vulnerability scanning in CI | P1 | TODO | zeta-integration | §5.3 | DR-008 | SBOM artifact per build |
| DR-1006 | Story | PHI logging policy + log scrubbing | P0 | TODO | zeta-integration | §5.3 | DR-006 | Logs contain pseudonymous IDs only |

## E11 — Regulatory & QMS

| Key | Type | Summary | Priority | Status | Owner | SRS | Depends | Acceptance |
|---|---|---|---|---|---|---|---|---|
| DR-1101 | Task | Intended use + indications for use statement | P0 | TODO | human:regulatory | §2.4, §8.1 | — | Signed off |
| DR-1102 | Task | Regulatory classification assessment (FDA pathway, EU MDR) | P0 | TODO | human:regulatory | §2.4 | DR-1101 | Documented pathway rationale |
| DR-1103 | Task | ISO 14971 risk file + hazard log (seed: excessive cusp height) | P0 | TODO | human:regulatory | §8.3 | DR-1101 | Hazards linked to gates/tickets |
| DR-1104 | Task | IEC 62304 software development plan + safety classification | P0 | TODO | human:regulatory | §8.4 | DR-1101 | Plan approved |
| DR-1105 | Task | ISO 13485 design controls + change control procedure | P1 | TODO | human:regulatory | §8.2 | DR-1104 | Procedure in use |
| DR-1106 | Task | Predetermined change control plan for AI models | P1 | TODO | human:regulatory | §2.4 | DR-705 | PCCP drafted |
| DR-1107 | Task | Cybersecurity documentation package | P1 | TODO | human:regulatory | §8.1 | DR-1001, DR-1005 | Package drafted |

## E12 — Clinical Validation

| Key | Type | Summary | Priority | Status | Owner | SRS | Depends | Acceptance |
|---|---|---|---|---|---|---|---|---|
| DR-1205 | Task | Locked test set freeze procedure | P0 | TODO | human:clinical | §3.2 AC, §8.5 | DR-306 | Frozen, hashed, access-controlled |
| DR-1201 | Task | Phase 1 retrospective technical validation protocol | P1 | TODO | human:clinical | §8.5 | DR-1205 | Protocol approved |
| DR-1202 | Task | Phase 2 blinded expert evaluation protocol | P1 | TODO | human:clinical | §8.5 | DR-1201 | Protocol approved |
| DR-1203 | Task | Phase 3 prospective workflow validation | P2 | TODO | human:clinical | §8.5 | DR-1202 | — |
| DR-1204 | Task | Phase 4 post-market monitoring (drift, demographic gaps) | P3 | TODO | human:clinical | §8.5 | DR-1203 | — |

## E13 — Infrastructure & Performance

| Key | Type | Summary | Priority | Status | Owner | SRS | Depends | Acceptance |
|---|---|---|---|---|---|---|---|---|
| DR-1301 | Task | Containerized GPU inference image | P1 | TODO | zeta-integration | §2.3 | DR-010 | Image builds and runs pipeline |
| DR-1302 | Task | Kubernetes deployment + object storage | P2 | TODO | zeta-integration | §2.3 | DR-1301 | — |
| DR-1303 | Task | Observability stack (metrics, tracing) | P2 | TODO | zeta-integration | §2.3 | DR-1301 | — |
| DR-1304 | Task | End-to-end benchmark <15 min/full arch | P1 | TODO | zeta-integration | NFR-PERF-001 | DR-501, DR-1301 | Measured on reference GPU config |
| DR-1305 | Task | Segmentation <60 s/full-arch benchmark | P2 | TODO | beta-diagnosis | NFR-PERF-002 | DR-201 | Timing recorded |
