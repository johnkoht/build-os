# Working Memory — multi-harness-build-os

## Discovered Patterns

- [Task 2 iteration] Native metadata must validate before any target mutation. Global sync prepares projections first and binds staged symlink contents before publication; project validation precedes deletion as well. Production CLI failure cases preserve original bytes/link type.

- [Task 2] Shared runtime operations/path defaults live in build/runtime.md; canonical workflows load it and an explicitly selected adapter. Root AGENTS preserves project rules; CLAUDE is a thin binding bridge.
- [Task 2] Claude entrypoints.json holds only native approve metadata; existing build-config global/project generation applies it with a thin adapter prefix and unchanged canonical body.

- [Task 1] Contract/inventory: adapters/README.md and workflow-inventory.md own operation boundaries and all 14 workflows; runtime manifests separate six capabilities per surface, with no native shipping verification yet.
- [Task 1] Merge boundary: ship finalization precedes merge consent; read-only bin/build-boundary captures/inspects saved evidence, preserving pending state and checking actual mainline ancestry.

- Existing build-config role chain is distinct from skill defaults; preserve it.
- Installed command bodies can be stale; canonical source plus provenance must drive sync.

## Active Gotchas

- [Task 2] Native projection is implemented, but legacy global sync still preserves installed bodies and installation still uses legacy paths until Tasks 3–4. Do not activate this intermediate checkout. Missing metadata fails generation; removing the shared approve flag without projection would weaken user-only invocation.
- [Task 2] Expand BUILD_OS_HOME/BUILD_OS_CONFIG_HOME to absolute paths before worker read lists; defaults are defined before loading runtime.md. Future scaffold migration should rename/reuse templates/project-claude.md as shared content, not duplicate it.

- [Task 1] Codex native custom-agent model can supersede spawn model; Task 6 must test actual conflict. Pi current official package namespace is @earendil-works/pi-coding-agent; verify/pin installed version in Task 7.
- [Task 1 review iteration] Finalization ancestry alone is insufficient: reconcile surviving branch/workspace drift. Only this plan's boundary/log files count as evidence; outstanding evidence stays pending, source corrections are incomplete until reviewed. Inspect staged and unstaged changes separately to avoid cancellation.
- [Task 1] Boundary metadata SHA is the finalization commit before the separate record/log commit. Mainline ancestry is local evidence; gitboss refreshes it. Never manufacture a missing legacy baseline or infer squash equivalence.

- Do not modify real global installations or stage unrelated main-checkout changes.
- Original main HEAD: 9bb1d00. Initial unrelated dirty-file hashes: /var/folders/rx/wg0xtbrj3rd446j2_zcr37km0000gn/T/build-os-ship-baseline-c1zk__je/unrelated-files.json.
- No .build expertise profiles exist. Read component LEARNINGS and shipped code instead.
- User correction: explicitly use gpt-6.1-sol for ALL build subagents (orchestrator, developers, reviewers). Do not inherit Astra for building. This is a current-run model preference, not a change to portable config fallback semantics.
- A native managed worktree is available; its returned path must be used in every implementation tool call.

## Shared Utilities Created

- [Task 2] project_claude_entrypoint() in bin/build-config reuses parser/serializer and is called by global sync and _build_managed_content; extend explicit harness selection in Task 3 without changing legacy Claude defaults.

- [Task 1] bin/build-boundary: stdlib-only capture/inspect CLI, production caller commands/ship.md. Installer Task 4 must include this bin helper in snapshots. No YAML dependency for lifecycle safety.

## Context Corrections

- Plans live under plans/, not stale dev/work/plans references.
- Full /ship already authorizes noncritical pre-mortem/PRD/build steps. Preserve actual critical-risk, structural-blocker, task-failure and final merge gates.

## Decision Ledger

- [2026-11-03] Root authorized useful Task8 implementation after independently reviewed Pi source while authenticated native evidence waits for user login refresh — docs affected: task-8-prompt.md, prd.md, prd.json, working-memory.md, build-log.md — status: folded. Final Task7/Task8 acceptance and original dependencies are unchanged; no native retry until confirmation.

- [2026-11-03] Builder authorized focused Task6 native-agent retirement correction, all-family regression matrix and another independent Sol review, then continuation with Pi/integration — docs affected: task-6-pause.md, task-7-prompt.md, prd.md, prd.json, working-memory.md, build-log.md — status: folded. Preserve prior attempts and unchanged ACs; no automatic acceptance or live activation.


