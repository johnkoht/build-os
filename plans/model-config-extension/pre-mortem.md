# Pre-Mortem: Model Config Extension (revised)

> **Revised 2026-08-09** alongside the plan after cross-model review. Fork-related risks removed (fork cut from scope). Risk 2's original premise was wrong — global sync has NO hand-edit protection (`_is_managed`/`_managed_file_hand_edited` are project-sync-only); corrected below. Review-surfaced risks folded in.

Sources: plan.md (revised), review.md, memory/entries/2026-07-08_skill-model-config-learnings.md, commands/LEARNINGS.md, bin/build-config. No expertise profiles in this repo (auto_load skipped — `.build/expertise/` absent).

---

### Risk 1: Live-state contamination during build verification (HIGH)

**Problem**: `sync --global` writes the real `~/.claude/commands/`; the live global config resolves *through the symlink into the repo*, so a worktree edit to `build/config.yaml` is a silent no-op that vanishes at merge (and would still get stamped AC-complete).

**Mitigation**: Every AC that runs the CLI sets `BUILD_OS_REPO` + `BUILD_OS_CLAUDE_HOME` to scratch paths — embedded in each task prompt. No bare `sync`. The live-config edit is a post-merge user step in verification-manual.md, never a build task.

**Verification**: grep task prompts for `BUILD_OS_CLAUDE_HOME`; `~/.claude/commands` mtimes unchanged by the build; no diff to `build/config.yaml` in the branch.

---

### Risk 2: `role` fallback semantics leak into a mid-build hard failure (HIGH)

**Problem**: The Agent tool's `model` param has no `inherit` value. If any skill body ever passes the CLI's `inherit` output through, a subagent dispatch hard-fails mid-build in an unrelated project — the opposite of "never blocks."

**Mitigation**: Designed out: the dispatch rule is verbatim "not-found / non-zero / `inherit` → omit the `model` parameter"; `role` validates output against `DISPATCHABLE_MODELS` before printing so typos surface at resolution time. Task 3's AC greps for the omit-language in all four command files.

**Verification**: AC asserts the rule text includes "omit"; task 2 ACs pin exact stdout/exit for every failure mode.

---

### Risk 3: Context gaps for developer subagents (HIGH)

**Problem**: `bin/build-config` has non-obvious constraints (`yaml.dump` + `_IndentDumper`, not `safe_dump`; `insert_after` ordering; managed-file marker; global-vs-project sync asymmetry — global path has NO hand-edit protection and overwrites silently).

**Mitigation**: Every CLI task prompt lists exact reading: `bin/build-config` (full), the 2026-07-08 learnings entry, `commands/LEARNINGS.md`, `review.md` (its code-level findings double as a map of the CLI's sharp edges).

**Verification**: prd.json task prompts contain the read lists.

---

### Risk 4: Dispatch rule silently skipped by future sessions (MEDIUM)

**Problem**: Prompt-enforced only — no error when forgotten, just quiet session-priced subagents.

**Mitigation**: Rule sits inside the dispatch step where the prompt is assembled; `Model:` line in the completion-report contract (build.md Step 4 + all five personas) makes every dispatch's model visible in build-logs; internals.md documents the failure mode.

**Verification**: greps for rule placement and `Model:` in all six files.

---

### Risk 5: Repo-source edits don't propagate (MEDIUM)

**Problem**: Task 3 edits four command bodies; live behavior comes from materialized `~/.claude/commands/` which only updates on delete+re-sync (gotcha confirmed 3× including today's hotfix). Shipping without the post-merge sync leaves the dispatch rule inert while the user believes it's active.

**Mitigation**: verification-manual.md step: `rm ~/.claude/commands/{build,ship,hotfix,plan-to-prd}.md && build-config sync --global`; ship report repeats it.

**Verification**: verification-manual.md exists with the step; ship report includes it.

---

### Risk 6: Backward compatibility of existing configs (MEDIUM)

**Problem**: Existing scalar `skills:` entries, `inherit`, and the user's live global config must keep resolving identically; `KNOWN_MODELS` gains `fable` without regressing validation or hints.

**Mitigation**: Task 1 AC: copy of current live global config into scratch resolves identically pre/post; `roles:` is additive-only (absent section = no behavior change); `sorted()` makes hint assertions stable.

**Verification**: scratch run diffing `show` output pre/post for untouched skills.

---

### Risk 7: CLI invocation form wrong in skill bodies (MEDIUM)

**Problem**: During `/build` the cwd is a worktree of an arbitrary project — `bin/build-config` doesn't exist there; only the PATH-installed `build-config` resolves. A subagent copying the repo-relative form used elsewhere in these docs writes a rule that always falls back.

**Mitigation**: Rule text specifies bare `build-config` explicitly; task 3 AC greps that no `bin/build-config` form appears in the dispatch rules.

**Verification**: grep in the four command files.

---

### Risk 8: Documentation drift (LOW)

**Problem**: AGENTS.md `[Config]`, `internals.md#config`, and the example file restate schema; partial updates contradict. `commands/LEARNINGS.md` already documents the inline-ignore gotcha — must be referenced, not duplicated.

**Mitigation**: One canonical precedence chain in internals.md; AGENTS.md summary points to it; task 4 AC checks for a single chain and the no-duplication rule.

**Verification**: grep shows one chain; example parses via scratch `role` run.

---

## Summary

Total risks identified: 8
Categories: environment/config, dispatch semantics, context gaps, integration, backward compat, documentation debt
CRITICAL risks (must address before proceeding): **none** — the two review-flagged near-CRITICALs (sync-path asymmetry, inherit-at-dispatch) were eliminated by cutting fork and pinning omit-param semantics respectively.

Gate result: PROCEED.
