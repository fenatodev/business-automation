#!/usr/bin/env bash
#
# continuous-dev-loop.sh — Agent-agnostic continuous development supervisor.
#
# Runs one independent agent execution per safe development milestone. The agent may
# commit, push, and open a PR; this supervisor waits for CI and merges normal,
# low-risk PRs. Protected scopes and unresolved gates stop for human review.
# Logs stay outside the repository. Stop with /tmp/business-automation.stop.
#
# This script is agent-agnostic. Configure your agent via environment variables:
#
#   BA_AGENT_BIN=/absolute/path/to/agent      (required; Junie wrapper below)
#   BA_AGENT_KIND=junie                       (default; uses --task flag)
#   BA_AGENT_KIND=stdin                       (fallback; reads task from stdin)
#   BA_AGENT_ARGS="--flag1 --flag2"           (optional extra arguments)
#
# Junie authentication must be supplied as JUNIE_API_KEY through a protected
# environment/secret manager; never put credentials in BA_AGENT_ARGS or Git.
#
# Examples:
#   BA_AGENT_BIN="$PWD/scripts/junie-wrapper.sh" scripts/continuous-dev-loop.sh
#   BA_AGENT_KIND=stdin BA_AGENT_BIN=/absolute/path/to/wrapper scripts/continuous-dev-loop.sh
#
# The agent receives the task prompt through the configured mode and must
# report one of:
#   PR_READY   — PR opened, ready for CI and merge
#   BLOCKED    — blocking condition; stop the loop
#   NO_SAFE_WP — no safe milestone available; retry after backoff
#
set -Eeuo pipefail

