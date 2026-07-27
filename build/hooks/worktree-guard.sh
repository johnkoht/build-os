#!/usr/bin/env bash
# worktree-guard.sh — PreToolUse hook for build-os-managed projects
#
# Blocks git branch CREATION and branch SWITCHES in the MAIN checkout of a
# build-os-managed project (.build/ marker) or the build-os source repo itself.
# In a shared working tree used by multiple concurrent agents, a `git checkout -b`
# / `git switch` mutates the shared HEAD and drags every other session onto the
# new branch. Route branch work through EnterWorktree / /ship instead.
#
# FAIL-OPEN: exit 0 on ANY ambiguity or error. This hook runs on EVERY Bash call
# in EVERY repo — a non-fail-open bug would block all shell commands machine-wide.
# The ONLY path that writes to stdout is the single terminal `deny` at the very end.
#
# Wired via settings.json (install.sh) to match: Bash
# Receives tool-call JSON on stdin with fields: tool_name, tool_input.command, cwd

set -euo pipefail

# --- Step 1: Locate jq (fail-open if absent) ---------------------------------
JQ=""
for candidate in jq /opt/homebrew/bin/jq /usr/local/bin/jq /usr/bin/jq; do
  if command -v "$candidate" &>/dev/null 2>&1; then
    JQ="$candidate"
    break
  fi
done
if [[ -z "$JQ" ]]; then
  exit 0
fi

# --- Step 2: Read stdin (fail-open on empty) ---------------------------------
STDIN_JSON="$(cat)" || exit 0
if [[ -z "$STDIN_JSON" ]]; then
  exit 0
fi

# --- Step 3: Parse command + cwd (fail-open on parse error) ------------------
CMD="$("$JQ" -r '.tool_input.command // ""' <<< "$STDIN_JSON" 2>/dev/null)" || { exit 0; }
CWD="$("$JQ" -r '.cwd // ""' <<< "$STDIN_JSON" 2>/dev/null)" || { exit 0; }

if [[ -z "$CMD" ]]; then
  exit 0
fi
if [[ -z "$CWD" ]]; then
  exit 0
fi

# --- Step 4: Escape hatch (per-command, anchored to START of command) --------
# `BUILD_OS_ALLOW_BRANCH=1 git ...` opts THIS command out. Must be the leading
# token — matching anywhere would let a quoted mention (commit message) disable
# the guard. This parses the command STRING; it is NOT read from the hook's env
# (an inline VAR= assignment never reaches the hook process).
if [[ "$CMD" =~ ^[[:space:]]*BUILD_OS_ALLOW_BRANCH=1([[:space:]]|$) ]]; then
  exit 0
fi

# --- Step 5: Self-gate — only act in a build-os-managed repo -----------------
# cwd must be a git repo; fail-open otherwise.
GIT_DIR="$(git -C "$CWD" rev-parse --git-dir 2>/dev/null)" || { exit 0; }
if [[ -z "$GIT_DIR" ]]; then
  exit 0
fi

