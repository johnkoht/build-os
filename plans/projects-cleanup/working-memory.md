# Working Memory — projects-cleanup

Cross-task knowledge. Every developer reads this before starting and updates it after completing.

## Discovered Patterns
*(Add: [Task N] pattern-name: description at file:line)*
- All tasks edit ONE file: `commands/projects.md`. Reuse the existing `/projects` scan (find-based enumeration, `pstatus` naming) verbatim — do not re-derive shell.

## Active Gotchas
*(Add: [Task N] issue the next developer must know about)*
- zsh: bare `plans/archive/*/` glob aborts the loop (`no matches found`) → use `find … 2>/dev/null`. Never name a scan var `status` (read-only zsh special) → use `pstatus`. (commands/LEARNINGS.md)
- Sync reads BODY from the existing target; a plain re-sync keeps a stale body. Delete `~/.claude/commands/projects.md` before re-syncing.
- [Task 3] CRITICAL: verifier template must exclude plan-artifact commits / plan.md existence / bare slug-grep prose as "not implementation evidence" (pre-mortem Risk 1).

## Shared Utilities Created
*(Add: [Task N] functionName() in path/to/file)*

## Context Corrections
*(Add: [Task N] MISSING_CONTEXT: what was missing and where to find it)*
