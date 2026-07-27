#!/usr/bin/env bash
# test-worktree-guard.sh — Test harness for worktree-guard.sh
#
# Structure (P0 fail-open cases assert FIRST — the hook must never emit `deny`
# on ambiguity, since it runs on every Bash call in every repo):
#  P0. empty stdin / malformed JSON / missing command / non-git cwd / no-git cmd → exit 0, no output
#  BLOCK. branch create + switch (checkout -b/-B, switch -c/-C, switch <b>, switch -,
#         checkout <ref>, checkout -, embedded (non-leading) escape token) → deny
#  PASS.  file/pathspec restore, --help, non-checkout git, non-git, leading escape hatch → exit 0
#  GATE.  worktree cwd → pass; build-os source repo → block; non-build repo → pass

set -euo pipefail

HOOK_SCRIPT="$(dirname "$0")/worktree-guard.sh"
if [[ ! -f "$HOOK_SCRIPT" ]]; then
  echo "ERROR: Hook script not found at $HOOK_SCRIPT" >&2
  exit 1
fi

PASS=0
FAIL=0
ERRORS=()

pass() { echo "  PASS: $1"; PASS=$((PASS + 1)); }
fail() { echo "  FAIL: $1 — $2"; FAIL=$((FAIL + 1)); ERRORS+=("$1: $2"); }

# Build synthetic Bash tool-call JSON
make_json() {
  local command="$1" cwd="$2"
  COMMAND="$command" CWD="$cwd" python3 -c "
import json, os
print(json.dumps({'tool_name':'Bash','tool_input':{'command':os.environ['COMMAND']},'cwd':os.environ['CWD']}))
"
}

run_hook() { echo "$1" | bash "$HOOK_SCRIPT" 2>/dev/null; }

# Assert the hook emitted a deny decision
should_deny() {
  echo "$1" | python3 -c "
import json, sys
d = sys.stdin.read().strip()
if not d: sys.exit(1)
try:
  o = json.loads(d)
  sys.exit(0 if o.get('hookSpecificOutput',{}).get('permissionDecision','')=='deny' else 1)
except Exception:
  sys.exit(1)
" 2>/dev/null
}

# Pass-through = empty output
should_pass() { [[ -z "$1" ]]; }

# Convenience: run in a repo (cwd) and assert deny / pass
assert_deny() {
  local name="$1" command="$2" cwd="$3"
  local out; out="$(run_hook "$(make_json "$command" "$cwd")")"
  if should_deny "$out"; then pass "$name"; else fail "$name" "expected deny, got: '$out'"; fi
}
assert_pass() {
  local name="$1" command="$2" cwd="$3"
  local out; out="$(run_hook "$(make_json "$command" "$cwd")")"
  if should_pass "$out"; then pass "$name"; else fail "$name" "expected pass-through, got: '$out'"; fi
}

TMPDIR_BASE="$(mktemp -d)"
trap 'rm -rf "$TMPDIR_BASE"' EXIT

echo ""
echo "worktree-guard.sh test harness"
echo "=============================="

# ============================================================================
# P0 — FAIL-OPEN (assert first). Any deny here is a machine-wide hazard.
# ============================================================================
echo ""
echo "P0: fail-open cases → exit 0, no output"

# (P0a) empty stdin
E=0; OUT="$(echo '' | bash "$HOOK_SCRIPT" 2>/dev/null)" || E=$?
if [[ -z "$OUT" && $E -eq 0 ]]; then pass "(P0a) empty stdin"; else fail "(P0a) empty stdin" "exit=$E out=$OUT"; fi

# (P0b) malformed JSON
E=0; OUT="$(echo 'not json {{{' | bash "$HOOK_SCRIPT" 2>/dev/null)" || E=$?
if [[ -z "$OUT" && $E -eq 0 ]]; then pass "(P0b) malformed JSON"; else fail "(P0b) malformed JSON" "exit=$E out=$OUT"; fi

# (P0c) valid JSON, missing command field
E=0; OUT="$(echo '{"tool_name":"Bash","tool_input":{},"cwd":"/tmp"}' | bash "$HOOK_SCRIPT" 2>/dev/null)" || E=$?
if [[ -z "$OUT" && $E -eq 0 ]]; then pass "(P0c) missing command"; else fail "(P0c) missing command" "exit=$E out=$OUT"; fi

# (P0d) non-git cwd (a bare temp dir)
NONGIT="${TMPDIR_BASE}/not-a-repo"; mkdir -p "$NONGIT"
assert_pass "(P0d) non-git cwd → git checkout -b x passes (fail-open)" "git checkout -b x" "$NONGIT"

# (P0e) command with no git token
BUILDREPO="${TMPDIR_BASE}/repo-build"; mkdir -p "$BUILDREPO/.build"
git -C "$BUILDREPO" init -q
echo one > "$BUILDREPO/a.txt"; git -C "$BUILDREPO" add . && git -C "$BUILDREPO" commit -q -m "c1"
echo two > "$BUILDREPO/a.txt"; git -C "$BUILDREPO" add . && git -C "$BUILDREPO" commit -q -m "c2"
DEFBRANCH="$(git -C "$BUILDREPO" branch --show-current)"
SHA="$(git -C "$BUILDREPO" rev-parse HEAD)"
assert_pass "(P0e) no git token (echo hi)" "echo hi" "$BUILDREPO"

# Note: a runtime missing-jq test is not portable (jq may live at an absolute
# path the locate-loop finds). The jq-locate loop is identical to isolation-guard's
# and fails open by the same contract; covered by inspection.

