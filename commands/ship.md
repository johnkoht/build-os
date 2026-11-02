---
name: ship
description: Full plan-to-merge workflow. Pre-mortem → review → PRD → worktree → build → wrap → merge. Say /ship after approving a plan.
bucket: execution
---

# Ship

Automate the complete build workflow from approved plan to merged code. Say `/ship` and walk away. Pauses only at intelligent gates when human judgment is truly needed.

**Relationship to /build**: Ship is end-to-end (plan → merge). It calls `/plan-to-prd` and `/build` internally. Use `/build` directly when you have a PRD and worktree already set up.

## When to Use

- After approving a plan: say `/ship`
- Medium plans (3-5 steps): `/ship` or `/build` directly
- Large plans (6+ steps): `/ship` (mandatory full workflow)
- **3-5 step, low-risk plans**: `/ship lite {slug}` — skips pre-mortem and cross-model review; keeps PRD, worktree, build, wrap, and merge. Use when the plan is simple enough that risk analysis adds no value.

## Prerequisites

- Plan at `plans/{slug}/plan.md` with `status: approved` (or plan is in conversation)

---

## Worktree Guard (MANDATORY before Phase 4.1)

```bash
git_dir=$(git rev-parse --git-dir 2>/dev/null)
if [[ "$git_dir" == ".git" ]]; then
  echo "❌ In main repo. Create worktree first (Phase 3.1)."
  exit 1
fi
echo "✅ Worktree: $(git branch --show-current)"
```

> Note: This guard passes correctly from `.claude/worktrees/` paths — `git rev-parse --git-dir` returns an absolute `.../.git/worktrees/<name>` there, never the literal string `.git`.

---

## Pre-Flight Check

Read plan frontmatter and detect invocation mode:
- `status: idea/draft` → **HALT**: "Approve the plan first."
- `status: planned/approved` → proceed
- `status: in-progress` → proceed (resume path — the build-log detects where the prior run left off; the Phase 0 start stamp already fired, so leave status as-is)
- `status: archived/superseded` → **HALT**: terminal plan; new work needs a new plan.
- `status: shipped` → run the merge-boundary preflight below. A finalized feature branch may still await merge; never reset its status or rebuild completed tasks.
- **`/ship lite {slug}` detected** → set `lite=true`; bypass Phase 1.2 AND Phase 1.3 regardless of frontmatter flags
- `has_pre_mortem: true` → skip Phase 1.2 (only checked when `lite=false`)
- `has_review: true` → skip Phase 1.3 (only checked when `lite=false`)
- `has_prd: true` → skip Phase 2.2

**Lite detection**: inspect the invocation args. If the first arg is the literal keyword `lite`, set `lite=true` and treat the second arg as `{slug}`. The `lite` signal is a separate pre-flight condition — it is NOT a frontmatter flag and cannot be set by the model.

---

## Merge-boundary preflight (finalized plans only)

Resolve `bin/build-boundary` from the active Build OS snapshot (`BUILD_OS_HOME`, default `~/.local/share/build-os`); while developing Build OS, use the explicit isolated source root. Run:

```bash
python3 "$BUILD_OS_HOME/bin/build-boundary" inspect --plan "plans/$slug"
```

Use the resolved home in this snippet even when the environment variable was initially unset. A missing helper or nonzero exit is **INCOMPLETE**, never permission to rebuild. The contract and metadata fields are defined in `adapters/README.md`.

- `merged` or `terminal`: **HALT** as genuinely terminal; no rebuilding or status reset. Gitboss must verify freshness of the explicit mainline ref before reporting mainline completion.
- `merge-pending`: switch tool/worker context to the reported existing workspace, preserving its branch and `shipped` stamp. Resume **only** Phase 5.4 wrap and Phase 5.7 gitboss checks/explicit merge consent (refresh mainline, re-check diff/conflicts). Skip Phases 0–5.3 and the already-completed finalization stamp. Update the build log with the resumed harness and outcome.
- `incomplete`: stop with the diagnostic; reconstruct missing legacy evidence explicitly or review post-finalization source corrections and reconcile the saved boundary. Never infer merge from filenames or slug grep. Unmerged/dirty boundary and build-log evidence stays merge-pending and must be committed/rechecked before cleanup.

Declined/failed merge retains the workspace, branch, finalized commit and boundary record. Do not perform Phase 6 cleanup until inclusion is confirmed. This is a saved workflow boundary, not a new lifecycle status or a user approval token.

---

## Workflow

