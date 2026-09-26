---
paths:
  - "datasets/**"
  - "src/dentrecon/reference/**"
  - "src/dentrecon/data/**"
---

# Data governance

- `datasets/raw/` is immutable source evidence; derived data goes to `datasets/processed/`.
- No PHI in the repository. Only de-identified/pseudonymised data with provenance records (FR-RD-001/002).
- Dataset partitions (train/val/test/clinical-eval) are patient-disjoint; any split change needs a leakage check (FR-RD-004).
- Demographic fields are optional metadata for stratification/weighting, never a sole anatomical determinant (CSR-001).
- Synthetic degradation augments real cases; never train on synthetic data alone (SRS §7.5).