# In a linked worktree, switching branches only moves THAT worktree's HEAD, which
# is safe — pass through. Detect the same way isolation-guard does: resolve
# --git-dir to absolute (it is relative ".git" in the main checkout) and look for
# the /worktrees/ path segment.
if [[ "$GIT_DIR" != /* ]]; then
  GIT_DIR_ABS="$(cd "$CWD" && cd "$GIT_DIR" && pwd -P 2>/dev/null)" || { exit 0; }
else
  GIT_DIR_ABS="$GIT_DIR"
fi
if [[ "$GIT_DIR_ABS" == */worktrees/* ]]; then
  exit 0
fi

TOPLEVEL="$(git -C "$CWD" rev-parse --show-toplevel 2>/dev/null)" || { exit 0; }
if [[ -z "$TOPLEVEL" ]]; then
  exit 0
fi

# Act only when this repo is build-os-managed (.build/ marker) OR is the build-os
# source repo itself. build-os has no .build/ dir, so key on a stable build-os
# source marker: build/hooks/isolation-guard.sh at the toplevel.
# NOTE: if isolation-guard.sh is ever renamed/moved, update this marker too —
# otherwise the self-gate silently stops firing in build-os. (See LEARNINGS.md)
if [[ ! -d "${TOPLEVEL}/.build" ]] && [[ ! -f "${TOPLEVEL}/build/hooks/isolation-guard.sh" ]]; then
  exit 0
fi

# --- Step 6: Tokenize the command and find the git subcommand ----------------
# Whitespace-split into tokens (fail-open on any error). Quote-awareness is not
# required: we only inspect exact-match tokens and strip surrounding quotes.
read -ra TOKENS <<< "$CMD" || { exit 0; }
if [[ ${#TOKENS[@]} -eq 0 ]]; then
  exit 0
fi

strip_quotes() {
  local s="$1"
  s="${s#[\"\']}"
  s="${s%[\"\']}"
  printf '%s' "$s"
}

# Find the first exact `git` token; the token IMMEDIATELY after it must be the
# subcommand. If a global option (e.g. `-C <path>`, `-c k=v`) sits between `git`
# and the subcommand, we fail-open — a documented gap (see LEARNINGS.md), kept
# deliberately simple so the guard never mis-parses. The dangerous direct forms
# (`git checkout ...`, `git switch ...`) always have the subcommand adjacent.
GIT_IDX=-1
for i in "${!TOKENS[@]}"; do
  if [[ "$(strip_quotes "${TOKENS[$i]}")" == "git" ]]; then
    GIT_IDX=$i
    break
  fi
done
if [[ $GIT_IDX -lt 0 ]]; then
  exit 0
fi

SUBCMD_IDX=$((GIT_IDX + 1))
if [[ $SUBCMD_IDX -ge ${#TOKENS[@]} ]]; then
  exit 0
fi
SUBCMD="$(strip_quotes "${TOKENS[$SUBCMD_IDX]}")"

if [[ "$SUBCMD" != "checkout" && "$SUBCMD" != "switch" ]]; then
  exit 0
fi

# Collect the args after the subcommand.
ARGS=()
for ((k = SUBCMD_IDX + 1; k < ${#TOKENS[@]}; k++)); do
  ARGS+=("$(strip_quotes "${TOKENS[$k]}")")
done

# Help requests never move HEAD.
for a in "${ARGS[@]:-}"; do
  if [[ "$a" == "--help" || "$a" == "-h" ]]; then
    exit 0
  fi
done

BLOCK=0

if [[ "$SUBCMD" == "switch" ]]; then
  # Every `git switch` moves HEAD (no read-only form).
  BLOCK=1
else
  # git checkout — disambiguate branch/ref switch from a file/pathspec restore.
  HAS_DASHDASH=0
  HAS_CREATE=0
  HAS_DASH=0
  for a in "${ARGS[@]:-}"; do
    case "$a" in
      --) HAS_DASHDASH=1 ;;
      -b | -B | --orphan) HAS_CREATE=1 ;;
      -) HAS_DASH=1 ;;
    esac
  done

  if [[ $HAS_CREATE -eq 1 || $HAS_DASH -eq 1 ]]; then
    # -b/-B/--orphan create+switch; `-` switches to previous branch.
    BLOCK=1
  elif [[ $HAS_DASHDASH -eq 1 ]]; then
    # `--` present → everything after is a pathspec → file restore, not a HEAD move.
    BLOCK=0
  else
    # Residual: `git checkout <args>` with no -b/-B/--orphan/`-`/`--`. Collect the
    # positional (non-option) args. A branch/ref SWITCH is exactly ONE positional
    # that resolves as a ref. `git checkout <ref> <pathspec>` (2+ positionals) is a
    # file restore FROM that ref — HEAD does not move (git treats a trailing
    # pathspec as files even without `--`) — so PASS. Zero positionals → PASS.
    # rev-parse ambiguity/error → fail-open (PASS).
    POSITIONALS=()
    for a in "${ARGS[@]:-}"; do
      if [[ -n "$a" && "$a" != -* ]]; then
        POSITIONALS+=("$a")
      fi
    done
    if [[ ${#POSITIONALS[@]} -eq 1 ]]; then
      if git -C "$CWD" rev-parse --verify --quiet "${POSITIONALS[0]}" >/dev/null 2>&1; then
        BLOCK=1
      fi
    fi
  fi
fi

if [[ $BLOCK -ne 1 ]]; then
  exit 0
fi

# --- Step 7: Terminal decision — the ONLY stdout path ------------------------
REASON="Blocked: '${SUBCMD}' would move HEAD in the SHARED main checkout of a build-os-managed repo. \
Concurrent agents share this working tree, so switching or creating a branch here drags every other \
session onto it. Use an isolated worktree instead: run the native \`EnterWorktree\` tool, or \`/ship\` \
for planned work. If you truly mean to switch branches in the shared tree, prefix the command with \
\`BUILD_OS_ALLOW_BRANCH=1\`."

printf '%s' "{\"hookSpecificOutput\":{\"hookEventName\":\"PreToolUse\",\"permissionDecision\":\"deny\",\"permissionDecisionReason\":\"${REASON}\"}}"
