---
description: Requirement traceability report (SRS IDs ↔ code ↔ tests ↔ tickets)
argument-hint: "[requirement-id prefix e.g. FR-AQ] (optional)"
---

Run the `traceability-auditor` subagent. Scope: requirement IDs starting with "$ARGUMENTS" if given, else all IDs in SRS §9.1 plus CSR-001..007.

Show its table and gap list. Then offer (do not do it automatically) to open tracker tickets for NOT-STARTED mandatory requirements that have no ticket.