```
[PHASE 0] Initialize Build Log         → plans/{slug}/build-log.md
[PHASE 1] Pre-Build (main branch)
  1.1 Save Plan
  1.2 Run Pre-Mortem                   → GATE: CRITICAL risks      [skipped in lite mode]
  1.3 Run Cross-Model Review           → GATE: Structural blockers [skipped in lite mode]
[PHASE 2] Memory & PRD (main branch)
  2.1 Memory Review
  2.2 Convert to PRD                   → /plan-to-prd
  2.3 Commit Artifacts
[PHASE 3] Worktree Setup
  3.1 Create Worktree                  → EnterWorktree
  3.2 Switch to Worktree
[PHASE 4] Build (worktree branch)
  4.1 Execute PRD                      → GATE: Task failures
  4.2 Final Review                     → GATE: Major rework needed
[PHASE 5] Wrap & Report
  5.1 Create Memory Entry
  5.2 Update LEARNINGS.md
  5.3 Commit Implementation
  5.4 Verify with /wrap
  5.5 Finalize Status                  → status: shipped + prd.json sync (on branch, pre-merge)
  5.6 Generate Ship Report
  5.7 Merge Gate (via Gitboss)         → INTERACTIVE
[PHASE 6] Cleanup
  6.1 Remove Worktree & Branch         → ExitWorktree
```

---

## Phase 0: Build Log

Check for `plans/{slug}/build-log.md`:
- **No file** → create with slug + timestamp
- **Exists, incomplete** → append session marker, resume
- **Exists, COMPLETE** → confirm re-run before proceeding

Update at every phase start and complete.

**Stamp the start transition.** Set `status: in-progress` in `plans/{slug}/plan.md` frontmatter (from `approved`). This is the lifecycle start stamp (see `/plan` → Plan Status Lifecycle). It runs on the main branch and lands with the Phase 2.3 artifact commit; the Phase 3 worktree branches from that HEAD, so the branch carries `in-progress`. On a resume where status is already `in-progress`, leave it. Phase 0 always executes on the happy path, so this stamp never sits inside a skippable phase.

---

## Phase 1: Pre-Build

### 1.1 Save Plan
If plan is only in conversation, save to `plans/{slug}/plan.md` (slug = kebab-case of title).

### 1.2 Pre-Mortem
**Skipped in lite mode.**

Run `/pre-mortem` against `plans/{slug}/plan.md`. Save to `plans/{slug}/pre-mortem.md`.

| Condition | Action |
|-----------|--------|
| No CRITICAL risks | → Proceed |
| Any CRITICAL risk | → **PAUSE** |

### 1.3 Cross-Model Review
**Skipped in lite mode.**

Run `/review` against plan + pre-mortem. Save to `plans/{slug}/review.md`.

| Condition | Action |
|-----------|--------|
| No structural blockers | → Proceed |
| Structural blockers | → **PAUSE** |

---

## Phase 2: Memory & PRD

### 2.1 Memory Review
Search `memory/entries/` (last 14 days + plan keywords). Check `~/.claude/build/memory/collaboration.md`. Synthesize 3-5 actionable bullets for the PRD prompt.

### 2.2 Convert to PRD
Run `/plan-to-prd` with memory synthesis. Validates prd.json has name, branchName, tasks array.

### 2.3 Commit Artifacts
```bash
git add plans/{slug}/ && git commit -m "plan: {slug} - artifacts"
```

---

## Phase 3: Worktree Setup

### 3.1 Create Worktree
Use the native `EnterWorktree` tool. The worktree lands in `.claude/worktrees/{slug}` on a new branch.

```
EnterWorktree(name: "{slug}")
```

> Requires `worktree.baseRef: head` in settings.json (set by install.sh / task-8) so the worktree branches from local HEAD and includes the Phase 2.3 artifact commit — not from `origin/main`.

### 3.2 Switch
`EnterWorktree` changes the working context to the new worktree. Verify the worktree is active and the branch is correct before proceeding to Phase 4.

---

## Phase 4: Build

> **Fix-routing:** Fix requests that arise during or after execution → use `/hotfix` (mandatory reviewer + tests). Never apply ad-hoc patches mid-build.

### 4.1 Execute PRD
Run `/build` with PRD at `plans/{slug}/prd.md`.

| Condition | Action |
|-----------|--------|
| All tasks pass | → Proceed |
| Task fails (2 attempts) | → **PAUSE** |

### 4.2 Final Review

**Role model resolution**: Before dispatching, run `build-config role orchestrator` (bare command — it is PATH-installed; `bin/build-config` does not exist in project worktrees). If the command is not found, exits non-zero, or prints `inherit` → omit the Agent tool's `model` parameter entirely (the Agent tool has no `inherit` value; passing it fails the dispatch). Otherwise pass the printed value as the Agent tool's `model` parameter.

Dispatch orchestrator: Does implementation match PRD intent? All ACs met?

| Condition | Action |
|-----------|--------|
| READY | → Proceed |
| NEEDS_REWORK | → **PAUSE** |

---

## Phase 5: Wrap & Report

### 5.1 Memory Entry
Create `memory/entries/YYYY-MM-DD_{slug}-learnings.md`. Add index to `memory/MEMORY.md`.

### 5.2 LEARNINGS.md
Review completion reports for regressions, first-use patterns, non-obvious decisions. Update relevant files.

