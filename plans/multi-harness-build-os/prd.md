# PRD — Multi-Harness Build OS

## Goal

One Build OS process and artifact model across Claude Code, Codex and Pi, with thin adapters, safe migration and truthful native capability evidence.

## Execution Contract

Use full `/ship` then `/build`; only isolated worktree source edits. Execute tasks sequentially with reviewer pre-work sanity checks, developer implementation, independent post-work review, and recorded tests/commits. Do not invent runtime success when credentials or native support are unavailable. Preserve existing dirty main-worktree changes. Native Claude tools/model aliases are unavailable here; use documented Codex equivalents and explicitly select gpt-6.1-sol for orchestration, development, and review per the builder's model correction. Do not inherit Astra for build work.

## Memory Synthesis

- Role resolution is a never-blocks contract: test data shapes as well as values, and omit inherited runtime overrides.
- Canonical command bodies must replace stale generated content safely; old output is not an authoritative source.
- Preserve decision-ledger capture/drain and keep lifecycle transitions at always-executed boundaries.
- Hooks fail open on ambiguous input; native enforcement claims require real evidence.
- Generated-file tests are insufficient: production call sites, actual installer failure recovery, and real runtime sessions are required.

## Tasks

### task-1: Pin workflow contracts and runtime capabilities

**Status:** complete; independent review approved after one iteration. Implementation: `50f2030`, correction: `f220ac0`.

**File:** `commands/`, `build/AGENTS.md`, `build/internals.md`, `adapters/README.md`, `adapters/*/capabilities.json`, `tests/`

Inventory every workflow and execution assumption; define minimal adapter operations, capability states, context requirements, explicit adapter selection, and the merge-pending resume boundary. Verify installed/runtime documentation before claiming native support.

**Dependencies:** none. **Pre-mortem risks:** 4, 6, 7, 8.

**Acceptance criteria:**

- An inventory maps every existing command and provider-specific path/tool/model/policy assumption to shared core or a named adapter; no workflow is dropped.
- The contract separately records discovery, independent review, model overrides, workspace behavior, user intent, and tool interception; each surface has verified/procedural/unavailable or experimental evidence, not blanket parity.
- Merge-resume distinguishes feature-branch finalization from actual mainline inclusion, retains pending branch/commit/workspace evidence, preserves explicit merge consent, and never rebuilds completed tasks or resets genuinely terminal plans.
- Concrete disposable Git scenarios cover declined/failed merge and confirmed inclusion; diagnostic behavior is bounded and actionable.
- Recon confirms no existing multi-harness implementation is being recreated; source snapshot and native runtime assumptions are recorded with references.

### task-2: Extract neutral workflow and context with Claude bindings

**Status:** complete; independent review approved after one iteration. Implementation: `925828e`, correction: `f999221`.

**File:** `commands/`, `build/AGENTS.md`, `build/agents/`, `build/standards/`, `build/internals.md`, `adapters/claude/`, `AGENTS.md`, `CLAUDE.md`, `tests/`

Keep commands/ as canonical workflows and build/ as shared roles/standards. Move executable runtime details into adapters with explicit source references. Preserve lifecycle, gates, four-layer context, quality gates, memory, working memory, decision ledger, and sequential delegation.

**Dependencies:** task-1. **Pre-mortem risks:** 4, 5, 7, 8.

**Acceptance criteria:**

- All existing workflows retain their semantics and argument handling; canonical bodies no longer assume Claude paths/tool names except explicit compatibility documentation.
- Claude binding supplies native dispatch/worktree/invocation behavior without maintaining a forked workflow body; shared context stays concise and detailed roles load on demand.
- Root AGENTS bootstrap and Claude bridge preserve project instructions; developer/reviewer context includes standards, role and applicable project expertise.
- Runtime command collision and shared skill discovery strategy is explicit, and unavailable capabilities halt dependent steps rather than fake approval/review.
- Touched stale dev/work/plans and worktree-recommended instructions are reconciled; source lint plus fixture generation verifies bodies/reference wiring rather than just file presence.

### task-3: Add neutral configuration, paths and diagnostics

**Status:** complete; independent review approved after one iteration. Implementation: `3acf180`, correction: `a1b2e25`.

**File:** `bin/build-config`, `build/config.yaml.example`, `build/internals.md`, `adapters/`, `tests/`

Extend existing utilities rather than duplicate their parsers: neutral core/config paths, explicit harness target, capability diagnostics, harness-scoped native models and legacy Claude compatibility.

**Dependencies:** task-2. **Pre-mortem risks:** 1, 4, 7, 8.

**Acceptance criteria:**

