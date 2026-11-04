---
title: Multi-Harness Build OS
slug: multi-harness-build-os
status: in-progress
created: 2026-11-01
has_pre_mortem: true
has_review: true
has_prd: true
---

# Multi-Harness Build OS

> Revised after the GPT-6.1 Sol review: incorporated merge-boundary handling, conservative legacy ownership, failed-activation verification, and native model-precedence checks. The full `/ship` pre-mortem and subsequent independent plan-plus-pre-mortem review passed; PRD artifacts are prepared for isolated execution.

## Build verification checkpoint — 2026-11-04

All eight PRD tasks are independently accepted within the recorded runtime/surface limits. The plan remains `in-progress`: root Phase4.2, wrap, finalization and explicit merge consent are still required. No live activation is authorized; the personal PII-hook alias cutover remains on HOLD. Historical execution-order/prerequisite notes below retain their dates.

## Problem

Build OS contains a useful development process, but its installation and execution contracts assume Claude Code. Commands reference `~/.claude/build`, dispatch through Claude's Agent tool, select Claude model aliases, enter native Claude worktrees, and depend on Claude hook payloads. Project setup primarily writes `CLAUDE.md`. Loading Codex or Pi into a project therefore does not reliably activate the same process, context, or safeguards.

Copying the Markdown into three harness directories would create three versions of the process while leaving the execution differences unresolved. The refactor must preserve the existing Claude workflow and make its actual boundaries explicit before adding adapters.

## Goal

Launch Claude Code, Codex, or Pi directly in an opted-in project and use the same Build OS planning, approval, build, review, memory, and shipping process through that harness's supported entrypoints. Maintain one authoritative workflow and one set of project artifacts, with thin adapters for runtime behavior and documented, tested capability differences. A project can move between harnesses at a saved workflow boundary without migrating its plans or memory.

## Approach

Use the shared core plus thin adapters direction already discussed. Keep this a local development framework: no controller is required when working directly in a project. Implement the common foundation and preserve Claude first, prove Codex next, and add Pi against the same contract. Each adapter must pass its own checks before being advertised as supported.

### Shared core and adapter boundary

Keep `commands/` as the authoritative workflow source and `build/` as the authoritative roles, standards, context, and policy source. Remove runtime-specific execution instructions from these bodies and place them under `adapters/{claude,codex,pi}/`. Do not maintain three copies of a workflow or introduce a general agent orchestration SDK.

| Shared Build OS contract | Adapter responsibility |
| --- | --- |
| Workflow meaning, artifact paths, lifecycle, human approval | Discover and invoke workflows through native commands or skills; distinguish user invocation from agent dispatch where supported |
| Four-layer context composition and project-local personas | Load core, standards, role, and relevant expertise into the actual worker session |
| Developer/reviewer/orchestrator responsibilities and handoff | Dispatch a separate agent/session, pass its workspace and context, collect completion or failure |
| Skill and role model precedence | Validate native model identifiers and apply supported runtime overrides |
| Isolated source editing and correct Git base | Enter or create a worktree and ensure subsequent tools and workers use it |
| Policy decisions and workflow checkpoints | Decode native events, invoke shared checks, and translate results into native hook/extension behavior |

Use a small capability description per adapter, consumed by diagnostics and workflow preflight. Record workflow discovery, independent role execution, model override support, workspace handling, user invocation controls, and tool interception separately. Distinguish verified enforcement, procedural guidance, and unavailable behavior. A capability on one Codex surface or Pi mode is not evidence that it works on every surface or mode.

Extend the existing `build-config` utility for path/config resolution, generation, and diagnostics where appropriate. Add executable helpers only for concrete operations that cannot be expressed reliably by loading instructions or using native runtime facilities. An adapter can consist primarily of instructions and generated entrypoints; it need not be a service.

### Contracts that stay intact

