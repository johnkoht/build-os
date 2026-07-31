---
title: Review — Worktree Guard
slug: worktree-guard
reviewed: 2026-07-26
verdict: revise
---

# Review: Worktree Guard

**Type**: Plan
**Review Path**: Full
**Complexity**: Medium–Large (6 tasks, 6 files, machine-wide blast radius)
**Recommended Track**: standard (/ship)

## Concerns

1. **Correctness (must fix) — escape hatch won't work as implied.** An inline `BUILD_OS_ALLOW_BRANCH=1 git checkout -b foo` exports the var only to the spawned command's env, not to the PreToolUse hook process. The hook receives the command as a string (`tool_input.command`) and runs in Claude Code's own env. Fix: parse the command string for a leading `BUILD_OS_ALLOW_BRANCH=1` token (per-command opt-in, recommended) rather than reading the hook's own env (session-wide, silently persists — the failure mode to avoid).

2. **Scope gap (decide) — inert in build-os itself.** Per build/hooks/LEARNINGS.md the `.build/` self-gate keeps hooks inert in build-os (no `.build/` marker). So the guard won't fire in this repo, where concurrent agents run today. Decide: (a) accept (consistent) or (b) special-case the build-os toplevel. State in Risks.

3. **Invariant (make explicit) — literal absolute path wiring.** install.sh must wire the hook with the `$HOME/.claude/build/hooks/...`-expanded literal absolute path; `~` expansion in hook command paths is undocumented (LEARNINGS).

4. **Verify during build — multiple PreToolUse matchers.** Three distinct PreToolUse entries will exist (Edit-group, EnterPlanMode, Bash). Task 4 must confirm install.sh appends a matcher (not overwrite) and test-settings-merge.sh asserts all three coexist.

## Test Coverage Gaps

- `git switch --help` / `git checkout -h` → PASS (help, not a switch).
- Chosen escape-hatch form → PASS (locks in Concern 1 as a test).
- fail-open P0 assertions: malformed stdin, missing jq, non-git cwd, unparseable command → exit 0.

## Strengths

- git-native disambiguation ladder (`--` → pass; `-b/-B` → block; else `rev-parse --verify` → block/pass) mirrors git's own resolution; robust vs. regex.
- Correctly scoped out /hotfix isolation.
- Flow-agnostic Bash guard won't collide with /ship (native EnterWorktree) or /hotfix (no branching).

## Devil's Advocate

**If this fails, it will be because...** `deny` is too aggressive for routine actions (`git checkout main`, `git checkout <sha>`), agents hit it often, and the escape hatch gets set session-wide permanently — silently disabling the guard. Mitigation: per-command escape hatch.

**The worst outcome would be...** a fail-open bug that isn't fail-open. This hook runs on every Bash call in every repo; a parse error emitting `deny` instead of `exit 0` blocks all shell commands machine-wide. Fail-open assertions are P0.

## Verdict

- [x] Revise — then pre-mortem before /approve

Pin (1) escape-hatch mechanism and (2) build-os self-gate decision (both change the build). After revising, run a pre-mortem before /approve (blast radius = every shell command, every repo).