# ============================================================================
# BLOCK — branch create + switch in the .build/ main checkout → deny
# ============================================================================
echo ""
echo "BLOCK: branch create/switch in main checkout → deny"
assert_deny "checkout -b" "git checkout -b feature-x" "$BUILDREPO"
assert_deny "checkout -B" "git checkout -B feature-x" "$BUILDREPO"
assert_deny "switch -c" "git switch -c feature-x" "$BUILDREPO"
assert_deny "switch -C" "git switch -C feature-x" "$BUILDREPO"
assert_deny "switch <branch>" "git switch $DEFBRANCH" "$BUILDREPO"
assert_deny "switch -" "git switch -" "$BUILDREPO"
assert_deny "checkout <branch ref>" "git checkout $DEFBRANCH" "$BUILDREPO"
assert_deny "checkout HEAD~1" "git checkout HEAD~1" "$BUILDREPO"
assert_deny "checkout <sha>" "git checkout $SHA" "$BUILDREPO"
assert_deny "checkout --orphan" "git checkout --orphan brand-new" "$BUILDREPO"
# --detach moves HEAD (single positional ref) → block
assert_deny "checkout --detach <ref>" "git checkout --detach $SHA" "$BUILDREPO"
assert_deny "switch --detach <ref>" "git switch --detach $DEFBRANCH" "$BUILDREPO"
# Risk 3 negative: escape token present but NOT leading → still block
assert_deny "embedded escape token still blocks" "echo BUILD_OS_ALLOW_BRANCH=1 && git checkout -b sneaky" "$BUILDREPO"

# ============================================================================
# PASS — file/pathspec restores, help, non-branch git, escape hatch
# ============================================================================
echo ""
echo "PASS: file restores / non-branch / escape hatch → exit 0"
echo "restore me" > "$BUILDREPO/a.txt"
assert_pass "checkout -- file" "git checkout -- a.txt" "$BUILDREPO"
assert_pass "checkout <ref> -- file" "git checkout HEAD -- a.txt" "$BUILDREPO"
# Finding A: `git checkout <ref> <pathspec>` WITHOUT `--` is a file restore, not a
# HEAD move (2+ positionals) — must PASS even though the ref resolves.
assert_pass "checkout <ref> file (no --)" "git checkout HEAD a.txt" "$BUILDREPO"
assert_pass "checkout <branch> file (no --)" "git checkout $DEFBRANCH a.txt" "$BUILDREPO"
assert_pass "checkout ." "git checkout ." "$BUILDREPO"
mkdir -p "$BUILDREPO/src"
assert_pass "checkout dir/" "git checkout src/" "$BUILDREPO"
assert_pass "checkout non-ref pathspec" "git checkout nonref-file.txt" "$BUILDREPO"
assert_pass "switch --help" "git switch --help" "$BUILDREPO"
assert_pass "checkout -h" "git checkout -h" "$BUILDREPO"
assert_pass "non-branch git (status)" "git status" "$BUILDREPO"
assert_pass "non-git command" "ls -la && rm -f foo" "$BUILDREPO"
# Leading escape hatch opts out
assert_pass "leading escape hatch" "BUILD_OS_ALLOW_BRANCH=1 git checkout -b intentional" "$BUILDREPO"

# ============================================================================
# GATE — worktree pass-through, build-os source repo, non-build repo
# ============================================================================
echo ""
echo "GATE: self-gate + worktree detection"

# Linked worktree of the .build/ repo → branch ops there only move that HEAD → pass
WT="${TMPDIR_BASE}/wt"
git -C "$BUILDREPO" worktree add "$WT" -b wt-branch -q
assert_pass "worktree cwd → checkout -b passes" "git checkout -b anything" "$WT"
git -C "$BUILDREPO" worktree remove "$WT" 2>/dev/null || true

# build-os SOURCE repo: no .build/, but has build/hooks/isolation-guard.sh marker → block
BUILDOS="${TMPDIR_BASE}/repo-buildos"; mkdir -p "$BUILDOS/build/hooks"
git -C "$BUILDOS" init -q
touch "$BUILDOS/build/hooks/isolation-guard.sh"
git -C "$BUILDOS" add . && git -C "$BUILDOS" commit -q -m "init"
assert_deny "build-os source repo self-gate → block" "git checkout -b x" "$BUILDOS"

# Plain git repo: no .build/, no build-os marker → pass
PLAIN="${TMPDIR_BASE}/repo-plain"; mkdir -p "$PLAIN"
git -C "$PLAIN" init -q
touch "$PLAIN/f"; git -C "$PLAIN" add . && git -C "$PLAIN" commit -q -m "init"
assert_pass "plain repo (no marker) → checkout -b passes" "git checkout -b x" "$PLAIN"

# Finding B (DOCUMENTED fail-open gap — pinned intentional, not accidental):
# a git global option between `git` and the subcommand (e.g. `git -C <path>`) makes
# the subcommand non-adjacent, so the parser fails open. Agents don't naturally
# prefix `-C`; the escape hatch covers intentional bypass. See LEARNINGS.md.
assert_pass "KNOWN GAP: git -C . checkout -b fails open" "git -C . checkout -b sneaky" "$BUILDREPO"

# --- Results -----------------------------------------------------------------
echo ""
echo "=============================="
echo "Results: $PASS passed, $FAIL failed"
if [[ $FAIL -gt 0 ]]; then
  echo ""; echo "Failures:"
  for e in "${ERRORS[@]}"; do echo "  - $e"; done
  echo ""
  exit 1
fi
echo "All tests passed."
echo ""
exit 0
