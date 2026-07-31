# Pre-Mortem: plan-status-lifecycle

**Date**: 2026-07-31 · **Scope**: Doc-only edits to 5 command files (plan, approve, ship, build, wrap) to maintain a plan-status lifecycle. No product code, no runtime, no schema.

Imagine it's a month out and the lifecycle stamping is unreliable. Why did it fail?

## Risks & Mitigations

| # | Severity | Risk | Failure mode | Mitigation (applied) |
|---|----------|------|--------------|----------------------|
| 1 | HIGH | **Ship resume path skips a stamp phase** (carried from review devil's-advocate). Build-log state detection re-enters mid-flow; if a stamp lives inside a skipped phase, a shipped plan stays stuck at `in-progress`. | Plan merges to main with `status: in-progress` forever; `/projects` still needs detective work. | Stamps placed at phase entry/exit points that always execute on the happy path — `in-progress` at Phase 0 (build-log creation, always runs), `shipped` at Phase 5 finalize (always runs pre-merge). The `/wrap` check (task 6) and future `/projects` drift warnings are the backstop. Residual risk accepted for a personal system. |
| 2 | MED | **False `shipped` stamp on aborted merge** (carried from review). Finalize stamps `shipped` at 5.5, before the 5.6 merge gate; if the merge is aborted the branch/plan may still read shipped. | A plan reads `shipped` but never landed on main. | For THIS ship, merge is pre-authorized and executed in the same flow — no human abort window. Placement pre-merge is deliberate (merge must carry the state). The merge-evidence cross-check in future `/projects` is the detection net. Accepted. |
| 3 | MED | **`/wrap` false-warns on the correct wrap-time value.** `/wrap` runs at 5.4, before the 5.5 `shipped` stamp — so `in-progress` is CORRECT at wrap time. A naive "status matches reality" check would warn on every ship. | Noise on every ship; the check gets ignored. | Task 6 states explicitly: `in-progress` is the correct wrap-time value and must NOT warn; warn only on `draft`/`approved` (stamp never fired) or a prd.json mismatch. Verified by task-7 grep + manual read of the wrap edit. |
| 4 | MED | **Body edits don't propagate to `~/.claude/commands/`** (known gotcha). `bin/build-config sync` reads the body from the EXISTING target file, so re-running sync alone keeps the stale body. | Live slash commands keep old behavior despite merged source. | Task 8: delete the 5 target files first (forces `copy2` of repo source), then `bin/build-config sync` (re-adds `model:`), then diff — expect ONLY the `model:` line to differ (bodies identical). |
| 5 | LOW | **`/plan` re-invocation regresses an in-progress/shipped plan.** | Accidental `/plan {slug}` overwrites a live plan's status. | Task 1 drafts-only rule: `/plan` re-invocation edits only `draft`; on any other status it halts and asks. |
| 6 | LOW | **Missed wiring point** — one of the five edits forgotten or mis-worded. | A transition silently never stamps. | Task 7 grep assertion pass over all five files before sync; run again and reported. |
| 7 | LOW | **prd.json self-application incomplete** — the very bug this plan fixes recurs on itself. | plan-status-lifecycle merges to main with stale prd.json statuses. | Finalize step reconciles prd.json to all-complete IN the worktree branch pre-merge; merge carries it. Explicitly verified in the ship report. |

## CRITICAL risks
None. Doc-only change, reversible, no runtime surface. Proceed.

## Go / No-Go
**GO.** Highest residual risk (#1) is inherent to the resume-path design and explicitly accepted in the plan and review; mitigations are in place at always-execute phase boundaries.
