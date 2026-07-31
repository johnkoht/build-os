# Implementation Review: projects-cleanup

**Type**: Implementation · **Review Path**: Full · **Complexity**: Large (8 tasks, subagent orchestration spec) · **Recommended Track**: full (`/ship`)
**Reviewed**: 2026-07-31 · Reviewer: ship orchestrator + dispatched read-only reviewer subagent. Domain profiles: `commands/LEARNINGS.md` (zsh scan traps, sync-reads-target).

## Scope

Single file: `commands/projects.md` — one new `# Cleanup Mode` section (~195 lines) + two pointer edits (the `/projects cleanup` "When to Use" bullet, and the Next-Actions Footer's routing bullet — the "not yet available" guard was removed since the plan is now shipping). Plus memory entry + `commands/LEARNINGS.md` (2 new patterns) + prd.json reconcile.

## AC verification (per PRD task)

| Task | Verdict | Evidence |
|------|---------|----------|
| 1 — Cleanup Mode section + contract | PASS | `# Cleanup Mode` triggered on `cleanup` arg; Contract block states propose-then-apply, zero-deletion + sole empty-stub exception, and the no-branch/worktree direct-commit-on-main context with isolation-guard/worktree-guard rationale. |
| 2 — Stage 1 classification | PASS (fixed) | Four buckets defined via a deterministic signal→bucket table referencing the Drift Rules. **Initial defect** (archive-candidate keyed on a Stage-2 result, leaving cleanly-shipped no-drift plans unclassified) **fixed**: terminal-status plans now route into Stage 2 via rule (c); `archive-candidate` is documented as a Stage-2 outcome, not a Stage-1 bucket. |
| 3 — Per-plan verifier (CRITICAL) | PASS | Inputs, three required checks (target artifacts on main, feat/fix/merge commit, build-log), four-value verdict, evidence-citation. The `⚠️ CRITICAL — what is NOT evidence` block names all three exclusions (plan-artifact commits, plan-file existence, bare `--grep` prose) — unmissable, not buried. Read-only + parallel single-message dispatch stated. |
| 4 — Cross-plan supersession | PASS | Single separate read-only/report-only agent; inputs = all titles+goals+verdicts; output = candidate pairs+rationale; distinct from per-plan verifiers. Per-plan `superseded-by` clarified to fire only on self-declared supersession. |
| 5 — Fast-follow extraction + stub | PASS | Three sources (build-log open items, backlog.md, review.md deferred); keep/extract/drop; stub template with `status: draft` + `parent_plan:`; `parent_prd:` documented as legacy synonym. |
| 6 — Archive mechanics | PASS | `git mv plans/{slug} plans/archive/{slug}`, first-use dir creation, terminal-status retention, `memory/`+`plans/` reference-grep; notes `/projects` collapses archived to a count. |
| 7 — Proposal + apply format | PASS | Diff-style change set grouped by action with per-item evidence line on status stamps; bulk approval for stamps/archives vs per-item for fast-follows/stubs; post-apply `/projects` re-render + `chore(plans): back-fill statuses` commit. |
| 8 — Sync documentation | PASS | Sync note documents delete-target-first → `bin/build-config sync --global` → `diff` (only `model:` differs), scoped to edits of this command file. Post-merge sync executed by the ship flow. |

## AC Validation Issues

None. All ACs are testable/specific/bounded (they assert the presence of named spec elements, checkable by reading the section).

## Test Coverage Gaps

N/A for a command-body spec — the "test" is the acceptance run (plan task 8), executed post-merge against the real `plans/`.

## Strengths

- The CRITICAL pre-mortem Risk 1 mitigation is embedded IN the verifier prompt template (bolded exclusion block with the exact `git log --grep … "until {slug} ships"` example), not merely referenced — this is what makes it actually reach the subagent.
- Read-only subagents + single write point in the main session keeps the propose-then-apply gate airtight.
- Reuses the existing `find`-based scan + `pstatus` naming; no new zsh traps.

## Devil's Advocate

**If this fails, it will be because...** the acceptance run's verifiers still over-confirm — e.g. a plan whose target artifact exists on main for an unrelated reason. Mitigated: verdicts require BOTH a target artifact AND an implementation/merge commit, shown per-item at approval, and this run's apply authority is scoped to four named plans with shipped-confirmed verdicts only.
**The worst outcome would be...** archiving a still-relevant plan on a bad supersession call. Mitigated: no supersession archiving is authorized this run (report-only); archives are `git mv` (recoverable).

## Verdict

- [x] **Approve** — all 8 ACs met; the one MUST-FIX from the pre-merge reviewer (Stage 1 archive-candidate contradiction) was addressed; two nice-to-haves (stub routing wording, per-plan `superseded-by` scoping) also folded in. No Revise-level findings outstanding. Cleared to merge.
