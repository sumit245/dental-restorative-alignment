---
description: Clinical-safety review of the current diff against CSR-001..007 and the fail-closed gate policy
argument-hint: "[path or git ref] (optional)"
---

Run the `clinical-safety-reviewer` subagent on: $ARGUMENTS (default: `git diff HEAD` plus untracked files under `src/`).

Relay its findings grouped by severity. For each BLOCKER or MAJOR, propose a concrete fix. Do not apply fixes unless the user asks.
