# Review: Model Config Extension

**Type**: Plan
**Review Path**: Full
**Complexity**: Large
**Recommended Track**: full
**Reviewer model**: opus (cross-model vs Fable session)
**Date**: 2026-08-09

## Concerns

1. **Task 3 targets the wrong function — the plan does not fix the bug in its own Problem statement.** `_build_managed_content` (build-config:437) is called only from `cmd_sync_project` (lines 415, 468). The global sync path — `cmd_sync_global`, lines 336-357 — never touches it; it reads the existing target's frontmatter and calls `apply_model_to_frontmatter` (line 353) directly. The file that actually broke (`~/.claude/commands/projects.md` running on Fable) is produced by the *global* path. Worse: this repo has no `.build/` directory at all, so `cmd_sync_project` returns at line 368 on every invocation here — task 3 as written modifies a code path that does not execute for the user's real setup. **Suggestion**: introduce one shared helper (`apply_fork_to_frontmatter(fm, fork_opts)`) and call it from *both* line 353 and line 445. Restate task 3 as "fork emission in both sync paths," with a scratch-prefix AC that asserts `context: fork` appears in the **global** target file.

2. **`resolve_model` will return a dict and crash downstream.** Task 2 says "parse `{model, fork, agent}` alongside scalar shorthand" but names no function. `resolve_model` (line 198) returns `global_skills.get(name)` raw. Feed it a mapping and: `validate_model` calls `difflib.get_close_matches(dict, ...)` → `TypeError` (an unhandled traceback, not a friendly error); `apply_model_to_frontmatter` writes `model: {model: haiku, fork: true}` into frontmatter; `_print_show_line` prints a dict. **Suggestion**: pin the contract — add `_normalize_skill_entry(value) -> (model|None, fork_opts|None)` and change `resolve_model`'s signature to return `(model, fork_opts, source)`. Update all four call sites (353, 392, 395, 562). Make this an explicit AC.

3. **Cross-layer precedence for the mapping form is undefined — and the default silently reverts the fix.** `resolve_model` short-circuits at the first non-`None` layer. If global has `projects: {model: haiku, fork: true}` and a project config has scalar `projects: sonnet`, the project scalar wins *as a unit* and `fork` vanishes — the skill silently goes back to running inline on the session model. **Suggestion**: pick whole-mapping resolution (consistent with the existing chain), and add a warning when a losing layer declared `fork: true` and the winning layer does not. Document in the internals precedence chain.

4. **The fork removal path is mutate-in-place, not regenerate.** Task 3 says removal "regenerates without the fork lines" — true for the project path (rebuilt from `meta["fm"]`), false for the global path, which reads frontmatter *from the target file* (line 351). Once `context`/`agent`/`background` are written there, they persist forever unless actively deleted. Same bug class as the last plan's mid-task fix, one layer deeper. **Suggestion**: mirror `apply_model_to_frontmatter`'s delete-on-`None` pattern for all three keys; add an AC for the add→remove→re-sync cycle *on the global target*; decide provenance (strip only when all three generated keys are present together, or record a managed-keys list).

5. **`inherit` is not a legal Agent-tool `model` value — the specified fallback fails at dispatch.** The Agent tool's `model` parameter is an enum (`sonnet|opus|haiku|fable`). Passing `inherit` is an invalid-parameter error that hard-fails a subagent dispatch mid-build — the opposite of "never blocks." **Suggestion**: the rule must be "if the resolved value is `inherit`, or the CLI is unavailable, **omit** the `model` parameter entirely." State it verbatim in build.md/ship.md/hotfix.md, and have `role <name>` validate output against a dispatch allowlist before printing.

6. **Two allowlists are being conflated.** `KNOWN_MODELS` governs *config values* (includes `inherit`); role dispatch needs the *Agent-tool enum* (excludes `inherit`). **Suggestion**: `KNOWN_MODELS` (config validation) and `DISPATCHABLE_MODELS = KNOWN_MODELS - {"inherit"}` (role output validation), documented as two distinct vocabularies.

7. **Fork ships with zero configured consumers.** Tasks 2-3 are the two hardest tasks and build an entire fork mechanism, but no task names a single skill that gets `fork: true`. `/projects` is excluded by the non-goal; every other build-os skill is interactive by the plan's own argument. The manual checklist item "fork actually switches model" has nothing to run against. **Suggestion**: either name one skill that gets `fork: true` at ship time (with live-session proof), or state plainly that fork lands as unused infrastructure — or cut tasks 2-3.

8. **Task 7 writes the live user config from inside a worktree build — contradicting pre-mortem Risk 1.** `~/.claude/build/config.yaml` resolves *through the symlink into the repo*, so a developer subagent editing `build/config.yaml` in the worktree creates a gitignored file that vanishes at merge and never touches the user's live config — a silent no-op that still gets marked AC-complete. **Suggestion**: split task 7. Example file is a build task; the live config edit moves to `verification-manual.md` as a post-merge user step.

9. **`roles.product-manager` has no consumer.** Task 5 edits only build.md/ship.md/hotfix.md; the product-manager persona is used by `/plan-to-prd`. **Suggestion**: add `commands/plan-to-prd.md` to task 5, or drop `product-manager` from the schema. Document that `/projects` cleanup verifiers stay hardcoded `haiku` deliberately.

10. **Risk 6's mitigation isn't in any task.** The `Model:` report line requires editing the completion-report contract in build.md Step 4 and the `build/agents/*.md` personas. **Suggestion**: explicit sub-item of task 5 with its own AC.

11. **`difflib` over a set is nondeterministic.** `get_close_matches(value, list(KNOWN_MODELS))` — set iteration order varies under hash randomization; "did you mean" hints aren't stable. **Suggestion**: `sorted(KNOWN_MODELS)`; one-line fix in task 1.

