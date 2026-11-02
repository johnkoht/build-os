---
name: build
description: Execute an existing PRD autonomously with Orchestrator + Reviewer. Use when you have a PRD and worktree already set up.
bucket: execution
---

# Build (Execute PRD)

**Runtime:** Resolve `BUILD_OS_HOME` to an absolute path (default `$HOME/.local/share/build-os`), then load `$BUILD_OS_HOME/build/runtime.md` and the explicitly selected adapter before this workflow; preserve the original invocation arguments.

Autonomously execute a PRD by dispatching subagents for each task, with two distinct roles: **Orchestrator** (senior engineering manager) and **Reviewer** (senior engineer).

**Relationship to /ship**: `/ship` calls this internally after PRD creation and worktree setup. Use `/build` directly when you have a PRD and worktree already set up.

## Prerequisites

- PRD exists at `plans/{slug}/prd.md`
- Task list exists at `plans/{slug}/prd.json`
- Working branch in a verified isolated worktree (required before source edits)

---

## Phase 0: Orient & Understand

**Read these first (MANDATORY)**:
1. `$BUILD_OS_HOME/build/AGENTS.md` — skills index, agent roles
2. `memory/MEMORY.md` — recent decisions and learnings
3. `$BUILD_OS_CONFIG_HOME/collaboration.md` — personal preferences
4. `plans/{slug}/plan.md` — original plan
5. `plans/{slug}/prd.md` — problem statement, goal, tasks
6. `plans/{slug}/prd.json` — structured task list with dependencies
7. LEARNINGS.md in directories the PRD touches

**Stamp the start transition (standalone runs).** When `/build` is invoked directly — NOT from `/ship` (which already stamped at its Phase 0) — set `status: in-progress` in `plans/{slug}/plan.md` frontmatter (see `/plan` → Plan Status Lifecycle). Skip if it is already `in-progress`. `/build` does NOT advance status any further than this.

**Recon Check (MANDATORY)**: For each task, verify it's not already done:
- Check if proposed output files already exist
- Grep for proposed function/class names
- Verify ACs aren't already met by existing code

Output a recon report:
```markdown
## Recon Report
| Task | Status | Evidence |
|------|--------|----------|
| task-1 | PHANTOM | already implemented at src/auth.ts:47 |
| task-2 | CONFIRMED | no existing implementation |
| task-3 | PARTIAL | exists but missing one feature |
```

PHANTOM/PARTIAL tasks → surface to builder before proceeding. Do NOT execute phantom tasks without builder decision.

---

## Phase 1: Pre-Mortem

Identify risks for THIS PRD before dispatching any subagent.

Risk categories:
1. **Context gaps** — What will subagents be missing? Which files/patterns must be in the prompt?
2. **Reimplementation risk** — Any task risks rebuilding something that exists?
3. **Backward compatibility** — Will changes break existing functionality?
4. **Test complexity** — Tricky scenarios to anticipate? Mocking challenges?
5. **Dependency ordering** — Task sequence correct? Any depends-on missing?
6. **Scope drift** — Any AC ambiguous enough to cause over/under-implementation?
7. **Integration risk** — Where do new components touch existing systems?
8. **Documentation debt** — What docs will become stale?

Present risks + mitigations to builder. Wait for approval before proceeding.

---

## Phase 2: Task Execution Loop

> Fix requests during execution → `/hotfix` (mandatory reviewer + tests), never ad-hoc patches.

> **Decision capture:** When a builder ruling lands mid-build that supersedes or refines a documented rule, append it to `plans/{slug}/working-memory.md` `## Decision Ledger` immediately — entry format and ledger-worthiness threshold per the working-memory template in `commands/plan-to-prd.md` (do not restate them here). Drain every `open` entry before the build completes: fold the ruling into the affected PROFILE.md/LEARNINGS.md now — updating EVERY statement of the old rule, not just one — or attach it as an AC to the next relevant task; then mark the entry `folded`.

For each pending task (in dependency order):

### Step 1: Prepare Context (Orchestrator)

- **Follow AGENTS.md `auto_load` procedure** for the task's target files. Attach loaded PROFILE.md bodies to the developer prompt below (Layer 4).
- Read completed tasks: what's been built, patterns established
- Identify files the subagent should read first (exact paths)
- Check which pre-mortem mitigations apply
- Check LEARNINGS.md in directories the subagent will touch
- Read `plans/{slug}/working-memory.md` for cross-task knowledge

### Step 2: Craft Subagent Prompt