### 5.3 Commit
```bash
git add -p && git commit -m "feat: {slug} - implementation"
```

### 5.4 /wrap
Run `/wrap`. Warnings → note and proceed. Failures → fix first.

> At this point plan.md status is still `in-progress` — that is the CORRECT wrap-time value (the `shipped` stamp is the next step, 5.5). `/wrap` must not warn on it.

### 5.5 Finalize Status (on branch, pre-merge)

Stamp the finalized state ON the worktree branch so the merge carries it to main — no post-merge fixup needed:

1. **plan.md** — set `status: shipped` in `plans/{slug}/plan.md` frontmatter (from `in-progress`).
2. **prd.json** — reconcile `plans/{slug}/prd.json`: set every `userStories[].status` to `"complete"` (and `passes: true`) to match the `/build` completion reports / build-log, and update `metadata.completedTasks`. Phase 4.1 already halts unless all tasks passed, so at finalize they should all be complete; this step stamps any that `/build` passed but didn't persist. **This is the worktree-guard prd.json drift fix** — reconciling on the branch means the merge carries accurate task statuses to main.
3. **Commit on the branch**: `git commit -m "chore(ship): finalize {slug} — status shipped + prd.json reconciled"`.

This runs AFTER 5.4 (`/wrap` sees the correct `in-progress`) and BEFORE the 5.7 merge gate. Placing it at a phase that always executes on the happy path keeps the stamp off any skippable/resume branch.

**Persist the merge boundary before asking for merge.** After the finalization commit, run the resolved helper:

```bash
python3 "$BUILD_OS_HOME/bin/build-boundary" capture --plan "plans/$slug" --base "$worktree_base_commit" --mainline "$mainline_ref" --harness "$active_harness"
```

`worktree_base_commit` is the intended committed HEAD recorded at Phase 3; `mainline_ref` is the explicit local target ref (for example `refs/heads/main`), never the feature branch; `active_harness` is `claude`, `codex`, or `pi`. Save JSON only after exit 0 to `plans/{slug}/merge-boundary.json`; do not replace valid evidence with failed output. Append its workspace/branch/base/finalized commit/mainline/harness to build-log and commit the record plus log. The finalization SHA intentionally precedes this evidence commit. Then continue to the merge consent gate. `capture` only diagnoses and emits metadata; it neither writes files nor grants consent.

### 5.6 Ship Report
```markdown
# Ship Complete: {slug}

| Tasks | Quality Gates | Iterations | Commits |
|-------|--------------|------------|---------|
| N/N   | ✓ All passed | N          | N       |
```

### 5.7 Merge Gate

**Role model resolution**: Before dispatching, run `build-config role gitboss` (bare command — it is PATH-installed; `bin/build-config` does not exist in project worktrees). If the command is not found, exits non-zero, or prints `inherit` → omit the Agent tool's `model` parameter entirely (the Agent tool has no `inherit` value; passing it fails the dispatch). Otherwise pass the printed value as the Agent tool's `model` parameter.

Dispatch gitboss for: pre-merge checks → diff review → builder prompt → merge → version decision.

---

## Phase 6: Cleanup

Only after confirmed mainline inclusion (not a shipped stamp or declined/failed merge), use the native `ExitWorktree` tool to remove the worktree and its branch:

```
ExitWorktree(action: "remove")
```

---

## Phase 7: Fresh-Session Nudge

Follow-up work after a ship — UI nitpicks, polish, small tweaks — is a different loop with a much smaller context budget than the ship itself. Continuing in this session pays the ship's context tax (re-injected skill bodies, large file reads, the whole transcript) on every small edit.

End the ship by recommending a clean break:

> ✅ Shipped. For follow-up tweaks/nitpicks, I'd recommend starting a **fresh chat** (`/clear`) — this session is carrying the full ship context and will bloat fast on small edits.
>
> Want me to write a **handoff doc** first so the new session starts with what it needs?

If the user says yes, write `plans/{slug}/handoff.md` with:
- **What shipped** — one paragraph + link to the PRD
- **Surface map** — which file owns which UI surface / area (so the fresh session jumps straight to the right file instead of re-discovering)
- **How to preview** — branch, dev command, route
- **Open punch list** — known-rough edges to revisit
- **Conventions** — design tokens / component patterns, or a pointer to the relevant `PROFILE.md`

Don't generate it unprompted — a clean ship with little follow-up doesn't need one.

---

## Recovery

| Phase | Failure | Recovery |
|-------|---------|----------|
| 1.2 | CRITICAL risk | Address → `/ship resume` |
| 1.3 | Blockers | Address → `/ship resume` |
| 2.2 | PRD fails | Run `/plan-to-prd` manually |
| 4.1 | Task fails | Resume via `/build` |
| 5.7 | Merge conflicts | Resolve or create PR |
| Any stall | Re-run `/ship {slug}` — build-log detects state |
