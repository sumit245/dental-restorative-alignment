---
description: Pick the next unblocked ticket from the tracker and propose it
argument-hint: "[epic key e.g. E01] (optional)"
---

Read `task_tracker.md`. Filter to `TODO` tickets (restricted to epic $ARGUMENTS if given) whose "Depends" tickets are all `DONE`.

Rank by: priority (P0 > P1 > P2 > P3), then current sprint first, then lowest key.

Show the top 3 candidates as: key, summary, priority, owner agent, SRS refs, why it is unblocked. Recommend one. Do not change any status or start work until the user confirms; then follow `/task <key>`.
