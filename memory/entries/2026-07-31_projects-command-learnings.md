# projects-command — learnings

**Shipped**: 2026-07-31 · **Mode**: /ship lite (read-only command, pre-mortem + plan review skipped)

## What shipped

`commands/projects.md` — a read-only `/projects` slash command that prints a grouped,
drift-aware status table of every plan under `plans/` (and `plans/archive/`). Deterministic-first:
the body prescribes exact shell one-liners for each signal (frontmatter grep, prd.json task counts
via `python3`, build-log ship-marker grep, `git log --grep` merge evidence) rather than
"read all the plans". Grouped by lifecycle order (`plan-status-lifecycle` vocabulary); each row
cross-checked against evidence and flagged `⚠️` on disagreement — never silently reclassified.
`/projects all` expands archived/superseded; `/projects cleanup` stubs to "not yet available"
until the `projects-cleanup` plan ships.

## Why trust-but-verify (not auto-reclassify)

Pre back-fill, most legacy plans read `approved` but are actually shipped. The command groups by
frontmatter (the single source of truth) and renders `⚠️ evidence suggests shipped …` instead of
lying or silently moving the row. The warning is itself the motivation to run cleanup. Confirmed
at acceptance: 6 of 9 rows carried an expected ⚠️ — correct behavior, not a bug.

## Gotchas → commands/LEARNINGS.md

Two zsh-specific shell traps in the prescribed snippets, both caught by the acceptance dry-run
(not by reading the file): a bare `plans/archive/*/` glob aborts the whole loop in zsh when the
dir is absent, and `status=$(…)` fails because `status` is a read-only special var in zsh. See
commands/LEARNINGS.md for the fixes (`find` instead of glob; never name a shell var `status`/`path`).

## Process note

`bin/build-config sync --global` handles a NEW command file correctly: when the target is absent
it `copy2`s the repo source, then re-adds the `model:` line — no manual delete needed for a
first-time file (unlike a body EDIT, which needs the delete-first dance).
