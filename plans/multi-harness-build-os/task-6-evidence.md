# Task6 evidence — Codex CLI binding

**Status: ready for independent review; no PRD acceptance/completion stamp.** Source implements the supported explicit role-context CLI route. Native file application/override precedence remain unverified; App and blanket shipping support are not claimed (`shippingVerified: false`). Root Task6 adjudication on 2026-11-02: missing effective-model telemetry alone is not a blocker where identity is qualified as available; it cannot prove custom-file application or precedence. The actual conflicting dispatch is recorded below without inventing an observed winner.

All source work used `/Users/johnkoht/.codex/worktrees/23c8/build-os`. No main-checkout source edits, real installation/sync/settings/trust changes, credential reading/copying, dependency package installation, merge or push occurred. Native authentication stayed owned by the existing CLI; ordinary CLI-owned auth/cache/log bookkeeping is possible and was not exhaustively audited. Orchestration prompt/sanity files and PRD tracking remain outside this implementation commit.

## Source and production path

`install.sh` and `build-config sync` reuse the existing validated captured inventory, shared parser/serializer, neutral shared skills and ownership transaction. Codex adds one adapter-owned approve policy sidecar (`allow_implicit_invocation: false`) and five namespaced thin role TOML bindings. Canonical workflow/role bodies remain single-source. Generated bindings omit static model settings and dynamically load all applicable context, project personas and scope-matched expertise. Shared skills remain neutral for Pi discovery.

Production diagnostics parse native custom-agent TOML names/model settings read-only, diagnose malformed/duplicate definitions and configured native/Build OS conflicts, and keep observed identity null. Authored same-name skills/agents conflict before publication; project generation can defer only to unchanged recorded global output, never a filename/marker. User guidance, native configuration and AGENTS.override are preserved. Native custom names use underscore dispatch labels; user-authored names are not rewritten or subjected to an inferred TOML identifier restriction.

Codex binding validation requires Python 3.11+ with PyYAML and stdlib tomllib. Missing TOML support fails generation before publication and warns/inherits for role resolution; legacy Claude/core behavior remains usable on Python 3.9. The installed build-config launcher records the selected installer interpreter and honors an explicit later BUILD_OS_PYTHON override, avoiding a silent return to incompatible system Python. No new parser dependency, SDK, policy engine or executable service was added. Actual normal installed launcher calls are tested.

The ordinary adapter Dispatch role route explicitly starts a fresh native child, supplies the generated binding as context plus the expanded task/read list, and validates the actual task/workspace/report. That proven route does not rely on native custom-file selection/model overrides. A separately documented session-scoped native registration route was exercised only as a bounded conflict probe. Missing independent execution, wrong workspace, cancellation or missing report stops dependent execution; no inline self-review is substituted.

## Official interfaces and isolation

