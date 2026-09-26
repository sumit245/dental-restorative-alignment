# datasets/

The contents of these folders are git-ignored. Scan data may contain PHI. Only the folder structure is committed.

| Folder | Purpose | Rules |
|---|---|---|
| `raw/` | Original scans exactly as received (STL/OBJ/PLY/DICOM) | Immutable source evidence (FR-AQ-006); Claude Code hooks block writes here |
| `processed/` | Derived and normalized data | Must record provenance back to a `raw/` SHA-256 |
| `reference/` | De-identified healthy reference scans + SSMs | De-identified/pseudonymised only (FR-RD-002) |
| `splits/` | Train/val/test/clinical-eval manifests | Patient-disjoint (FR-RD-004); frozen test set is hashed (DR-1205) |
