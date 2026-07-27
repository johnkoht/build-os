# PRD — Worktree Guard

## Goal

Add a fail-open `worktree-guard.sh` PreToolUse hook (matcher `Bash`) that hard-denies git branch creation and branch switches in the shared main checkout of `.build/`-marked repos and the build-os source repo, routing the agent to `EnterWorktree` / `/ship`, so one agent branching can no longer yank every other iTerm pane onto a new branch.

## Global constraints (apply to EVERY task)

- **Read first (always)**: `build/hooks/isolation-guard.sh` (the scaffold to mirror), `build/hooks/LEARNINGS.md` (invariants), plus the per-task files listed below.
- **Fail-open is sacred**: this hook fires on EVERY Bash call in EVERY repo. Any path other than the single terminal decision must `exit 0`. Guard every external call with `|| { exit 0; }`.
- **Sequential only**: no parallel subagents on this repo. Per-phase reviewer after each task.
- Mitigations below are quoted from `pre-mortem.md` (Risks 1–6) and must be applied in-task, not just referenced.

---

## Task 1 — P0 fail-open test scaffold (TDD, comes BEFORE hook logic)

**Read first**: `build/hooks/test-isolation-guard.sh` (test style + temp-git-repo harness), `build/hooks/LEARNINGS.md`.

**Description**: Create `build/hooks/test-worktree-guard.sh` with ONLY the P0 fail-open assertions first, so the hook is written against a red bar. The hook file may be a stub at this point (or absent — tests should invoke the path that will exist).

**Mitigation embedded (Risk 1 — CRITICAL)**: The hook must never block anything on ambiguity. These P0 cases each assert `exit 0` AND empty stdout.

**Acceptance Criteria**:
- `test-worktree-guard.sh` exists, is executable, and contains assertions for: (a) empty stdin, (b) malformed/non-JSON stdin, (c) missing `jq` (simulated by PATH stripping), (d) `cwd` that is not a git repo, (e) a command with no `git` token.
- Each P0 case asserts exit code 0 and empty stdout.
- Running the harness fails loudly (non-zero) if any P0 case produces non-zero exit or any stdout.

## Task 2 — Implement `worktree-guard.sh`

**Read first**: `build/hooks/isolation-guard.sh` (copy its scaffold verbatim: jq locate, stdin read, `.build/` gate, worktree detection, symlink canonicalization), `build/hooks/LEARNINGS.md`.

**Description**: Write `build/hooks/worktree-guard.sh` reading `tool_input.command` + `cwd`, applying the decision ladder, emitting `deny` only at the single terminal point.

**Mitigations embedded**:
- (Risk 1) `|| { exit 0; }` on every external call; `deny` JSON emitted at ONE terminal point only; audit `set -euo pipefail` for pipe-abort paths that skip the intended `exit 0`.
- (Risk 2) Decision ladder: `git switch …` → BLOCK (excluding `--help`/`-h`); `git checkout` with `--` anywhere → PASS; `-b`/`-B` → BLOCK; residual `git checkout <arg>` → `git -C "$cwd" rev-parse --verify --quiet <arg>` → resolves to a ref → BLOCK, else PASS; any rev-parse error/ambiguity → PASS.
- (Risk 3) Escape hatch: PASS only when the command string, after optional leading whitespace, BEGINS with `BUILD_OS_ALLOW_BRANCH=1` followed by whitespace then `git` (anchored to start-of-string).
- (Risk 5) Self-gate: act when toplevel has `.build/` OR when `build/hooks/isolation-guard.sh` exists at toplevel (build-os source repo).
- (Risk 6) Worktree detection reused verbatim from isolation-guard, keyed on `cwd`; inside a linked worktree → PASS.

**Acceptance Criteria**:
- All 5 Task-1 P0 tests pass against the real hook.
- Hook is executable (`chmod +x`) with `#!/usr/bin/env bash` shebang.
- Only code path that writes to stdout is the terminal `deny` JSON (`permissionDecision: "deny"`, `hookEventName: "PreToolUse"`); every other path is `exit 0` with no stdout.
- Self-gate: in a temp git repo with neither `.build/` nor the build-os marker, `git checkout -b x` → PASS (exit 0).

## Task 3 — Complete the test matrix

