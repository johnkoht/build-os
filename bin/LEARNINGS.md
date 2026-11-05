# LEARNINGS — bin/

## build-config: never-blocks contracts need shape guards, not just value guards

`role <name>`'s contract is "any failure → print `inherit`, warn, exit 0" — bad config must never
crash a build. The first implementation validated bad *values* (`sonnett`) but crashed on bad
*shapes*: `roles: {developer: [a, b]}` hit `value not in DISPATCHABLE_MODELS` with an unhashable
type (TypeError), and `roles:` authored as a YAML list broke dict indexing in `resolve_role`.
Both were plausible hand-edit mistakes in a user-authored YAML file — precisely what the contract
exists to survive. Guards: `isinstance(value, str)` before any set-membership check on YAML data;
`isinstance(layer, dict)` before indexing (`cfg.get(...) or {}` only catches falsy, not
wrong-typed truthy). When testing a graceful-degradation contract, enumerate input shapes
(int/bool/list/dict/null/non-mapping), not just bad values of the expected type.

## build-config: two model vocabularies, deliberately distinct

`KNOWN_MODELS` = legal *config* values (includes `inherit`). `DISPATCHABLE_MODELS` =
`KNOWN_MODELS - {"inherit"}` = values a skill may pass as the Agent tool's `model` parameter
(the tool's enum has no `inherit`; passing it fails the dispatch — skills omit the param
instead). Derived, not a second hardcoded list. Keep it that way; if they ever diverge further
(frontmatter vocabulary vs dispatch vocabulary), split explicitly, don't overload one set.

## Testing build-config: scratch prefixes + one seeding gotcha

All testing runs under scratch HOME and explicit BUILD_OS_HOME, BUILD_OS_CONFIG_HOME, BUILD_OS_REPO and BUILD_OS_CLAUDE_HOME (never the real user installation). Task4 creates absent target directories; do not seed unproven source symlinks. Legacy directory links and each generated command require prior recorded digests. The
missing-pyyaml path is testable by overriding `builtins.__import__` to raise ImportError for
`yaml` only, then exec'ing the script source.

## Merge boundaries use Git ancestry, not plan presence

**What**: `build-boundary` is a small stdlib-only diagnostic called by ship before merge/resume.
**Why this matters**: Planning artifacts already exist on main before implementation, while model config dependencies may be unavailable. Neither plan presence nor optional YAML parsing should decide merge state.
**Details**: Validate full commit IDs, base ancestry, finalized plan/PRD and explicit local mainline. Reconcile the surviving branch tip and workspace before returning merged: finalization ancestry alone can hide later corrections. Staged, unstaged and untracked paths must be checked separately (staged and working changes can cancel in a HEAD-to-working-tree diff). Only the current plan's boundary/log files count as evidence, and outstanding evidence remains merge-pending. Confirmed inclusion remains terminal after legitimate cleanup when no surviving branch has unmerged work. The checker never fetches, writes, merges or authorizes. Squashed/rebased histories require explicit evidence reconciliation rather than guessed equivalence.
**Source**: multi-harness-build-os task-1, 2026-11-01.

## Do not return merged before checking surviving feature work

**What**: Independent Task 1 review reproduced an early-return bug: merging the finalization SHA hid a later unmerged source correction or dirty workspace.
**Why this matters**: A valid saved commit proves inclusion of that snapshot, not completion of subsequent work.
**Details**: Five regression cases failed before the fix. Inspect surviving branch changes and index/worktree/untracked paths before terminal classification; evidence-only changes keep merge pending, while source corrections return incomplete for review. Never expand the two-file evidence allowance to whole plan directories.
**Source**: multi-harness-build-os Task 1 independent-review iteration, 2026-11-01.

## Native approval metadata is a projection, not shared workflow policy

**What**: project_claude_entrypoint applies adapter-owned metadata and a binding prefix at both existing generation paths.
**Why this matters**: Shared approve semantics cannot replace the native user-only invocation flag.
**Details**: Missing/invalid metadata must fail generation, never emit an automatically invocable approve command. The body remains canonical; legacy no-selector generation is Claude. Future harness generation should reuse the parser/serializer and select its own binding explicitly.
**Source**: multi-harness-build-os Task 2, 2026-11-01.

## Validate native restrictions before publishing any entrypoint