- [2026-11-02] Explicit Sol applies to native Codex smoke parents too; required conflict fixtures may use supported Sol/Luna, never an inherited Astra default — docs affected: task-6-prompt.md, working-memory.md; developer informed — status: folded. Claude native test models remain separate product verification.

- [2026-11-02] Continue remaining Codex/Pi/integration work while Claude native verification waits for reported 09:00 America/Chicago reset; no verification waived — docs affected: plan.md, prd.md, prd.json, build-log.md, working-memory.md — status: folded. This supersedes earlier no-Task6/pending-user-order checkpoint directions. Task6 depends on accepted Task4 + reviewed Task5 source; final Task8 depends on Task5 and Task7. Retry native readiness no earlier than 2026-11-02T15:00:00Z.


- [2026-11-01] Use GPT-6.1 Sol for building as well as reviews; Astra is unnecessary for build subagents — docs affected: prd.md execution contract, working-memory.md, build-log.md, task-3-prompt.md — status: folded. Earlier task reports retain their historical model provenance.

- [2026-11-01] Orchestrator adjudicated the current official Claude skills reference supersedes absolute ignored-inline-frontmatter claims: documented model override lasts the current turn; next prompt resumes session. Preserve projects Explore/haiku and inline interactive parent, and distinguish docs from blocked installed-runtime observation — docs affected: commands/LEARNINGS.md, adapters/claude/README.md, adapters/runtime-evidence.md; historical CHANGELOG/memory/plan supersession pointers retained — status: folded.

## Task 3 configuration handoff

- Explicit `--harness` before/after subcommands selects neutral global config and `harnesses.<id>` scopes; absent selector remains legacy Claude. Core/config paths resolve absolutely, with BUILD_OS_REPO/BUILD_OS_CLAUDE_HOME compatibility preserved.
- Original parser/serializer and separate role/skill entrypoints remain shared. Selected key presence stops fallback, including null/invalid/inherit; roles never consume skill defaults. Unknown roles and dependency/config/native evidence failures warn and print exactly inherit.
- Native catalog validation is deliberately offline and explicit: BUILD_OS_CODEX_MODEL_CATALOG uses models/slug; BUILD_OS_PI_MODEL_CATALOG uses providers/models/id and exact provider/id selection. Selected CLI availability and catalog membership are not runtime execution evidence. Task6/7 must bind actual runtime config/provider/dispatch and verify observed precedence.
- `diagnose` is read-only JSON: absolute roots, adapter/surface/origin, active preference path, selection/source/effective overrides, missing/shadowed guidance, duplicate discovery, manifest capabilities and observedModel null. Parse failures or personal conflicts set selectionBlocked and omit effective overrides.
- Different neutral/legacy config or preference bytes block selection/init/show/sync without overwrite, including --force. Explicit native scopes never fall back to unscoped Claude aliases. Codex/Pi sync explicitly fails before any Claude target generation; Task4 owns migration/transactions and later adapter tasks own generation.
- Verification: 58 unittest methods (24 added), 92 hook assertions, 2 round-trip fixtures, compile/whitespace pass in scratch roots. Read-only fixture assertions disable Python bytecode caches and canonicalize macOS temporary paths. Independent review is pending; no PRD completion stamp.

### Task3 R1 correction

Both selected project/global mapping scopes must validate before either resolver returns an override, even when the project selects a concrete model or inherit. ConfigResolutionError preserves candidate/source only for diagnostics; role dispatch always inherits on shape errors. Diagnostics enumerate skills/roles independently, retain all five roles and explicit per-entry error/effective fields, and cannot lose role results because no project skill default exists. The 80-case production matrix failed before the fix and passes after it. Final gates: 60 tests, 92 hook assertions, 2 fixtures, compile/whitespace. Independent Sol re-review APPROVED with 16 additional production CLI cases; Task3 accepted after one iteration.

## Task4 installation handoff

