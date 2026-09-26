---
description: Work a tracker ticket end-to-end (read → test → implement → verify → update tracker)
argument-hint: <ticket-key e.g. DR-104>
---

Work ticket **$ARGUMENTS** from `task_tracker.md`.

1. Find the ticket row. If it is missing, stop and say so. If any ticket in its "Depends" column is not DONE, report the blockers and stop unless the user says to proceed.
2. Set its status to `IN PROGRESS` in `task_tracker.md`.
3. Read every SRS ID it cites in `docs/software_requirement_specification.md` and the owning agent's brief in `.claude/agents/`. Delegate to that subagent only if the user asked for delegation.
4. Write failing tests first (`tests/unit/` or `tests/integration/`), citing the requirement IDs in test names or docstrings.
5. Implement the smallest change that meets the ticket's acceptance criteria. Keep the SRS invariants in CLAUDE.md intact.
6. Run `make check`. Fix until green.
7. If the change touches agents, safety gates, API approval/export, or datasets, run the `clinical-safety-reviewer` subagent on the diff and resolve BLOCKER/MAJOR findings.
8. Set status to `IN REVIEW` (or `DONE` if the user asked to close it), add a one-line note with what shipped, and open follow-up tickets for anything deferred.
9. Summarise: files changed, tests added, what remains.
