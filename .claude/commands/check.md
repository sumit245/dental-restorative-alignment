---
description: Run lint, type-check and tests; summarise failures
allowed-tools: Bash(make check), Bash(make lint), Bash(make typecheck), Bash(make test), Bash(uv run pytest:*)
---

Run `make check`. If anything fails, show the failing check, the exact error lines, and the likely cause. Do not change code unless the user asks.