- `install.sh [install|recover|rollback|remove] --source-root PATH --targets claude,codex,pi --dry-run --legacy-manifest PATH` calls concrete `bin/build-install.py`. BUILD_OS_PYTHON selects the existing PyYAML interpreter; all development targets remain scratch. BUILD_OS_BIN_HOME optionally isolates CLI links too.
- Core activation is a managed symlink to a content-addressed tracked-file snapshot beside BUILD_OS_HOME; `.build-os-snapshot.json` validates installed inputs and lets normal installed sync work without Git or the original checkout. Writable config/preferences remain external; Claude compatibility aliases reference that single store. No source support symlinks remain after a successful snapshot installation.
- Per-path schemaVersion 1 ownership records include canonical origin, source version, generated descriptor/digest and previous state. Names/markers confer no ownership. A prior recorded directory-link digest is necessary but insufficient: every generated workflow child needs its own prior output digest. Materialized unknown files conflict. Do not mint a manifest from unknown current bytes.
- Every selected output/config/native restriction/ownership conflict validates before publication. File/link writes stage and atomically replace; pending journals record exact before/after states including ownership. Caught errors reverse automatically; hard interruption can leave mixed output and requires explicit recover before reuse. Pending rollback is blocked. Recovery validates edits and unrecorded added children before reversing anything. Known link-to-directory gaps and interrupted reversals are recoverable; empty dirs and orphan snapshots may remain. No simultaneous-installer or power-loss guarantee.
- `build-config sync` shares transactions; existing snapshot installations refresh snapshots through the same installer path. Standalone sync generates entrypoints only. `recover|rollback|remove [--project] [--dry-run]` manages global/project journals. --all prevalidates both scopes, then runs separate transactions; it is not cross-scope atomic. Last changing transaction owns rollback; idempotent calls retain history.
- Task2's temporary stale-body/installer boundary and Task3's unsupported native-generation boundary are superseded for generation only: Claude bodies now come from canonical source; Codex/Pi emit a single neutral namespaced skill per workflow, require explicit harness/surface selection, and omit project duplicates when the shared global skill exists. Native runtime discovery/dispatch/models/events remain Tasks5–7 and unverified. Capability manifests remain unchanged.
- Missing-only new-project uses renamed templates/project-agents.md plus a thin Claude bridge. Existing guidance/memory/config/quality gates stay byte-identical. Cleanup/retrofit retain explicit proposal/review/approval and zero-information-loss maintenance scope; automatic bootstrap remains missing-only.
- Final gates: 80/80 unittest methods (60 prior +20 production installer/sync/scaffold methods), 92/92 hook assertions, 2 round-trip fixtures, compile/bash syntax/whitespace passed. Actual hard-interruption matrices cover every 33 fresh, 36 legacy and 3 upgrade publication boundaries, plus a link-conversion gap and pre-replace failure. Details/limitations are in task-4-evidence.md. Independent review pending; no PRD stamp and no live activation.

### Task4 first independent-review correction — R1/R2

- Review reproduced public untracked commands and dangling build aliases despite tracked-only snapshot copying. Installation/installed sync now captures the validated input inventory before projection, passes its exact workflow/metadata bytes through the existing parser, and derives compatibility child names from that same set. Tracked source propagation and snapshot-only/no-Git sync remain covered. Untracked linked legacy children conflict instead of being copied into new active output.
- Review also reproduced settings and migrated personal config/preferences mode 0600 widening to 0644. Settings preserves its prior mode; missing neutral authority copies the legacy mode; new personal files default0600. Exact descriptor modes remain part of idempotence, recover/rollback/removal and mode-edit protection. Four new actual-installer regressions failed before the fix and passed afterward.
- Provenance fixtures resolve their base paths before recording keys; default macOS /var TMPDIR no longer depends on the canonical /private/var workaround. No native-support claims or PRD status changes. Final correction gates and commit are recorded in task-4-evidence.md; independent re-review remains pending.

## Task4 independent acceptance

Task4 accepted after first correction (`f0d487a` + `d7cccae`). Independent Sol verified 84 tests, 92 hook assertions, two fixtures and three extra real CLI checks. Carry validated-inventory generation and mode preservation into all adapters. Shared skills remain generation foundations; all native capability manifests stay unverified pending Tasks5–7.

## Task5 partial implementation and native gate

