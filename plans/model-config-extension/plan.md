---
title: Model Config Extension
slug: model-config-extension
status: approved
created: 2026-08-09
has_pre_mortem: false
has_review: false
has_prd: false
---

# Model Config Extension

## Problem

The skill-model-config system (shipped 2026-07-08) writes `model:` frontmatter into materialized `~/.claude/commands/*.md`, but Claude Code now ignores that field for skills that run inline — the session model executes them anyway (confirmed against official docs: model-config.md, skills.md). Result: `/projects` ran on Fable despite `model: haiku` in its frontmatter. The frontmatter is only honored when a skill runs in a forked subagent (`context: fork`).

Separately, the config has no coverage for subagent roles. `/build` and `/ship` dispatch orchestrator/developer/reviewer/gitboss subagents with no model override, so they all inherit the parent skill's model — and those role subagents are where most of a `/ship` run's tokens are actually burned.

A hotfix (in flight on a separate branch) patches `projects.md` to delegate its scan work to a haiku subagent in the skill body. That's a stopgap for one skill; this plan makes the config system effective again across the board.

## Goal

Setting a model in `config.yaml` reliably controls what actually burns tokens: forked skills run on their configured model, and every role subagent dispatched by `/build`/`/ship`/`/hotfix` runs on its configured model. Fable is a valid config value. The docs tell the truth about inline skills.

## Approach

Three mechanisms, all building on the existing `bin/build-config` CLI and layered YAML (project `.build/config.yaml` over global `~/.claude/build/config.yaml`):

**1. Fork support for non-interactive skills.** Extend the `skills:` config entry to accept a mapping form — `projects: {model: haiku, fork: true, agent: Explore}` alongside the existing scalar shorthand. When `fork: true`, sync emits `context: fork`, `agent:`, and `background: false` into the materialized command frontmatter, which is the only way the harness honors `model:`. Fork is strictly opt-in per skill: most build-os skills are interactive (approval gates, propose-then-apply flows) and must stay inline — a forked subagent cannot pause for user input. Nothing gets forked by default.

**2. Role models resolved at dispatch time — no new synced files.** Add a `roles:` section to config.yaml (`orchestrator`, `developer`, `reviewer`, `gitboss`, `product-manager`) and a `bin/build-config role <name>` subcommand that prints the resolved model (project > global > `inherit`). `/build`, `/ship`, and `/hotfix` get a one-line dispatch rule: resolve the role's model via the CLI and pass it as the Agent tool's `model` parameter — which the harness does honor for subagents. This deliberately avoids syncing `model:` into `~/.claude/build/agents/*.md`: those role files are prompt personas (Context Stack Layer 3), not harness agent definitions, so frontmatter there is inert — and `~/.claude/build` is a live symlink into the repo, so writing user-specific values into it would commit personal config. Dispatch-time resolution means no second managed-file target, no hand-edit protection, no removal-path CRUD bugs (the exact bug class from the last plan's mid-task fix). If the CLI is unavailable (no pyyaml), dispatch falls back to `inherit` with a one-line warning — never blocks a build.

*Considered and rejected:* converting role personas into real `.claude/agents/` definitions (harness-honored `model:` frontmatter). It's the "native" mechanism but a larger refactor — moves the Context Stack composition into agent definitions, changes how Layer 4 profiles attach, and creates another materialization/sync surface. Revisit if dispatch-time resolution proves clunky.

**3. Housekeeping.** Add `fable` to `KNOWN_MODELS`. Update AGENTS.md `[Config]` and `internals.md#config` to state plainly: inline skills always run on the session model; `model:` frontmatter only works via fork or subagent dispatch; the mitigation for interactive skills is configured role models (most tokens) or `/model` before invoking (the thin orchestration layer).

**Explicit non-goal:** splitting `/projects` table mode into a separate forkable skill. The hotfix's body-level haiku delegation already gets the economics; a mode split adds command surface for marginal gain. Reconsider only if the delegation pattern proves unreliable.

## Tasks

1. **Add `fable` to model allowlist** — extend `KNOWN_MODELS` in `bin/build-config`, verify validation + "did you mean" hints still work, extend `self-test`.
2. **Mapping form for `skills:` entries** — parse `{model, fork, agent}` alongside scalar shorthand; validate `agent` values; scalar and mapping forms coexist in one file.
3. **Fork emission in sync** — `_build_managed_content` emits `context: fork` / `agent:` / `background: false` when configured; hand-edit compare stays correct for both generated shapes; removal path (fork flag deleted from config) regenerates without the fork lines — explicit test for this, per the last plan's learnings.
4. **`roles:` config section + `role` subcommand** — schema, precedence (project > global > inherit), `bin/build-config role <name>` prints resolved model, `show` includes a roles table, graceful no-pyyaml fallback.
5. **Dispatch rule in skills** — edit `commands/build.md`, `ship.md`, `hotfix.md`: before dispatching a role subagent, resolve its model via the CLI and pass it as the Agent tool `model` parameter; include the fallback-to-inherit behavior.
6. **Docs** — AGENTS.md `[Config]` block and `internals.md#config`: inline-ignore behavior, fork mechanism, roles resolution, updated precedence chain.
7. **`config.yaml.example` + live config update** — document the new sections with rationale comments; set sensible starting values (roles: sonnet for developer/orchestrator/reviewer, haiku for gitboss).
8. **Verification** — extend `self-test` fixtures for mapping-form round-trip; scratch-prefix run (`BUILD_OS_CLAUDE_HOME`) covering sync with fork on/off and role resolution; manual live-session checklist (fork actually switches model, dispatched role reports its model).

## Risks

- **Harness behavior drift**: fork/`model:` semantics were verified against docs today but Claude Code moves fast. Mitigation: the manual verification checklist includes a live-session check; docs cite the source pages so future drift is diagnosable.
- **Hand-edit false positives after fork emission changes generated content**: existing materialized files will differ from newly generated shapes on first re-sync. Mitigation: task 3 explicitly tests the transition; sync messaging tells the user this is expected once and `--force` is safe here.
- **Dispatch rule is prompt-enforced, not harness-enforced**: a skill could forget to pass the model param. Mitigation: the rule lives in each skill's dispatch step (the same place the subagent prompt is built), and role subagent completion reports include the model they ran on so drift is visible.
- **CLI dependency at dispatch time (pyyaml)**: mitigation is the explicit `inherit` fallback — a missing dependency degrades to today's behavior, never blocks.
- **Overlap with the in-flight projects.md hotfix**: this plan touches `commands/build.md`/`ship.md`/`hotfix.md` but not `projects.md`. No file conflict; the hotfix's delegation pattern stays as-is per the non-goal.

On approval → /approve → /ship model-config-extension
