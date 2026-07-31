# Review: plan-status-lifecycle

**Type**: Plan · **Review Path**: Full · **Complexity**: Large (7→8 tasks, 5 command files) · **Recommended Track**: standard (`/ship`)
**Reviewed**: 2026-07-31 · Findings folded into plan same day.

## Concerns (addressed in plan)

1. **Ordering bug — `/wrap` staleness check vs. finalize stamp** (blocking, fixed). `/wrap` runs at ship Phase 5.4; the `shipped` stamp lands at 5.5. As originally written, the wrap check ("plan.md status matches reality") would fire a false warning on every ship, since `in-progress` is the correct wrap-time value. Task 6 now states the expected wrap-time value explicitly and warns only on `draft`/`approved` or prd.json mismatch.
2. **`/plan` re-invocation regression** (fixed). The `/plan` skill updates drafts in place; nothing stopped it from editing an `in-progress` plan and leaving status ambiguous. Task 1 now includes the drafts-only rule.
3. **Finalize wording** (fixed). "Stamp any the builder confirmed done" implied manual confirmation inside an autonomous flow; now reconciles from `/build` completion reports (Phase 4.1 already gates on all-pass).
4. **No verification step** (fixed). Added task 7: grep-based assertion pass over the five edited command files, retrofit-check style.

## Strengths

- Correct root-cause framing: fixes the pipeline so drift stops accruing; leaves back-fill to the verified cleanup run rather than blind stamping.
- Stamps in the worktree branch pre-merge so the merge carries state to main — directly addresses the observed worktree-guard prd.json failure mode.
- No new command, no new state file; plan.md frontmatter stays the single source of truth.

## Devil's Advocate

**If this fails, it will be because...** a `/ship resume` path skips the phase carrying a stamp (build-log state detection re-enters mid-flow), leaving a shipped plan stuck at `in-progress`. Mitigated by the wrap check + `/projects` drift warnings; residual risk accepted.
**The worst outcome would be...** a false `shipped` stamp on a plan whose merge was aborted at 5.6. Placement before the merge gate makes this possible; the merge-evidence cross-check in `/projects` is the detection net. Acceptable for a personal system; worth a pre-mortem look.

## Verdict

- [x] Approve pending pre-mortem (Large plan; pre-mortem is satisfied automatically by `/ship` Phase 1.2 — no separate action needed if shipping non-lite)
