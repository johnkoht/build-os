# PRD: projects-command

**Branch**: feature/projects-command
**Mode**: /ship lite (read-only slash command; pre-mortem + cross-model plan review skipped)

## Goal

Add a read-only `/projects` slash command (`commands/projects.md`) that prints a grouped,
drift-aware status table of every plan in `plans/` (and `plans/archive/`), using cheap
deterministic shell signals and never writing or fixing anything.

## Memory synthesis (Phase 2.1)

- **Sync gotcha** (`reference_build_config_sync_body`): repo `commands/` edits don't propagate
  to `~/.claude/commands/` on their own. For a NEW file the target doesn't exist, so
  `bin/build-config sync --global` copies the source (see `cmd_sync_global`: copies when target
  missing). No delete needed here; verify the synced body matches source.
- **Read-only means read-only** (`feedback` + task authority): the acceptance run must not "fix"
  the drift it observes — the drift is expected pre-back-fill and belongs to `projects-cleanup`.
- **Verify before recommending** (`feedback_verify_before_recommending_actions`): re-check the
  filesystem at acceptance time rather than trusting in-session assumptions about plan state.

## User stories

See `prd.json` for the machine-readable task list (task-1 .. task-6) with acceptance criteria.

1. **task-1** — Skeleton + scan procedure (frontmatter, read-only hard rule, shell signals).
2. **task-2** — Table format (grouped by lifecycle order, columns, summary line, archive collapse).
3. **task-3** — Edge-case handling (no plan.md, missing prd.json, empty stories, legacy status, fallbacks).
4. **task-4** — Drift rules with fixed one-clause warning strings.
5. **task-5** — Next-actions footer + `cleanup` arg stub.
6. **task-6** — Sync + acceptance run against real `plans/`.

## Out of scope

- The `cleanup` implementation (separate `projects-cleanup` plan).
- Back-filling stale plan frontmatter (that is the first `/projects cleanup` run).
- A `bin/` script for full determinism (v2 option if output wobbles).