- Task5 remains INCOMPLETE; no acceptance/PRD completion stamp. Native Claude 2.1.309 print readiness with disposable auth returned not logged in. Authorized retained-auth safe-mode check then reached `429 usage_limit_reached` before inference (zero tokens/cost, no child). This demonstrates an account-allowance prerequisite, not failed adapter semantics or lack of auth in the existing profile. No retries across models/providers or spending-limit changes. Raw output remains local scratch; committed evidence is sanitized.
- Actual installer audit reproduced duplicated legacy/canonical hook transport. Exact standard expected-matcher/type/path entries now consolidate to the canonical quoted path; unrelated paths/wrappers/matchers survive. Customized options on known transports conflict before publication. Three actual-entrypoint regressions cover lifecycle, mixed/preexisting canonical cases, and customized conflicts. Hook policy scripts/allowlist/fail-open behavior are unchanged.
- Native discovery/arguments, planning/approval, independent reviewer/worker, role/projects effective model, committed-HEAD workspace/child cwd and actual policy events are still unverified. No successful installer/config test substitutes for them. See task-5-evidence.md and Claude capability manifest for the gate and prerequisites.

## Task5 partial source acceptance and external native gate

`ffe6db4` independently SOURCE APPROVED, 87 tests / 92 hook assertions / 2 fixtures plus two actual-installer edge cases. Known standard Claude legacy/canonical hook transports consolidate with unrelated hooks/settings/private modes preserved; customized known transports conflict before mutation. Overall Task 5 remains in-progress/passes false because native retained-auth prerequisite returned 429 usage_limit_reached with zero usage/spawns. Safe-mode prerequisite does not prove adapter execution. No native retry/provider/limit changes and no Task 6 while root awaits user execution-order direction. Current inline frontmatter documentation ruling is folded in Decision Ledger; model execution still unobserved.

## Resume authorization — 2026-11-02

The user explicitly said to continue the rest and wait until 9am Chicago for Claude verification. Earlier checkpoint statements awaiting order direction are historical and superseded. All build subagents remain explicitly GPT-6.1 Sol. Retain sequential workers, scratch-only install tests, reviewed code gates, and honest pending native status. At resume 14:02 UTC it is 08:02 Chicago; no Claude retry before 15:00 UTC.

## Task6 Codex implementation and native handoff

- Reused captured inventory/parser/serializer/transactions for neutral skill metadata and five thin underscore-named role bindings. Approve's allow_implicit_invocation:false omitted it from the observed implicit catalog but a separate direct user invocation worked; this is not immutable origin attestation. Authored skills/agents/AGENTS overrides/config stay preserved, unknown duplicates conflict. Native TOML names/models are diagnosed separately from observed identity.
- Codex validation requires Python 3.11+ tomllib plus existing PyYAML; older Python warns/inherits for roles and stops Codex generation before writes while legacy Claude/core remains usable. Installed build-config launcher retains the chosen interpreter and accepts explicit BUILD_OS_PYTHON override. Actual 3.9 compatibility and normal installed entrypoints were checked.
- Native CLI 0.166.0 generated discovery/quoted arguments/draft-stop/direct approval passed. Retained-auth inference deliberately disabled automatic AGENTS and explicitly loaded scratch guidance; separate scratch-auth init-only AGENTS.override shadowing passed. Do not conflate those scopes. No auth files were read/copied, no real config/trust/install changed.
- Native sandbox denied worktree creation on protected Git metadata, correctly stopping without spawn/source changes. Explicit operator created exact committed-plan-base worktree; real fresh worker loaded Layers 1–4/persona/expertise and changed only fixture value, then operator committed that diff. Distinct fresh reviewer approved correct task/workspace/commit with checks; main stayed BASE. A cancelled child was interrupted with no valid report and dependent execution stopped.
- Supported ordinary dispatch is fresh native child plus explicit generated binding/context, not unverified native custom-definition application. Initial hyphenated spawn label was rejected; generated labels now use build_os_ROLE. Do not infer that unrelated authored TOML names must be rewritten.
- Explicit current-session trust plus documented agents.<name>.config_file registration exposed agent_type/native model metadata; real Sol spawn versus Luna file conflict ran. No effective-model telemetry or native-file instruction marker returned. File application/precedence remain unverified and cannot control required behavior/cost. Per root Task6 adjudication (2026-11-02), telemetry absence alone is not a blocker where the plan qualifies identity when exposed; it never proves native-file application. No further speculative model calls. No App/hook/automatic creation/blanket shipping claim; shippingVerified false. Exact scenarios/gates in task-6-evidence.md. PRD acceptance remains reviewer-owned.

### Task6 first independent-review correction — R1

