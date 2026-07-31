# Build Log: projects-command

**Slug**: projects-command
**Mode**: /ship lite (low-risk, read-only command — pre-mortem + cross-model review skipped)
**Started**: 2026-07-31

## Phases

- [x] Phase 0 — Build log created; plan.md stamped `status: in-progress`
- [x] Phase 2.1 — Memory review
- [x] Phase 2.2 — PRD generated (prd.md + prd.json)
- [x] Phase 2.3 — Artifacts committed on main
- [x] Phase 3 — Worktree created (git worktree add from HEAD)
- [x] Phase 4.1 — Built commands/projects.md
- [x] Phase 4.2 — Final review
- [x] Phase 5.1 — Memory entry
- [x] Phase 5.3 — Implementation commit
- [x] Phase 5.4 — /wrap check
- [x] Phase 5.5 — Finalize: status shipped + prd.json reconcile
- [x] Impl review (mandatory) — impl-review.md
- [x] Phase 5.7 — Merge to main
- [x] Phase 6 — Worktree removed
- [x] Post-merge — sync + acceptance run

## Notes

Shipped as read-only slash command. No product code paths touched.

Two zsh bugs in the prescribed scan snippets, caught by the Phase 4.2 acceptance dry-run:
1. `plans/archive/*/` bare glob aborts the loop in zsh when the dir is absent → switched to `find`.
2. `status=$(…)` fails — `status` is a read-only special var in zsh → renamed to `pstatus`.
Both fixed in commands/projects.md; captured in commands/LEARNINGS.md.
