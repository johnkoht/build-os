# PRD: /projects cleanup — verified grooming of the plan portfolio

**Slug:** projects-cleanup · **Target file:** `commands/projects.md` (single file — extend with a `cleanup` mode) · **Sync target:** `~/.claude/commands/projects.md`

## Goal

Extend `commands/projects.md` with a `cleanup` mode: a three-stage, propose-then-apply grooming flow (scan → parallel read-only verifier subagents → consolidated proposal applied only on approval) that back-fills plan statuses, adds supersede links, extracts fast-follows, and archives terminal plans — with zero information loss. The first real run doubles as the acceptance test.

## Domain notes (read before editing)

- `commands/LEARNINGS.md` — zsh scan traps (bare-glob nomatch aborts loop → use `find`; `status` is a read-only zsh var → use `pstatus`); sync reads BODY from the existing target (delete target before re-sync).
- The cleanup mode writes to `plans/` on main in the shared checkout — `plans/` is the sanctioned direct-commit surface (isolation-guard allowlists it; worktree-guard blocks branch creation there). The command must NOT attempt a branch/worktree.
- Reuse the existing `/projects` `find`-based enumeration and `pstatus` naming verbatim.

---

## Tasks

### Task 1 — Add the `cleanup` mode section + contract
**File:** `commands/projects.md`

Add a top-level `## Cleanup Mode` section triggered by the `cleanup` argument. State up front: propose-then-apply contract (audit → show full change set → apply only on explicit approval); zero-deletion rule (archive = move via `git mv`, supersede = annotate frontmatter; sole exception: an empty stub directory may be deleted with explicit per-item builder approval); execution context — cleanup applies changes directly on main in the shared checkout because `plans/` is the sanctioned direct-commit surface, and the command MUST NOT create a branch or worktree (worktree-guard would deny it).

**Acceptance Criteria:**
- A `## Cleanup Mode` (or equivalently-named) section exists in `commands/projects.md`, triggered on the `cleanup` arg.
- The section explicitly states the propose-then-apply contract, the zero-deletion rule with the single empty-stub exception, and the "no branch/worktree — direct commit on main via the `plans/` allowlist" execution context.

### Task 2 — Stage 1 classification rules
**File:** `commands/projects.md`

Map the `/projects` scan/drift signals deterministically to four buckets: `clean` (no drift, non-terminal → skip), `verify` (drift warning OR claims completion → needs a subagent), `stub` (no `plan.md`), `archive-candidate` (verified terminal). Reference the existing Drift Rules table so the mapping is unambiguous.

**Acceptance Criteria:**
- Stage 1 defines all four buckets and the deterministic signal → bucket mapping, referencing the existing `/projects` drift signals.
- The mapping is deterministic (no "read the whole plan" judgment at stage 1).

### Task 3 — Stage 2 per-plan verifier subagent spec (CRITICAL: plan-artifact exclusion)
**File:** `commands/projects.md`

