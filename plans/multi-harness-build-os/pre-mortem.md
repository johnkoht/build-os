# Pre-Mortem: Multi-Harness Build OS

Date: 2026-11-01. Scope: approved plan, including the Sol review refinements. No project expertise profiles exist; sources are the actual commands, installer, config utility, hooks, component LEARNINGS, and project memory. This is the full `/ship` pre-build risk assessment.

## Risk 1: Migrating unknown files overwrites personal instructions

**Severity:** HIGH. **Categories:** backward compatibility, rollback.

**Problem:** Legacy materialized commands have no reliable last-generated digest. `new-project` currently writes existing memory and CLAUDE files. Same-name files cannot prove ownership.

**Mitigation:** Read `install.sh`, `bin/build-config`, `bin/new-project`, and their LEARNINGS before tasks 3–5. Snapshot only managed installation contents; preserve user config/preferences separately. Treat unknown ownership as conflict, preserve original bytes, and require explicit conflict resolution. Scaffold missing files only. No broad directory replacement or adoption by filename.

**Verification:** Real installer fixtures for symlink/materialized legacy layouts, unrelated same-name commands, custom root guidance, and conflicting old/new config. Verify original bytes and unrelated files survive, and repeat migration is idempotent.

## Risk 2: Build changes alter the live installation before review

**Severity:** HIGH. **Categories:** environment, integration.

**Problem:** Existing live support files and executables are symlinked into this checkout, while installed command bodies may be stale. Tests or source edits on main can affect unrelated sessions.

**Mitigation:** Commit only plan artifacts on main, create a managed worktree from that exact HEAD, and perform source edits exclusively there. Use isolated HOME/config/source overrides for every install/sync check. Do not activate the real installation during this build. Preserve current uncommitted hook work; do not import it into the feature branch as if it were committed source.

**Verification:** Record initial dirty paths, artifact commit, branch/workspace identity, and scratch roots. Check final main-worktree dirty file contents against the original snapshot. Detect any tests that point at real global configuration before running them.

## Risk 3: Staged activation leaves mixed versions after failure

**Severity:** HIGH. **Categories:** rollback, test complexity.

**Problem:** Core snapshots, native commands, settings, executable links, and compatibility paths may update at different times. Mirrored helper tests can miss production installer failures.

**Mitigation:** Define transaction/recovery semantics before installer implementation. Validate first; maintain explicit ownership and rollback records. Exercise failures through the actual installation entrypoint, including interrupted activation, without touching real homes.

**Verification:** Inject validation and activation failures at meaningful boundaries; recovery leaves or restores a usable previous installation and consistent records. Confirm no owned-file cleanup removes unknown files.

## Risk 4: Native discovery or configuration defeats the adapter

**Severity:** HIGH. **Categories:** context gaps, integration.

**Problem:** AGENTS overrides, duplicated shared skills, native command collisions, and native custom-agent model settings can override generated output. A resolver result is not runtime execution evidence.

**Mitigation:** Tasks 1/6/7 verify official current runtime interfaces before implementation. Keep common workflow source neutral, resolve the adapter explicitly, namespace colliding names, and expose discovery/shadowing diagnostics. Preserve project/global skill precedence and the separate role chain. Test malformed shapes and omit inherit overrides.

**Verification:** Native skill/agent loading and tiny disposable runtime checks where credentials permit; native model-conflict fixture; separate configured versus observed reporting. Never claim model identity from generated metadata alone.

## Risk 5: Review or isolation silently degrades to prose

**Severity:** HIGH. **Categories:** integration, scope drift.

**Problem:** Pi lacks built-in subagents; runtime tool interception differs. A simulated reviewer or capability flag can create false confidence while tools execute in the main checkout.

**Mitigation:** Separate supported procedural guidance from verified native enforcement. Require an independent execution context and explicit cwd for each role; collect failure/cancellation/output records. Block dependent execution when the required capability is absent, while allowing planning and explicit reviewer handoff. Preserve hooks' existing fail-open ambiguity behavior and document accepted interception gaps; do not expand into a sandbox.

**Verification:** Exercise wrong workspace, worker crash/cancel/missing report, unavailable independent review, and native event decisions. Pi stays experimental until real runtime evidence exists. Missing credentials or runtime availability is an honest incomplete verification result, never a passing test.

## Risk 6: Branch finalization is mistaken for a completed merge

**Severity:** HIGH. **Categories:** backward compatibility, dependency ordering.

**Problem:** `/ship` stamps shipped on the feature branch before interactive merge, but terminal preflight can reject a later resume. A second harness may report completion or rebuild completed work.

**Mitigation:** Task 1 defines a merge-pending saved boundary using branch/workspace/base/finalization metadata and mainline merge evidence. Preserve stamp ordering and the user's merge gate. Resume only remaining verification/merge steps; do not reset terminal state or run completed tasks again.

**Verification:** Disposable Git fixtures for declined merge, failed merge, and confirmed mainline inclusion, resumed from a second adapter. Review branch-local state versus mainline evidence explicitly.

## Risk 7: Shared-core extraction duplicates behavior or expands scope

**Severity:** MEDIUM. **Categories:** reimplementation, scope, performance.

**Problem:** Rebuilding existing config/policy logic or inventing a universal orchestrator would grow the project and duplicate context. Porting only build/ship misses projects, cleanup, retrofit, and scaffold assumptions.

**Mitigation:** Recon every task before implementation; inventory all workflows, reuse existing parsers/role chain, and keep one canonical body. Add only concrete adapter operations with production callers. Keep context index concise and roles sequential. No central memory, router, messaging, durable VM agents, or generalized SDK.

**Verification:** Coupling inventory and ownership map; generated-source propagation tests; production caller audit; all commands accounted for; contextual size/discovery check. Surface genuine phantom tasks rather than executing them.

## Risk 8: Mitigations and new contracts vanish between tasks

**Severity:** MEDIUM. **Categories:** context gaps, documentation debt.

**Problem:** Task agents can miss pre-mortem details, overwrite one another's decisions, or update only one of several contradictory instruction sources.

**Mitigation:** Follow `/build` context assembly with exact read lists, relevant risks, working-memory handoff, reviewer sanity check and post-work review per task. Maintain one PRD/task representation, carry all four review refinements into ACs, and record new runtime patterns in nearest LEARNINGS. Drain Decision Ledger before wrap. Do not parallelize changes in this codebase.

**Verification:** Review task prompts/reports and final holistic audit against goal, docs, actual call paths, and original acceptance criteria. Track incomplete evidence explicitly rather than marking all tasks complete.

## Summary

Eight risks identified. Categories: context, reuse, compatibility, test complexity, ordering, scope, integration, documentation, environment, performance, rollback.

CRITICAL risks requiring a new builder decision before proceeding: none identified with these mitigations. HIGH risks are mandatory implementation/test requirements and must be attached to task prompts. An unavailable mandatory runtime or failed review remains an execution gate, not grounds to waive acceptance criteria.

Proceed through the already authorized full `/ship` gates: independent plan-plus-pre-mortem review, then PRD and isolated implementation. No live installation activation is authorized by this assessment.
