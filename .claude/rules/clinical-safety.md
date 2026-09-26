---
paths:
  - "src/dentrecon/**/*.py"
---

# Clinical safety invariants for pipeline code

- Missing clinical fact → `dentrecon.core.provenance.UNKNOWN`. Never introduce a guessed default.
- Tag generated/inferred data with `Evidence`; only a recorded clinician action yields `CLINICIAN_CONFIRMED`.
- New safety checks are `GateResult`s that fail closed (`passed=None` until implemented).
- Only `dentrecon.safety.gates.authorize_manufacturing` may authorise release.
- Agents subclass `BaseAgent` and return `AgentOutput`; never mutate `inputs["upstream"]` objects.
- Cite SRS requirement IDs (FR-*, NFR-*, CSR-*) and tracker keys (DR-*) in docstrings for traceability.