WORKTREE="${BA_CONTINUOUS_WORKTREE:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
WORKTREE="$(cd "$WORKTREE" && pwd)"
export BA_CONTINUOUS_WORKTREE="$WORKTREE"
LOG_DIR="${BA_CONTINUOUS_LOG_DIR:-/tmp/business-automation-agent-loop}"
STOP_FILE="${BA_CONTINUOUS_STOP_FILE:-/tmp/business-automation.stop}"
TASK_FILE="${BA_CONTINUOUS_TASK_FILE:-$WORKTREE/scripts/continuous-dev-task.md}"
if [[ "$TASK_FILE" != /* ]]; then TASK_FILE="$PWD/$TASK_FILE"; fi
INTERVAL="${BA_CONTINUOUS_INTERVAL:-20}"
MAX_BACKOFF="${BA_CONTINUOUS_MAX_BACKOFF:-300}"

# Agent configuration (BA_AGENT_BIN is required)
AGENT_BIN="${BA_AGENT_BIN:-}"
if [[ "$AGENT_BIN" == */* && "$AGENT_BIN" != /* ]]; then AGENT_BIN="$PWD/$AGENT_BIN"; fi
AGENT_KIND="${BA_AGENT_KIND:-junie}"
AGENT_ARGS="${BA_AGENT_ARGS:-}"

GH_BIN="${BA_GH_BIN:-gh}"

usage() {
  cat <<'EOF'
Usage: scripts/continuous-dev-loop.sh [--once] [--dry-run]

Runs one independent agent execution per safe development milestone. The agent may
commit, push, and open a PR; the supervisor waits for CI and automatically
merges normal, low-risk PRs. Protected scopes and unresolved gates stop for
human review. Logs are written outside the repository.

Required environment:
  BA_AGENT_BIN=/path/to/agent   Agent executable (required)
  For Junie CLI: set JUNIE_API_KEY via a protected environment/secret manager

Optional environment:
  BA_AGENT_KIND=junie           Agent mode (default: junie, uses --task flag)
  BA_AGENT_KIND=stdin           Fallback mode (reads task from stdin)
  BA_AGENT_ARGS="--f1 --f2"     Extra arguments passed to the agent
  BA_CONTINUOUS_WORKTREE=/path  Worktree directory (default: script parent)
  BA_CONTINUOUS_LOG_DIR=/path   Log directory (default: /tmp/business-automation-agent-loop)
  BA_CONTINUOUS_STOP_FILE=/path Stop sentinel file (default: /tmp/business-automation.stop)
  BA_CONTINUOUS_TASK_FILE=/path Task prompt file (default: scripts/continuous-dev-task.md)
  BA_CONTINUOUS_INTERVAL=20     Base backoff interval in seconds
  BA_CONTINUOUS_MAX_BACKOFF=300 Maximum backoff interval in seconds
  BA_GH_BIN=gh                  GitHub CLI path

Options:
  --once     Process at most one milestone; it can push/open/merge a PR before exiting
  --dry-run  Check local readiness and print the plan; no agent or GitHub mutation
  -h, --help Show this help

Agent contract:
  The agent receives the task prompt (via --task for Junie or stdin for generic
  agents) and must end its output with exactly one status: PR_READY, BLOCKED,
  or NO_SAFE_WP.
EOF
}

ONCE=0
DRY_RUN=0
while (($#)); do
  case "$1" in
    --once) ONCE=1; shift ;;
    --dry-run) DRY_RUN=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage >&2; exit 64 ;;
  esac
done

mkdir -p "$LOG_DIR"
RUN_ID="$(date -u +%Y%m%dT%H%M%SZ)-$$"
RUN_LOG="$LOG_DIR/$RUN_ID.log"
exec > >(tee -a "$RUN_LOG") 2>&1

stop_requested() { [[ -e "$STOP_FILE" ]]; }
log() { printf '[%s] %s\n' "$(date -u +%FT%TZ)" "$*"; }

on_signal() {
  log "STOP: received interrupt; preserving worktree and logs"
  exit 130
}
trap on_signal INT TERM

require_tools() {
  [[ -n "$AGENT_BIN" ]] || { log "BLOCKED: BA_AGENT_BIN is not set"; return 1; }
  command -v "$AGENT_BIN" >/dev/null 2>&1 || { log "BLOCKED: agent executable not found: $AGENT_BIN"; return 1; }
  if [[ "$AGENT_KIND" == "junie" && -z "${JUNIE_API_KEY:-}" ]]; then
    log "BLOCKED: JUNIE_API_KEY is required for Junie; provide it through a protected environment"
    return 1
  fi
  command -v git >/dev/null || { log "BLOCKED: git not found"; return 1; }
  command -v "$GH_BIN" >/dev/null || { log "BLOCKED: GitHub CLI not found: $GH_BIN"; return 1; }
  command -v jq >/dev/null || { log "BLOCKED: jq not found"; return 1; }
  [[ -f "$TASK_FILE" ]] || { log "BLOCKED: task file missing: $TASK_FILE"; return 1; }
}

worktree_clean() {
  local changes
  changes="$(git -C "$WORKTREE" status --porcelain=v1)"
  if [[ -n "$changes" ]]; then
    log "BLOCKED: worktree has unexpected local changes"
    printf '%s\n' "$changes"
    return 1
  fi
}

open_agent_prs() {
  "$GH_BIN" pr list --state open --limit 100 --json number,title,headRefName,headRefOid \
    --jq '.[] | select(.headRefName | startswith("wp/"))'
}

prepare_main() {
  worktree_clean || return 1
  local branch
  branch="$(git -C "$WORKTREE" branch --show-current)"
  [[ "$branch" == "main" ]] || { log "BLOCKED: worktree is on $branch, expected main"; return 1; }
  git -C "$WORKTREE" fetch origin
  git -C "$WORKTREE" pull --ff-only origin main
  worktree_clean || return 1
  if [[ -n "$(open_agent_prs)" ]]; then
    log "BLOCKED: an agent WP PR is already open"
    open_agent_prs
    return 1
  fi
}

pr_risk_reason() {
  local number="$1" title files
  title="$("$GH_BIN" pr view "$number" --json title --jq '.title')"
  files="$("$GH_BIN" pr diff "$number" --name-only)"
  if printf '%s\n' "$files" | grep -Eiq '(^|/)(alembic|migrations?)(/|$)|(^|/)alembic\.ini$|(^|/)app/(auth|dependencies|database|models|schemas)\.py$|(^|/)app/routers/jobs\.py$|(^|/)(AGENTS\.md|pyproject\.toml|uv\.lock|requirements[^/]*|continuous-dev-loop\.sh|continuous-dev-task\.md|development-continuity\.md)$|(^|/)docs/(DECISIONS|PRODUCT|ROADMAP)\.md$|(^|/)docs/architecture/adr(/|$)|(^|/)\.github/workflows(/|$)|(^|/)(auth|security|rbac|tenant|tenancy|credentials?)(/|[.])|(^|/)(Dockerfile|docker-compose[^/]*)$|(^|/)(deploy|cloudflare|vps|n8n)(/|$)|(^|/)(\.env|.*[.](pem|key))$'; then
    printf '%s\n' "high-risk PR #$number ($title)"
    return 0
  fi
  return 1
}

sync_main_after_merge() {
  git -C "$WORKTREE" fetch origin
  git -C "$WORKTREE" switch main
  git -C "$WORKTREE" pull --ff-only origin main
  worktree_clean
}

wait_for_ci() {
  local number="$1" checks pending failures
  while :; do
    stop_requested && { log "STOP: stop file requested while waiting for CI"; return 130; }
    checks="$("$GH_BIN" pr view "$number" --json statusCheckRollup)" || {
      log "BLOCKED: unable to read CI status for PR #$number"
      return 1
    }
    pending="$(printf '%s' "$checks" | jq '[.statusCheckRollup[] | select(.status != "COMPLETED")] | length')"
    failures="$(printf '%s' "$checks" | jq '[.statusCheckRollup[] | select(.status == "COMPLETED" and ((.conclusion // "") | IN("FAILURE", "CANCELLED", "TIMED_OUT", "ACTION_REQUIRED")))] | length')"
    if (( failures > 0 )); then
      log "BLOCKED: CI failed for PR #$number"
      printf '%s\n' "$checks" | jq -r '.statusCheckRollup[] | [.name, .status, (.conclusion // ""), (.detailsUrl // "")] | @tsv'
      return 1
    fi
    if (( pending == 0 )); then
      if [[ "$(printf '%s' "$checks" | jq '.statusCheckRollup | length')" == "0" ]]; then
        log "BLOCKED: PR #$number has no reported checks"
        return 1
      fi
      log "CI PASS: all checks completed for PR #$number"
      return 0
    fi
    log "WAIT: PR #$number has $pending pending check(s)"
    sleep 10
  done
}

merge_agent_pr() {
  local prs count number branch expected_sha current_sha review merge_status checks_output
  prs="$(open_agent_prs)"
  count="$(printf '%s\n' "$prs" | jq -s 'length')"
  if [[ "$count" != "1" ]]; then
    if [[ "$count" == "0" ]]; then
      log "BLOCKED: agent ended without exactly one open WP PR"
    else
      log "BLOCKED: multiple open WP PRs; refusing to choose"
      printf '%s\n' "$prs"
    fi
    return 10
  fi

  number="$(printf '%s\n' "$prs" | jq -r '.number')"
  branch="$(printf '%s\n' "$prs" | jq -r '.headRefName')"
  expected_sha="$(printf '%s\n' "$prs" | jq -r '.headRefOid')"
  log "PR #$number branch=$branch head=$expected_sha"

  if pr_risk_reason "$number"; then
    log "BLOCKED: PR requires human review because it matches a protected scope"
    return 10
  fi

  review="$("$GH_BIN" pr view "$number" --json reviewDecision --jq '.reviewDecision // ""')"
  merge_status="$("$GH_BIN" pr view "$number" --json mergeStateStatus --jq '.mergeStateStatus // ""')"
  if [[ "$review" == "CHANGES_REQUESTED" || "$review" == "REVIEW_REQUIRED" || "$merge_status" == "BLOCKED" ]]; then
    log "BLOCKED: PR #$number requires human review (review=$review merge=$merge_status)"
    return 10
  fi

  log "WAIT: watching CI for PR #$number"
  local ci_code=0
  if wait_for_ci "$number"; then
    ci_code=0
  else
    ci_code=$?
  fi
  if (( ci_code == 130 )); then
    return 130
  fi
  if (( ci_code != 0 )); then
    return 10
  fi

  current_sha="$("$GH_BIN" pr view "$number" --json headRefOid --jq '.headRefOid')"
  if [[ "$current_sha" != "$expected_sha" ]]; then
    log "BLOCKED: PR #$number head changed from $expected_sha to $current_sha"
    return 10
  fi

  log "MERGE: merging PR #$number normally"
  if ! "$GH_BIN" pr merge "$number" --merge --delete-branch=false; then
    log "BLOCKED: normal merge failed for PR #$number; human action may be required"
    return 10
  fi
  local state
  state="$("$GH_BIN" pr view "$number" --json state --jq '.state')"
  [[ "$state" == "MERGED" ]] || { log "BLOCKED: PR #$number did not reach MERGED state"; return 10; }
  sync_main_after_merge
  log "PASS: PR #$number merged and main synchronized"
}

run_agent() {
  log "START: independent agent execution ($AGENT_BIN, kind=$AGENT_KIND)"

  local last_message="$LOG_DIR/$RUN_ID.last-message.txt"

  # Build agent command arguments based on agent kind
  local args=()
  if [[ -n "$AGENT_ARGS" ]]; then
    read -ra args <<< "$AGENT_ARGS"
  fi

  (
    cd "$WORKTREE"
    case "$AGENT_KIND" in
      junie)
        # Junie CLI: pass task via --task flag (non-interactive mode).
        local task_content
        task_content="$(<"$TASK_FILE")"
        export JUNIE_API_KEY
        "$AGENT_BIN" --task="$task_content" "${args[@]}" > "$last_message" 2>&1
        ;;
      stdin)
        # Generic stdin mode: agent reads task from stdin.
        "$AGENT_BIN" "${args[@]}" < "$TASK_FILE" > "$last_message" 2>&1
        ;;
      *)
        log "BLOCKED: unsupported agent kind: $AGENT_KIND"
        return 1
        ;;
    esac
  )
}

agent_status() {
  local last_message="$LOG_DIR/$RUN_ID.last-message.txt" status_line
  [[ -f "$last_message" ]] || return 1
  status_line="$(awk 'NF { last = $0 } END { print last }' "$last_message")"
  if [[ "$status_line" =~ ^[[:space:]]*\**(PR_READY|BLOCKED|NO_SAFE_WP)\**[[:space:]]*$ ]]; then
    printf '%s\n' "${BASH_REMATCH[1]}"
  else
    return 1
  fi
}

main() {
  require_tools || exit 2
  if stop_requested; then log "STOP: stop file exists: $STOP_FILE"; exit 0; fi
  if ((DRY_RUN)); then
    worktree_clean || exit 3
    local branch
    branch="$(git -C "$WORKTREE" branch --show-current)"
    [[ "$branch" == "main" ]] || { log "BLOCKED: dry-run expects main, found $branch"; exit 3; }
    log "DRY-RUN: local preflight passed for $WORKTREE on main"
    log "DRY-RUN: no fetch/pull, agent, PR, push, or merge was performed; logs were written to $RUN_LOG"
    log "DRY-RUN: a full run can push/open one milestone PR and merge it after successful CI if it is low risk and GitHub permits"
    exit 0
  fi
  prepare_main || exit 3
  run_agent || { log "BLOCKED: agent execution failed; no retry in this run"; exit 4; }
  case "$(agent_status || true)" in
    PR_READY)
      ;;
    NO_SAFE_WP)
      log "NO_SAFE_WP: no safe milestone selected; retrying after backoff"
      return 11
      ;;
    BLOCKED)
      log "BLOCKED: agent reported a blocking condition"
      return 10
      ;;
    *)
      log "BLOCKED: agent output missing or invalid status"
      return 10
      ;;
  esac
  merge_agent_pr || exit $?
}

if ((ONCE)); then
  main
  exit $?
fi

backoff="$INTERVAL"
while :; do
  stop_requested && { log "STOP: stop file exists: $STOP_FILE"; exit 0; }
  if main; then
    backoff="$INTERVAL"
  else
    code=$?
    (( code == 130 )) && { log "STOP: interrupted while waiting"; exit 130; }
    (( code == 10 )) && { log "STOP: terminal BLOCKED state"; exit 10; }
    log "WAIT: retrying after ${backoff}s unless stopped"
    sleep "$backoff"
    next=$((backoff * 2))
    (( next < backoff )) && next="$MAX_BACKOFF"
    (( next > MAX_BACKOFF )) && next="$MAX_BACKOFF"
    backoff="$next"
  fi
done