- BUILD_OS_HOME defaults to ~/.local/share/build-os; global preferences/config default to ~/.config/build-os with scratch overrides; project config stays .build/config.yaml.
- Legacy callers without a harness selector retain Claude behavior; unscoped model aliases are Claude-only and never forwarded as Codex/Pi identifiers.
- Skills retain project skill/bucket/default then global skill/bucket/default precedence; roles use project role then global role then inherit; explicit inherit stops fallback.
- Role resolution handles malformed mapping/value shapes, missing dependencies/CLI/config and unknown models without aborting: warns, resolves inherit, and dispatch omits override.
- Diagnostics report active adapter, resolution sources, shadowed/missing guidance and available capabilities truthfully; tests cover scalar/list/dict/null/bool values, conflicts, and legacy self-test regression.

### task-4: Implement staged installation and conservative project migration

**Status:** complete; independent review approved after one iteration. Implementation: `f0d487a`, correction: `d7cccae`.

**File:** `install.sh`, `bin/build-config`, `bin/new-project`, `templates/`, `commands/build-os-retrofit.md`, `commands/cleanup.md`, `tests/`

Provide selected-target preview/install/sync, immutable coherent snapshots and external writable preferences, managed native projections, first-migration provenance, rollback/recovery and non-destructive scaffold/retrofit.

**Dependencies:** task-3. **Pre-mortem risks:** 1, 2, 3, 4, 8.

**Acceptance criteria:**

- The actual installer supports dry-run and explicit targets/source root; source checkout edits do not mutate active snapshot; development tests never write real user homes.
- Canonical source body updates propagate; last-generated digest/version distinguishes managed unchanged targets from user edits; no-baseline files are never adopted by name alone.
- Legacy symlink/materialized installs migrate conservatively; differing old/new config is reported without overwrite; unrelated same-name commands, custom AGENTS/CLAUDE, memory and quality gates retain original bytes.
- Stage and validate before activation; real-entrypoint failure injection and interruption recovery prove the previous installation remains usable and ownership/rollback records match active files.
- Repeat install/sync is unchanged; dry-run writes nothing; rollback/removal only touch owned files; paths containing spaces and mixed harness selections are tested.
- New-project creates missing scaffolding without clobbering existing content; retrofit/cleanup and expertise pointers use the neutral bootstrap and paths.

### task-5: Complete Claude adapter and regression verification

**Status:** complete for the recorded Claude Code 2.1.309 CLI print scope; source `ffe6db4` and native evidence `2842eab` independently APPROVED. Fourteen actual scenarios close the prior usage-limit gap. EnterPlanMode print support, TUI/App, ExitWorktree removal and full shipping remain explicitly unverified; no blanket support claim.

**File:** `adapters/claude/`, `build/hooks/`, `bin/build-config`, `install.sh`, `tests/`, `commands/projects.md`

Map existing native command metadata, role dispatch, policies and workspace operations to the adapter. Reuse shared policy decisions only when required by another adapter. Keep Claude command UX and legacy aliases.

**Dependencies:** task-4. **Pre-mortem risks:** 2, 4, 5, 7, 8.

**Acceptance criteria:**

- All familiar Claude workflow commands remain available, with canonical body updates and configured role models applied at actual dispatch boundaries.
- Worktree tools start from current intended HEAD with committed artifacts; all tools and child roles use isolated workspace; no live sync/install occurs.
- Existing hook suites and config self-test pass in scratch environments; fail-open ambiguity behavior and deliberate directory allowlist remain documented and unchanged unless explicitly adjudicated.
- Projects deliberate mechanical worker model choices and interactive mode behavior are accounted for, with independent reviewer and approval controls preserved.
- Native smoke checks record runtime version/surface and evidence; generated metadata alone never counts as confirmed model/guard execution.

### task-6: Implement Codex CLI adapter

**Status:** complete; independent attempt3 APPROVED after the builder-authorized focused correction `a199398`. Earlier implementation `2bc0cc2` and first correction `a106693` remain recorded. Shared skill/policy/native-agent automatic retirement now shares exact origin/current/previous-state validation; native capability limits remain explicitly scoped.

**File:** `adapters/codex/`, `bin/build-config`, `install.sh`, `tests/`, `docs/`

Generate portable discoverable skills and role wiring using documented Codex interfaces. Preserve dynamic role context, native model precedence, explicit user approval and workspace/policy diagnostics. CLI is the initial support surface.

**Dependencies:** task-4; Task5 is independently complete, including the recorded native print verification. **Pre-mortem risks:** 4, 5, 8.

**Acceptance criteria:**

- Skills are discoverable in documented locations, preserve arguments, avoid native name collisions and duplicate shared discovery; existing user skills and AGENTS.override are respected.
- A real disposable CLI session loads shared instructions, plans without execution, recognizes explicit user approval and uses an isolated workspace with a genuinely separate reviewer context.
- Conflicting Build OS and native custom-agent model settings are exercised at real dispatch; record configured versus observed precedence without unsupported telemetry claims.
- Unavailable hooks/model switching/reviewer capability is explicit and dependent execution is stopped or handed off through the documented separate-reviewer path.
- App support is not claimed without a distinct smoke check; absence of runtime/credential evidence remains incomplete, not a fabricated passing result.

