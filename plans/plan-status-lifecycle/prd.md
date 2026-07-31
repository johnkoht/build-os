# PRD: plan-status-lifecycle

## Goal

Make `plans/{slug}/plan.md` `status` a field the existing pipeline maintains automatically (`draft → approved → in-progress → shipped`, plus terminal `archived`/`superseded`), and reconcile prd.json task statuses on the merged branch so `/projects` tooling can trust written state instead of running heuristics.

## Scope note

Tasks 1-7 (source edits + verification) are the buildable, pre-merge deliverable and are tracked in prd.json. Plan task 8 (re-sync edited command files to `~/.claude/commands/`) is a post-merge deployment step executed by the ship flow after the merge to main — it is not a pre-merge userStory, so prd.json can be legitimately all-complete at the finalize/merge gate.

## Tasks

### task-1 — Document the lifecycle in commands/plan.md
Add a "Plan Status Lifecycle" section defining the full vocabulary and who owns each transition, plus a drafts-only re-invocation rule (`/plan {slug}` halts on any non-`draft` status rather than regressing it). Legacy `planned` == `draft`.
**AC:**
- commands/plan.md contains a section headed "Plan Status Lifecycle" naming all six states: draft, approved, in-progress, shipped, archived, superseded.
- The section states `superseded` requires a `superseded_by: {slug}` field and that legacy `planned` is treated as `draft`.
- The `/plan` re-invocation rule halts (asks) when status is not `draft`.

### task-2 — Extend /approve status check in commands/approve.md
Step 2's status check names the full vocabulary: `in-progress`/`shipped`/`archived`/`superseded` → explain and halt rather than silently re-approve.
**AC:**
- commands/approve.md step 2 enumerates in-progress, shipped, archived, superseded and halts with an explanation on each.
- draft/planned → approve path and idempotent already-approved path are preserved.

### task-3 — /ship start transition in commands/ship.md
Phase 0 sets `status: in-progress` in plan.md; the pre-flight status-routing adds `in-progress → proceed (resume)`.
**AC:**
- ship.md Phase 0 instructs stamping plan.md `status: in-progress`.
- Pre-flight routing lists `in-progress` → proceed (resume path).

### task-4 — /ship finalize transition in commands/ship.md
Between 5.4 (`/wrap`) and the merge gate, add a finalize step: set `status: shipped` in plan.md AND reconcile prd.json `userStories[].status` against /build completion, committed on the branch so the merge carries it.
**AC:**
- ship.md has a finalize step positioned after /wrap and before the merge gate.
- It stamps `status: shipped` in plan.md and reconciles prd.json task statuses, committed on the worktree branch pre-merge.
- The workflow phase list/diagram reflects the new step.

### task-5 — /build standalone stamp + completion note in commands/build.md
Standalone `/build` stamps `status: in-progress` at start; a completion note states final status stamping belongs to `/ship`/`/wrap` (build does not set `shipped`).
**AC:**
- build.md instructs stamping plan.md `status: in-progress` at start of a standalone run.
- build.md notes that `/build` does not set `shipped`; final status stamping belongs to `/ship` finalize (and `/wrap` flags staleness).

### task-6 — /wrap checklist row in commands/wrap.md
Add one checklist row: prd.json task statuses match build completion AND plan.md status is `in-progress`. Warn (never block) only on `draft`/`approved` (stamp never fired) or prd.json mismatch — `in-progress` is the CORRECT wrap-time value and must NOT warn.
**AC:**
- wrap.md checklist has a row covering plan.md status + prd.json/completion sync.
- The row's Pass condition treats `in-progress` as correct (no warning); warns on draft/approved or prd.json mismatch.
- Severity is ⚠️ (warn), never ✗.
- Output table includes the new row.

### task-7 — Grep-based verification pass
After the edits, a grep assertion pass confirms each edited file contains its expected transition instruction.
**AC:**
- A grep assertion passes for each of the five files (plan.md lifecycle section, approve.md full vocabulary, ship.md both stamps, build.md in-progress stamp, wrap.md status row).
- Results recorded (pass/fail per file).
