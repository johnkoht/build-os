# Changelog

Notable changes to build-os. Newest first.

## 2026-11-03 — multi-harness source checkpoint (not activated)

One canonical workflow/context source now feeds selected Claude/Codex and experimental Pi bindings. Added neutral scoped configuration, staged tracked snapshots, exact ownership/recovery/rollback, missing-only AGENTS scaffold and merge-pending saved boundaries. Legacy source-linked Claude bootstrap remains usable before migration; unknown output still requires genuine prior provenance. See [installation/migration](build/installation.md) and the [runtime support matrix](README.md#runtime-evidence-and-limits).

Claude 2.1.309 print and Codex CLI 0.166.0 have bounded native evidence. Pi 1.5.0 source is independently approved but authenticated acceptance and native cross-harness handoff remain INCOMPLETE. No full-shipping, Codex App, live activation or mainline completion claim. Earlier entries below describe their dated release behavior, superseded by current instructions where linked.

## 2026-08-10 — decision-ledger

Rulings that supersede documented rules (PROFILE/LEARNINGS) now get captured, drained back into the docs, and gated — closing the stale-by-supersession gap where agents quote partially-outdated docs as ground truth (motivated by a kohbo-dashboard incident: three wrong ACs written from a 679-line PROFILE that a ruling had updated in one section but not another).

### Added
- **Decision Ledger** — `## Decision Ledger` section in the `/plan-to-prd` working-memory template (canonical entry format + ledger-worthiness threshold: "an agent would later quote the old rule and be wrong"). `/build` captures builder rulings mid-build and drains open entries into PROFILE/LEARNINGS (or attaches them as ACs); `/wrap` gains a checklist row + check section (⚠️ on open entries, N/A for legacy plans).
- **`decision_writeback`** principle (AGENTS.md `[Build Principles]`) — a superseding ruling updates EVERY statement of the old rule in the same turn, dated.
- **`docs_are_claims`** principle (AGENTS.md `[Expertise]`) — PROFILEs/LEARNINGS are claims to verify against shipped code; `last_validated` covers the file, not every line.
- **Subagent pushback** — `/build`'s developer prompt template now instructs: if an AC contradicts shipped code or a loaded PROFILE line appears superseded, STOP and report "this AC is wrong" with evidence; orchestrator adjudicates.
- **`/hotfix` supersession check** — Phase 4 routing pass asks whether any conversation ruling superseded a documented rule; report gains a `Superseded rules:` line.

### Changed
- `/plan-to-prd` AC quality check: documented rules cited in ACs are claims — verify against shipped code before quoting.

## 2026-08-09 — model-config-extension

> 2026-11-01: The inline-frontmatter claim in this historical entry is superseded; see [current documented behavior and unverified runtime limit](commands/LEARNINGS.md#inline-model-behavior-is-versioned-explicit-projects-workers-stay-mechanical). Historical release outcomes remain unchanged.

Dispatch-time model config for role subagents — closes the gap left by `model:` frontmatter, which Claude Code ignores for inline skill execution.

### Added
- **`roles:`** config (global + project) + **`build-config role <name>`** — resolves project > global > unset, never blocks (bad/missing config → `inherit`, warn, exit 0).
- **`fable`** added to the model allowlist.
- Dispatch rule + **`Model:`** completion-report line in `/build`, `/ship`, `/hotfix` and all five build/agents personas.

### Changed
- `internals.md#config` is now the single canonical precedence reference for both skills and roles; `AGENTS.md` `[Config]` line updated to point there.

## 2026-07-12 — protocol-guardrails

Make routing through the build protocol structurally hard to skip (hooks + skills, not just docs).

### Added
- **`/plan`** skill — plan-mode replacement: explores read-only, discusses, saves a draft to
  `plans/{slug}/plan.md`, ends with a keep-editing / `/approve` gate. Never auto-executes.
- **`/approve`** skill — user-only gate (`disable-model-invocation`) that marks a plan approved and
  prints the next-step menu.
- **`/ship lite`** — lighter `/ship` mode for 3-5 step, low-risk plans (skips pre-mortem + review).
- **Guardrail hooks** (`build/hooks/`): `isolation-guard` (PreToolUse `ask` on source edits to a
  `.build/` project's main checkout → routes to `/ship`/`/hotfix`) and `plan-redirect` (native plan
  mode → `/plan`). Fail-open, `.build/`-scoped, with test harnesses.
- `CHANGELOG.md` (this file).

### Changed
- **Worktrees** standardized to `.claude/worktrees/` via native `EnterWorktree`/`ExitWorktree`
  (replaces hand-rolled `git worktree add`); `worktree.baseRef: head`.
- **`/hotfix`** — reviewer subagent is now mandatory; explicit test gate before review.
- **Docs steer** — `AGENTS.md` `isolation_gate` (guards editing source on main, not branch-switching)
  and `small_tasks` (explicit boundary); `CLAUDE.md` `plan_first`/`zero_context_switching` point to
  `/plan` and `/hotfix`. Fix requests route to `/hotfix`, never ad-hoc.
- **`install.sh`** — now merges the guardrail hooks into `~/.claude/settings.json` (idempotent, backs
  up, validates) and sets `worktree.baseRef`. `new-project` and `/build-os-retrofit` opt projects in
  (create `.build/`, gitignore `.claude/worktrees/`, verify hooks).

### Notes
- build-os itself is intentionally not given a `.build/` marker (so the guards don't fire during
  framework development).
- Deferred ideas tracked in `plans/protocol-guardrails/backlog.md`.
- The `plan-redirect` hook's live firing depends on `EnterPlanMode` being hook-matchable in your
  Claude Code version — verify once per install (see `build/hooks/README.md`); the `CLAUDE.md`
  `/plan` callout is the fallback.