**What**: A failed metadata load previously left raw approve.md published because global sync copied the source first; symlink materialization exposed the same unprojected body.
**Why this matters**: Returning an error after publication does not preserve user-only approval.
**Details**: Validate the complete metadata snapshot before target mutation, prepare all global outputs in memory, and apply projections to a private materialization directory before replacing the legacy symlink. Project sync validates before creating/deleting targets too. Production CLI regression fixtures cover missing/malformed/late-invalid metadata across empty, materialized and symlink layouts; failure preserves original bytes and link type. This is a narrow projection fix; full installer activation/ownership transactions remain Task 4.
**Source**: multi-harness-build-os Task 2 independent review iteration, 2026-11-01.

## Explicit harness scopes and nonsecret catalog evidence

**What**: build-config extends its existing parser and separate resolvers with explicit native scopes; absent selectors preserve Claude compatibility.
**Why this matters**: Claude aliases and skill defaults must never accidentally become another harness's dispatch parameters.
**Details**: Scope selection happens before the original project/global chains. Key presence stops fallback even for malformed/null values; shape guards run before mapping operations. Roles validate the allowlist and always print one identifier or inherit, including when optional YAML is missing and selectors precede the command. Native catalogs are explicit nonsecret inputs, not auth/config discovery or proof of execution. Differing neutral/legacy personal files block selection and mutation; diagnostics remain read-only and report both roots and observed-model absence. All test homes and native catalog/CLI availability fixtures are isolated; macOS resolves /var to /private/var, and PYTHONDONTWRITEBYTECODE prevents interpreter cache writes from contaminating read-only assertions.
**Source**: multi-harness-build-os Task 3, 2026-11-01.

## Validate lower-precedence mapping shapes before returning an override

**What**: Independent Task3 review reproduced a project role value bypassing malformed global nested mappings, while diagnostics reported inherit or lost the role list.
**Why this matters**: A higher-precedence value cannot make an invalid selected configuration valid, and diagnostics must describe the same dispatch result.
**Details**: Both existing resolver chains now validate every selected mapping first. ConfigResolutionError carries the configured candidate/source as diagnostic data, never as a dispatch override. Diagnostics catch errors per entry, retain all five role entries with configured/source/error/effective fields and inherit on malformed mappings; skill discovery failure cannot erase role enumeration. The production CLI regression matrix covers scalar/list/null/bool nested roles/skills/task_models/harnesses/selected-harness values, legacy and explicit Codex selection, and presence/absence of project skill defaults. All 80 matrix subcases failed before correction. Explicit inherit stops valid-value fallback but cannot bypass malformed lower mapping shapes.
**Source**: multi-harness-build-os Task3 independent-review R1, 2026-11-01.


## Journal parent links and atomic publication need real interruption coverage

**What**: Installation and sync share bin/build-install.py; per-path generated digests and exact before/after journals replace marker/name ownership.
**Why this matters**: Directory-link migration changes what a child path reads before/after its parent operation. A virtual absent child is not absent while its old parent link remains active. Unlinking an existing file before writing its replacement also destroys the usable prior state on write failure.
**Details**: File/link publication uses a private temporary entry and atomic replace. Pending recovery recognizes only the known link-to-directory absent intermediate, skips unactivated child operations hidden by the original link, and rejects unrecorded user-added children before reversing any path. Explicit rollback requires recorded before/after states and protects later edits. Integration tests run actual installer processes through all fresh/upgrade/legacy publication boundaries, a pre-replace failure and a hard exit inside directory-link conversion. Validation precedes staging/publication; dry-run creates nothing. Global sync refreshes snapshots only when the record actually owns a core snapshot; standalone generation records must not accidentally trigger installation on their second call. The last changing transaction owns rollback history; unchanged calls retain it.
**Source**: multi-harness-build-os Task4, 2026-11-01.

## Installation outputs must share the captured snapshot inventory and modes

**What**: Task4 review reproduced untracked workflows escaping read_skills' checkout glob and untracked build children becoming dangling compatibility aliases; it also found existing private modes widened to 0644.
**Why this matters**: Filtering only snapshot copies does not constrain independently generated public output. Preserving bytes without permissions can expose personal settings/preferences.
**Details**: Installation and installed sync capture validated tracked/snapshot descriptors first, feed those exact command/metadata bytes through the existing parser/projection, and derive compatibility children from the same inventory. Untracked checkout files are not generated, aliased or owned; a legacy linked untracked child requires explicit reconciliation rather than copying it into active output. Settings merges retain existing modes, personal migration copies the legacy mode, and new personal settings/config/preferences use 0600. Journal descriptors already include mode, so idempotence, recovery, rollback/removal and mode-edit conflicts must retain it. Four actual-installer regressions failed before correction and pass afterward. Resolve fixture paths before recording provenance keys: macOS /var and /private/var aliases otherwise make valid baselines fail under default TMPDIR.
**Source**: multi-harness-build-os Task4 independent-review R1/R2 correction, 2026-11-01.