- Independent review reproduced global-owned reuse bypassing the remaining discovery scan: authored project-native/shared and ancestor-shared duplicates returned successful unchanged sync. Three new actual CLI methods failed in six Codex-only/mixed Pi subcases before correction; complete-tree equality still held, isolating incorrect acceptance rather than destructive mutation.
- Complete discovery validation now precedes reuse; it receives the current validated transaction ownership. Exempt only exact unchanged validated global output and unchanged project-owned workflow output whose previous state is absent and which the same transaction will retire. Reject/preserve authored/edited duplicates and prior-state restoration that would leave another skill. Existing transaction retirement performs the removal; no unknown-file adoption/deletion.
- Five new methods also cover legitimate project→global retirement of skills/policy/roles, mixed Pi, unchanged repeat and unsafe retirement. Focused 15/15 Codex methods passed; full correction gates passed 102/102 tests (152.106 seconds), 92/92 hook assertions, 2/2 fixtures, compilation/syntax/whitespace and 5/5 actual Python 3.9 compatibility checks. Exact commands/results are in Task6 evidence. Native claims were independently assessed under root adjudication; no native call repeated. PRD acceptance remains reviewer-owned.

## Task6 two-review pause

Task6 remains unaccepted at2bc0cc2+a106693 after two ITERATE verdicts. Skill duplicate scan now precedes reuse, but native-agent reuse can retire an owned project file by restoring a prior same-name definition next to global output. Historical gate: no third correction or Task7 until builder direction; superseded by the 2026-11-03 authorization below. Context correction: structural early-return findings require auditing all analogous shared-skill/native-agent reuse and retirement paths together. The bounded matrix is task-6-pause.md. All102 tests,92 hook assertions,two fixtures,five Python3.9 checks pass; gates do not prove this missing case. Task5 native work is separately authorized after root readiness success at2026-11-02T15:01:04Z; do not repeat readiness.

## Task5 native continuation — 2026-11-02

- Root's single authorized readiness succeeded; not repeated. Fourteen bounded sequential real Claude Code 2.1.309 print scenarios ran for reported $0.12758964 (readiness excluded). Mandatory reachable smoke is supplied; acceptance remains independent-review-owned. Prior external429 checkpoint is historical, superseded here. No source defect/fix, no Task6 retirement changes or Task7 work.
- Retained-auth test isolation was demonstrated by empty-control/project init differences and scratch-only InstructionsLoaded paths, with project/local sources, scratch session settings, explicit live-guidance exclusions, disabled auto-memory, no persistence and strict empty MCP. Installer targets Claude only in scratch HOME/all roots; generated bytes copied unchanged to project commands. This verifies project discovery, not live/global-install discovery or universal automatic bootstrap.
- Native canonical plan draft-stop/quoted arguments, automatic Skill approve rejection, direct approve status-only stop, exact committed-artifact native EnterWorktree and dirty-main preservation passed. Native developer/reviewer loaded all four layers/persona/expertise/memory and proved child cwd. Configured aliases haiku/sonnet applied at Agent calls matched forwarded native model fields. Projects used Explore/haiku and cleanup remained inline awaiting choice.
- Operator committed the native developer fixture edit. Developer skipped a vague test request; fresh independent reviewer ran the explicit fixture assertion and checked exact committed diff/clean status. Preserve this distinction. Initial policy Write stopped at native preread requirement; corrected Read-then-Edit emitted actual ask and was denied in dontAsk, branch Bash deny passed, metadata/worktree/non-opt-in writes passed.
- EnterPlanMode was absent from print tools even when requested; no native event, remains unverified/procedural. No ExitWorktree removal, full ship/merge, TUI/App, inline-frontmatter runtime override or arbitrary shell-write enforcement claim. Six capability records now cite bounded native evidence; shippingVerified false. Sanitized durable results and remaining scopes: task-5-native-results.json/task-5-evidence.md. Final independent gates pending; inherited current baseline102/92/2/5compat was not redundantly rerun for evidence-only changes.

## Task5 native independent acceptance —2026-11-02

