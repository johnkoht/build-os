---
title: Plan Status Lifecycle — make plan.md status a maintained field
slug: plan-status-lifecycle
status: in-progress
created: 2026-07-31
has_pre_mortem: true
has_review: true
has_prd: true
---

# Plan Status Lifecycle — make plan.md status a maintained field

## Problem

Every plan in `plans/` reads `status: approved` forever — nothing in the pipeline advances status past approval. Evidence of "done" is scattered and contradictory: `profile-auto-load` and `skill-model-config` have all-complete prd.json but `approved` frontmatter; `worktree-guard` shipped (per git history and build-log) but its main-checkout prd.json still says all 7 tasks `pending` because task-status updates happened in the worktree copy and were never reflected back; `protocol-guardrails` has an empty `userStories` array; `context-diet-globals` is an empty directory. Frontmatter shape is also inconsistent — some plans lack `title`/`slug`/`created`.

Any tool that wants to list or groom plans (the upcoming `/projects` and `/projects cleanup`) is forced into heuristic detective work on every run unless status becomes a real, written field.

## Goal

Plan lifecycle status is recorded in `plans/{slug}/plan.md` frontmatter and maintained automatically by the existing pipeline: `/plan` writes `draft`, `/approve` sets `approved`, `/ship` sets `in-progress` at build start and `shipped` at finalize, and prd.json task statuses on the merged branch match reality. Terminal states `archived` and `superseded` (with `superseded_by: {slug}`) are defined for `/projects cleanup` to use.

## Approach

Define the vocabulary once, then make each existing command stamp its own transition — no new command, no new state file. The status lives only in plan.md frontmatter (single source of truth); prd.json remains task-level detail. The `shipped` stamp and prd.json sync happen in the worktree branch before the merge gate, so the merge itself carries the finalized state to main — no post-merge fixup on main needed.

Lifecycle: `draft → approved → in-progress → shipped`, plus terminal `archived` and `superseded` (requires `superseded_by: {slug}`). Legacy value `planned` is treated as `draft`.

Back-fill of the six existing plan directories is deliberately NOT in scope here — that is the first run of `/projects cleanup` (separate plan), which verifies before stamping. This plan only fixes the pipeline so drift stops accruing.

## Tasks

1. Document the lifecycle — add a short "Plan Status Lifecycle" section to `commands/plan.md` (the template's frontmatter block already says `status: draft`; add the full vocabulary and who owns each transition) so every command references one definition. Include the rule that `/plan` re-invocation only edits `draft` plans — on any other status it halts and asks, so an accidental `/plan {slug}` can't regress an in-progress or shipped plan.
2. `/approve` transition — `commands/approve.md` already sets `approved`; extend its step-2 status check to name the full vocabulary (`in-progress`/`shipped`/`archived`/`superseded` → explain and halt rather than silently re-approve).
3. `/ship` start transition — in `commands/ship.md` Phase 0 (build-log creation), set `status: in-progress` in plan.md frontmatter; update the Phase 0 status-routing table so `in-progress` → proceed (resume path, already implied by "re-run /ship — build-log detects state").
4. `/ship` finalize transition — in Phase 5 (between 5.4 `/wrap` and 5.6 merge gate), add a finalize step: set `status: shipped` in plan.md AND reconcile prd.json `userStories[].status` against the `/build` completion reports / build-log (Phase 4.1 already halts if tasks are incomplete, so at this point all should be `complete` — the step stamps any that /build passed but didn't persist), commit as part of the branch so the merge carries it. This is the worktree-guard bug fix.
5. `/build` standalone path — `commands/build.md` is also invoked directly (without `/ship`); add the same `in-progress` stamp at start and a completion note that final status stamping belongs to `/ship`/`/wrap`, with `/wrap` warning if plan.md status is stale.
6. `/wrap` check — add one row to the `commands/wrap.md` checklist: prd.json task statuses match the build's actual completion state, and plan.md status is `in-progress` (warn, don't block). Note the ordering carefully: `/wrap` runs at Phase 5.4, BEFORE the 5.5 finalize stamp — so `in-progress` is the CORRECT wrap-time value and must not warn; only `draft`/`approved` (stamp never fired) or a prd.json mismatch warrants a warning.
7. Verification — after the command edits, add a grep-based assertion pass (retrofit-check style): each edited command file contains its expected transition instruction (plan.md → lifecycle section, approve.md → full vocabulary, ship.md → both stamps, build.md → in-progress stamp, wrap.md → status row). Cheap, catches a missed wiring point before sync.
8. Sync — re-sync edited command files to `~/.claude/commands/` (delete targets + re-copy, per the known sync gotcha), and verify with a quick diff.

## Risks

- Ship resume paths skip phases (build-log state detection), so a stamp placed inside a skipped phase never fires: place stamps at phase entry/exit points that always execute on the happy path, and the `/wrap` check (task 6) catches any miss.
- `archived`/`superseded` defined but unused until `/projects cleanup` ships: acceptable — defining them here keeps the vocabulary in one place.
- Command-body edits silently not propagating to `~/.claude/commands/` (known gotcha): task 7 makes the sync + diff explicit.

On approval → /approve → /ship plan-status-lifecycle
