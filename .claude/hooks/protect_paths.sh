#!/usr/bin/env bash
# PreToolUse guard (Edit|Write|MultiEdit|NotebookEdit|Bash).
#  - datasets/raw/ is immutable source evidence (FR-AQ-006) -> deny
#  - model weights never hand-edited or committed -> deny
#  - SRS is a controlled baseline document (change control) -> ask
set -euo pipefail

input="$(cat)"
tool="$(jq -r '.tool_name // empty' <<<"$input")"
root="${CLAUDE_PROJECT_DIR:-$(pwd)}"

decide() { # $1=deny|ask  $2=reason
  jq -n --arg d "$1" --arg r "$2" \
    '{hookSpecificOutput:{hookEventName:"PreToolUse",permissionDecision:$d,permissionDecisionReason:$r}}'
  exit 0
}

RAW_MSG="datasets/raw/ is immutable source evidence (SRS FR-AQ-006). Write derived data to datasets/processed/ instead."

if [[ "$tool" == "Bash" ]]; then
  cmd="$(jq -r '.tool_input.command // empty' <<<"$input")"
  # Deny only when datasets/raw is the target of a destructive/writing command or redirect.
  if grep -qE '(^|[;&|[:space:]])(rm|mv|cp|shred|truncate|tee|touch|chmod|rsync)[[:space:]][^;&|]*datasets/raw|sed[[:space:]]+-i[^;&|]*datasets/raw|of=[^[:space:]]*datasets/raw|>>?[[:space:]]*[^[:space:]]*datasets/raw' <<<"$cmd"; then
    decide deny "$RAW_MSG"
  fi
  exit 0
fi

path="$(jq -r '.tool_input.file_path // .tool_input.notebook_path // empty' <<<"$input")"
[[ -z "$path" ]] && exit 0
rel="${path#"$root"/}"

case "$rel" in
  datasets/raw/*)
    decide deny "$RAW_MSG" ;;
  *.pt|*.pth|*.ckpt|*.onnx|*.safetensors)
    decide deny "Model weights are build artifacts; register them in the model registry (SRS §13), do not edit or write them directly." ;;
  docs/software_requirement_specification.md)
    decide ask "SRS-AIDR-001 is the controlled requirements baseline. Changes need change-control (IEC 62304). Confirm this edit is intended." ;;
esac
exit 0
