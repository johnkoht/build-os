---
title: Worktree Guard — block branch switches in the shared main checkout
slug: worktree-guard
status: approved
created: 2026-07-26
has_pre_mortem: true
has_review: true
has_prd: true
---

# Worktree Guard — block branch switches in the shared main checkout

## Problem

Multiple concurrent Claude agents run in separate iTerm panes but share ONE working tree and therefore ONE `.git/HEAD`. When any agent runs `git checkout -b`, `git switch -c`, or a plain branch switch, it rewrites HEAD for the entire checkout — instantly dragging every other pane onto the new branch. Because the other panes were never on their own branch, they follow the shared HEAD. This causes chaos across active sessions.

The existing `isolation-guard.sh` only guards file EDITS (`Edit|Write|MultiEdit|NotebookEdit`) — it never inspects Bash/git commands. So branch creation and switching in the shared main checkout are completely unguarded. This is the gap.

Scope note (from investigation): `/ship` is already safe — it isolates via the native `EnterWorktree` tool and never runs a Bash `git checkout`. `/hotfix` has no branch/worktree logic at all (it edits and commits in place), so it is not a cause of the yanking either. The yanking comes from ad-hoc `git checkout -b` / `git switch -c` run manually or by an improvising agent in any session. The fix must therefore be flow-agnostic — a guard on the raw git command, not tied to any skill.

## Goal

A new `worktree-guard.sh` PreToolUse hook (matcher: `Bash`) that hard-denies branch creation AND branch switches in the main checkout of a `.build/`-marked repo, routing the agent to `EnterWorktree` / `/ship`. It passes through cleanly when the command is a file/pathspec restore, when already inside a linked worktree, in non-`.build/` repos, and on any parse ambiguity (fail-open). It never interferes with `/ship` (native tool) or `/hotfix` (no branching).

## Approach

Mirror `isolation-guard.sh` structure exactly: locate `jq` (fail-open if absent), read stdin JSON, self-gate, detect worktree via `git rev-parse --git-dir` containing `/worktrees/`, honor the macOS symlink-canonicalization gotcha, and fail-open on any error or ambiguity. The new hook reads `tool_input.command` (the raw bash string) and `cwd` instead of a file path.

Self-gate (revised per review): fire when the toplevel has a `.build/` marker OR when the toplevel IS the build-os source repo — detected by the presence of `build/hooks/isolation-guard.sh` at toplevel (a stable build-os-only marker; basename matching is too fragile). build-os has no `.build/` dir, so without this special-case the guard would be inert in the very repo where concurrent agents run today. Add a matching test case both ways.

The hard part — distinguishing a HEAD-moving branch op from a harmless file restore in `git checkout` — is resolved the same way git itself disambiguates, via this decision ladder applied to each detected `git checkout` / `git switch` invocation:

1. `git switch …` (any form) → **BLOCK**. `git switch` always moves HEAD; there is no read-only form. (Excludes `--help`.)
2. `git checkout` with `--` present anywhere → **PASS**. The `--` means everything after is a pathspec; `git checkout <ref> -- <file>` restores a file without moving HEAD.
3. `git checkout -b` / `-B <name>` → **BLOCK** (create + switch).
4. `git checkout <arg>` (no `--`, no `-b`) — ambiguous (branch vs. file). Resolve the first non-flag arg with `git -C "$cwd" rev-parse --verify --quiet <arg>`:
   - resolves to a ref/commit → **BLOCK** (it would move HEAD: branch switch or detached checkout, incl. `git checkout -`, `HEAD~1`, a sha).
   - does not resolve → **PASS** (pathspec/file restore: `git checkout file.txt`, `git checkout .`, `git checkout src/`).

Blocking uses `permissionDecision: "deny"` (hard block, per confirmed scope) with a reason routing to `EnterWorktree` / `/ship`. Escape hatch (revised per review): the hook parses the raw command string for a leading `BUILD_OS_ALLOW_BRANCH=1` token → PASS. This is a per-command opt-in — NOT a read of the hook's own environment, which an inline `VAR=1 git …` would never populate (the var reaches the spawned command, not the hook process). Per-command also avoids a session-wide env var silently disabling the guard for a whole session.

Parsing caveat (documented, accepted): the hook confidently parses direct forms (`git checkout …`, `git switch …`, with common env/flag prefixes). For compound commands it cannot confidently tokenize (e.g. buried in `&&` chains or subshells), it fails OPEN — consistent with the project's fail-open invariant. This weakens the guard on exotic commands but never wrongly blocks legit work; noted in LEARNINGS.

## Tasks

