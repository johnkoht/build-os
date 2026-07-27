# Worktree Guard — learnings

**Date:** 2026-07-26
**Slug:** worktree-guard
**PRD:** plans/worktree-guard/prd.md

## What shipped

A third PreToolUse guardrail hook, `build/hooks/worktree-guard.sh` (matcher `Bash`), completing the family started in [protocol-guardrails](2026-07-12_protocol-guardrails-learnings.md). It hard-denies git branch **creation and switches** in the shared MAIN checkout of a `.build/`-marked repo (or the build-os source repo itself), routing to `EnterWorktree` / `/ship`. Fixes the real-world failure mode: with 1–4 iTerm panes sharing one working tree, one agent's `git checkout -b` mutated the shared `HEAD` and yanked every other pane onto the new branch.

Wired into `install.sh` as Hook 3 (idempotent, append-by-command-path). Escape hatch: leading `BUILD_OS_ALLOW_BRANCH=1` token.

## Signal-tagged learnings

- **NEW_PATTERN — the edit-guard family needed a Bash sibling.** `isolation-guard` only guards `Edit|Write|MultiEdit`; branch operations are Bash and were completely unguarded. The gap was invisible until the shared-HEAD symptom appeared. Guardrails must cover the *tool* that causes the harm (Bash/git), not just the tool that's conceptually adjacent (edits).
- **NEW_PATTERN — resolve `git checkout` ambiguity the way git does.** Branch-switch vs. file-restore is genuinely ambiguous. The robust ladder: `--` → pathspec (PASS); `-b/-B/--orphan/-` → BLOCK; else count positionals — exactly ONE that `rev-parse --verify` resolves as a ref → BLOCK, **2+ positionals (`checkout <ref> <file>`) → PASS** (restore, no HEAD move, even without `--`). The reviewer caught that last case as a false-positive in the first cut; it's the exact "trains users onto the escape hatch" risk the pre-mortem named.
- **MISSING_CONTEXT — inline env vars never reach a hook.** `BUILD_OS_ALLOW_BRANCH=1 git …` exports the var only to the spawned command, not the hook process. The escape hatch must be *parsed from the command string* (anchored to start), not read from the hook's env. Applies to any future command-inspecting hook.
- **NEW_PATTERN — self-gate must special-case build-os itself.** build-os has no `.build/` marker, so guardrail hooks are inert in it by default. Keyed the self-gate on `build/hooks/isolation-guard.sh` at toplevel as the build-os marker — with a documented coupling: if that file is renamed, the marker must move too.
- **BLOCKER_RESOLVED — fail-open is the P0 for any Bash-matcher hook.** It runs on every shell command in every repo; a bug that emits `deny` on ambiguity blocks all shell machine-wide. TDD'd the fail-open cases first; `|| { exit 0; }` on every external call; single terminal deny. Independent reviewer stress-tested every path and could not break it.

## Process notes

- Review → pre-mortem → build loop worked as designed: the /review pass caught two design bugs pre-build (escape-hatch env visibility, build-os inert), the pre-mortem elevated fail-open to a TDD-first constraint, and the independent Phase-4.2 reviewer caught the one correctness bug (ref+pathspec restore) that self-review and 29 green tests missed. The reviewer subagent earned its keep here.
- Deferred (documented gap, pinned by test): `git -C <path> checkout -b` fails open — non-adjacent subcommand. Fails safe; agents don't naturally prefix `-C`.