Task5 is complete for recorded Claude2.1.309 CLI print scope: sourceffe6db4 and evidence2842eab independently APPROVED. Fourteen bounded scenarios passed; reviewer re-extracted sanitized evidence and checked bytes/context/model/reviewer/workspace/capability scopes without repeating paid calls or static full suite. Earlier native429 blockage is historical and superseded. EnterPlanMode print, TUI/App, ExitWorktree/full-ship/global-discovery/inline-frontmatter behavior remain unverified. Current102/92/2/5 baseline inherited; native cost$0.12758964 excluding root readiness. Task6 was paused at this checkpoint; the 2026-11-03 builder authorization below permits the focused correction and independent re-review, then Task7 after acceptance.

## Active resume — 2026-11-03

User said “yes please continue” to the concrete Task6 correction/re-review/continue-Pi request. Implement the saved bounded matrix with Sol and independent Sol review; do not restart accepted Tasks1–5 or repeat paid native tests without a new relevant concern. Task5 verification is accepted. Continue Task7 then Task8 upon Task6 acceptance, retaining normal gates. All implementation remains in this isolated worktree; main dirty work and live installations remain untouched.

## Task6 authorized correction 2 — shared retirement guard

- Wrote the required pre-edit audit of every reuse shortcut and the common retirement consumer in task-6-evidence.md: Claude equal-model compatibility, neutral SKILL, approve sidecar, native TOML and sync tx.remove. The missed sibling branch explains why the first correction was incomplete.
- All five native names under pure/mixed targets reproduced R2 before source changes: 10 actual CLI subcases exited0, restored the prior role, changed the tree and retained duplicate identity in diagnose. Shared guard now checks exact origin/current ownership/descriptor/prior absent across automatic neutral reuse/retirement; global reuse checks canonical origin as well. Common retirement derives expected origin independently from the scoped artifact family/path; two stale cross-family label cases fail before routing repair and pass afterward. Prior file/link/malformed/different-name is conservatively rejected without mutation. Explicit remove/rollback and Claude restoration remain intentionally unchanged.
- Added the saved 9-method/97-scenario production CLI matrix with full-tree conflict equality, absent-prior retirement/idempotence/explicit rollback, alternate filenames, late staged-update preservation and Claude compatibility. Final required gates passed 111/111 tests in 266.819 seconds, 92/92 hook assertions, 2/2 fixtures, compilation/syntax/whitespace and 5/5 actual Python 3.9 compatibility checks; exact commands/results are in Task6 evidence. No new native call, dependency, parser, SDK or discovery platform. One authorized attempt only; no PRD acceptance stamp or Task7 dispatch by this developer.

## Task6 independent acceptance —2026-11-03

Task6 accepted after user-authorized attempt3, commit a199398. Helpers can_retire/require_retirement now cover shared SKILL/policy/native-role automatic reuse/retirement; require_owned_global checks exact origin, and retirement_origin derives canonical expected origin from scoped path family rather than trusting stored origin. Previous files/links remain conservative conflicts for automatic discovery reconciliation; explicit remove/rollback and Claude equal-model restoration remain unchanged. Independent111/92/2/5 compatibility gates and two extra real prior-state scenarios pass. Carry this guard/origin audit into any new Pi artifact family, not a parallel policy. Native-file precedence/TUI/App/automatic Codex creation limits are unchanged. Tasks1–6 accepted; Task7 and8 remain.

## Task7 source / native prerequisite checkpoint —2026-11-03