- `/plan` explores first and writes only `plans/{slug}/plan.md`; approval remains a separate user decision. Preserve the current lifecycle and terminal-state protection from `commands/plan.md`.
- Preserve `/ship`, `/ship lite`, standalone `/build`, and their existing distinctions. Pre-mortem, review, PRD, task execution, wrap, and finalization keep their current ordering and requirements.
- Preserve independent review, the developer/reviewer iteration loop, quality gates, decision-ledger capture and drain, working memory, and build logs. Keep any existing explicitly documented fallback scoped to its original workflow; do not turn it into a general self-review exception.
- Source edits use an isolated workspace. Worktrees start from the intended current HEAD, including committed planning artifacts. Planning and memory exceptions remain explicit; resolve existing disagreement about `.build/*` when extracting the policy rather than silently broadening access.
- Keep `plans/`, `memory/`, `LEARNINGS.md`, `.build/expertise/`, `.build/agents/`, and existing project quality gates. Shared project context must remain concise and load detailed material on demand.
- Preserve sequential delegation preferences and human control over approval and merge. Build OS approval is distinct from a harness's tool-permission settings; installation must not weaken those settings.

Preserve the existing pre-merge finalization ordering: a feature branch may already contain a `shipped` stamp while its merge awaits user approval. That stamp alone is not evidence of mainline completion. If merge is declined or fails, retain the finalized branch and artifacts, report merge pending, and record the workspace/base/finalized commit in the build log. Task 1 must define a merge-resume path that checks actual mainline merge evidence, resumes the remaining wrap/merge checks without rebuilding or resetting terminal status, and preserves the user merge gate. A genuinely merged plan remains terminal; this is a clarification of the existing finalization boundary, not a new lifecycle vocabulary.

### Paths, installation, and project context

Introduce a harness-neutral installed core at `BUILD_OS_HOME`, defaulting to `~/.local/share/build-os`, and a global configuration/preferences home at `~/.config/build-os` with a test override. Keep project configuration at `.build/config.yaml`. Installation uses an explicit source root and selected harness targets; normal project sessions resolve the installed core, not a hardcoded checkout path.

Stage and validate generated output before activation. Install a coherent snapshot of core and adapter files so editing the Build OS checkout does not immediately alter running projects through live support-file symlinks. Keep writable personal preferences and model configuration outside the replaceable snapshot. Development checks use scratch homes; activating the user's installation remains a separate post-merge operation.

Exercise validation failure and interrupted/failed activation through the production installer, including failures between updating the snapshot, native entrypoints, compatibility paths, and settings. Recovery must leave or restore the previous installation usable, with ownership and rollback records matching the active files. Specify the recovery mechanism in the PRD; a passing test of copied settings-merge logic is insufficient.

Retain the existing Claude entrypoints and legacy `~/.claude/build` compatibility path during migration. Migrate existing global config and collaboration memory without copying them into competing authoritative stores. When both old and new user configurations exist and differ, report the conflict and leave them untouched until resolved. Preserve old CLI behavior for callers that omit a harness selector; that compatibility path means Claude, not automatic model-name guessing.

Use root `AGENTS.md` for shared project instructions and a thin `CLAUDE.md` bridge for Claude-specific bootstrap. Preserve existing project-authored instructions through an explicit migration diff or managed sections; never overwrite a custom `AGENTS.md`, `CLAUDE.md`, memory index, or quality-gate block. Update scaffold, retrofit, cleanup, and expertise pointers together. Build OS's own repository should use the same bootstrap pattern.

Generate only owned native entrypoints. Track the canonical source version and last generated digest so sync distinguishes a normal source update from a user edit. Read bodies from canonical source; do not preserve stale installed bodies. Back up conflicts and report them without overwriting unrelated files. Repeated install/sync should produce no changes, and removal/rollback should affect only artifacts Build OS owns.

For first migration, a matching filename is not ownership evidence. Adopt a legacy file only when a trusted recorded source/output baseline establishes that it was generated and remains unmodified; otherwise leave it untouched and report a conflict for explicit resolution. Cover stale generated bodies, personalized edits, and unrelated same-name commands without prior digests. Never invent a provenance baseline by hashing an unknown existing file and silently taking ownership.

### Harness entrypoints and execution

**Claude Code:** Preserve the familiar slash commands and current role-dispatch behavior through the Claude adapter. Translate existing hooks around shared policy checks while preserving their documented failure behavior. Existing `model:` frontmatter is not proof that an inline workflow changed models; report selection at the actual execution boundary. Native worktree tools may remain the preferred Claude path.

