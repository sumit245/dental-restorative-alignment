#!/usr/bin/env bash
# PostToolUse (Edit|Write|MultiEdit): format + lint the touched Python file.
# Exit 2 feeds remaining lint errors back to Claude.
set -uo pipefail

input="$(cat)"
path="$(jq -r '.tool_input.file_path // empty' <<<"$input")"
[[ "$path" == *.py && -f "$path" ]] || exit 0
command -v uv >/dev/null 2>&1 || exit 0
cd "${CLAUDE_PROJECT_DIR:-$(pwd)}" || exit 0

uv run --quiet ruff format "$path" >/dev/null 2>&1
if ! out="$(uv run --quiet ruff check --fix "$path" 2>&1)"; then
  echo "ruff found issues in $path:" >&2
  echo "$out" >&2
  exit 2
fi
exit 0