- Pinned released Pi1.5.0 only in disposable prefix/cache/HOME. Initial help invocation accidentally inherited real HOME and provisioned configured lsp-pi/pi-subagents packages before help. Full prior mutation/settings state unknown; immediately disclosed, no speculative restore or credential inspection. Installed loader resolves packages before noExtensions filtering: flags alone are not settings/auth isolation. See task-7-evidence.md for exact incident and root-adjudicated continuation.
- Private native API-only isolation control passed with owning authPath and every other setting/resource/store/session scratch/in-memory; it is not shipped SDK integration or CLI bridge proof. Runtime-owned status inventory found only Anthropic configured. One bounded readiness failed refresh HTTP400 invalid_grant with zero tokens/cost. No auth retry/login/provider workaround. Required authenticated independent worker/reviewer/native tool events stay INCOMPLETE; Pi experimental/shippingVerifiedfalse. Prepared dedicated user-run-only scratch login launcher, never executed/copied credentials.
- Thin production extension explicitly loads from the snapshot with -e; neutral shared skills remain one canonical projection. No automatic discoverable extension wrapper/new retirement family. Pi native skill duplicate paths now participate before shared global reuse; accepted retirement/origin guards and explicit remove/rollback/Claude restoration remain unchanged. Portable approve metadata hides implicit invocation; actual user confirmation remains adapter-owned.
- All five roles use minimal explicit phase + opaque task identity + exact readlist. Planning nondevelopers are read-only at verified Git root/base/branch and allow pre-PRD/uncommitted/multi-plan context. Execution/code review/developers require linked workspace; supplied plan artifacts checked at intended base, developer task membership only when PRD supplied. Hotfix need not invent PRD/plan artifacts. Only execution orchestrator delegates sequential fresh developer/reviewer contexts; no coordinator fanout, user intent stays interactive parent. Keep lifecycle semantics in canonical workflows.
- Inherit needs native parent identity as one --models fresh-session scope while omitting --model role override; otherwise a new CLI silently chooses unrelated profile default. Native no-inference probe proved exact Haiku scope despite conflicting Opus profile default. Missing parent or mismatched reported model is INCOMPLETE. No hosted inference identity claimed.
- Native scratch checks passed extension explicit loading, project --approve/--no-approve resource trust,14 generated skill-command discovery, actual name-collision failure, selected model scope, child role-tool availability and TUI exact-plan No/unchanged draft. Accepted canonical approval update, real model tool interception and actual independent worker/reviewer remain pending. Actual production CLI child absent-auth failure produced correct native workspace/session and actionable INCOMPLETE. Full evidence/scopes in task-7-evidence.md; source review/native acceptance remain independent-review-owned.

Final Task7 source gates:123/123 methods (270.405s),92 hooks,two fixtures,five actual Python3.9 checks, strict TS/native declarations,compile/syntax/whitespace and actual installed snapshot extension loading pass. Required authenticated evidence remains pending; independent SOURCE review next, no PRD completion. Gate/evidence paths and scopes are in task-7-evidence.md.

### Task7 first source-review correction — R1/R2

Independent SOURCE review found nested detached-role cancellation leakage; root also reproduced ordinary-main isolation bypass by naming a parent directory worktrees. Before-source production tests reproduced both surviving nested roles and incorrect ordinary-repository COMPLETE. Fix uses one outer-owned POSIX group, joined nested roles, TERM→500ms→KILL and confirmed bounded owned cleanup; nested cancel addresses actual PID, not negative nonleader PID. Premature coordinator exit with active joined roles forces INCOMPLETE. Actual pinned native public createBashTool print shutdown (no auth/inference) stopped managed native/shell/sleep PIDs and prevented delayed write. Arbitrary escaped/daemonized descendants/Windows and authenticated model-origin tool events remain unverified. Execution isolation now compares canonical actual Git-dir/common-dir structurally; planning-main/hotfix/multi-plan semantics stay intact. Final gates/source re-review pending; no PRD stamp or auth retry.

Task7 first correction final gates pass128/128 methods (302.506s),92 hook assertions,two fixtures,five actual Python3.9 checks, strict native TS,compile/syntax/whitespace; focused17/17 (37.312s). Source frozen for independent re-review. Root/nested TERM→KILL, premature coordinator exit, native managed-shell cleanup and structural Git proof are recorded in task-7-evidence.md. Authenticated acceptance remains INCOMPLETE, no Task8 work or PRD stamp by this developer.

## Task7 independent SOURCE acceptance —2026-11-03

SOURCE independently APPROVED at `74c019f1efcd8e587a61b47dce96af75565c4487` after one correction. Reviewer passed128 tests (309.756s),92 hook assertions,two fixtures,five actual Python3.9 checks,strict TypeScript/native declarations,compile/syntax/whitespace; two extra coordinator-crash cases proved TERM-ignoring nested developer/reviewer cleanup without delayed writes. R1/R2 resolved. Root independently confirmed its retained ordinary-repository fixture now rejects execution; reviewer owns acceptance.

Overall Task7 remains in-progress/passesfalse/experimental: authenticated independent worker/reviewer, accepted canonical approval update and model-origin policy evidence are missing after invalid_grant. No auth retry until user confirms refresh; no failure-count inflation. Six of eight tasks complete. Under root direction continue independent Task8 legacy source-upgrade compatibility, documentation and conformance work now, retaining original final dependencies5+7 and all native ACs. Historical incident qualification remains: initial real-HOME help provisioned packages, complete prior mutation/settings state unknown, no speculative cleanup.
