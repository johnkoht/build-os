# Review: projects-cleanup

**Type**: Plan · **Review Path**: Full · **Complexity**: Large (8 tasks, subagent orchestration, portfolio-wide writes) · **Recommended Track**: standard (`/ship`)
**Reviewed**: 2026-07-31 · Findings folded into plan same day.

## Concerns (addressed in plan)

1. **Execution context was unstated** (fixed, load-bearing). Cleanup writes to `plans/` on main in the shared checkout. Per `build/hooks/LEARNINGS.md`: isolation-guard allowlists `plans/` for direct main-checkout edits, and worktree-guard hard-blocks branch creation there — so direct-commit-on-main is not a workflow bypass here, it is the only sanctioned path, and the command must not attempt a branch/worktree. Task 1 now states this explicitly so a future session doesn't "helpfully" branch and get denied.
2. **Zero-deletion rule vs. stub disposition** (fixed). Offering to delete `context-diet-globals` contradicted "nothing is deleted." Now an explicit sole exception: empty stub dirs, per-item builder approval only.
3. **`parent_plan:` vs. existing `parent_prd:`** (fixed). `profile-auto-load-followups` already uses `parent_prd:`. Task 5 standardizes on `parent_plan:` with `parent_prd:` read as legacy synonym.

## Concerns (accepted as-is)

4. **Subagent verdict quality** — mitigated by evidence-citation requirement + builder approval gate; nothing auto-applies. Adequate.
5. **prd.json back-fill edits on merged plans** — forward-correction commit, clearly messaged. Fine.
6. **Reference-grep scope** — memory/ and plans/ covered; commands/ and build/ are unlikely to reference plan paths. Accepted.

## Strengths

- Read-only subagents + single write point in the main session keeps the propose-then-apply gate airtight — the strongest design decision in the set.
- Cross-plan supersession as a separate single agent (needs all goals in one context) rather than bolted onto per-plan verifiers — correct decomposition.
- Task 8 makes the first real run the acceptance test, with per-plan expected outcomes named up front — including the two genuinely ambiguous cases (protocol-guardrails' empty userStories, context-diet-globals).

## Devil's Advocate

**If this fails, it will be because...** verifier subagents confuse "plan artifacts committed on main" (Phase 2.3 commits plan.md/prd.md before build) with "implementation shipped" — every plan looks half-done in git. The verifier prompt must direct agents at implementation evidence (target files on main, feature commits), never at plan-artifact commits. Fold into task 3's prompt template during PRD.
**The worst outcome would be...** a wrong supersession link + archive burying a still-relevant plan. Recoverable (moves, not deletes; git history), and the per-item evidence display makes it catchable at approval.

## Verdict

- [x] Approve pending pre-mortem (Large; satisfied by `/ship` Phase 1.2 — carry the devil's-advocate item on verifier prompts into the pre-mortem)
