## Review: Multi-Harness Build OS

**Date**: 2026-11-01
**Type**: Plan
**Review Path**: Full — eight tasks spanning installation, configuration, context discovery, execution, policy, and three adapters
**Complexity**: Large
**Recommended Track**: full
**Model**: gpt-6.1-sol, as requested/configured; this is not independent runtime telemetry.

The shared core plus thin adapters direction is sound. I found no structural blocker requiring revision. The plan preserves the existing process, addresses the actual installation and configuration defects, and treats unsupported runtime behavior honestly. Approval remains conditional on the required pre-mortem.

### Review Basis

Reviewed the plan against `build/AGENTS.md`, build standards, reviewer instructions, project memory, collaboration preferences, component learnings, and implementation sources including `install.sh`, all of `bin/build-config`, `bin/new-project`, project templates, workflow commands, and hooks. There is no `.build/expertise/` directory in this repository, so no scope-matched or adjacent expertise profiles were available.

Official documentation supports the proposed Codex instruction, skill, and subagent entrypoints. It also confirms that custom-agent model settings can take precedence over spawn settings, which belongs in adapter verification. [OpenAI Docs: project guidance](https://learn.chatgpt.com/docs/agent-configuration/agents-md), [skills](https://learn.chatgpt.com/docs/build-skills), [subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents).

Pi’s own documentation supports skills, prompt templates, extension commands, and tool interception, while explicitly omitting built-in subagents. The plan correctly makes separate worker/reviewer execution something to prove. [Pi README](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/README.md), [extensions](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/extensions.md).

This was a read-only plan review. The reviewer changed no files, ran no installation or sync, and executed no implementation tests. The parent agent saved this report afterward.

### Plan Review Checklist

| Concern | Assessment |
|---|---|
| Scope | Pass. The portability work is broad but coherent; controller, fleet, messaging, and central memory work are explicitly excluded. |
| Risks | Pass with refinements below. Migration, discovery conflicts, unsupported capabilities, enforcement differences, and existing uncommitted work are acknowledged. |
| Dependencies | Pass. Claude and the common foundation precede Codex and Pi; adapter implementation remains sequential. |
| Patterns | Pass. Reuses canonical Markdown, existing helpers, project artifacts, and the established execution process. |
| Backward compatibility | Pass at plan level. Legacy callers, model precedence, Claude entrypoints, personalized instructions, and both installed layouts are covered. |
| Completeness | Pass at plan level. Concrete runtime choices are appropriately assigned to discovery and adapter tasks. |
| Test coverage | Pass with additions below. Every code-touching task has verification expectations, with common integration scenarios. |
| Quality gates | Pass. Independent review, existing checks, real runtime smoke checks, scratch installation, and post-merge activation are explicit. |

### Concerns

1. **Lifecycle: qualify “shipped means merged” for the pre-merge branch.** The plan preserves current lifecycle ordering while requiring that `shipped` mean merged (`plan.md:47`, `111`). Existing `/ship` deliberately stamps `shipped` on the feature branch before the interactive merge gate, while its preflight rejects terminal plans. A declined or failed merge therefore needs an explicit interpretation when resuming or changing harnesses. Evidence: [ship.md:47](/Users/johnkoht/code/build-os/commands/ship.md:47), [ship.md:203](/Users/johnkoht/code/build-os/commands/ship.md:203), [ship.md:222](/Users/johnkoht/code/build-os/commands/ship.md:222).
   - **Suggestion:** In Task 1, distinguish branch finalization from confirmed mainline shipping and define the saved boundary after a declined/failed merge. Preserve the existing stamp ordering unless a separate lifecycle change is explicitly agreed. This is a bounded contract clarification, not grounds for redesigning the lifecycle.

2. **Migration: new digests cannot establish ownership retroactively.** The proposed source-version/digest tracking fixes future synchronization, but legacy global commands do not carry that provenance. The current installer treats an existing real command directory as managed, and global sync reads installed command bodies. A stale generated command and a personalized edit may consequently look identical to the migration. Evidence: [install.sh:13](/Users/johnkoht/code/build-os/install.sh:13), [build-config:384](/Users/johnkoht/code/build-os/bin/build-config:384). Project sync also compares installed content against newly generated content rather than a recorded previous digest: [build-config:504](/Users/johnkoht/code/build-os/bin/build-config:504).
   - **Suggestion:** Make the first-migration rule explicit: files without a trusted ownership baseline require conservative comparison or a reported conflict. Same-name files must not become owned merely because their filenames match. This follows the plan’s existing preservation policy and can be specified in the PRD.

3. **Installer verification: include unsuccessful activation.** Task 4 covers successful migration, conflict handling, idempotence, and rollback, but does not explicitly cover validation failure or interruption between staging and activation. That matters because the installation spans a core snapshot, native entrypoints, compatibility paths, and settings. Existing settings tests mirror installer logic rather than invoke the production installer: [test-settings-merge.sh:32](/Users/johnkoht/code/build-os/build/hooks/test-settings-merge.sh:32).
   - **Suggestion:** Add failure-injection cases against the actual installation entrypoint. A failed activation must leave the previous installation usable and keep ownership/rollback records consistent. The transaction mechanism is an implementation detail for the PRD.

These are targeted refinements. None invalidates the chosen architecture.

### AC Validation Issues

No acceptance criterion is wholly untestable or unbounded. Three criteria would benefit from sharper observable outcomes:

| Task | AC | Issue | Suggested Fix |
|---|---|---|---|
| 1 / 8 | Lifecycle scenarios; `shipped` means merged | Branch-local finalization and mainline completion are not distinguished. | Specify expected artifacts and resume behavior when merge is declined or fails after finalization. |
| 4 | Only owned entrypoints are generated; user edits produce conflicts | Legacy files may have no prior ownership/digest record. | Specify conservative first-migration behavior and a fixture containing an unrelated same-name command. |
| 4 / 8 | Staged snapshots and rollback | Successful rollback does not establish safe failed activation. | Assert the previous installation remains usable after staged validation or activation failure. |

Native configuration syntax, adapter file layouts, worker message schemas, and exact CLI invocations are reasonably deferred to the PRD after Task 1’s capability audit. Their absence is not a plan blocker.

### Test Coverage Gaps

No code-touching task lacks test expectations outright. Add these cases during PRD conversion:

- **Tasks 1/8:** decline or fail the merge after branch finalization, then resume from another harness.
- **Task 4:** first migration without provenance, an unrelated same-name entrypoint, and failed/interrupted activation through the actual installer.
- **Task 6:** configured Build OS model selection versus a conflicting native custom-agent model setting. Record the effective behavior rather than reporting the resolver result as execution proof.

The plan already schedules genuine independent review, worker failures/cancellation, actual workspace checks, user-intent approval tests, discovery conflicts, and runtime smoke checks. Those are verification commitments, not missing architectural decisions.

### Strengths

- **It addresses shipped defects.** Canonical-body regeneration directly fixes the stale-body path in `build-config:389`; snapshot installation addresses live support-file symlinks in `install.sh:24`.
- **Process semantics remain central.** `/ship lite`, standalone `/build`, human approval, independent review, decision-ledger handling, and sequential execution survive the adapter split.
- **Model fallback stays separate from execution safety.** Invalid model configuration may inherit; unavailable isolation or independent review cannot silently pass.
- **Capability claims are appropriately narrow.** Codex CLI and App are separate targets; Pi remains experimental until verified; prompt guidance is not presented as interception.
- **Migration protects personal context.** This matters because today’s scaffold overwrites the memory index and `CLAUDE.md` after accepting an existing directory: [new-project:101](/Users/johnkoht/code/build-os/bin/new-project:101), [new-project:117](/Users/johnkoht/code/build-os/bin/new-project:117).
- **Scope is disciplined.** The plan avoids creating an orchestration platform and preserves existing artifacts as the handoff interface.

### Devil’s Advocate

**If this fails, it will be because...** the generated entrypoints look correct while the actual runtime loads different instructions, uses the wrong checkout, applies another model setting, or never starts an independent reviewer. The plan’s real-session scenarios are essential evidence; generated-file assertions cannot substitute for them.

**The worst outcome would be...** migration damages personalized instructions or leaves a mixed installation that claims approval, isolation, or review protections it does not provide. Conservative ownership, staged activation, preserved permission settings, and truthful capability diagnostics are the right protections.

### Verdict

- [ ] Approve
- [ ] Approve with suggestions
- [x] Approve pending pre-mortem
- [ ] Revise

No structural revision is required. Carry the three bounded refinements into Task 1 and PRD acceptance criteria.

The Large-plan pre-mortem remains required. [commands/review.md](/Users/johnkoht/code/build-os/commands/review.md) states: **“Large: REQUIRED — cannot Approve without pre-mortem.”** After it is prepared, review the plan and pre-mortem together before implementation.

### Suggested Changes

**Change 1: Clarify the merge boundary**

- **What’s wrong:** The verification wording conflates a finalized feature branch with merged mainline state.
- **What to do:** Define declined/failed merge and subsequent cross-harness resume behavior.
- **Where to fix:** Task 1 and Verification Scenarios → Lifecycle and user intent.

**Change 2: Define legacy ownership conservatively**

- **What’s wrong:** Future provenance does not establish whether existing unmarked files are generated or personalized.
- **What to do:** Add an explicit no-baseline migration rule and same-name collision fixture.
- **Where to fix:** Paths, installation, and project context; Task 4.

**Change 3: Verify failed activation**

- **What’s wrong:** Current scenarios establish successful installation and rollback, but leave partial activation behavior implicit.
- **What to do:** Add production-entrypoint failure injection and prove the previous installation remains usable.
- **Where to fix:** Task 4 acceptance criteria and Verification Scenarios → Install and sync.

### Workflow State Note

At review completion, the plan remained `draft` with `has_review: false`. This report records the requested independent review; it does not mark the later plan-plus-pre-mortem gate satisfied. `commands/ship.md:50` skips that gate when `has_review` is true. No approval, pre-mortem, plan revision, or implementation was performed during the review.

### Follow-up

The user subsequently authorized incorporating the findings and approving the plan. The parent agent folded all three suggested changes and the native model-precedence test into the approach, task acceptance criteria, and verification scenarios, then set `status: approved`. `has_pre_mortem` and `has_review` remain false so the full `/ship` workflow still performs the pre-mortem and reviews the revised plan with it. This follow-up records disposition of the findings; it is not a new independent review or implementation authorization beyond the approved planning stage.

## Full Ship Gate — Revised Plan + Pre-Mortem

**Date:** 2026-11-01. **Review Path:** Full. **Complexity:** Large. **Recommended Track:** full. **Model:** gpt-6.1-sol, as requested/configured; no independent runtime telemetry claimed.

**Gate outcome: No structural blockers. Approve.** The revised plan addresses the earlier findings, and the required pre-mortem provides concrete mitigations and verification expectations. Proceed to PRD conversion and isolated implementation.

### Checklist

| Concern | Assessment |
| --- | --- |
| Scope | Pass — shared core and thin adapters remain bounded; fleet/controller work stays excluded. |
| Risks | Pass — eight identified risks have actionable mitigations; no unmitigated CRITICAL risk identified. |
| Dependencies | Pass — foundation and Claude preservation precede sequential Codex/Pi implementation. |
| Patterns | Pass — retains canonical Markdown, existing helpers, artifacts, and execution process. |
| Backward compatibility | Pass — protects legacy callers, personal instructions, config precedence, and Claude behavior. |
| Completeness | Pass — unresolved native interfaces are assigned to capability discovery and adapter verification. |
| Test coverage | Pass at plan level — migration conflicts, failed activation, merge resume, native precedence, and real runtime scenarios. |
| Quality gates | Pass — independent review, scratch validation, honest incomplete results, and post-merge activation boundaries remain explicit. |

### Resolution and AC Validation

- Merge boundary: task acceptance criteria and pre-mortem Risk 6 require declined/failed merge followed by cross-harness resume, with mainline evidence and no unnecessary rebuilding.
- Legacy ownership: Task 4 and Risk 1 require conservative handling without provenance, original-byte preservation, and explicit conflict resolution.
- Failed activation: Task 4 and Risk 3 require failures through the production installer, recovery semantics before implementation, and consistent ownership records.
- Native model precedence: Task 6 and Risk 4 require actual dispatch verification rather than resolver output alone.

No additional AC issue or test gap requires another plan revision. Carry the mitigations into task prompts and acceptance criteria. Runtime or credential limitations remain incomplete verification, never a passing result.

### Strengths

Protects live installation and unrelated dirty work; separates model fallback from required execution capabilities; requires genuine independent review and truthful reporting; keeps Pi experimental until runtime evidence exists; addresses the first review's hazards.

### Devil’s Advocate

**If this fails, it will be because...** task execution validates generated files while missing actual discovery, workspace, dispatch, or recovery behavior. Runtime checks and production-installer fixtures address this.

**The worst outcome would be...** personal instructions are damaged or a mixed installation falsely reports protections. Ownership conflicts, activation recovery, and honest diagnostics remain mandatory.

### Verdict

- [x] Approve
- [ ] Approve with suggestions
- [ ] Approve pending pre-mortem
- [ ] Revise

The pre-mortem requirement is satisfied. No new scope or builder decision is needed at this gate. This supersedes the earlier pending-pre-mortem verdict; workflow flags now record the completed gate. Review only: no implementation tests, installs/syncs, source edits, or additional subagents by the reviewer.
