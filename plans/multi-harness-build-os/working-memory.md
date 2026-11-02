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

- [2026-11-01] Use GPT-6.1 Sol for building as well as reviews; Astra is unnecessary for build subagents — docs affected: prd.md execution contract, working-memory.md, build-log.md, task-3-prompt.md — status: folded. Earlier task reports retain their historical model provenance.

## Task 3 configuration handoff

- Explicit `--harness` before/after subcommands selects neutral global config and `harnesses.<id>` scopes; absent selector remains legacy Claude. Core/config paths resolve absolutely, with BUILD_OS_REPO/BUILD_OS_CLAUDE_HOME compatibility preserved.
- Original parser/serializer and separate role/skill entrypoints remain shared. Selected key presence stops fallback, including null/invalid/inherit; roles never consume skill defaults. Unknown roles and dependency/config/native evidence failures warn and print exactly inherit.
- Native catalog validation is deliberately offline and explicit: BUILD_OS_CODEX_MODEL_CATALOG uses models/slug; BUILD_OS_PI_MODEL_CATALOG uses providers/models/id and exact provider/id selection. Selected CLI availability and catalog membership are not runtime execution evidence. Task6/7 must bind actual runtime config/provider/dispatch and verify observed precedence.
- `diagnose` is read-only JSON: absolute roots, adapter/surface/origin, active preference path, selection/source/effective overrides, missing/shadowed guidance, duplicate discovery, manifest capabilities and observedModel null. Parse failures or personal conflicts set selectionBlocked and omit effective overrides.
- Different neutral/legacy config or preference bytes block selection/init/show/sync without overwrite, including --force. Explicit native scopes never fall back to unscoped Claude aliases. Codex/Pi sync explicitly fails before any Claude target generation; Task4 owns migration/transactions and later adapter tasks own generation.
- Verification: 58 unittest methods (24 added), 92 hook assertions, 2 round-trip fixtures, compile/whitespace pass in scratch roots. Read-only fixture assertions disable Python bytecode caches and canonicalize macOS temporary paths. Independent review is pending; no PRD completion stamp.

### Task3 R1 correction

Both selected project/global mapping scopes must validate before either resolver returns an override, even when the project selects a concrete model or inherit. ConfigResolutionError preserves candidate/source only for diagnostics; role dispatch always inherits on shape errors. Diagnostics enumerate skills/roles independently, retain all five roles and explicit per-entry error/effective fields, and cannot lose role results because no project skill default exists. The 80-case production matrix failed before the fix and passes after it. Final gates: 60 tests, 92 hook assertions, 2 fixtures, compile/whitespace. Independent Sol re-review APPROVED with 16 additional production CLI cases; Task3 accepted after one iteration.
