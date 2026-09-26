---
description: Add a ticket to task_tracker.md in the house format
argument-hint: <epic key> <summary>
---

Add a ticket to `task_tracker.md` for: $ARGUMENTS

- Place it in the named epic's table. Key = next free `DR-<epic number><nn>` in that epic.
- Fill every column: Type (Story/Task/Bug/Spike), Summary, Priority (P0 safety-critical, P1 mandatory, P2 desirable, P3 future), Status `TODO`, Owner (agent name from `.claude/agents/`), SRS refs (real IDs only — check the SRS), Depends, Acceptance.
- If no SRS requirement covers it, write `—` in SRS refs and flag that to the user (possible scope creep or missing requirement).
- Show the added row. Do not start work on it.
