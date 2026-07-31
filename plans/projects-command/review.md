# Review: projects-command

**Type**: Plan · **Review Path**: Full · **Complexity**: Medium (6 tasks, 1 new file) · **Recommended Track**: `/ship lite` acceptable (read-only command, no code paths touched)
**Reviewed**: 2026-07-31 · Findings folded into plan same day.

## Concerns (addressed in plan)

1. **Archived-row inconsistency** (fixed). Task 2 listed Archived as a table group while the risk section said "summary count unless asked." Now consistent: count line by default, full rows via `/projects all`.
2. **Missing edge cases** (fixed). `plans/archive/` not existing yet (skip silently) and jq-absent machines (python3 for JSON, degrade tasks column to `—`) added to task 3.

## Concerns (accepted as-is)

3. **`git log --grep {slug}` false positives** — already flagged in Risks; warnings phrased as evidence, never auto-reclassify. Fine.
4. **Determinism depends on model discipline** — the command prescribes exact shell snippets, but a model can still improvise. The read-only hard rule + fixed warning strings in task 4 are the right containment; true determinism (a bin/ script) is a v2 option if output wobbles in practice.

## Strengths

- Trust-but-verify design is the right transition strategy: pre-back-fill, every stale row shows ⚠️ instead of lying, and the warning is itself the motivation to run cleanup.
- Task 6's acceptance run against real known ground truth (worktree-guard shipped, context-diet-globals empty) is a genuine quality gate, not a checkbox.
- Deferring `cleanup` to its own plan keeps this shippable in one small pass.

## Devil's Advocate

**If this fails, it will be because...** frontmatter parsing via shell one-liners chokes on the inconsistent legacy frontmatter (some plans lack title/created) and rows silently drop. Task 3's fallbacks cover the known shapes; the acceptance run must count rows (6 dirs in, 6 rows out).
**The worst outcome would be...** low — the command is read-only; worst case is a misleading table, and the drift column's "evidence suggests" phrasing bounds even that.

## Verdict

- [x] Approve with suggestions (all folded in; pre-mortem optional given read-only scope — builder's call with `/ship lite`)
