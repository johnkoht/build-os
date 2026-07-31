---
title: /projects Command — status table of all plans with drift warnings
slug: projects-command
status: in-progress
created: 2026-07-31
has_pre_mortem: false
has_review: true
has_prd: false
depends_on: plan-status-lifecycle
---

# /projects Command — status table of all plans with drift warnings

## Problem

There is no way to see the state of the plan portfolio at a glance. Answering "what's in flight, what's done, what's stale?" today means opening each `plans/{slug}/` directory and cross-referencing plan.md frontmatter, prd.json, build-log.md, and git history by hand — and the frontmatter is currently wrong for most shipped plans, so even that manual read misleads.

## Goal

Typing `/projects` prints a grouped, readable table of every plan (Draft / Approved / In Progress / Shipped / Archived / Superseded) with per-plan detail — title, created date, artifact flags, task progress — plus a ⚠️ drift column whenever frontmatter disagrees with cheap corroborating evidence. It ends with a short next-actions menu (dig into a plan, run `/projects cleanup`) so it doubles as the entry point for grooming.

## Approach

A new `commands/projects.md` slash command, read-only, deterministic-first: the command body instructs specific shell one-liners (frontmatter extraction, prd.json task counts via python3/jq, `grep` for a shipped marker in build-log.md, `git log --oneline --grep {slug}` for merge evidence) rather than open-ended "read all the plans" — fast, cheap, and consistent between runs. The model's job is only to run the checks, assemble the table, and phrase the warnings.

Trust-but-verify: frontmatter status is the primary grouping key (per plan-status-lifecycle), but each row is cross-checked against prd.json completion, build-log ship markers, and git evidence. Disagreement never silently reclassifies a plan — it renders as ⚠️ with a one-clause explanation and a pointer to `/projects cleanup`. This is what carries the command through the transition period before back-fill, and what catches future drift.

The `cleanup` argument is recognized but implemented in the separate `projects-cleanup` plan; for now `/projects cleanup` prints "not yet available" if that plan hasn't shipped. Splitting keeps this plan small and low-risk (`/ship lite` candidate).

## Tasks

1. Create `commands/projects.md` — frontmatter (name, description, bucket: mechanical, read-only framing), scan procedure over `plans/*/` and `plans/archive/*/`, explicit shell snippets for each signal, and hard rule: no writes, no fixes, warnings only.
2. Define the table format — grouped by status in lifecycle order; columns: slug, title, created, artifacts (`PM ✓ R ✓ PRD ✓`), tasks (`5/7` from prd.json), ⚠️ drift note. One summary line at top (e.g. "6 plans: 1 draft, 2 in progress, 3 shipped"). Archived/superseded plans render as a single summary count line by default (full rows only on `/projects all`), keeping the table focused on the working set.
3. Edge-case handling — directory with no plan.md (render as `⚠️ empty/stub`, e.g. `context-diet-globals`), missing prd.json (`—`), empty `userStories` (`0 tasks ⚠️`), unknown status value, legacy `planned`, missing title/created (fall back to dir name, `?`), `plans/archive/` not yet existing (skip silently), and jq-absent machines (shell snippets use python3 for JSON, matching what's guaranteed on the platform, or degrade the tasks column to `—`).
4. Drift rules — enumerate the checks precisely: frontmatter pre-`shipped` but prd.json all-complete; frontmatter pre-`shipped` but build-log/git shows merge; frontmatter `shipped` but no git evidence; `superseded` without `superseded_by`. Each maps to a fixed one-clause warning string.
5. Next-actions footer — after the table: "Ask me about any plan for detail" and "`/projects cleanup` to verify + groom" (with a note when drift warnings are present that cleanup will resolve them).
6. Sync `commands/projects.md` to `~/.claude/commands/` (delete + re-copy) and verify `/projects` resolves; run it once against the real `plans/` dir and eyeball the output against known ground truth (worktree-guard shipped, context-diet-globals empty).

## Risks

- Heuristic false positives (e.g. `git log --grep {slug}` matching an unrelated commit): warnings are phrased as "evidence suggests", never auto-reclassify; cleanup mode does the real verification.
- Table bloat as plan count grows: grouped-by-status layout with one line per plan scales fine to dozens; archived plans summarized as a count line unless asked.
- Depends on plan-status-lifecycle vocabulary: ship that first; until back-fill runs, most rows will carry ⚠️ — that's correct behavior, not a bug, and motivates the cleanup run.

On approval → /approve → /ship projects-command