12. **How the dispatch rule invokes the CLI is unspecified.** During `/build` the cwd is a worktree of an arbitrary project where `bin/build-config` doesn't exist; only the PATH-installed `build-config` (symlinked by install.sh) resolves. **Suggestion**: the rule must specify bare `build-config role <name>` with "command not found" mapped to the omit-the-param fallback.

## AC Validation Issues

| Task | Stated AC / claim | Problem | Fix |
|---|---|---|---|
| 3 | "`_build_managed_content` emits `context: fork`…" | Wrong function; global sync never calls it, and project sync never fires in this repo (no `.build/`) | Shared helper called from both paths; AC asserts on the global target file |
| 3 | "hand-edit compare stays correct for both generated shapes" | Global sync has **no** hand-edit protection (`_is_managed`/`_managed_file_hand_edited` are project-only) | Scope AC to project sync, or make global hand-edit protection explicit in-scope work |
| 2 | "scalar and mapping forms coexist in one file" | Doesn't cover cross-layer mixing (Concern 3) or the `resolve_model` return contract (Concern 2) | Add ACs for scalar-project-over-mapping-global and the normalized return tuple |
| 4 | "precedence (project > global > inherit)" | Silent on whether `default_model` participates | Pin: roles do **not** fall back to `default_model`; unset role → omit param |
| 7 | "+ live config update" | Live-state write during worktree build; silent no-op through the symlink | Move to `verification-manual.md` |
| 8 | "extend `self-test` fixtures for mapping-form round-trip" | `cmd_self_test` round-trips repo source markdown, not config — nothing to extend | Add a synthetic fork-frontmatter fixture or a separate config-parsing self-test — say which |
| 5 | "include the fallback-to-inherit behavior" | `inherit` invalid at the Agent tool (Concern 5) | Reword to "omit the `model` parameter" |

## Test Coverage Gaps

- No AC proves fork works end-to-end (no configured consumer — Concern 7).
- No AC exercises `role` → Agent dispatch; add: run `build-config role developer`, assert stdout ∈ dispatch allowlist, exit 0.
- Regression test for the existing global sync path (live-config copy in scratch, identical resolution pre/post) belongs on task 3, not just tasks 1-2.
- No test for `show` with a mapping-form entry (`_print_show_line` prints a raw dict).
- Malformed-mapping cases untested: `fork: "yes"`, `{fork: true}` without `model`, `{model: haiku, agent: null}`.

## Strengths

- The rejected alternative (real `.claude/agents/` definitions) is argued properly, with a revisit trigger — a real trade-off, not a hand-wave.
- Refusing to write into `~/.claude/build/agents/*.md` is the single best call in the plan (live symlink → would commit personal config; avoids a second managed-file surface and the removal-path bug class).
- Fork opt-in with a stated reason is the correct default.
- The `/projects` mode-split non-goal shows discipline.
- The pre-mortem carries the two hardest-won learnings forward correctly (scratch prefixes; post-merge rm+re-sync).

## Devil's Advocate

**If this fails, it will be because...** the plan was written against a mental model of `bin/build-config` rather than the code. Three of its eight tasks name behavior that lives in `cmd_sync_project` — a code path that cannot execute on this machine (no `.build/` dir). A developer subagent implements fork emission cleanly in the wrong function, every scratch-prefix AC passes, and the feature never writes a byte into `~/.claude/commands/` — config still not controlling what burns tokens, now with 200 more lines of CLI and a passing test suite.

**The worst outcome would be...** the failure surfacing at dispatch time in someone else's build: `role` prints `inherit`, the skill body passes `model: "inherit"` to the Agent tool, the tool rejects it, and a `/ship` run dies mid-build — with the risk register claiming this path "never blocks a build." Cost-control infrastructure that crashes builds is strictly worse than inert frontmatter. Close behind: task 7's live-config edit silently no-ops through the symlink and ships AC-complete while every subagent keeps inheriting Opus.

## Verdict

- [x] **Revise**

Two structural defects block: task 3 modifies a code path that does not execute for the actual bug (Concern 1), and the `inherit` fallback is an invalid Agent-tool parameter that will hard-fail dispatch (Concern 5) — plus fork ships with no configured consumer (Concern 7). All fixable with task-list edits, not a redesign.

## Suggested Changes (summary)

1. Retarget fork emission to both sync paths via shared `apply_fork_to_frontmatter` helper (delete-on-`None` contract).
2. Pin `resolve_model` return contract `(model, fork_opts, source)`; update all four call sites.
3. Define whole-mapping cross-layer precedence + warning when a losing layer's `fork: true` is discarded.
4. Replace inherit-fallback with omit-the-`model`-param; `role` validates against dispatch allowlist before printing.
5. Split `KNOWN_MODELS` / `DISPATCHABLE_MODELS`; `sorted()` for deterministic did-you-mean hints.
6. Name a fork consumer or declare/cut unused fork infrastructure.
7. Split task 7: example file in-build; live-config edit → verification-manual.md post-merge step.
8. Resolve `product-manager` consumer (add plan-to-prd.md to task 5, or drop the role); document `/projects` verifiers stay hardcoded haiku.
9. Land the `Model:` completion-report line as explicit task 5 work (build.md Step 4 + agent personas).
10. Specify bare `build-config` invocation (PATH-installed, not repo-relative) with command-not-found → omit param.
11. Correct pre-mortem Risk 2's premise (global sync has no hand-edit protection).
12. Add missing pre-mortem risks: mapping-form string-contract crash (HIGH), sync-path asymmetry → passing-but-inert (HIGH), inherit-at-dispatch hard failure (MEDIUM).
