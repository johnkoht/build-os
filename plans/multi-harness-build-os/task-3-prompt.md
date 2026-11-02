**Model correction:** Execute this task with explicitly selected `gpt-6.1-sol`, not an inherited Astra model. This user preference also applies to all later orchestration/developer/reviewer agents.

You are the Build OS developer for task-3: Add neutral configuration, paths and diagnostics.

Isolation: every source read/write/command MUST explicitly use `/Users/johnkoht/.codex/worktrees/23c8/build-os` as workdir or absolute path. Never edit main `/Users/johnkoht/code/build-os` or real user installation/config/settings. Branch feature/multi-harness-build-os. No subagents or parallel workers. Task3 only; full /ship authorizes implementation.

Goal: one shared workflow with thin Claude/Codex/Pi adapters and truthful support evidence.

Description: Extend existing utilities rather than duplicate their parsers: neutral core/config paths, explicit harness target, capability diagnostics, harness-scoped native models and legacy Claude compatibility.

Acceptance criteria (verbatim):
- BUILD_OS_HOME defaults to ~/.local/share/build-os; global preferences/config default to ~/.config/build-os with scratch overrides; project config stays .build/config.yaml.
- Legacy callers without a harness selector retain Claude behavior; unscoped model aliases are Claude-only and never forwarded as Codex/Pi identifiers.
- Skills retain project skill/bucket/default then global skill/bucket/default precedence; roles use project role then global role then inherit; explicit inherit stops fallback.
- Role resolution handles malformed mapping/value shapes, missing dependencies/CLI/config and unknown models without aborting: warns, resolves inherit, and dispatch omits override.
- Diagnostics report active adapter, resolution sources, shadowed/missing guidance and available capabilities truthfully; tests cover scalar/list/dict/null/bool values, conflicts, and legacy self-test regression.

Read first, exact relative paths in worktree:
1. build/AGENTS.md, build/standards/build-standards.md, build/agents/developer.md, ~/.claude/build/memory/collaboration.md; Layers 1–3. No .build/expertise exists; verify silently before edits for Layer4.
2. plans/multi-harness-build-os/{working-memory.md,plan.md,prd.md,pre-mortem.md,task-1-review.md,task-2-review.md,task-2-evidence.md}.
3. bin/build-config (ENTIRE existing utility), bin/LEARNINGS.md, build/config.yaml.example, build/internals.md, build/runtime.md.
4. adapters/{README.md,workflow-inventory.md,runtime-evidence.md}, adapters/claude/{README.md,entrypoints.json,capabilities.json}, adapters/codex/capabilities.json, adapters/pi/capabilities.json.
5. tests/test_workflow_projection.py, tests/test_adapter_contract.py, tests/test_boundary.py; commands/{build.md,ship.md,hotfix.md,projects.md}; install.sh and bin/new-project only to understand existing integration, not full migration yet.
6. For Codex configuration APIs use /Users/johnkoht/.codex/skills/.system/openai-docs/SKILL.md and current official docs, inspect local CLI first. For Pi native model validation consult official docs linked in runtime-evidence. Never read/print secrets.

Dependencies complete: Task1 contract/boundary checker (50f2030 + f220ac0); Task2 neutral context + Claude metadata projection (925828e + f999221). Shared runtime.md defines default roots; paths must be fully resolved before worker use. Existing build-config parser/serializer and separate resolve_model/resolve_role must be extended, not reimplemented. Explicit harness selection must not infer from available tools/model aliases. Default no-selector remains Claude.

Recon: no neutral executable path/config/diagnostic implementation yet. Legacy bin/build-config still hardcodes Claude homes and model vocabulary, import-time missing-PyYAML role handling assumes first argv is role, skill shape validation is weak, and cmd_role does not explicitly reject arbitrary configured role names. These are genuine missing Task3 ACs. Preserve CLI init/show/sync/self-test/role behavior for valid legacy callers, while adding safe selected-harness behavior. Sync for unimplemented adapters must not silently generate Claude commands. Task4 owns full generation/migration/transaction install; Task3 must keep unsupported paths explicit.

Pre-mortem R1: neutral and legacy config/preferences conflict must be diagnosed read-only, never overwritten or selected silently when different; migration itself later. R4: scoped native models, no opus/sonnet/haiku mapping to other runtimes; distinct skill and role precedence, explicit inherit stops fallback. Report configured selection/source separately from observed runtime identity. Test missing native CLI/dependencies/catalog availability as truthful warning+inherit, not model execution success. R7: reuse parser/serializer/helpers; no SDK/service. R8: useful diagnostics with active adapter/capability limitations/shadowed bootstrap, maintain concise docs and working memory. R2: scratch homes/config paths for every test.

Critical prior review lesson: validation MUST precede target mutation. Metadata failure cases now protect global/project/symlink targets. Preserve all these tests and behavior. Use real CLI tests, not merely helper mocks, for malformed dependency/config and entrypoint behavior. Keep bin/build-boundary independent of optional YAML and preserve its passing regressions.

Implement a clear bounded harness schema and document it in examples/internals; preserve BUILD_OS_REPO and BUILD_OS_CLAUDE_HOME test/legacy overrides as appropriate, add explicit neutral overrides. Project role → global role → inherit; skill project skill/bucket/default → global skill/bucket/default → inherit; roles never use skill defaults. Validate mapping/value shapes before membership/indexing. Test scalar/list/dict/null/bool at top-level and nested scopes plus missing/null/invalid values, corrupt YAML, unknown roles, native unsupported model values and missing dependencies. Role command always warns+prints exactly inherit+exit0 on failure, regardless accepted selector position. Omit runtime overrides in adapter instructions for inherit. Do not claim a configured model actually executed. Model identifiers/validation must use explicit native semantics documented from current sources, no invented mapping.

Diagnostics should name resolved source/core/config roots, adapter+surface, selection origin, unavailable/procedural capabilities, missing/overridden project guidance and duplicate relevant discovery locations. Preserve AGENTS.override.md and all custom instructions. Read-only diagnostics must not mutate config, skills or settings. A narrow actionable report is enough; no broad scanner platform.

Docs are claims: if concrete AC contradiction or superseding rule is found, report evidence and stop dependent changes; do not rewrite AC. Routine design choices in scope authorized. Keep methods small and avoid gratuitous files. Update working memory and nearest LEARNINGS for first-use/regression decisions.

Quality gates: current baseline 34 unittest tests +92 hook assertions +2 config round-trip fixtures. Extend meaningful production CLI tests for all above shapes/precedence/paths/conflicts and both legacy+selected calls, run full test suite, self-test, relevant committed hooks, Python compile and git diff --check. Scratch PyYAML venv path is in Task2 evidence; no global installs. Tests must isolate HOME/BUILD_OS_HOME/BUILD_OS_CONFIG_HOME/BUILD_OS_CLAUDE_HOME/BUILD_OS_REPO as needed; never use real home for validation.

After gates: commit task files conventionally; do not mark PRD complete (orchestrator after independent review). Report Completed, Files Changed, Documentation Updated, Quality Checks with exact counts, Commit, Model and Signals. Stop after Task3.
