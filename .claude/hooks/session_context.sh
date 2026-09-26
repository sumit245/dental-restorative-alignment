#!/usr/bin/env bash
# SessionStart: surface in-flight tracker tickets so work resumes where it stopped.
set -uo pipefail

tracker="${CLAUDE_PROJECT_DIR:-$(pwd)}/task_tracker.md"
[[ -f "$tracker" ]] || exit 0

active="$(grep -E '^\| DR-[0-9]+ .*\| (IN PROGRESS|IN REVIEW|BLOCKED) \|' "$tracker" || true)"
if [[ -n "$active" ]]; then
  echo "Active tickets in task_tracker.md:"
  echo "$active" | awk -F'|' '{gsub(/^ +| +$/,"",$2); gsub(/^ +| +$/,"",$4); gsub(/^ +| +$/,"",$6); print "  " $2 " [" $6 "] " $4}'
else
  echo "No active tickets. Use /next-task to pick one from task_tracker.md."
fi
exit 0