**Codex:** Generate Build OS skills in the documented `.agents/skills` discovery locations and load shared project guidance through `AGENTS.md`. Use namespaced skill names where native commands such as plan/review would collide. Map roles to the supported subagent mechanism, retaining dynamic context composition and project-local personas. Verify the actual supported CLI/App surface before selecting hooks or plugin packaging. Codex instruction discovery and skill discovery are documented separately: [project instructions](https://learn.chatgpt.com/docs/agent-configuration/agents-md), [skills](https://learn.chatgpt.com/docs/build-skills), and [subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents).

**Pi:** Use skills for workflow content and prompt templates or a small extension for native command entrypoints. Pi documents extension events, commands, and tool interception, but its coding-agent README deliberately leaves built-in subagents out. Prove separate worker/reviewer sessions using a narrowly scoped extension or subprocess bridge; do not build a general fleet runtime. Keep core content portable if both Pi and Codex discover `.agents/skills`: shared entries must select an adapter explicitly rather than assume which harness loaded them. References: [skills](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/skills.md), [prompt templates](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/prompt-templates.md), [extensions](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/extensions.md), and [coding-agent scope](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/README.md).

No adapter may count inline self-review as an independent reviewer. If a required execution capability is missing, stop before the dependent build step and report the supported alternative, such as an explicit handoff to a separate reviewer session. Read-only planning can remain available. Hook coverage must be reported accurately; prompt instructions and preflight checks are not a sandbox and cannot guarantee interception of arbitrary shell writes.

### Configuration and handoff

Add harness-scoped model settings without interpreting `opus`, `sonnet`, or `haiku` as Codex/Pi model identifiers. Treat existing unscoped model configuration as legacy Claude configuration. Within each harness, preserve skill precedence across project/global skill, bucket, and default values; keep role precedence separate as project role → global role → inherit. An explicit project `inherit` must stop fallback to a global override.

Keep role resolution non-blocking on malformed config, missing dependencies, or unknown models: warn and inherit; adapters omit the runtime override rather than passing a literal `inherit`. Missing independent-review or isolation capability is a separate execution problem and must not be hidden by this model fallback. Report configured selection separately from runtime-confirmed model identity when the runtime exposes it.

Resume through existing plan/PRD state, working memory, decision ledger, and build log. Add harness/role/workspace provenance to existing reports only where useful. Do not translate private transcript formats or promise to transfer an in-memory conversation. Cross-harness handoff is sequential at a saved boundary; simultaneous agents editing one checkout are outside this plan.

### Scope boundaries

In scope: portable Build OS workflows, context discovery, configuration, installation, project migration, isolated execution, role handoff, guards, validation, and documentation for Claude Code, Codex, and Pi.

Out of scope: One Construct's controller, Tars/Oracle changes, centralized memory or timeline storage, Hindsight/Paperclip evaluation, Linear automation, MQTT/pub-sub, VM workers, Pi Durable, messaging channels, and cross-project orchestration. Existing local artifacts remain the integration surface for that later work. Do not refactor or discard the currently uncommitted hook/PII work as part of this draft.

## Tasks

1. **Pin the workflow and capability contract.** Audit every command, including `/projects`, hotfix, cleanup, retrofit, and scaffold paths; inventory provider paths, tool names, model aliases, hooks, and invocation restrictions. Record tested runtime versions and surfaces. Reconcile touched stale instructions such as `dev/work/plans` paths and the suggestion that worktrees are merely recommended. Acceptance: each runtime-specific assumption has an adapter owner; lifecycle, approval, isolation, and review requirements have concrete scenarios; required versus optional capabilities are explicit. Planning baseline: local Codex CLI is `0.166.0`, Claude Code is `2.1.309`, and Pi is not installed on PATH; these are observations, not proof of compatibility.

2. **Separate the shared instructions from Claude execution details.** Update `commands/`, `build/AGENTS.md`, roles, standards, internals, and relevant templates to reference shared operations and resolved core paths. Introduce `adapters/claude/` and the adapter contract without changing workflow semantics. Keep the core context index small. Acceptance: a workflow body has one source; runtime-specific examples live in adapters or migration documentation; every role still receives all four applicable context layers; Claude output remains behaviorally equivalent before adding another runtime.

3. **Add neutral path resolution and harness-aware configuration.** Extend `bin/build-config` and config examples with explicit harness selection, neutral installation/config paths, adapter capabilities, and diagnostics. Preserve legacy Claude callers, skill/role precedence, and never-blocking role model resolution. Acceptance: scratch-config tests cover precedence, explicit inherit, malformed mapping/value shapes, missing dependencies, unsupported models, and unknown roles; diagnostics show the source of a value, active adapter, and unavailable capabilities without claiming that a model override executed.

4. **Make generation and migration safe.** Update `install.sh`, sync, `bin/new-project`, project templates, retrofit, and cleanup. Add selected-target installation, preview/dry-run, staged snapshots, provenance for generated files, preservation of user-owned sections, and a documented rollback. Add shared project `AGENTS.md` bootstrap and the Claude bridge. Acceptance: fresh install, legacy symlink install, materialized install, and existing custom project all migrate in scratch homes; source body updates propagate; user-edited targets produce conflicts; unrelated settings and memory survive; a second run is unchanged; no development validation mutates the real global installation.

5. **Complete and verify the Claude adapter.** Move native role dispatch, command metadata, worktree entry/exit, and hook transport into the adapter. Extract reusable policy decisions only where a second adapter needs them, preserving existing policy behavior unless the plan explicitly changes it. Include deliberate model choices in `/projects` in the mapping. Acceptance: existing config/hook checks pass in isolation; familiar command names still work; latest committed planning artifacts appear in the worktree; child sessions use that worktree; sync updates the full command body; no live installer or global sync runs during the build.

6. **Implement and verify the Codex adapter.** Generate discoverable skills and role wiring, preserve invocation arguments, establish user-only approval handling supported by the selected surface, and map workspace/policy behavior. Respect existing user skills, configuration, and `AGENTS.override.md`; diagnostics should identify shadowed bootstrap instructions rather than overwrite them. Acceptance: a disposable project completes the common workflow scenarios below with a genuinely separate reviewer; command-name collisions and duplicate discovery are resolved; unsupported hooks/model switches are labeled explicitly. CLI support is the first target; App support is claimed only after its own smoke check.

7. **Implement and verify the Pi adapter.** Package workflow entrypoints and the minimal extension needed for execution, approval interaction, policy events, and separate role sessions. Preserve native TUI behavior and keep session history owned by Pi. Acceptance: a pinned Pi version runs the common scenarios in a disposable project; worker failure/cancellation is surfaced; reviewer output is tied to the correct task/workspace; project trust and extension loading work without global permission changes; shared skill discovery does not load Codex-specific instructions. Until these pass, label Pi experimental and do not advertise full shipping support.

8. **Run cross-harness conformance and document activation.** Add meaningful automated checks around generation/config/policy boundaries and manual smoke instructions where real harness sessions are necessary. Update README, internals, installation instructions, command invocation mapping, supported-version/capability matrix, and project migration guide. Acceptance: each claimed supported runtime has recorded scenario results; Claude → Codex → Pi handoff preserves one plan and its memory at saved boundaries; rollback restores the previous installation; post-merge activation instructions specify exactly which targets to sync. Keep formal review, pre-mortem, PRD, and verification artifacts in this plan directory when the approved pipeline creates them.

Tasks 1–5 establish and verify the common foundation. Tasks 6 and 7 consume that foundation; complete them sequentially under current collaboration preferences. Task 8 validates the combined result. Use the existing build process's independent review and quality gates throughout implementation. Builder-authorized exception (2026-11-02): Tasks 1–4 and Task 5 source review are complete; continue Tasks 6–8 implementation while Claude native verification waits for the reported 09:00 Chicago allowance reset. Retry that verification after the reset at a safe sequential boundary. Task 8 cannot be accepted and the build cannot be finalized until all required native verification, including Claude, passes.

The following review refinements are required acceptance criteria for the referenced tasks and must carry into the PRD:

- **Tasks 1 and 8:** define and exercise declined/failed merge after branch finalization, followed by resume from another harness. Mainline merge evidence determines completion; a branch-local stamp must not block the documented merge-resume path or cause completed work to rerun.
- **Task 4:** migrate legacy files without provenance conservatively; preserve an unrelated same-name command and report ambiguous files as conflicts. Inject staged validation and activation failures through the actual installer, then verify that the previous installation is usable and ownership/rollback records are consistent.
- **Task 6:** exercise a conflict between Build OS model selection and a native custom-agent model setting. Verify effective precedence in a real dispatch and report the observed result; resolver output alone is not proof of the executed model.

## Verification Scenarios

- **Lifecycle and user intent:** planning stops at draft; an agent-generated suggestion does not count as user approval; explicit approval advances the plan; starting/resuming does not regress state; failed checks prevent successful completion; genuinely merged/terminal plans are protected. Reconcile final artifacts before merge, distinguish the feature branch's finalization stamp from mainline shipping evidence, and test declined/failed merge followed by cross-harness merge-resume without rebuilding or bypassing user approval.
- **Isolation and context:** start from a dirty main checkout without stashing or switching it; carry committed plan artifacts into the new workspace; verify actual tool and child-session working directories; supply standards, project expertise, quality gates, and working memory to developer and reviewer; preserve unrelated work.
- **Independent review:** a second execution context reviews the relevant diff; unavailable dispatch, worker crash, cancellation, or missing output is reported as incomplete; the parent cannot fabricate a passed review. Exercise the manual handoff path where supported.
- **Install and sync:** use temporary home/config roots; cover symlinks, materialized outputs, canonical body updates, modified generated files, custom bootstrap files, duplicate skill discovery, paths containing spaces, repeat installation, dry-run, and rollback. Include first migration without provenance and unrelated same-name files. Inject failed validation and interrupted/failed activation through the actual installation entrypoint; verify recovery preserves the previous installation's usability and consistent ownership records. Assert no writes outside the test roots.
- **Models and policy:** verify selected model parameters at dispatch, not just generated metadata; test conflicting native custom-agent model settings and report effective precedence; assert inherit omits the override; run native event fixtures through shared checks and adapter output handling; distinguish fail-open legacy behavior from an enforced denial. Test only the interception surfaces actually claimed.
- **Cross-harness continuity:** save a plan in one harness, approve through a user action, build in another, and review/resume in a third using the same artifacts. No runtime transcript import or concurrent editing is required.

## Risks

- **An abstraction larger than the framework:** keep the canonical Markdown and existing helpers; introduce executable interfaces only for verified consumers. Do not add a daemon, universal event bus, or generic SDK.
- **Unequal runtime capabilities:** gate execution on the capabilities a workflow needs and document limited modes. Avoid claims of equivalent enforcement or model selection based on similarly named features.
- **Breaking the established Claude installation:** preserve command names and legacy config behavior, test both installed layouts, use owned-file manifests and backups, and activate only after merge. Snapshot installation changes the current live-symlink development behavior and must be documented.
- **Duplicated context or conflicting discovery:** share one project context source, keep native bootstraps thin, namespace skills where needed, and detect shadowing/duplicate discovery. Do not put harness-specific bodies in a shared discovery directory.
- **Unsafe migration of personalized projects:** scaffold creates missing structure; migration proposes changes to existing content. Never use today's overwriting scaffold as an unattended migration mechanism.
- **Guardrail overstatement:** hooks and prompt rules have different coverage. Record the actual policy and failure semantics, including current isolation allowlist drift, and avoid presenting Build OS as a security boundary.
- **Runtime API drift and uninstalled Pi:** pin the versions used for implementation checks and revalidate official interfaces before coding each adapter. Pi support remains unverified until a real runtime test succeeds.
- **Scope collision with existing work:** preserve the current uncommitted changes and the separate memory-budget plan; review the final merged hook state before extracting adapters so this work does not erase or misrepresent another change.

On approval → /approve → /ship multi-harness-build-os
