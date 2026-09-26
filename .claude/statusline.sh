#!/usr/bin/env bash

# ============================================================
# Claude Code — Professional Status Line
# ============================================================

set -u

INPUT="$(cat)"

# ---------- Helpers ----------
json() {
    echo "$INPUT" | jq -r "$1 // empty" 2>/dev/null
}

# ---------- Session ----------
MODEL="$(json '.model.display_name')"
EFFORT="$(json '.effort.level')"
VERSION="$(json '.version')"

# ---------- Workspace ----------
DIR="$(json '.workspace.current_dir')"
PROJECT="$(basename "${DIR:-unknown}")"

# ---------- Git ----------
BRANCH=""
CHANGES="0"

if [ -n "${DIR:-}" ] && git -C "$DIR" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    BRANCH="$(git -C "$DIR" branch --show-current 2>/dev/null)"
    [ -z "$BRANCH" ] && BRANCH="$(git -C "$DIR" rev-parse --short HEAD 2>/dev/null)"

    CHANGES="$(git -C "$DIR" status --porcelain 2>/dev/null | wc -l | tr -d ' ')"
fi

# ---------- Context ----------
CTX="$(json '.context_window.used_percentage')"
CTX="${CTX:-0}"
CTX="${CTX%.*}"

# ---------- Cost ----------
COST="$(json '.cost.total_cost_usd')"
COST="${COST:-0}"

# ---------- Code Changes ----------
ADDED="$(json '.cost.total_lines_added')"
REMOVED="$(json '.cost.total_lines_removed')"

ADDED="${ADDED:-0}"
REMOVED="${REMOVED:-0}"

# ---------- Rate Limits ----------
FIVE_HOUR="$(json '.rate_limits.five_hour.used_percentage')"
SEVEN_DAY="$(json '.rate_limits.seven_day.used_percentage')"

FIVE_HOUR="${FIVE_HOUR:-}"
SEVEN_DAY="${SEVEN_DAY:-}"

# ---------- Context Bar ----------
BAR_WIDTH=12
FILLED=$((CTX * BAR_WIDTH / 100))
EMPTY=$((BAR_WIDTH - FILLED))

BAR=""

if [ "$FILLED" -gt 0 ]; then
    BAR="$(printf '%*s' "$FILLED" '' | tr ' ' '█')"
fi

if [ "$EMPTY" -gt 0 ]; then
    BAR="${BAR}$(printf '%*s' "$EMPTY" '' | tr ' ' '░')"
fi

# ---------- Colors ----------
RESET="\033[0m"
BOLD="\033[1m"
DIM="\033[2m"

BLUE="\033[34m"
CYAN="\033[36m"
GREEN="\033[32m"
YELLOW="\033[33m"
RED="\033[31m"
MAGENTA="\033[35m"

# ---------- Dynamic Context Color ----------
if [ "$CTX" -ge 85 ]; then
    CTX_COLOR="$RED"
elif [ "$CTX" -ge 65 ]; then
    CTX_COLOR="$YELLOW"
else
    CTX_COLOR="$GREEN"
fi

# ---------- Dynamic Git Color ----------
if [ "${CHANGES:-0}" -gt 0 ]; then
    GIT_COLOR="$YELLOW"
else
    GIT_COLOR="$GREEN"
fi

# ---------- Rate Limit Formatting ----------
LIMITS=""

if [ -n "$FIVE_HOUR" ]; then
    FIVE_INT="${FIVE_HOUR%.*}"
    LIMITS="${LIMITS}5h ${FIVE_INT}%"
fi

if [ -n "$SEVEN_DAY" ]; then
    SEVEN_INT="${SEVEN_DAY%.*}"

    [ -n "$LIMITS" ] && LIMITS="${LIMITS} · "

    LIMITS="${LIMITS}7d ${SEVEN_INT}%"
fi

# ============================================================
# LINE 1 — Project / Git / Model
# ============================================================

printf "${BOLD}${CYAN}◆ ${PROJECT}${RESET}"

if [ -n "$BRANCH" ]; then
    printf " ${DIM}│${RESET} ${GIT_COLOR}⎇ ${BRANCH}${RESET}"
fi

if [ "${CHANGES:-0}" -gt 0 ]; then
    printf " ${DIM}(${RESET}${YELLOW}${CHANGES} changed${RESET}${DIM})${RESET}"
else
    printf " ${DIM}(clean)${RESET}"
fi

printf " ${DIM}│${RESET} ${MAGENTA}${MODEL:-Claude}${RESET}"

if [ -n "$EFFORT" ]; then
    printf " ${DIM}·${RESET} ${EFFORT}"
fi

printf "\n"

# ============================================================
# LINE 2 — Context / Limits / Cost / Changes
# ============================================================

printf "${CTX_COLOR}CTX ${BAR} ${CTX}%%${RESET}"

if [ -n "$LIMITS" ]; then
    printf " ${DIM}│${RESET} ${BLUE}${LIMITS}${RESET}"
fi

printf " ${DIM}│${RESET} \$%.2f" "$COST"

if [ "$ADDED" -gt 0 ] || [ "$REMOVED" -gt 0 ]; then
    printf " ${GREEN}+%s${RESET}/${RED}-%s${RESET}" "$ADDED" "$REMOVED"
fi

printf "\n"