Specify the per-plan read-only verifier: prompt template with inputs (plan goal, ACs, slug), required checks (do the plan's TARGET files/hooks/command-sections exist on main; does git history show a `feat`/`fix`/merge IMPLEMENTATION commit; does the build-log conclude shipped/merged), structured output verdict (`shipped-confirmed` / `partially-done (open items: …)` / `not-done` / `superseded-by {slug}`) with cited evidence (concrete target paths + implementation/merge commit hashes), read-only constraint, and parallel dispatch in one message.

**CRITICAL exclusion clause (pre-mortem Risk 1 / review devil's-advocate):** The template MUST explicitly direct the verifier at IMPLEMENTATION evidence ONLY and state that the following are NOT evidence of shipping: `plan: {slug} - artifacts` commits (ship Phase 2.3 commits plan.md/prd.md BEFORE any build), the existence of plan.md/prd.md/review.md themselves, and bare slug mentions in unrelated commit prose (e.g. `git log --grep {slug}` matching a commit that only says "until {slug} ships"). A verdict of `shipped-confirmed` must cite a real target artifact + implementation/merge commit, never a plan-artifact commit.

**Acceptance Criteria:**
- The per-plan template lists exact inputs, required checks, the four-value structured verdict, and the evidence-citation requirement.
- The template contains an explicit "NOT implementation evidence" exclusion naming plan-artifact commits, plan.md/prd.md existence, and bare slug-grep prose matches.
- Read-only constraint and parallel single-message dispatch are stated.

### Task 4 — Stage 2 cross-plan supersession subagent spec
**File:** `commands/projects.md`

Specify a single separate cross-plan subagent (needs all plans in one context): inputs = all plan titles + goals + per-plan verdicts; output = candidate duplicate/supersession pairs with rationale. Read-only; output is proposal input, never auto-applied.

**Acceptance Criteria:**
- A single cross-plan subagent spec exists, distinct from the per-plan verifiers, taking all titles+goals+verdicts and emitting candidate pairs + rationale.
- It is stated as read-only / report-only (supersession never auto-applies).

### Task 5 — Fast-follow extraction procedure + stub template
**File:** `commands/projects.md`

Define where to look (build-log open items, `backlog.md`, `review.md` deferred items), the per-item three-way choice (keep open / extract stub / drop), and the extracted-stub template (standard plan.md frontmatter, `status: draft`, `parent_plan:` link, an `On approval` footer). Standardize on `parent_plan:` going forward and treat the existing `parent_prd:` key as a legacy synonym wherever either is read.

**Acceptance Criteria:**
- The procedure names the three source locations, the three-way per-item choice, and the stub template with `status: draft` + `parent_plan:` link.
- `parent_prd:` is documented as a legacy synonym of `parent_plan:` (both read).

### Task 6 — Archive mechanics
**File:** `commands/projects.md`

Create `plans/archive/` on first use; `git mv` the whole plan directory; leave frontmatter status at its terminal value; include the `memory/` + `plans/` reference-grep for moved slugs (with any needed link updates) in the proposal; confirm `/projects` renders archived plans as a summary count.

**Acceptance Criteria:**
- Archive mechanics specify `git mv plans/{slug} plans/archive/{slug}`, first-use dir creation, terminal-status retention, and the reference-grep over `memory/` + `plans/`.
- States that `/projects` collapses archived plans to a count line (already implemented in the scan).

### Task 7 — Proposal + apply format
**File:** `commands/projects.md`

Define the consolidated diff-style proposal layout grouped by action (status stamps w/ evidence line each, `superseded_by` links, fast-follow extractions, archive moves, stub dispositions), per-item approval for fast-follows vs. bulk approval for status stamps, and the post-apply steps: re-run `/projects` to show the clean table + commit as `chore(plans): back-fill statuses …`.

**Acceptance Criteria:**
- The proposal format groups changes by action with a per-item evidence line for status stamps.
- Specifies per-item approval for fast-follows, bulk approval for status stamps, and a post-apply `/projects` re-render + commit.

### Task 8 — Sync to global
**File:** `~/.claude/commands/projects.md` (via `bin/build-config`)

After merge to main, DELETE `~/.claude/commands/projects.md`, run `bin/build-config sync --global`, then `diff` to confirm only the `model:` frontmatter line differs. (The first real cleanup RUN is executed by the ship orchestrator as the acceptance test, not by this build task — this task only covers the sync mechanics being documented/correct. Sync itself happens post-merge in the ship flow.)

**Acceptance Criteria:**
- Task 8 of the plan is satisfied by the post-merge sync producing a body-identical `~/.claude/commands/projects.md` (only `model:` line added).
- <!-- inferred from plan --> The cleanup section documents that its own sync follows the delete-then-resync procedure (so future edits propagate).

---

## Notes for the builder

- Sequential subagent execution only (per collaboration.md) — but note the *cleanup command's own* verifier subagents are read-only and dispatched in parallel; that is the command's runtime behavior, not the build's.
- Phantom-task check: confirm `commands/projects.md` does not already contain a cleanup mode beyond the current stub pointer before writing.
- Embed the Task 3 exclusion clause directly in the developer prompt — do not merely reference the pre-mortem.