## Consolidate known legacy hook transport before adding canonical paths

**What**: Claude installation previously kept exact legacy build/hooks commands and appended canonical core commands; compatibility aliases made both transports active.
**Why this matters**: Command-string idempotence alone misses duplicate policy evaluation when two paths resolve to the same installed hook.
**Details**: The production settings merge matches the exact expected event matcher, command type and shell-tokenized absolute known path. Standard type/command-only entries consolidate once to the canonical quoted command; unrelated hooks in mixed entries survive, and an emptied duplicate entry is removed. A matching basename, wrapper/arguments or different matcher never authorizes deletion. Customized options on known transports conflict before staging/publication rather than silently lose user options or activate a second transport. Settings remain explicit merge inputs with exact prior bytes/mode journaled; repeat, dry-run, rollback/removal retain their contracts. Actual installer regressions cover legacy, canonical-plus-legacy, mixed user hooks, custom-option conflicts and lifecycle restoration.
**Source**: multi-harness-build-os Task5 regression, 2026-11-01.

## Codex native names, dynamic bindings and interpreter continuity

**What**: Codex standalone agent identity comes from TOML name, not filename; shared skill discovery and native custom-agent models can collide with generated bindings.
**Why this matters**: A generated same-name file or inherited model is not proof of ownership, independent context or observed runtime identity. Python 3.9 also lacks stdlib TOML even when the installer has PyYAML.
**Details**: Actual Codex 0.166.0 dispatch rejected hyphenated spawn labels; use build_os_developer/build_os_product_manager (lowercase/digits/underscores) while shared skills keep build-os-NAME. This constraint was discovered only at native spawn, after TOML generation tests passed; it does not establish a TOML-name restriction for unrelated authored definitions. Reuse captured inventory/projection/transaction code for explicit-only approve metadata and namespaced thin role bindings. Parse user agent TOML with real tomllib; do not invent a regex parser or edit user agents/config to force precedence. Require Python 3.11+ for Codex generation/validation, with actionable no-publication failure and warn/inherit role fallback on older Python; preserve legacy Claude/core behavior. Install a quoted build-config launcher retaining sys.executable, with explicit BUILD_OS_PYTHON override, so a successful modern install cannot later silently select an incompatible system Python. Project discovery may reuse only unchanged recorded global output; authored same-name output conflicts. Native user-origin approval remains procedural: allow_implicit_invocation:false removes approve from implicit matching, not immutable user attestation. Native sandbox-protected Git metadata can require actual operator workspace/commit handoff; record that separately from child cwd/use.
**Source**: multi-harness-build-os Task6, 2026-11-02.

## Native role file metadata is not proof of application

**What**: Codex 0.166.0's isolated generic spawn route loaded role context explicitly; custom selection appeared only after current-session trust plus documented agents.<name>.config_file registration.
**Why this matters**: The native schema advertised Luna while a real conflict dispatch requested Sol, yet no effective-model telemetry or native-file instruction marker was returned. Treating the advertised model as observed execution would invent precedence evidence.
**Details**: Ordinary Codex adapter dispatch uses the proven fresh-child explicit role-context route with generated thin binding/read lists. Native custom-file application/precedence remain unverified and must not control required behavior/cost. Root Task6 adjudication (2026-11-02): absent telemetry alone is not a blocker when identity is qualified as available, but never proves native-file application. Model self-report is not telemetry. Automatic AGENTS override was separately observed in scratch-auth native initialization; retained-auth inference deliberately disabled automatic guidance and loaded scratch context explicitly. Keep those scopes distinct.
**Source**: multi-harness-build-os Task6 native sessions and root adjudication, 2026-11-02.

## Validate discovery before an owned-global reuse shortcut

**What**: Task6 independent review found project sync returned success before scanning duplicate skills whenever an unchanged owned global skill existed.
**Why this matters**: Validating the global output proves ownership, not unique discovery. An authored project-native, project-shared or ancestor-shared skill can still compete with that output.
**Details**: Perform the complete selected discovery scan before the global-reuse continue. Exempt the exact validated unchanged global output; a project skill is exempt only when the current transaction owns its exact workflow origin, its descriptor is unchanged, and its previous state is absent so retirement cannot restore another discoverable file. Pass the already-validated transaction ownership into projection rather than inventing new provenance. Reject/preserve authored or edited duplicates and owned output whose previous state would reappear; never delete/adopt unknown files to reconcile discovery. Six actual project-sync regression subcases (three locations × Codex-only/mixed Pi) failed before correction with exit 0/unchanged and now conflict with complete tree equality. Safe owned project→global retirement and unchanged repeat remain supported.
**Source**: multi-harness-build-os Task6 independent-review R1, 2026-11-02.

