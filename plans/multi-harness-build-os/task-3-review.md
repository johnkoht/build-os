# Review: Task 3 — Neutral configuration, paths and diagnostics

**Verdict: ITERATE**

Reviewed implementation `3acf1800c5954b3b8e7b8c4fa79161f7b61f9b01` against `7136db3`. No source changes, live installation/config changes, commits or PRD completion changes were made. Existing orchestration tracking diffs were preserved.

**Technical review:** One must-fix consistency failure below. Shape guards, native alias separation, distinct precedence chains, explicit inherit, conflict preservation and unsupported native generation otherwise behave as documented in the reviewed cases.

**AC review:** Diagnostics do not consistently describe actual role dispatch when nested configuration is malformed. This fails the accepted truthful diagnostics and malformed configuration fallback requirements.

**Quality/reuse:** Pass. Changes extend the existing parser/serializer and separate role/skill resolvers. New helpers have production callers through role/show/sync/diagnose; no SDK/service or parallel implementation was added. Task 2 metadata validation remains ahead of publication and its production failure regressions pass.

**Documentation impact:** Neutral roots, explicit selectors/scopes, native catalog inputs and diagnostics are documented. Native support remains unverified. Official [Codex catalog documentation](https://learn.chatgpt.com/docs/model-catalogs) confirms top-level models and slug identifiers; official [Pi model configuration](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/models-configuration.md) confirms providers/models/id. The implementation deliberately checks identifier membership rather than claiming a complete valid native configuration, authentication or executed model identity. Missing native execution is not a Task 3 blocker.

## Required change

### R1 — Nested malformed global mappings bypass dispatch fallback but block diagnostics

**Evidence:** `bin/build-config:326–332` validates each scope only as the precedence walk reaches it. A project value returns before the global mapping is validated. Conversely, `bin/build-config:867–890` resolves all selections inside one shared try block; a later malformed scope aborts enumeration and rewrites earlier effective selections to inherit.

Reproduced through the production CLI with an isolated HOME and all BUILD_OS roots overridden:

```yaml
# <scratch>/.claude/build/config.yaml
roles: [bad]
```

```yaml
# <scratch-project>/.build/config.yaml
default_model: inherit
roles:
  developer: sonnet
```

`role developer` exits 0, stdout is exactly `sonnet\n`, and stderr is empty. `diagnose` exits 0 but reports `selectionBlocked: true`, developer configured `sonnet` from `project.roles.developer` with effective `inherit`, and warning `global.roles must be a mapping`. Thus the report says the override is blocked while dispatch actually applies it. Removing project default_model causes diagnostics to return an empty selections mapping, losing even the role/source report.

**What to do:** Make shape validation/failure policy consistent before dispatch and diagnostics resolve selections. Under the accepted malformed-config fallback contract, validate both selected config scopes before returning an override, warn and inherit on malformed mappings, and retain useful per-role diagnostic entries/source/error information rather than aborting the entire selection enumeration. Keep explicit inherit and the separate role/skill chains intact. Do not hide the disagreement by changing documentation or narrowing the AC.

**Files to check:** `bin/build-config`, `tests/test_config_resolution.py`, `bin/LEARNINGS.md`, Task 3 evidence.

**Re-verify:** Add production CLI regression cases with valid project override plus malformed global nested roles/skills/task_models/harness scopes (scalar/list/null/bool and selected harness cases), and assert actual role stdout agrees with diagnostic effective selection. Cover both with and without a project skill default so diagnostics cannot silently lose role entries. Re-run all quality gates.

## Independent quality gates

All existing gates pass; they do not cover R1:

- 58/58 unittest methods, including the Task 2 metadata publication matrices and all 24 new Task 3 methods.
- 92/92 hook assertions: isolation 13, plan redirect 8, settings merge 37, worktree guard 34.
- 2/2 config round-trip fixtures through production self-test.
- Python compilation of both executable Python utilities and all tests.
- Commit-range `git diff --check 7136db3 3acf1800` and current worktree whitespace check.

Gate logs: `/var/folders/rx/wg0xtbrj3rd446j2_zcr37km0000gn/T/task3-review-gates-pnh_f975` (`0.log`–`7.log`). PyYAML interpreter: `/var/folders/rx/wg0xtbrj3rd446j2_zcr37km0000gn/T/build-os-task1-gates-n9_imldn/venv/bin/python`. Independent reproduction home/project: `/var/folders/rx/wg0xtbrj3rd446j2_zcr37km0000gn/T/task3-review-4qyppulp`. Gates used scratch HOME, BUILD_OS_HOME, BUILD_OS_CONFIG_HOME, BUILD_OS_CLAUDE_HOME and explicit worktree BUILD_OS_REPO; bytecode compilation output was directed to scratch.

**Model:** Explicitly configured `gpt-6.1-sol` per reviewer dispatch. No independent runtime identity telemetry is exposed; configuration is not proof of observed model identity.

**Signals:** REUSE; NEW_PATTERN; ITERATION_REQUIRED.

## Post-work attempt 2 — APPROVED

**Final verdict: APPROVED**

Independently reviewed correction `a1b2e256e75f1bf924506082e635c25755e1dd6e` atop `3acf1800`, retaining the initial ITERATE finding above as history. R1 is resolved; no remaining must-fix findings.

Both existing precedence chains now validate all selected project/global mapping scopes before a successful return. `ConfigResolutionError` preserves the candidate/source only for diagnostics; the production role command warns, prints exactly inherit and exits 0. Diagnostics catch these errors per entry, preserve all five roles and their configured/source/error/effective fields, and agree with dispatch. The correction does not suppress the malformed scope or hide the disagreement in documentation. Its helpers have production callers in the existing resolvers and diagnose path; no parallel parser or SDK was introduced.

The 80-subcase regression matrix meaningfully exercises the original failure across nested roles/skills/task_models/harness scopes, legacy Claude and selected Codex, with and without skill defaults. Existing valid precedence, explicit inherit, separate role/skill chains, legacy no-selector behavior, conflicts, selectors, native availability/catalog failures, unsupported generation and read-only diagnostic tests remain passing. Task 2's metadata validation-before-publication matrices remain intact and passing. Native execution/support claims remain appropriately unverified.

Additional independent production checks passed: 15 cases exercising the original malformed-global case with project concrete/inherit values, reversed malformed project/global layers, integer nested mappings, and malformed inactive Pi scopes that must not contaminate selected legacy Claude resolution. A separate malformed source-skill YAML case confirms skill discovery failure retains all five role entries and does not suppress an otherwise valid role selection. These checks use disposable homes/config/source roots only.

Independent gates passed:

- 60/60 unittest methods in 65.444 seconds, including the 80-case R1 matrix.
- 92/92 hook assertions: 13 isolation, 8 plan redirect, 37 settings merge, 34 worktree guard.
- 2/2 byte-identical round-trip fixtures through production self-test.
- Compilation of both Python executable utilities and all test files, with bytecode directed to scratch.
- Commit-range whitespace check `git diff --check 7136db3 a1b2e256` and current worktree whitespace check.

Gate logs: `/var/folders/rx/wg0xtbrj3rd446j2_zcr37km0000gn/T/task3-rereview-gates-pmczpniq` (`0.log`–`7.log`). Interpreter: `/var/folders/rx/wg0xtbrj3rd446j2_zcr37km0000gn/T/build-os-task1-gates-n9_imldn/venv/bin/python`. Additional scratch cases: `/var/folders/rx/wg0xtbrj3rd446j2_zcr37km0000gn/T/task3-rereview-extra-628cu2s0` and `/var/folders/rx/wg0xtbrj3rd446j2_zcr37km0000gn/T/task3-rereview-discovery-pd_zklzv`.

No source edits, live installation/config changes, commits or PRD completion changes were made by this review. Existing orchestration diffs remain preserved.

**Model:** Explicitly configured `gpt-6.1-sol` per reviewer dispatch; independent runtime identity telemetry is unavailable.

**Signals:** REUSE; BLOCKER_RESOLVED.