```markdown
You are implementing Task [ID] from the [plan-name] PRD.

**PRD Goal**: [1 sentence]
**Task ID**: [id]
**Title**: [title]
**Description**: [full description from prd.json]

**Acceptance Criteria**:
- [criterion 1]
- [criterion 2]

**Working Memory**: Before starting, read `plans/{slug}/working-memory.md`.
After completing, add entries to relevant sections. If nothing new: write NOTHING_NOVEL — Task N.

**Context - Read These Files First**:
1. `plans/{slug}/working-memory.md` — cross-task knowledge
2. [domain expertise profiles loaded via auto_load — attached above as Layer 4]
3. [specific files relevant to this task] — [why]

**Important Patterns**:
- [Pattern]: See [specific file]

**Reuse & Design**: Use existing services, helpers, and abstractions. Do not reimplement what exists.

**Docs vs. shipped code**: Documented rules (PROFILE/LEARNINGS lines, rules quoted in ACs) are claims, not ground truth. If an acceptance criterion contradicts shipped code, or a loaded PROFILE/LEARNINGS line appears superseded, STOP and report "this AC is wrong" with concrete evidence — the file path + observed behavior, or a dated superseding ruling. Do not silently comply. Do not rewrite the AC yourself: the orchestrator adjudicates.

**Pre-Mortem Mitigations Applied**:
- [Mitigation 1]

**Quality Gates**: [from project AGENTS.md (or existing CLAUDE.md) QUALITY_GATES]

After implementation:
1. Run quality gates (must pass)
2. Commit: "type(scope): description"
3. Report commitSha; the orchestrator marks plans/{slug}/prd.json complete only after independent review.

**Post-Task Signals**:
REUSE / MISSING_CONTEXT / NEW_PATTERN / BLOCKER_RESOLVED / NOTHING_NOVEL / OTHER
(at least one — NOTHING_NOVEL is the expected default)

Proceed.
```

**Role dispatch**: Use the selected adapter’s Dispatch role operation for `reviewer` (Steps 3 and 5) and `developer` (Step 4), with Load context, the absolute workspace and task ID. Resolve the role model through that adapter; errors inherit by omitting the override. Missing independent execution is a separate blocker. Run one task/worker at a time.

### Step 3: Reviewer Pre-Work Sanity Check

Validate the task prompt: AC clear and testable? Context sufficient? Dependencies available?

If **NEEDS REFINEMENT** → refine prompt, then dispatch developer.

### Step 4: Dispatch Developer Subagent

Wait for completion report (Completed, Files Changed, Documentation Updated, Quality Checks, Commit, Model, Signals).

### Step 5: Reviewer Code Review

Technical review, AC review, quality check (DRY/KISS), reuse check, documentation review, quality gates.

**If APPROVED** → proceed.
**If ITERATE** → dispatch developer with structured feedback. Repeat until APPROVED; after two failed attempts, pause and re-examine the task/context with the builder.

### Step 5.5: Documentation Synthesis

Before marking complete — did the developer's report reveal an undocumented pattern or first-use? If yes, send back with targeted note before marking complete.

### Step 6: Update Tracking

Mark task complete in `plans/{slug}/prd.json`.
Output `[DONE:N]` after each task.

---

## Phase 3: Holistic Review & Close

> **Status stamping:** `/build` does NOT set `shipped`. Final status stamping belongs to `/ship` Phase 5 finalize, which also reconciles prd.json and carries the state through the merge. For a standalone `/build`, run `/wrap` before merging — it warns if plan.md status is stale (still `draft`/`approved`), i.e. the `in-progress` start stamp never fired.

### Holistic Review

1. Does this solve the PRD's problem statement?
2. Anything missing that the task-level ACs didn't cover?
3. Any docs now stale?
4. Decision Ledger drained — no `open` entries left in `plans/{slug}/working-memory.md`?

### Memory Entry (MANDATORY before final report)

Create `memory/entries/YYYY-MM-DD_{slug}-learnings.md`:
1. Metrics (tasks, success rate, iterations, tests added)
2. Pre-mortem effectiveness (risks materialized?)
3. What worked / what didn't (+/-)
4. Recommendations (continue/stop/start)
5. Follow-ups (refactor items, doc gaps)

Add index line to `memory/MEMORY.md`.

### Final Report

```markdown
# PRD Complete: {slug}

**Status**: ✅ N/N tasks complete
**Quality**: N% first-attempt | N iterations
**Tests**: N passing (+N added)

## Deliverables
- [Feature] — description

## Key Learnings
1. [Learning] — [Evidence]

## Recommendations
- **Continue**: [patterns that worked]
- **Stop**: [patterns to change]
- **Start**: [new practices]

## Refactor Items
- plans/refactor-[name]/plan.md — [summary]
```
