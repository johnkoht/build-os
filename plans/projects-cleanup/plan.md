---
title: /projects cleanup — verified grooming of the plan portfolio
slug: projects-cleanup
status: in-progress
created: 2026-07-31
has_pre_mortem: true
has_review: true
has_prd: true
depends_on: projects-command
---

# /projects cleanup — verified grooming of the plan portfolio

## Problem

Even with the lifecycle maintained going forward, the portfolio needs periodic grooming and a one-time back-fill: six existing plans carry wrong or missing status, shipped plans clutter the working set, some plans may be superseded by later ones, and fast-follow items live buried in build-logs and backlog.md files (`protocol-guardrails/backlog.md`, the pattern that spawned `profile-auto-load-followups`) where they're invisible. Stamping statuses without verification would just codify guesses — "done" claims need checking against git history and the actual codebase.

## Goal

`/projects cleanup` audits every plan with subagent verification, then presents one consolidated proposal — status corrections, supersede links, archive moves, and extracted fast-follow draft plans — and applies it only on approval. Zero information loss: nothing is deleted, only moved, annotated, or extracted. The first run doubles as the back-fill that corrects all current plans.

## Approach

Extend `commands/projects.md` with a `cleanup` mode (same command file — shares the scan and drift rules from `/projects`; avoids colliding with the existing `/cleanup` skill, which grooms context files, not plans). Follow the `/cleanup` skill's propose-then-apply contract: audit → show full change set → apply on explicit approval.

Three stages:

**Stage 1 — scan (inline, cheap).** Run the `/projects` scan to classify plans: `clean` (no drift, non-terminal, skip), `verify` (drift warning or claims completion), `stub` (no plan.md), `archive-candidate` (verified terminal).

**Stage 2 — verify (parallel subagents).** For each `verify` plan, spawn a read-only Explore/general-purpose subagent that loads the plan's goal + acceptance criteria and confirms against reality: does the described artifact exist on main (files, hooks, command sections), does git history show the merge, does the build-log conclude shipped? Each returns a structured verdict: `shipped-confirmed` / `partially-done (open items: …)` / `not-done` / `superseded-by {slug}`, with evidence (commits, file paths). A separate single subagent does the cross-plan pass — comparing goals across all plans to flag duplicates/supersession — since that judgment needs all plans in one context, not one plan each. Subagents are read-only; all writes happen in stage 3 from the main session.

**Stage 3 — propose, then apply.** Consolidate into one proposal grouped by action: status stamps (with evidence line each), `superseded_by` links, fast-follow extractions (each open item found in a shipped plan's build-log/backlog → keep-open, extract to new `plans/{new-slug}/plan.md` draft stub with `parent_plan:` link, or drop — builder decides per item), archive moves (`git mv plans/{slug} plans/archive/{slug}` for terminal plans), and stub dispositions (e.g. delete-or-keep the empty `context-diet-globals` dir — builder call). Apply after approval, then re-run `/projects` to show the clean table as confirmation, and commit.

## Tasks

1. Add the `cleanup` mode section to `commands/projects.md` — trigger on the `cleanup` argument, propose-then-apply contract stated up front, zero-deletion rule (archive = move, supersede = annotate; sole exception: an empty stub directory may be deleted with explicit per-item builder approval). State the execution context explicitly: cleanup applies its changes directly on main in the shared checkout — `plans/` is the sanctioned direct-commit surface (isolation-guard allowlists it) and worktree-guard blocks branch creation there, so the command must NOT attempt a branch or worktree.
2. Stage 1 classification rules — map `/projects` drift warnings to `clean`/`verify`/`stub`/`archive-candidate` deterministically.
3. Stage 2 verification subagent spec — the per-plan prompt template (inputs: plan goal, ACs, slug; required checks: files on main, git log, build-log conclusion; output: structured verdict + evidence), read-only constraint, parallel dispatch in one message.
4. Stage 2 cross-plan subagent spec — duplicate/supersession detection prompt (inputs: all plan titles + goals + verdicts; output: candidate pairs with rationale).
5. Fast-follow extraction procedure — where to look (build-log open items, backlog.md, review.md deferred items), the per-item three-way choice (keep open / extract stub / drop), and the extracted-stub template (standard plan.md frontmatter, `status: draft`, `parent_plan:` link, `On approval` footer). Standardize on `parent_plan:` going forward; treat the existing `parent_prd:` key (used by `profile-auto-load-followups`) as a legacy synonym wherever either is read.
6. Archive mechanics — create `plans/archive/` on first use, `git mv` the whole directory, leave frontmatter status as the terminal value; confirm `/projects` renders archived plans as a summary count.
7. Proposal + apply format — the consolidated diff-style summary layout, per-item approval for fast-follows vs. bulk approval for status stamps, post-apply `/projects` re-render and commit step.
8. Sync to `~/.claude/commands/` (delete + re-copy), then run the first real cleanup against the six current plans as the acceptance test: expect `profile-auto-load`, `profile-auto-load-followups`, `skill-model-config`, `worktree-guard` → shipped-verified (worktree-guard's prd.json corrected to complete); `protocol-guardrails` → verdict from evidence (empty userStories needs the subagent's judgment); `context-diet-globals` → stub disposition.

## Risks

- Subagent false "shipped-confirmed" (plausible-looking evidence, wrong conclusion): verdicts must cite concrete commits/paths, the proposal shows evidence per item, and the builder approves before any write — nothing auto-applies.
- Fast-follow extraction spawning plan clutter: extraction is opt-in per item with "drop" as an explicit choice; stubs are `draft` and visible in `/projects`, so they face review pressure rather than hiding in build-logs.
- Archive moves breaking references (memory entries, other plans' `parent_prd` links point at `plans/{slug}/…`): stage 3 greps `memory/` and `plans/` for path references to moved slugs and includes needed link updates in the proposal.
- prd.json edits on main for already-merged plans are history rewrites of a sort: they're forward corrections committed as `chore(plans): back-fill statuses`, not amendments to shipped commits — acceptable.

On approval → /approve → /ship projects-cleanup