**Read first**: `build/hooks/test-isolation-guard.sh`, the Task-1 harness.

**Description**: Extend `test-worktree-guard.sh` to the full case matrix (~18–20 assertions total incl. P0).

**Acceptance Criteria**:
- BLOCK (deny emitted): `git checkout -b x`, `git checkout -B x`, `git switch -c x`, `git switch -C x`, `git switch other`, `git switch -`, `git checkout main` (ref), `git checkout HEAD~1`, `git checkout <sha>`, and `git commit -m "BUILD_OS_ALLOW_BRANCH=1"` (embedded token must STILL block — Risk 3).
- PASS (exit 0): `git checkout -- file`, `git checkout <ref> -- file`, `git checkout .`, `git checkout src/`, `git checkout nonref-file.txt` (non-ref pathspec), `git switch --help`, `git checkout -h`, a non-checkout git command (`git status`), a non-git bash command, and leading `BUILD_OS_ALLOW_BRANCH=1 git checkout -b x`.
- Pass-through: `git checkout -b x` with `cwd` inside a linked worktree → PASS; build-os repo self-gate → BLOCK.
- Harness exits 0 only when every assertion passes; prints a per-case PASS/FAIL line.

## Task 4 — Wire into `install.sh`

**Read first**: `install.sh` lines ~100–200 (the `HOOK_ISOLATION`/`HOOK_PLAN` vars, the executable checks, and the inline `python3` merge block).

**Description**: Add `worktree-guard` as Hook 3 following the existing pattern exactly.

**Mitigation embedded (Risk 4)**: Merge must APPEND by matcher (not overwrite the array) and be idempotent via the existing `existing_commands` command-path detection. Wire with the `$CLAUDE_DIR/build/hooks/...` literal absolute path (matches existing vars; `~` expansion undocumented — LEARNINGS).

**Acceptance Criteria**:
- New `HOOK_WORKTREE="$CLAUDE_DIR/build/hooks/worktree-guard.sh"` var; added to the `-x` executable guard chain.
- Passed as a new positional arg to the `python3` block; a Hook 3 block appends `{"matcher": "Bash", "hooks": [{"type": "command", "command": hook_worktree}]}` guarded by the `not in existing_commands` check.
- After merge, `hooks.PreToolUse` contains exactly three matcher entries: `Edit|Write|MultiEdit|NotebookEdit`, `EnterPlanMode`, `Bash`.
- Running the merge twice against a temp settings.json yields exactly one `Bash` entry (idempotent).

## Task 5 — Update `test-settings-merge.sh`

**Read first**: `build/hooks/test-settings-merge.sh` (current 27 cases).

**Acceptance Criteria**:
- Adds assertions that after merge all three PreToolUse matchers coexist and no existing matcher was clobbered.
- Adds an idempotency assertion: a second merge run produces exactly one `Bash` matcher.
- Full harness passes (previous 27 cases still green + new cases).

## Task 6 — Docs: README + LEARNINGS

**Read first**: `build/hooks/README.md`, `build/hooks/LEARNINGS.md`.

**Acceptance Criteria**:
- `README.md` gains a `worktree-guard.sh` section: purpose, matcher (`Bash`), the decision ladder, the escape-hatch exact form, and the test-harness pointer.
- `LEARNINGS.md` documents: the git-checkout branch-vs-pathspec disambiguation logic, the fail-open-on-compound-command caveat, the exact escape-hatch form, and the build-os self-gate marker coupling to `isolation-guard.sh` (Risk 5 — "this marker must move if that file is renamed").
- No existing README/LEARNINGS content removed.

## Task 7 — Activation verification + dark-code audit

**Read first**: the three test harnesses.

**Description**: Prove the hook is not dark code — authored AND wired AND green.

**Acceptance Criteria**:
- `test-worktree-guard.sh`, `test-settings-merge.sh`, `test-isolation-guard.sh`, `test-plan-redirect.sh` all pass (no regressions).
- Confirm and document: `build/` is a live symlink (hook live on save), but `install.sh` must re-run to merge the settings.json Bash entry — stated in the ship report so activation isn't assumed.
- `worktree-guard.sh` is referenced in `install.sh` (grep confirms the wire-up exists), not merely present on disk.
