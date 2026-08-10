# Working Memory — decision-ledger

Cross-task knowledge. Every developer reads this before starting and updates it after completing.

## Discovered Patterns
*(Add: [Task N] pattern-name: description at file:line)*

## Active Gotchas
*(Add: [Task N] issue the next developer must know about)*

- [Pre-build] `bin/build-config sync` is post-merge-only — do NOT run it from this worktree; it sources bodies from the main checkout and would install stale files. Sync is a ship step, not a build task.
- [Task 1] Updating prd.json with Python's json module: use `ensure_ascii=False` or the dump re-escapes em-dashes/arrows in unrelated tasks' text and bloats the diff.
- [Pre-build] Additive edits only in all five files: exact insertion anchors, no renumbering/reflow — hotfix.md's review prompt cites post-mortem.md by line numbers; build.md steps are referenced by other commands.

## Shared Utilities Created
*(Add: [Task N] functionName() in path/to/file)*

## Context Corrections
*(Add: [Task N] MISSING_CONTEXT: what was missing and where to find it)*

## Decision Ledger
*(This build dogfoods the feature it ships. Entry format per the plan-to-prd template being added in task-2: `[YYYY-MM-DD] ruling — docs affected: <paths> — status: open|folded`)*

- [2026-08-09] `docs_are_claims` principle placed in AGENTS.md `[Expertise]` (next to `auto_load`), NOT `[Build Principles]` — profile-loading agents read [Expertise]; review.md concern 4 flagged this as builder's-call and the orchestrator ruled pre-dispatch — docs affected: build/AGENTS.md (task-1), plans/decision-ledger/prd.md — status: folded (encoded in task-1 AC)

NOTHING_NOVEL — Task 1
NOTHING_NOVEL — Task 2
NOTHING_NOVEL — Task 3
NOTHING_NOVEL — Task 4
NOTHING_NOVEL — Task 5
