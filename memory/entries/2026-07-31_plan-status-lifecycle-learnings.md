# Plan Status Lifecycle — learnings

**Date**: 2026-07-31 · **Slug**: plan-status-lifecycle · **Track**: /ship (full, autonomous)

## What shipped

`status` in `plans/{slug}/plan.md` is now a pipeline-maintained field, not a write-once label. Vocabulary defined once in `commands/plan.md`; each existing command stamps its own transition:

- `/plan` → `draft` (drafts-only re-invocation; HALTs on any advanced status)
- `/approve` → `approved` (full-vocabulary status check; HALTs on in-progress/shipped/terminal)
- `/ship` Phase 0 → `in-progress`; new Phase 5.5 finalize → `shipped` + prd.json reconcile, committed on the branch pre-merge
- `/build` standalone → `in-progress` at start; never sets `shipped`
- `/wrap` → new "Plan status sync" checklist row (warn-only)

Terminal `archived` / `superseded` (needs `superseded_by`) defined for the future `/projects cleanup`. Legacy `planned` == `draft`. Back-fill of existing plan dirs deliberately out of scope.

## Metrics

Tasks 7/7 (prd userStories) + plan task 8 (post-merge sync). First-attempt clean; 12/12 grep assertions passed. No iterations needed. Doc-only, no runtime tests.

## Pre-mortem effectiveness

- Top risk (resume path skips a stamp phase) → mitigated by placing both stamps at always-execute phase boundaries (Phase 0, Phase 5.5) + the /wrap warn-row backstop. Did not materialize.
- False `shipped` on aborted merge → accepted residual; merge was executed in-flow so no abort window.

## Self-application (the interesting part)

This plan's own Phase 5.5 finalize was applied to ITSELF: plan.md merged to main as `status: shipped`, prd.json userStories reconciled to `complete` on the branch pre-merge. This directly demonstrates the fix for the worktree-guard prd.json drift (statuses updated in the worktree copy but never reflected to main).

## Gotchas surfaced (see commands/LEARNINGS.md)

1. `bin/build-config sync` reads the command BODY from the EXISTING `~/.claude/commands/` target, not repo source → body edits DON'T propagate unless you delete the target first (then sync re-adds `model:`). Task 8 does exactly this.
2. `/wrap` runs at ship Phase 5.4, BEFORE the 5.5 `shipped` stamp — so `in-progress` is the CORRECT wrap-time value; the wrap check must not warn on it (would false-fire every ship).

## Recommendations

- **Continue**: define-once + stamp-per-command; finalize on the branch so the merge carries state (no post-merge fixup on main).
- **Start**: `/projects cleanup` (separate plan) to verify-then-stamp the six existing drifted plan dirs.
