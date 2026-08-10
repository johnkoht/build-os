# Review: Decision Ledger & Write-Back

**Type**: Plan
**Review Path**: Full
**Complexity**: Medium (6 tasks, 6 files, one cross-cutting design decision)
**Recommended Track**: standard — full /ship flow

## Concerns

1. **Sync ordering vs. worktree isolation (task 6)**: /ship executes builds in a worktree, but `bin/build-config sync` sources command bodies from the repo checkout. If task 6 runs inside the build (pre-merge), `~/.claude/commands/` gets synced from stale main-checkout files — or worse, appears to succeed while installing old bodies.
   - Suggestion: Make task 6 explicitly post-merge — run from the main checkout after /ship finalize, and note this in the task so the orchestrator doesn't schedule it as a build task.

2. **Rulings outside a build have no backstop**: The ledger lives in `working-memory.md`, which only exists for PRD builds. A ruling during a planning conversation or ad-hoc session gets only the same-turn write-back rule — if that's missed, no downstream gate catches it. The kohbo incident was mid-build, so the main case is covered, but the gap should be named.
   - Suggestion: Add an explicit scope note (accepted gap) or route no-build rulings to `memory/entries/` as the fallback ledger.

3. **Verification method weaker than the documented one (task 6)**: The plan says "verify each installed file contains the new sections." `commands/LEARNINGS.md` prescribes the stronger check: `diff repo/commands/<name>.md ~/.claude/commands/<name>.md` expecting ONLY the `model:` line to differ.
   - Suggestion: Use the diff method verbatim in task 6.

4. **`docs_are_claims` placement (task 1)**: It's a rule about trusting PROFILE/LEARNINGS content, so it arguably belongs in AGENTS.md `[Expertise]` next to `auto_load`, where profile-loading agents will read it — rather than `[Build Principles]`.
   - Suggestion: Builder's call; flag at implementation time.

5. **hotfix integration (task 5)**: Phase 4 Close already has a profile-routing step (Phase 3 reviewer decides PROFILE/LEARNINGS/none). The new supersession question should be woven into that step, not appended as a parallel item — otherwise two adjacent instructions both say "update the docs" with different triggers.
   - Suggestion: Word task 5 as extending step 1 of Phase 4 ("routing decision + supersession check"), not adding a new step.

## AC Validation Issues

Tasks are edit-instructions rather than formal ACs (appropriate for a docs-only plan). Each names its file, section, and the content to add — testable by inspection. No vague criteria found. Formal ACs land at /plan-to-prd time; the pushback/threshold wording will need the AC quality check applied then.

## Test Coverage Gaps

N/A — docs-only change; no code paths. Verification is task 6's sync-diff check (see concern 3).

## Strengths

- Correctly diagnoses why existing gates (wrap drift check, staleness heuristics) structurally cannot catch supersession — the mechanism is aimed at the actual failure mode, not a symptom.
- Two-layer design (write-back + ledger backstop + wrap gate) means no single point of discipline failure.
- Explicit ledger-worthiness threshold ("an agent would later quote the old rule and be wrong") pre-empts the ceremony-creep objection.
- Encodes the mitigation that empirically worked in kohbo (builder pushback) rather than inventing an untested one.
- Task 6 already knows the sync gotcha (delete + re-sync), matching LEARNINGS.

## Devil's Advocate

**If this fails, it will be because...** capture still depends on the in-session agent recognizing, mid-conversation, that a casual ruling is ledger-worthy. That's instruction-following at the weakest enforcement point — the same point that failed in kohbo. The wrap gate only audits what was ledgered; an unledgered ruling is invisible to every downstream gate. The design reduces this risk (threshold + prompt placement) but cannot eliminate it.

**The worst outcome would be...** false confidence: /wrap shows a green "Decision Ledger ✅" row while stale doc lines persist, and agents trust docs *more* because "we have a system now." Second-order: pushback overcorrection turns valid ACs into relitigating sessions. Both argue for keeping the "docs are claims" read-time posture strong — it's the only layer that works when capture fails.

## Verdict

- [ ] Approve
- [ ] Approve with suggestions
- [x] Approve pending pre-mortem
- [ ] Revise

Medium plan, `has_pre_mortem: false`. /ship runs a pre-mortem at Phase 1, so approving and shipping satisfies this without a separate step. Concerns 1, 3, and 5 should be folded into the plan text before /approve; 2 and 4 are builder's-call flags.

## Suggested Changes

**Change 1**: Ordering
- **What's wrong**: Task 6 doesn't say when sync runs; inside the worktree build it would install stale bodies.
- **What to do**: Mark task 6 post-merge, main checkout only.
- **Where to fix**: plan.md task 6.

**Change 2**: Verification
- **What's wrong**: "contains the new sections" is weaker than the documented diff check.
- **What to do**: Specify `diff` per commands/LEARNINGS.md — only `model:` line may differ.
- **Where to fix**: plan.md task 6.

**Change 3**: Integration
- **What's wrong**: Task 5 reads as a new parallel close-phase item next to the existing routing step.
- **What to do**: Extend Phase 4 step 1 instead.
- **Where to fix**: plan.md task 5.

**Change 4** (optional): Scope note
- **What's wrong**: No-build rulings have no ledger backstop; gap is unstated.
- **What to do**: Add an out-of-scope/accepted-gap note, or name `memory/entries/` as the fallback.
- **Where to fix**: plan.md Risks or a Scope section.
