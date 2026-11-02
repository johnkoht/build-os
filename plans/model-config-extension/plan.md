---
title: Model Config Extension
slug: model-config-extension
status: shipped
created: 2026-08-09
has_pre_mortem: true
has_review: true
has_prd: true
---

# Model Config Extension

> 2026-11-01 supersession note: Historical inline-frontmatter claims below are not current runtime guidance. The current official skills reference documents a current-turn model override; installed Claude 2.1.309 execution remains unverified after a usage-limit prerequisite failure. See [current learning](../../commands/LEARNINGS.md#inline-model-behavior-is-versioned-explicit-projects-workers-stay-mechanical). Historical outcomes are retained.


> **Revised 2026-08-09** after cross-model review (opus, verdict: Revise — see review.md). Fork support was cut per builder decision: it had zero consumers (every build-os skill is interactive) and its tasks targeted a sync path that never executes on this machine. Cost control for interactive skills uses the proven body-level dispatch pattern instead (see commands/LEARNINGS.md). Fork is deferred to the backlog, triggered by a non-interactive skill actually existing.

## Problem

The skill-model-config system (shipped 2026-07-08) writes `model:` frontmatter into materialized `~/.claude/commands/*.md`, but Claude Code ignores that field for skills that run inline — the session model executes them anyway (confirmed against official docs: model-config.md, skills.md). Result: `/projects` ran on Fable despite `model: haiku` in its frontmatter.

The effective cost lever is subagent dispatch: the Agent tool's per-invocation `model` parameter IS honored. A hotfix (merged 2026-08-09) applied this to `/projects` by hand. But the config has no coverage for subagent *roles* — `/build`, `/ship`, `/hotfix`, and `/plan-to-prd` dispatch orchestrator/developer/reviewer/gitboss/product-manager subagents with no model override, so they all inherit the session model — and those role subagents are where most of a `/ship` run's tokens are actually burned.

Also: `fable` is not in the CLI's model allowlist (predates the Claude 5 family), and the docs still imply `model:` frontmatter controls inline skills.

## Goal

Every role subagent dispatched by build-os skills runs on the model configured in `config.yaml` (project over global), with a fallback that can never break a build. `fable` is a valid config value. The docs tell the truth about inline skills and document the two working cost-control patterns.

## Approach

**Role models resolved at dispatch time — no new synced files.** Add a `roles:` section to config.yaml and a `build-config role <name>` subcommand that prints the resolved model. Skills resolve the role's model via the PATH-installed CLI and pass it as the Agent tool's `model` parameter. This deliberately avoids syncing `model:` into `~/.claude/build/agents/*.md`: those role files are prompt personas (Context Stack Layer 3), not harness agent definitions — frontmatter there is inert — and `~/.claude/build` is a live symlink into the repo, so writing user-specific values would commit personal config. Dispatch-time resolution means no second managed-file target, no hand-edit protection surface, no removal-path CRUD bugs.

**Pinned semantics (from review):**

- Two allowlists: `KNOWN_MODELS` (config vocabulary, includes `inherit`) and `DISPATCHABLE_MODELS = KNOWN_MODELS - {"inherit"}` (legal Agent-tool values). `role` validates its output against `DISPATCHABLE_MODELS` before printing, so a config typo surfaces at resolution time, not as a tool error mid-build.
- Roles do NOT fall back to `default_model` (that's skill vocabulary). Precedence: project `roles.<name>` > global `roles.<name>` > unset. Unset, unknown role, missing pyyaml, or any CLI failure all resolve to: print `inherit`, warn on stderr, exit 0.
- The dispatch rule in skills is verbatim: run bare `build-config role <name>` (PATH-installed by install.sh — the repo-relative `bin/build-config` does not exist in project worktrees); if the command is not found, exits non-zero, or prints `inherit` → **omit the `model` parameter entirely** (Agent tool has no `inherit` value; passing it would hard-fail the dispatch). Otherwise pass the output as the Agent tool's `model` parameter.
- Role subagent completion reports gain a `Model:` line so drift (a session forgetting the rule) is visible in every build-log.

*Considered and rejected:* converting role personas into real `.claude/agents/` definitions (harness-honored `model:` frontmatter). Larger refactor — moves Context Stack composition into agent definitions, changes Layer 4 attachment, creates another materialization surface. Revisit if dispatch-time resolution proves clunky.

**Housekeeping.** Add `fable` to `KNOWN_MODELS`; make did-you-mean hints deterministic (`sorted()`). Update AGENTS.md `[Config]` and `internals.md#config`: inline skills always run on the session model; the two working patterns are (a) body-level Agent dispatch with explicit model (interactive skills — reference the commands/LEARNINGS.md entry, don't duplicate it) and (b) configured role models (this plan). Note that `/projects` cleanup verifiers stay hardcoded `haiku` deliberately.

**Explicit non-goals:** fork support (`context: fork` emission) — backlogged until a non-interactive skill exists to consume it; splitting `/projects` table mode into a forkable skill; editing the live `~/.claude/build/config.yaml` during the build (post-merge user step — a worktree edit would silently no-op through the symlink).

## Tasks

1. **Allowlists + fable** — **File:** `bin/build-config`. Add `fable` to `KNOWN_MODELS`; add `DISPATCHABLE_MODELS = KNOWN_MODELS - {"inherit"}`; change `list(KNOWN_MODELS)` → `sorted(KNOWN_MODELS)` in `validate_model` for deterministic hints. ACs (all under `BUILD_OS_REPO`/`BUILD_OS_CLAUDE_HOME` scratch prefixes): `default_model: fable` validates; `fabel` → "did you mean fable" deterministically; a copy of the current live global config resolves identically pre/post change; `self-test` passes.
2. **`roles:` section + `role` subcommand** — **File:** `bin/build-config`. Parse optional `roles:` mapping (scalar values only) from both config layers; `build-config role <name>` prints the resolved model. ACs: exact stdout/stderr/exit-code for: configured role (prints model, exit 0); project overrides global; unset role → `inherit` + stderr warning, exit 0; unknown role name → same; value not in `DISPATCHABLE_MODELS` (e.g. `sonnett`, or literal `inherit` configured) → `inherit` + warning naming the bad value, exit 0; pyyaml missing → `inherit` + install-hint warning, exit 0. `show` gains a roles table; `show` with no roles configured prints nothing extra. `self-test` passes.
3. **Dispatch rule in skills** — **Files:** `commands/build.md`, `commands/ship.md`, `commands/hotfix.md`, `commands/plan-to-prd.md`. Inside each dispatch step (where the subagent prompt is assembled, not a preamble): the verbatim rule from Approach (bare `build-config role <name>`; not-found/non-zero/`inherit` → omit the param). Extend the completion-report contract in build.md Step 4 with a `Model:` line, and add the same line to the report templates in `build/agents/{developer,reviewer,orchestrator,gitboss,product-manager}.md`. ACs: grep confirms rule text in all four command files at the dispatch step; grep confirms `Model:` in build.md Step 4 and all five personas; no other sections modified (diff review).
4. **Docs** — **Files:** `build/AGENTS.md` `[Config]` block, `build/internals.md#config`. Canonical precedence chain updated in internals.md only (skills chain unchanged; roles chain added), AGENTS.md summary line points to it. Document: inline-ignore behavior (pointer to commands/LEARNINGS.md entry — no duplication), the two cost-control patterns, roles-don't-use-default_model, the omit-param fallback, deliberate hardcoded-haiku verifiers in /projects, fork deferral. AC: exactly one precedence chain exists across the three doc surfaces (grep); no contradiction between AGENTS.md summary and internals.md.
5. **config.yaml.example** — **File:** `build/config.yaml.example`. Add commented `roles:` section with rationale (developer/orchestrator/reviewer: sonnet, gitboss: haiku, product-manager: opus as suggested starting values); note roles ignore `default_model`. AC: uncommenting the section in a scratch config makes `role developer` print `sonnet`; example parses clean. Live `~/.claude/build/config.yaml` is NOT touched in-build (see non-goals).
6. **Verification artifacts** — **File:** `plans/model-config-extension/verification-manual.md`. Post-merge user steps: (1) edit live global config: add `roles:` section; (2) `rm ~/.claude/commands/{build,ship,hotfix,plan-to-prd}.md && build-config sync --global` (body edits don't propagate otherwise — established gotcha); (3) live-session check: run a `/hotfix` or `/build` dispatch and confirm the completion report's `Model:` line shows the configured model; (4) `build-config role developer` from a non-build-os directory resolves via PATH. AC: file exists with these steps; ship report repeats step 2.

## Risks

- **Dispatch rule is prompt-enforced, not harness-enforced**: a future session could skip it. Mitigation: rule lives inside each dispatch step; `Model:` report line makes drift visible; internals.md documents the failure mode.
- **Live-state contamination during build**: any AC running the CLI uses `BUILD_OS_REPO`/`BUILD_OS_CLAUDE_HOME` scratch prefixes — never bare `sync --global` from the worktree, never editing live config through the symlink (silent no-op). Embedded in every CLI task AC.
- **Propagation**: command-body edits are inert until the user's post-merge rm+re-sync (verification-manual step; repeated in ship report).
- **Backward compat**: existing scalar `skills:` entries and the live global config must resolve identically pre/post (task 1 AC); `roles:` is purely additive.
- **Harness drift**: Agent-tool model enum or frontmatter behavior may change again; docs cite sources, and the `Model:` report line gives a live signal if dispatch overrides stop working.

On approval → /approve → /ship model-config-extension
