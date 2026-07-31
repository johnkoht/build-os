# projects-cleanup — learnings

**Date:** 2026-07-31 · **Slug:** projects-cleanup · **Shipped via:** `/ship` (full workflow)

## What shipped

Extended `commands/projects.md` with a `# Cleanup Mode` section — the write-capable counterpart
to the read-only `/projects` table. Three stages: (1) deterministic scan/classify into
`stub`/`verify`/`clean`; (2) parallel **read-only** verifier subagents (one per `verify` plan) +
one cross-plan supersession agent; (3) one consolidated propose-then-apply change set (status
back-fills, supersede links, fast-follow extractions, archive `git mv`s). Zero information loss —
archive = move, supersede = annotate, sole deletion exception is an empty stub dir with per-item
approval. Runs directly on main (no branch/worktree — `plans/` is the sanctioned direct-commit
surface). First real run doubled as the acceptance test / one-time back-fill.

## Learnings

- **NEW_PATTERN — verifier subagents must be told what is NOT evidence.** Ship Phase 2.3 commits
  `plan.md`/`prd.md` to main *before any build*, so every plan looks partly-present in git. A
  naive "does the slug appear in git / do the plan files exist" verifier returns false
  `shipped-confirmed` for merely-planned work. Fix: the verifier prompt carries an explicit
  exclusion block — plan-artifact commits, plan-file existence, and bare `git log --grep` prose
  hits are NOT implementation evidence; `shipped-confirmed` must cite a real target artifact AND
  an implementation/merge commit. This was the pre-mortem's CRITICAL Risk 1 and the review's
  devil's-advocate; folding it into the prompt template (not just the pre-mortem doc) is what
  makes it stick.

- **NEW_PATTERN — `archive-candidate` is a Stage-2 outcome, not a Stage-1 bucket.** First draft
  classified terminal plans as `archive-candidate` at scan time "if a verifier confirmed it" — a
  Stage-2 result leaking into a deterministic Stage-1 rule. It left cleanly-shipped, no-drift
  plans unclassified (not stub/verify/clean) so they never reached the archive flow. Fix: route
  ALL terminal-status plans into Stage 2 as `verify` for confirmation; `archive-candidate` is
  then a *verdict outcome*. Lesson: a classification stage may only key off inputs it actually
  has at that stage.

- **REUSE — single-file doc-spec ships cleanest as author-then-reviewer, not N sequential
  developer subagents.** All 8 PRD tasks edited one file (`commands/projects.md`). Spawning a
  developer subagent per task would have serialized edits to the same file with merge friction.
  Authoring the whole section directly, then dispatching ONE focused reviewer against the PRD ACs
  (build → reviewer → fix), matched the quality gate with far less overhead.

- **REUSE — the two zsh scan traps held.** Reused the existing `find`-based enumeration and
  `pstatus` naming verbatim; the one new shell line (reference-grep) is glob-free. No
  `status=`/bare-`plans/archive/*` regressions. (commands/LEARNINGS.md.)

## Acceptance-test result

See the ship report / build-log. First run verified the six legacy plans, back-filled statuses,
and archived the confirmed-shipped ones — the deferred judgment calls (protocol-guardrails,
context-diet-globals, fast-follow candidates) were reported for builder decision, not auto-applied.
