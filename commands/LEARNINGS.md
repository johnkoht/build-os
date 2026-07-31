# LEARNINGS — commands/ (build-os slash-command bodies)

Component-local gotchas for authoring and syncing the slash-command skill files.

## Editing a command body does NOT propagate to ~/.claude/commands/ on its own

`bin/build-config sync --global` reads each command's BODY from the EXISTING target file in `~/.claude/commands/` (see build-config, the `with open(target_file)` read), then only re-applies the `model:` frontmatter. So re-running sync after a body edit keeps the STALE body.

To propagate a body edit: **delete the target file first** (`rm ~/.claude/commands/<name>.md`), THEN run `bin/build-config sync` — the missing target triggers `copy2` of the repo source, and sync re-adds the `model:` line. Verify with `diff repo/commands/<name>.md ~/.claude/commands/<name>.md` — expect ONLY the `model:` line to differ. (Cross-ref: memory `reference_build_config_sync_body`.)

## /wrap runs BEFORE the /ship finalize stamp — `in-progress` is correct at wrap time

`/wrap` is ship Phase 5.4; the `shipped` stamp is Phase 5.5 (finalize). So when `/wrap`'s "Plan status sync" row runs, `in-progress` is the CORRECT value and must NOT warn. A naive "status == shipped?" check here would false-fire on every single ship. Warn only on `draft`/`approved` (start stamp never fired) or a prd.json/completion mismatch.

## Plan status is pipeline-maintained — stamp at always-execute phase boundaries

The lifecycle (`draft → approved → in-progress → shipped`, + terminal `archived`/`superseded`) is defined ONCE in `plan.md`; every other command references it. Stamps must sit at phase entry/exit points that always run on the happy path (ship Phase 0, ship Phase 5.5), never inside a phase a `/ship resume` might skip — otherwise a shipped plan stays stuck at `in-progress`.

## Scan-style commands: two zsh traps in prescribed shell snippets

Read-only "scan every plan dir" commands (`/projects`) prescribe shell one-liners the model runs in the user's shell — which is zsh here. Two traps, both invisible on a read and only caught by actually running the snippet:

- **Bare unmatched glob aborts the loop.** `for d in plans/*/ plans/archive/*/` fails with `no matches found` in zsh the moment `plans/archive/` is absent — *before* any `[ -d "$d" ] || continue` guard runs (bash with nullglob-off would instead pass the literal string, which the guard catches; zsh does neither by default). Fix: enumerate with `find plans -mindepth 1 -maxdepth 1 -type d` (+ a second `find plans/archive … 2>/dev/null`) — no shell glob, missing dir skipped silently in any shell.
- **`status` is a read-only special var in zsh** (`$status` == `$?`). `status=$(grep …)` dies with `read-only variable: status`. Never name a scan var `status` (or `path`, `argv`, `cdpath`, `fpath` — all zsh specials). Use `pstatus` etc.