1. **Write the P0 fail-open tests FIRST (TDD — Risk 1).** Before any decision logic, `test-worktree-guard.sh` must assert `exit 0` + empty stdout for: malformed stdin, empty stdin, missing jq (PATH-stripped), non-git cwd, command with no git token. The hook does not ship if any P0 test is red.
2. Write `build/hooks/worktree-guard.sh` — mirror isolation-guard's fail-open scaffold (jq locate, stdin read, self-gate, worktree detection, symlink canonicalization). Fail-open discipline (Risk 1): `|| { exit 0; }` on EVERY external call; the `deny` JSON is emitted at the SINGLE terminal decision point only, never as a side effect; audit `set -euo pipefail` pipe-abort hazards. Self-gate on `.build/` marker OR build-os source marker (`build/hooks/isolation-guard.sh` at toplevel). Worktree detection reused verbatim from isolation-guard, keyed on `cwd`; inside a worktree → PASS (Risk 6). Parse `tool_input.command`; apply the block/pass decision ladder (rev-parse via `git -C "$cwd"`, ambiguity → fail-open — Risk 2); honor a `BUILD_OS_ALLOW_BRANCH=1` token anchored to START of the command string followed by `git` (Risk 3). Emit `deny` with routing reason.
3. Complete `build/hooks/test-worktree-guard.sh` (built P0-first in Task 1) — add BLOCK cases (`checkout -b/-B`, `switch -c/-C`, `switch <branch>`, `switch -`, `checkout main`, `checkout HEAD~1`, `checkout <sha>`, `git commit -m "BUILD_OS_ALLOW_BRANCH=1"` still blocks — Risk 3); PASS cases (`checkout -- file`, `checkout file.txt` non-ref, `checkout .`, `checkout src/`, `checkout HEAD -- file`, `switch --help` / `checkout -h`, non-checkout git cmd, non-git bash, leading `BUILD_OS_ALLOW_BRANCH=1`); pass-through cases (inside worktree cwd, non-`.build/` non-build-os repo, build-os repo self-gate fires). ~18–20 assertions total.
4. Wire into `install.sh` merge logic (~lines 81–203) — add a third PreToolUse entry, matcher `Bash`, alongside isolation-guard + plan-redirect. Wire with the `$HOME/.claude/build/hooks/...`-expanded LITERAL absolute path (`~` expansion in hook command paths is undocumented — LEARNINGS). Merge must APPEND by matcher and be idempotent on re-run (no duplicate Bash entry — Risk 4).
5. Update `build/hooks/test-settings-merge.sh` (27 cases) to assert the merge APPENDS a third PreToolUse matcher (not overwrite), that all three matchers (Edit-group, EnterPlanMode, Bash) coexist, and that a SECOND merge run stays idempotent (Risk 4).
6. Update `build/hooks/README.md` (behavior, matcher, decision ladder) and `build/hooks/LEARNINGS.md` (git-checkout disambiguation logic, fail-open-on-compound caveat, `BUILD_OS_ALLOW_BRANCH` escape-hatch exact form, build-os self-gate marker coupling to `isolation-guard.sh` — Risk 5).
7. Verify activation path: `build/` is a live symlink so the hook is live on save, but `install.sh` must re-run to merge the settings.json entry. Confirm and note in the report.

## Risks

- **False-blocking file restores**: `git checkout file.txt` where a same-named branch exists is genuinely ambiguous (git itself warns). The rev-parse ladder leans BLOCK when the arg resolves as a ref — correct for git's own behavior, but note it; `BUILD_OS_ALLOW_BRANCH=1` is the escape hatch.
- **Compound-command bypass**: git buried in `&&`/subshells fails open and slips through. Accepted per fail-open invariant; documented in LEARNINGS. Covers the overwhelmingly common direct-form case.
- **Machine-wide blast radius (P0)**: this hook fires on EVERY Bash call in EVERY repo. A parse bug that emits `deny` instead of `exit 0` would block all shell commands machine-wide. Fail-open on malformed stdin / missing jq / non-git cwd / unparseable command are P0 test assertions, not nice-to-haves.
- **Deny friction → hatch abuse**: if `deny` fires on routine `git checkout main` / `checkout <sha>` often enough, the per-command hatch becomes reflex and erodes the guard. Per-command (not session) scope keeps each use deliberate; revisit if friction is high.
- **build-os self-gate marker**: relies on `build/hooks/isolation-guard.sh` existing at toplevel. If that file is ever moved/renamed the self-gate silently stops firing in build-os — note in LEARNINGS so the marker moves with it.
- **Blocking a legit return to main**: in the shared tree you are canonically already on main, so switches *away* are exactly what we want to stop; the escape hatch covers rare intentional cases.
- **Out of scope (flag, don't fold in without approval)**: `/hotfix` runs unisolated in the shared tree — concurrent hotfixes contend on one branch. Related but separate from HEAD-yanking; decide separately whether `/hotfix` should also worktree-isolate.

On approval → /approve → /ship worktree-guard
