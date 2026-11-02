---
name: approve
description: User-only gate. Marks the pending plan approved and prints the next-step menu. An agent cannot approve its own plan; explicit user invocation is required.
bucket: planning
---

# Approve

**Runtime:** Resolve `BUILD_OS_HOME` to an absolute path (default `$HOME/.local/share/build-os`), then load `$BUILD_OS_HOME/build/runtime.md` and the explicitly selected adapter before this workflow; preserve the original invocation arguments.

Mark the current draft plan as approved and surface the next-step menu. This skill is user-only: an agent suggestion or dispatch cannot approve a plan. Use the selected adapter’s Confirm intent operation to verify explicit user invocation of Build OS approve; if user origin cannot be established, stop for a direct user handoff.

## Behavior

### 1. Find the plan

Look for `plans/{slug}/plan.md` — the most recently written or discussed plan.

- **Plan exists on disk** → proceed to step 2.
- **Plan exists only in conversation** → save it to `plans/{slug}/plan.md` first using the template from `/plan` (frontmatter: title, slug, status: draft, created: today, has_pre_mortem/has_review/has_prd: false; body: Problem, Goal, Approach, Tasks, Risks; closing line: `On approval → /approve → /ship {slug}`), then proceed to step 2.
- **No plan found** → say: "No pending plan found. Run `/plan` to create one first."

### 2. Check current status

Match against the full lifecycle vocabulary (defined in `/plan` → Plan Status Lifecycle):

- `status: approved` already → skip to step 4 (idempotent path).
- `status: draft` or `status: planned` (legacy `planned` == `draft`) → proceed to step 3.
- `status: in-progress` → **HALT**: this plan is already being shipped/built. Explain and do not re-approve — approval already happened; use `/ship resume` if a build stalled.
- `status: shipped` → **HALT**: this plan is finalized; use `/ship` merge-boundary checks for a pending merge. A genuinely merged plan needs a NEW plan, not re-approval.
- `status: archived` → **HALT**: this plan is terminal (archived). Explain; do not re-approve — create a fresh plan if the work is being revived.
- `status: superseded` → **HALT**: this plan was superseded (see its `superseded_by`). Explain; approve the superseding plan instead.

### 3. Approve the plan

Update `plans/{slug}/plan.md` frontmatter: set `status: approved`.

Do not change any other frontmatter fields. Do not modify the plan body.

### 4. Print the next-step menu

```
Plan approved: {slug}

Next steps — pick one:

  /ship            Full workflow (pre-mortem → review → PRD → worktree → build → wrap → merge)
  /ship lite       Lightweight (3-5 steps, low-risk — skips pre-mortem + review)
  /build           Execute directly (use when PRD + worktree already exist)
```

If the plan was already approved (idempotent path), prepend:

```
Plan {slug} is already approved.
```

then print the menu above.

---

## What This Skill Does NOT Do

- Does not implement anything
- Does not invoke `/ship`, `/build`, or any other skill automatically
- Does not modify the plan body, tasks, or any file other than the plan frontmatter
- Does not run on agent-generated approval — requires explicit user invocation through the selected adapter