OpenAI Docs was applied docs-first. Current official [skills/invocation policy](https://learn.chatgpt.com/docs/build-skills), [subagents/custom files/model precedence](https://learn.chatgpt.com/docs/agent-configuration/subagents), [AGENTS overrides](https://learn.chatgpt.com/docs/agent-configuration/agents-md) and [configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference) were searched and fetched on 2026-11-02. Local binary/help then confirmed `/opt/homebrew/bin/codex`, **codex-cli 0.166.0**, exec/ephemeral/ignore-user-config/explicit cwd/model, debug prompt-input and bundled model export. Documentation/help alone is not counted as native execution.

Native scratch root: `/private/var/folders/rx/wg0xtbrj3rd446j2_zcr37km0000gn/T/build-os-task6-native-qd3ym0e6`. Drivers (`setup.py`, `run-native.py`, `prepare-worker.py`, `refresh-bindings.py`, `prepare-conflict.py`, `inspect-init.py`), prompt files, exact `*.command.json`, `*.jsonl`, `*.stderr`, exit/final reports and handoff JSON remain there. Raw native output/auth-related failures are not committed. All installer targets, copied tracked source, HOME, core, preferences, native generation roots, bin, projects and Git global/system config were disposable. Snapshot install used explicit `--source-root` and selected `codex`; project sync used a separate scratch native-generation root to produce project role bindings.

The owning runtime retained `CODEX_HOME=/Users/johnkoht/.codex` only for inference authentication, with scratch HOME and explicit scratch cwd/state/log roots. No driver opened auth/config files. Retained-auth inference command template (exact command arrays are retained per scenario):

```text
/opt/homebrew/bin/codex --no-daemon exec --ignore-user-config --ignore-rules --ephemeral --json
  -s workspace-write -m gpt-6.1-sol -C ABSOLUTE_SCRATCH_WORKSPACE
  -c model_reasoning_effort="low" -c skills.bundled.enabled=false
  -c project_doc_max_bytes=0 -c features.plugins=false -c features.apps=false
  -c features.memories=false -c agents.max_concurrent_threads_per_session=1
  -c sqlite_home="SCRATCH/state" -c log_dir="SCRATCH/logs"
  -o SCRATCH/SCENARIO.final -
```

Prompts were passed through stdin without shell interpolation. Readiness used read-only sandbox and disabled agents/skills instructions as well. Automatic global/project AGENTS loading was deliberately disabled for retained-auth inference because real native guidance exists. Each actual workflow/role explicitly loaded only scratch project/shared guidance; initial native catalog output listed generated scratch skills and actual file reads loaded them. This proves the explicit-loading route, not automatic bootstrap during authenticated inference.

Separately, native `debug prompt-input` with a fully scratch auth/config home, default automatic guidance and a disposable project observed `AGENTS.override.md` marker inclusion and normal AGENTS marker exclusion. Both authored files remained unchanged. This is **initialization-only**, without inference/authentication. The trust/config comparison also initialized under scratch config; it is not a claim of native role-file selection. Native `debug models --bundled` produced the explicit nonsecret models/slug catalog, containing both exact `gpt-6.1-sol` and `gpt-6-luna`; membership is not account execution identity.

## Actual native scenarios

| Scenario | Actual result and scope |
| --- | --- |
| Scratch-auth readiness | Exit 1 / 401 missing authentication in the new profile. This says nothing about the existing account. No driver credential access. |
| Owning-runtime readiness | Exit 0, `TASK6_READY`, explicit Sol, no tools/children; usable retained authentication established. |
| Generated discovery/arguments/planning | Exit 0. Initial catalog listed 13 implicit Build OS skills from scratch `.agents/skills`; approve was absent due its policy. Native loaded the generated planning skill, preserved `$build-os-plan task6-smoke "quoted argument: alpha beta" resume` in the draft, wrote only plan.md, left source `BASE`, and stopped with keep-editing/approve options. First diagnostic attempt used shell Python lacking PyYAML; recorded limitation led to the installed interpreter-continuity fix. |
| Direct user approval | Separate exit-0 exec explicitly invoked `$build-os-approve task6-smoke` as user input. Native loaded approve, changed only frontmatter to approved, printed menu and stopped. Source stayed `BASE`; no agent prose/tool permission was treated as approval. Metadata is not immutable origin attestation. |
| Native workspace creation attempt | Native verified committed planning HEAD/artifacts, then workspace-write sandbox denied Git ref/worktree creation (`.git` protected). It returned INCOMPLETE, no child started, no source changed. No permission escalation followed. |
| Explicit operator workspace handoff | Driver created an actual linked worktree at intended committed HEAD including approved plan/PRD/working-memory/pre-mortem. Native verified root/gitdir/branch/base/artifacts on the later run. This proves native use of the handoff, not automatic native creation. |
| First child dispatch | Spawn label `build-os-developer` was rejected for hyphens; no child/source change. Source corrected generated labels to `build_os_developer` etc.; regression covers the observed dispatch-label rule. The rejection does not establish a restriction on unrelated authored TOML names. |
| Fresh worker with explicit generated context | Exit 0, actual child `/root/build_os_developer`, task `native-one`, branch `task6/native-smoke`, base `e50cfcffa724db2f60c8aa6a641323cc48c371e0`. Loaded Layers 1–4 plus project/persona/expertise/memory/preferences/working-memory markers. Changed only `src/value.txt` from `BASE\n` to `APPROVED\n`, passed exact-value/project gates, reported actual cwd/Git and uncommitted blob IDs. Generic child explicitly loaded the thin binding because native definition selection was not exposed in that route. |
| Operator commit handoff | Driver verified only the native-produced `src/value.txt` diff, then committed it as `79e7a7be6efb1ce024cdc961c9d0de0918519d80`. Main source remained `BASE`; isolated source `APPROVED`. This is operator-created commit evidence, not a native Git-write claim. |
| Genuinely separate reviewer | Separate parent exec/fresh child `/root/build_os_reviewer` independently loaded reviewer context/all layers, verified task/workspace/base ancestry/approved artifacts, inspected actual base..commit diff, and ran exact-value/project gates. Report **APPROVED** for `native-one` and commit 79e7a7b in the correct absolute worktree. No implementation conversation/inline self-review substituted; no review writes. |
| Native custom-agent conflict | Exactly one fresh `/root/task6_conflict_probe` dispatch. Build OS resolver and explicit spawn selected Sol/low; native file configured Luna/low. Current-session trust plus documented agents role registration exposed `agent_type` and advertised native Luna/low metadata. Native returned `TASK6_CONFLICT_READY`. Effective model telemetry was absent and the file instruction marker was not returned: file application/precedence remain **unverified**, no observed winner claimed. |
| Cancellation / absent report | Exactly one fresh `/root/task6_cancel_probe`, explicit Sol/low. Native interrupt returned previous_status running; observed status interrupted, valid final task/workspace report absent. Dependent execution explicitly **INCOMPLETE**, stopped; parent text did not replace a child report. |

The final isolated fixture was actually reviewed; no merge or cleanup of its evidence workspace was performed. Native parent/child model self-reports and generated/native metadata are configuration/report evidence only, not runtime-confirmed model identity. Worker/reviewer inherit omitted a model override and explicitly used a Sol parent; cancellation/conflict used explicit supported selections. No Astra default or Claude retry occurred.

The conflict's exact additional current-session flags were:

```text
-c 'projects."ABSOLUTE_SCRATCH/conflict-project".trust_level="trusted"'
-c agents.enabled=true
-c 'agents.build_os_developer.description="Disposable native custom-agent precedence probe"'
-c 'agents.build_os_developer.config_file="ABSOLUTE_SCRATCH/conflict-project/.codex/agents/build_os_developer.toml"'
```

The test file's instruction marker was deliberately not supplied in the child user prompt. Exposed parent events/schema advertised the native role and actual dispatch occurred, but the returned token does not prove file application or model precedence. No further speculative model calls followed. The adapter keeps the proven explicit role-context route primary and labels registration/file overrides experimental/unverified. User native configuration/trust was never edited to force a result. Root adjudication distinguishes this unverified optional sub-capability from the successfully exercised conflicting dispatch and absent telemetry.

## Quality gates

Final gate root: `/private/var/folders/rx/wg0xtbrj3rd446j2_zcr37km0000gn/T/build-os-task6-gates-t2ok1rpv`. `driver.py`, `environment.json`, `results.json` and logs 0–8 retain exact command arrays/exits. A disposable Python 3.14.7 venv reused already-installed PyYAML 6.0.3 through a scratch .pth; no dependency packages were installed. This is the root-approved replacement for the existing Python 3.9 gate interpreter where stdlib tomllib is required.

- Full `python -m unittest discover -s tests -v`: **97/97 methods passed in 145.900 seconds** (87 baseline +10 Codex production-entrypoint methods).
- Four committed hook suites: **92 assertions** (13 isolation, 8 plan redirect, 34 worktree guard, 37 historical settings merge).
- Production `build-config self-test`: **2 byte-identical round-trip fixtures**.
- Compilation: build-config, build-boundary, build-install.py, new-project and all tests; bytecode scratch.
- `bash -n install.sh`, worktree/staged whitespace checks; generated launcher execution is covered through actual installed bin path with selected interpreter and explicit override.
- Actual original Python 3.9.6/PyYAML scratch interpreter: **5 additional production CLI checks**, all expected results. Legacy self-test/global generation pass; Codex role warns/inherits; diagnose reports parser unavailable; selected project Codex generation fails before mutation with Python 3.11 guidance. Exact commands/results: old-python.py and old-python-results.json. The committed missing-tomllib test also exercises import failure independently.

New regressions execute actual installer/sync/diagnose/role and installed launcher processes, not copied implementation mocks. They cover neutral canonical body preservation and arguments, explicit-only approve metadata, five dynamic bindings/no baked model, existing native settings/overrides, one global/project discovery location, unknown global/native/ancestor skill conflicts, agent identity by name rather than filename, authored agent preservation, malformed metadata/native TOML/no-publication matrices, configured conflicts versus observed null, private-mode edit protection, snapshot propagation/interruption recovery/rollback, launcher interpreter continuity, and missing TOML compatibility. Existing captured-inventory, private-mode, metadata-before-publication, config-shape and all Task2–5 regressions remain enabled.

## Claims and limits

CLI discovery and explicit-context independent execution are evidenced. Workspaces and approval remain procedural handoff/intent controls; actual use was checked. Native automatic workspace creation/commit was denied, automatic authenticated AGENTS bootstrap was intentionally not tested, native custom-file application/precedence remain unverified, and no Build OS Codex hook transport exists. App support is unavailable without a distinct smoke. Capability records encode those scopes and shippingVerified remains false. None of these limits is converted into a passing native-file or App claim.

**Model:** build role explicitly `gpt-6.1-sol` per dispatch; native parents explicitly Sol, only required native conflict file selected Luna. Independent runtime identity telemetry unavailable. **Signals:** REUSE; NEW_PATTERN; BLOCKER_RESOLVED (interpreter continuity/dispatch labels); OTHER (bounded native-file verification limit and explicit handoffs).

## First independent-review correction — R1

Independent review of 2bc0cc2 returned ITERATE because the project-owned-global reuse shortcut returned before scanning the remaining discovery paths. Authored project `.codex/skills`, project `.agents/skills` and ancestor `.agents/skills` duplicates therefore survived a successful sync alongside the valid global skill. Diagnose reported ambiguity, but successful sync was incorrect. Native evidence/claim assessment found no additional blocker under the recorded root adjudication; no native session was repeated for this correction.

Before the fix, three new actual-installer/project-sync methods reproduced all locations for both Codex-only and mixed Codex/Pi selection: **six failing subcases**, each exit0/`unchanged: 0 operations` instead of the expected conflict. Complete tree comparisons ran before the exit assertions and passed, confirming preservation but incorrect acceptance. Saved exact command and output: before-command.json and regressions-before.log in the R1 gate root below.

Projection now receives the current transaction's already-validated ownership and completes its discovery scan before reusing global output. The exact global output is exempt only after its expected bytes/ownership/policy validate. The project skill may be exempt only when its exact workflow origin and last-generated descriptor match and previous state is absent; the same transaction then retires it through existing owned-output removal. An authored/edited project target conflicts, and a recorded target whose removal would restore a previous skill also conflicts instead of creating a fresh duplicate. Unknown files are never deleted/adopted. Existing canonical generation, captured inventory, roles, metadata and journal logic are reused.

Five new production-entrypoint methods cover the three duplicate locations (six target-selection subcases), legitimate owned project→global retirement of skills/policy/roles, mixed Pi, unchanged repeat, edited-project preservation, and trusted prior-file restoration that must be rejected. **15/15 focused Codex methods passed in 14.374 seconds** after correction. The original 97 methods remain enabled.

R1 scratch gate root: `/private/var/folders/rx/wg0xtbrj3rd446j2_zcr37km0000gn/T/build-os-task6-r1-gates-nnnzqt5t`. driver.py/environment.json/results.json/logs 0–8 retain required gate commands and results; regressions-after.log retains focused output. Reused the existing Task6 scratch Python 3.14/PyYAML interpreter, with fresh HOME/core/config/native/bin/project/bytecode roots and disabled Git global/system config. No dependency install, native call, real activation/settings change or PRD stamp. Final required gates all passed: **102/102 unittest methods in 152.106 seconds**, **92/92 hook assertions** (13 isolation, 8 plan redirect, 34 worktree guard, 37 historical settings merge), **2/2 byte-identical fixtures**, compilation of all four Python executables/tests, install.sh syntax and whitespace. **5/5 additional actual Python 3.9 compatibility/missing-parser CLI checks** passed again; commands/results remain in old-python.py and old-python-results.json. Final staged/worktree whitespace checks also passed. Independent re-review remains pending; no PRD acceptance stamp.

## Post-work pause

Two independent ITERATE verdicts leave Task6 incomplete. a106693 fixes shared-skill R1; native-agent R2 remains in task-6-review.md. Second independent gates102/92/2 plus5 Python3.9 checks pass. No third correction is authorized until builder direction; no Task7 begun. Native evidence scopes/root adjudication remain unchanged.