### task-7: Implement Pi adapter and minimal role bridge

**File:** `adapters/pi/`, `bin/build-config`, `install.sh`, `tests/`, `docs/`

Provide Pi workflow skills/templates and only the minimal extension or subprocess integration necessary for separate developer/reviewer execution, approval interaction and policy mapping. Keep native TUI/session ownership.

**Dependencies:** task-6. **Pre-mortem risks:** 4, 5, 7, 8.

**Current status (November3):** COMPLETE after independent native/hotfix acceptance at `bfcf5a7`; prior source acceptance74c019f retained. Pinned Pi1.5 selected native CLI roles/policy and TUI canonical approval are verified within recorded scopes. Task8 native handoff and evolving-context refinement are now independently accepted; no full-shipping or broad surface claim.

**Acceptance criteria:**

- Pin and record a tested Pi version; official discovery/extensions/interfaces are verified before coding; shared skills never assume Codex when loaded by Pi.
- An isolated real Pi test proves separate worker and reviewer contexts, correct task/workspace association, and normal workflow entrypoints without modifying global permissions.
- Worker crash/cancellation/missing output and unavailable capabilities produce actionable incomplete results; inline self-review cannot satisfy independent review.
- Native extension loading/project trust and policy fixtures are exercised; no general fleet runtime, daemon, message bus or durable-agent subsystem is added.
- Pi remains experimental until real workflow evidence exists; required unavailable credentials/runtime checks keep task verification incomplete rather than falsely green.

### task-8: Conformance, documentation and activation handoff

**File:** `tests/`, `README.md`, `build/internals.md`, `docs/`, `plans/multi-harness-build-os/`, `memory/`, `bin/LEARNINGS.md`, `commands/LEARNINGS.md`, `build/hooks/LEARNINGS.md`

Run combined conformance, audit production callers and final docs, record accurate support evidence, prepare rollback/post-merge activation instructions, and complete Build OS memory and holistic review.

**Dependencies:** task-5, task-7. Task5 and Task7 are independently complete; combined source/native conformance is independently accepted within recorded scopes. **Pre-mortem risks:** 1, 2, 3, 4, 5, 6, 7, 8.

**Current status (November4):** COMPLETE after independent source/native acceptance at `3966d7e5`, including the bounded evolving-context hotfix. All eight tasks pass. The plan remains in-progress for root Phase4.2, wrap, finalization and fresh merge consent; no live activation or merge is claimed.

**Acceptance criteria:**

- Automated config/generation/policy/installer tests and existing quality gates pass; fixtures cover all review refinements and run production entrypoints, not copied implementation logic.
- Claimed supported surfaces each have recorded native scenario results; saved-boundary cross-harness handoff retains one plan/memory and merge-pending resume behavior.
- README/internals/setup/command mapping/capability matrix/migration guide describe actual behavior and limits; no TODO or unverified capability is presented as finished.
- Dark-code audit identifies production callers for new executable helpers; all first-use patterns/regressions are documented and Decision Ledger has no open entries.
- Working memory, build log, task status/commit evidence and memory index agree with verified outcomes; incomplete mandatory verification prevents all-complete marking.
- Post-merge activation and rollback instructions name exact targets; live activation is not performed during the build. Preserve original unrelated dirty work and stop at concrete merge consent gate.

## Quality Gates

Run the existing build-config self-test and relevant committed hook suites under scratch HOME/config roots. Add targeted automated tests for new helpers and production installer paths. Run native disposable sessions per adapter before claiming support; treat unavailable mandatory verification as incomplete. Final gate: all task ACs, independent review, `/wrap`, then explicit merge gate.

## Builder-authorized execution order — 2026-11-02

Continue Codex, Pi, and remaining integration work while Task 5 native verification remains pending. Task 5 source has independent approval; Task 6 can build on accepted Task 4 and that reviewed source. The builder reports Claude allowance resets at 09:00 America/Chicago on November 2 (15:00 UTC); attempt retained-auth native readiness once after that time at a safe sequential boundary, then run required scenarios if available. No model/provider quota workarounds, limit changes, or premature passing status. Final conformance/completion still requires Task 5 as well as Task 7; this changes order, not acceptance criteria.

## Builder-authorized Task6 continuation — 2026-11-03

After the two-review pause, the builder approved the concrete native-agent retirement fix and all-family matrix in task-6-pause.md, another independent Sol review, and continuation with Pi/integration after acceptance. Previous attempts remain recorded and ACs unchanged. Task5 Claude native verification is already independently accepted; no repeat is needed absent a new relevant finding.
