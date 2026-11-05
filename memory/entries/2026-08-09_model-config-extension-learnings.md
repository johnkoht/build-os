# model-config-extension — Learnings

**Date**: 2026-08-09
**PRD**: `plans/model-config-extension/prd.md`
**Branch**: `worktree-model-config-extension`

> 2026-11-01 supersession note: Historical inline-frontmatter claims below are not current runtime guidance. The current official skills reference documents a current-turn model override; installed Claude 2.1.309 execution remains unverified after a usage-limit prerequisite failure. See [current learning](../../commands/LEARNINGS.md#inline-model-behavior-is-versioned-explicit-projects-workers-stay-mechanical). Historical outcomes are retained.

## What shipped

Dispatch-time role model configuration, replacing the assumption that `model:` frontmatter controls skill cost.

- `bin/build-config`: `fable` in `KNOWN_MODELS`; `DISPATCHABLE_MODELS` (= KNOWN − inherit) as a second, derived vocabulary; deterministic did-you-mean hints; `roles:` config section (both layers) + `build-config role <name>` with a never-blocks contract (any failure → `inherit`/warn/exit 0, including missing pyyaml via an argv peek in the ImportError handler).
- `commands/{build,ship,hotfix}.md`: verbatim dispatch rule at every subagent dispatch site — bare `build-config role <role>`, omit the Agent-tool `model` param on not-found/non-zero/`inherit`. `plan-to-prd.md` deliberately excluded (no dispatch site; product-manager role is forward-looking).
- All five `build/agents/*.md` personas + build.md report contract: `Model:` line so model drift is visible in every build-log.
- `build/internals.md#config` is now the single canonical precedence reference (skills chain + new roles chain); AGENTS.md `[Config]` points to it. `config.yaml.example` gained a commented `roles:` block.
- `verification-manual.md`: post-merge steps (live config roles, rm+re-sync of the three edited commands, live `Model:` check, PATH check).

## Metrics

- Tasks: 6/6 complete; 1 iteration (task-2), rest first-attempt
- Dev/reviewer subagents ran on **sonnet** via explicit Agent-tool model params — dogfooding the pattern this plan formalizes; cross-model plan review ran on **opus**
- Pre-mortem: 8 risks (revised), 0 CRITICAL, 0 materialized
- Cross-model review: verdict **Revise** — 12 concerns, 2 structural; led to cutting fork support entirely (builder decision)

## The headline learning: review against the code, not the mental model

The original plan aimed fork emission at `_build_managed_content` — a function only the *project* sync path calls, and this repo has no `.build/` dir, so that path never executes here. Every scratch AC would have passed while the feature never wrote a byte to `~/.claude/commands/`. The opus reviewer caught it **only because the review prompt required reading `bin/build-config` in full and validating each task against actual call sites.** Same review killed the `inherit`-as-Agent-param fallback (invalid enum value → mid-build hard failure). Plan reviews that don't open the target code validate narrative coherence, not correctness.

## Pre-mortem effectiveness

- Risk 1 (live-state contamination): 0 incidents — every subagent used `BUILD_OS_REPO`/`BUILD_OS_CLAUDE_HOME` scratch prefixes; one gap (scratch needs `claude/commands` symlink seeded or sync exits 4) surfaced in task-1 and propagated via working-memory to all later tasks.
- Risk 2 (never-blocks contract): partially materialized anyway — reviewer found two TypeError paths (unhashable `roles` values; non-mapping `roles:` section) the ACs' *string-only* bad-value test couldn't catch. Lesson: for a "survives malformed input" contract, the AC matrix must enumerate input *shapes* (int/bool/list/dict/null/non-mapping), not just bad values of the expected type.
- The `**Model:**` vs `Model:` grep-literalism trap (task-3) and the AC3 pointer-not-duplication substring check (task-4) both bit mildly — grep-based ACs test literal bytes; word the AC or the artifact accordingly.

## What worked (+)

- **Per-task reviewer protocol earned its cost**: task-2's ITERATE (crash paths) was found by a reviewer explicitly told "tracebacks = ITERATE" and given edge cases beyond the ACs. First-attempt approval elsewhere kept overhead reasonable; orchestrator inline-reviewed the two pure-markdown tasks instead of dispatching.
- **Working-memory pipeline**: task-1's scratch-symlink gotcha, task-3's plan-to-prd exclusion, and the grep traps all flowed forward; zero repeated mistakes.
- **Builder decision at the review gate (cut fork)** turned a Revise verdict into a smaller, fully-consumed plan the same day — the two hardest tasks and 4 of 12 concerns vanished by deletion.
- **Explicit Agent-tool model params during this very build**: the whole execution ran on sonnet subagents while the session model is Fable — live proof of the mechanism before it was even merged.

## What didn't work (−)

- Plan written from a mental model of the CLI (see headline). The /plan skill's explore phase read structure (`grep def`) but not call graphs.
- prd.json task descriptions aren't updated when an upstream task legitimately re-scopes (task-3 dropped plan-to-prd.md; task-6's description still said 4 files). Reconciled at finalize, but descriptions drifted mid-build.

## Recommendations

- **Continue**: cross-model plan review with mandatory full-read of the code being modified; scratch prefixes for anything touching `~/.claude`; working-memory pre-seeding with prior-task gotchas; explicit model params on every Agent dispatch (now formalized by this very feature).
- **Start**: for never-blocks/graceful-degradation contracts, write the malformed-input *shape matrix* into the ACs up front. When a task re-scopes, update downstream prd.json descriptions in the same commit.
- **Stop**: treating `model:` frontmatter as a cost lever anywhere (it only works under `context: fork`).

## Follow-ups

- Backlog: fork emission in sync (`context: fork`) — trigger: a non-interactive skill exists (e.g. if `/projects` table mode ever splits).
- `/plan-to-prd` has no dispatch site; if it ever gains one, wire `build-config role product-manager` (config value already documented as forward-looking).
- Post-merge: run `plans/model-config-extension/verification-manual.md` (roles in live config, rm+re-sync build/ship/hotfix, live `Model:` check).