## Audit sibling reuse paths and automatic retirement together

**What**: The first Task6 correction guarded shared SKILL reuse but missed native TOML reuse feeding the same tx.remove previous-state restoration.
**Why this matters**: A valid trusted prior agent can be restored beside a global agent with the same TOML name even when current generated bytes and global provenance validate. A passing test of the reported branch does not prove sibling paths safe.
**Details**: Audit Claude equal-model, neutral SKILL, approve policy, native TOML reuse and their common automatic retirement consumer before fixing an early-return finding. Shared can_retire/require_retirement now require exact canonical origin, unchanged owned current descriptor and previous absent for automatic neutral reconciliation; global reuse also checks exact origin. Common retirement derives expected origin from scoped artifact paths (SKILL, approve policy, native TOML), never from the record's own origin label; stale cross-family labels are rejected too. Previous file/link, malformed and different-name prior are conservatively ambiguous and conflict without writes. Sidecar retirement uses the same guard. Common sync retirement validates before any staged update can publish. Explicit remove/rollback and Claude equal-model command restoration intentionally keep the original recorded-state restoration contract; the guard is not placed inside Transaction.remove. Native identity remains TOML name, not filename. Production CLI matrix covers all five names, pure/mixed targets, provenance/current/prior variants and full-tree preservation, plus original Claude semantics.
**Source**: Task6 authorized correction 2/R2 and missed-sibling-path context repair, 2026-11-03.

## Pi native discovery participates before shared reuse

**What**: Pi-only and mixed shared-skill projection scan both project .pi/skills and the selected agent-dir skills before reusing a global output.
**Why this matters**: A valid owned shared global file does not make authored native duplicates safe; the Task6 complete-scan invariant applies to Pi too.
**Details**: Shared approve uses portable disable-model-invocation metadata; Codex keeps its separate native policy sidecar. No automatic Pi extension wrapper is generated: the thin extension is part of the validated core snapshot and explicitly loaded with -e. Consequently no new discoverable retirement family bypasses the accepted can_retire/require_retirement/exact-origin/scoped-retirement guard. Unknown Pi native skills conflict without adoption/deletion. Preserve explicit remove/rollback and Claude restoration semantics.
**Source**: Task7 production installer fixtures, 2026-11-03.

## Source-linked legacy upgrades happen before installer migration

**What**: Old tracked9bb1d00 installs materialized commands while support and CLI remain linked to source; upgrading source therefore immediately exposes new bootstrap/helper behavior.
**Why this matters**: A separate post-merge installer decision alone cannot isolate legacy sessions from the merge.
**Details**: Actual old installer/generator fixtures upgrade only tracked source and preserve personal bytes/modes. core_home permits only Claude's known build symlink when the default neutral core is absent, with no explicit root; validate build basename/runtime/adapter context. Explicit roots, existing/broken neutral roots and Codex/Pi never fall back. Legacy personal authority remains no-selector; neutral selection never silently adopts it. Unknown materialized outputs still conflict without writes; only genuinely prior captured generated descriptors authorize sync. The installed modern launcher preserves its interpreter, while old source-linked CLI continues its existing PATH-python contract. Bootstrap, global bridge and scaffold must describe the same rule.
**Source**: multi-harness-build-os Task8,2026-11-03.

## Native continuity evidence needs actual state and a scoped fresh review

**What**: A continuous native fixture can prove shared-artifact and merge-pending behavior while retaining explicit operator Git/finalization handoffs and limited CLI telemetry.
**Why this matters**: A parent summary and scratch database location do not independently prove hidden child execution details or an empty-history runtime.
**Details**: Task8 observes actual normal Claude/Codex/Pi entrypoints, source effects and fresh native reviewer commands against exact committed workspace/base/diff; compare all artifacts before/after resume and retain original memory/task/shipped/merge-pending state. Do not infer hidden nested-worker identity/model/context/report from parent prose. A scratch Codex sqlite_home can auto-backfill owning-profile thread metadata; avoid broad history queries and exclude unrelated rows from evidence. Keep native DB untouched, own derived output separate, configured/observed model and exposed token/cost fields distinct. Reuse accepted separate-role proof rather than replaying paid work to compensate for telemetry limits. Operator actions never become native automation claims.
**Source**: multi-harness-build-os Task8 native continuity/root adjudication,2026-11-03.
