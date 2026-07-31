# Pre-Mortem: projects-cleanup

**Target file:** `commands/projects.md` (extend with a `cleanup` mode). Sync target `~/.claude/commands/projects.md`. Domain: build-os slash-command bodies — see `commands/LEARNINGS.md` (zsh scan traps, sync-reads-existing-target gotcha).

---

### Risk 1: Verifier subagents mistake plan-artifact commits for shipped implementation (CRITICAL — devil's-advocate carry-over from review)

**Problem**: Ship Phase 2.3 commits `plan.md` / `prd.md` / `prd.json` to main BEFORE any build runs. A per-plan verifier that greps `git log` for the slug, or looks for "the plan's files on main", will see those artifact commits for EVERY plan and conclude "shipped" — even for plans that were only ever planned. `git log --grep projects-cleanup` already false-matches commit d906097 ("until projects-cleanup ships"). This makes every plan look at least half-done and would produce false `shipped-confirmed` verdicts that then get stamped and archived.

**Mitigation**: Task 3's per-plan verifier prompt template MUST direct agents at IMPLEMENTATION evidence ONLY:
- the plan's *target* files/hooks/command-sections actually existing on main (the thing the plan was supposed to build, not its plan.md),
- a `feat`/`fix` implementation commit or a merge commit for the slug (not `plan:` artifact commits, not commits that merely mention the slug in prose),
- the build-log concluding shipped/merged.
The template must explicitly say: plan-artifact commits (`plan: {slug} - artifacts`), the plan.md/prd.md/review.md files themselves, and bare slug mentions in unrelated commit messages are NOT implementation evidence. Verdicts must cite concrete target paths + implementation/merge commit hashes.

**Verification**: Read the committed `commands/projects.md` cleanup section — the Stage-2 template contains an explicit "NOT evidence: plan-artifact commits / plan.md existence / prose slug mentions" exclusion. In the acceptance run, spot-check that each `shipped-confirmed` verdict cites a real implementation artifact (e.g. `build/hooks/worktree-guard.sh`), not `plan.md`.

---

### Risk 2: zsh scan traps re-introduced in the new cleanup code (HIGH)

**Problem**: The cleanup mode reuses/extends the `/projects` scan. Two known zsh traps (`commands/LEARNINGS.md`): a bare `plans/archive/*/` glob aborts the loop with `no matches found`; a scan var named `status` dies with `read-only variable: status`. New shell snippets in the cleanup section could re-introduce either.

**Mitigation**: Cleanup section reuses the existing `/projects` `find`-based enumeration verbatim and the `pstatus` naming. Any new snippet (archive `git mv`, reference-grep) avoids bare globs — use `find … 2>/dev/null` — and never names a var `status`/`path`/`argv`/`fpath`/`cdpath`.

**Verification**: grep the new section for `for d in plans/*` bare globs and `\bstatus=` assignments — expect none. The acceptance run exercises the scan against the real `plans/` (which has no `plans/archive/` yet), so a glob trap would surface immediately.

---

### Risk 3: Sync leaves a stale body in ~/.claude/commands/ (HIGH)

**Problem**: `bin/build-config sync --global` reads each command BODY from the EXISTING target file, then only re-applies `model:` frontmatter. Running sync after editing the repo body keeps the STALE global body (`commands/LEARNINGS.md`, memory `reference_build_config_sync_body`).

**Mitigation**: DELETE `~/.claude/commands/projects.md` first, THEN run `bin/build-config sync --global`, THEN `diff` repo-source vs global — expect ONLY the added `model:` frontmatter line to differ.

**Verification**: `diff commands/projects.md ~/.claude/commands/projects.md` shows only the `model:` line added; body identical.

---

### Risk 4: Archive move breaks inbound references (MEDIUM)

**Problem**: `git mv plans/{slug} plans/archive/{slug}` changes paths that memory entries or other plans' `parent_prd:`/`parent_plan:` links may point at (e.g. `profile-auto-load-followups` → `parent_prd: profile-auto-load`; archiving `profile-auto-load` moves its dir). Stale references then dangle.

**Mitigation**: Task 6 / Stage 3 greps `memory/` and `plans/` for path references to each moved slug and includes needed link updates in the same commit. In the acceptance run, `profile-auto-load` and `profile-auto-load-followups` are BOTH being archived together, so their cross-link stays internally consistent, but the grep still runs to catch memory-entry references.

**Verification**: After archive, `grep -rn "plans/<slug>" memory/ plans/` (excluding `plans/archive/<slug>` itself) returns no stale references to the old path.

---

### Risk 5: Wrong supersession link buries a still-relevant plan (MEDIUM)

**Problem**: The cross-plan pass could over-eagerly flag a plan as superseded and archive a plan that is still live. Worst outcome per review.

**Mitigation**: Supersession is REPORT-ONLY in the proposal with rationale + evidence; nothing auto-applies; archives are `git mv` (recoverable via git history), never deletes. For this acceptance run, the task-8 authority is scoped: only the four named plans get stamped+archived, and only if their verdict is `shipped-confirmed` with concrete evidence. No supersession archiving is authorized this run — report only.

**Verification**: Post-run, the only archived dirs are the four named shipped plans; no plan was archived on a supersession judgment alone.

---

### Risk 6: prd.json back-fill treated as a rewrite of shipped history (LOW)

**Problem**: Editing merged plans' `prd.json` (worktree-guard's `userStories[].status` → complete) looks like rewriting shipped work.

**Mitigation**: These are forward corrections committed fresh as `chore(plans): back-fill statuses + archive shipped plans` — not amendments to the shipped commits. Documented as acceptable in the plan's Risks section.

**Verification**: `git log` shows a new back-fill commit; no `--amend`/rebase of historical commits.

---

### Risk 7: context-diet-globals stub deleted without approval (LOW but explicit)

**Problem**: The zero-deletion rule has one exception (empty stub dir, per-item builder approval). An over-eager run could delete `context-diet-globals` (no plan.md).

**Mitigation**: Task-8 authority for this run is REPORT-ONLY on `context-diet-globals` — NEVER delete; leave in place and report options. The command's zero-deletion contract makes deletion require explicit per-item approval regardless.

**Verification**: `plans/context-diet-globals/` still exists after the run.

---

## Summary

Total risks identified: 7
Categories: context gaps, reimplementation/scan-reuse, backward-compat (references), integration (sync), scope drift (supersession), rollback safety (archive=move), config (sync).
CRITICAL risks (must address before proceeding): **Risk 1** (verifier plan-artifact confusion) — addressed by an explicit exclusion clause in the Stage-2 template (folded into PRD task 3).

Ready to proceed. No CRITICAL risk is unmitigated — Risk 1's mitigation is a concrete prompt-template requirement carried into the PRD.
