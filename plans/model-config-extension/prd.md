# PRD — Model Config Extension

## Goal

Every role subagent dispatched by build-os skills (`/build`, `/ship`, `/hotfix`, `/plan-to-prd`) runs on the model configured in `config.yaml` (project layer over global), resolved at dispatch time via a new `build-config role <name>` subcommand, with a fallback that can never break a build. `fable` becomes a valid config value, and the docs accurately describe why inline `model:` frontmatter does nothing.

**Global constraints (apply to every task):**
- All CLI verification runs under scratch prefixes: `BUILD_OS_REPO=<scratch>/repo BUILD_OS_CLAUDE_HOME=<scratch>/claude`. Never run bare `build-config sync` or edit `build/config.yaml` / `~/.claude/build/config.yaml` — the latter resolves through a live symlink into this repo (a worktree edit is a silent no-op that vanishes at merge).
- Sequential task execution only; each developer reads `working-memory.md` first and updates it after.
- YAML writes use `yaml.dump` with `_IndentDumper` — `yaml.safe_dump` rejects the `Dumper=` kwarg.

---

## Task 1 — Allowlists + fable (`task-1`)

**File:** `bin/build-config`
**Read first:** `bin/build-config` (full), `memory/entries/2026-07-08_skill-model-config-learnings.md`, `plans/model-config-extension/review.md` (Concerns 5, 6, 11)

Add `fable` to `KNOWN_MODELS`. Add `DISPATCHABLE_MODELS = KNOWN_MODELS - {"inherit"}` as a distinct constant with a comment naming the two vocabularies (config values vs legal Agent-tool `model` values). In `validate_model`, change `list(KNOWN_MODELS)` to `sorted(KNOWN_MODELS)` so did-you-mean hints are deterministic under hash randomization.

**Acceptance criteria:**
1. In a scratch prefix, a config with `default_model: fable` passes `sync --global` validation with exit 0.
2. `default_model: fabel` fails validation with a hint containing `fable`, exit non-zero without `--force`; the hint is identical across 3 consecutive runs.
3. A byte-for-byte copy of the repo's current `config.yaml.example` values (uncommented) plus the current live global config's content, placed in scratch, produces identical `show` output before and after this change (capture pre-change output first).
4. `build-config self-test` passes.

## Task 2 — `roles:` section + `role` subcommand (`task-2`)

**File:** `bin/build-config`
**Read first:** `bin/build-config` (`resolve_model`, `load_yaml_file`, `cmd_show`, `build_parser`), `plans/model-config-extension/review.md` (Concerns 2, 5, 6 — context for why roles bypass `resolve_model`'s skill chain), `plans/model-config-extension/plan.md` (Approach → Pinned semantics)

Parse an optional `roles:` mapping (scalar string values only) from both config layers. New subcommand `build-config role <name>`: resolve project `roles.<name>` > global `roles.<name>` > unset. Roles do NOT fall back to `default_model` or `task_models`. Before printing, validate the resolved value against `DISPATCHABLE_MODELS`. Failure modes all print `inherit` to stdout, a one-line warning to stderr, and exit 0: unset role, unknown role name, resolved value not in `DISPATCHABLE_MODELS` (warning names the bad value and the legal set), pyyaml missing (warning includes the existing 3-option install hint). Extend `cmd_show`: when any `roles:` are configured, print a roles table (name, resolved model, source layer); print nothing extra when none are.

**Acceptance criteria:**
1. Scratch config with global `roles: {developer: sonnet}`: `role developer` prints exactly `sonnet`, stderr empty, exit 0.
2. Project layer `roles: {developer: haiku}` over the same global: prints `haiku`, exit 0.
3. `role gitboss` with no `roles:` entry for it: stdout exactly `inherit`, one stderr warning line, exit 0.
4. `role developer` with global `roles: {developer: sonnett}`: stdout `inherit`, stderr warning containing `sonnett`, exit 0.
5. `role developer` with `roles: {developer: inherit}`: stdout `inherit`, exit 0 (explicit inherit is legal config, not an error — no bad-value warning).
6. Simulated missing pyyaml (e.g. `PYTHONPATH` shadowing per the existing self-test approach, or documented manual check): stdout `inherit`, stderr contains install hint, exit 0.
7. `show` with roles configured includes each role with its source layer; `show` without roles is byte-identical to pre-change output.
8. `self-test` passes.

## Task 3 — Dispatch rule in skills (`task-3`)

**Files:** `commands/build.md`, `commands/ship.md`, `commands/hotfix.md`, `commands/plan-to-prd.md`, `build/agents/developer.md`, `build/agents/reviewer.md`, `build/agents/orchestrator.md`, `build/agents/gitboss.md`, `build/agents/product-manager.md`
**Read first:** all nine target files (full), `commands/LEARNINGS.md` (model-frontmatter entry — the pattern being formalized), `plans/model-config-extension/plan.md` (Approach → Pinned semantics — the rule text source)

Insert the dispatch rule inside each file's subagent-dispatch step (adjacent to where the subagent prompt is assembled — not in a preamble): resolve the role's model with bare `build-config role <role>` (PATH-installed; never `bin/build-config`, which does not exist in project worktrees); if the command is not found, exits non-zero, or prints `inherit` → omit the Agent tool's `model` parameter entirely; otherwise pass the printed value as the `model` parameter. Roles per file: build.md → developer, reviewer, orchestrator; ship.md → orchestrator (4.2), gitboss (5.7); hotfix.md → its reviewer/developer dispatches; plan-to-prd.md → product-manager (if it dispatches; if it runs inline, add the rule to its one dispatch site or record in working-memory.md that it has none and drop the file from scope with a note). Extend the completion-report contract in build.md Step 4 with a `Model:` line (the model the subagent actually ran on, or `inherit`), and add the same line to the report template/instructions in all five persona files.

**Acceptance criteria:**
1. `grep -l "build-config role" commands/build.md commands/ship.md commands/hotfix.md commands/plan-to-prd.md` matches all four files (or three plus a working-memory.md note for plan-to-prd per the no-dispatch-site case).
2. `grep "bin/build-config role"` across the four files matches nothing.
3. Each occurrence of the rule contains the word `omit` and names all three fallback triggers (not found / non-zero / `inherit`).
4. `grep -c "Model:"` ≥ 1 in build.md's Step 4 completion-report list and in each of the five persona files.
5. Diff review: no hunks outside dispatch steps, report contracts, and persona report templates.

## Task 4 — Docs: config chain + patterns (`task-4`)

**Files:** `build/AGENTS.md` (`[Config]` block), `build/internals.md` (`#config` section)
**Read first:** both target sections (full), `commands/LEARNINGS.md` (model-frontmatter entry), `plans/model-config-extension/plan.md` (Approach)

internals.md#config becomes the single canonical precedence reference: existing skills chain unchanged; add the roles chain (project `roles.<name>` > global `roles.<name>` > unset → omit param; no `default_model` participation). Document: inline skills always run on the session model regardless of `model:` frontmatter (one-line statement + pointer to the commands/LEARNINGS.md entry — do not duplicate its content); the two working cost-control patterns (body-level Agent dispatch with explicit model for interactive skills; configured role models for build-pipeline subagents); the omit-param fallback and why (`inherit` is not a legal Agent-tool value); `/projects` cleanup verifiers stay hardcoded `haiku` deliberately; fork support deferred (backlog trigger: a non-interactive skill exists). Update the AGENTS.md `[Config]` summary line to mention roles and point to internals.md — no chain restated there.

**Acceptance criteria:**
1. Exactly one full precedence chain exists across AGENTS.md + internals.md (grep for the chain's distinctive layer-numbering; single match, in internals.md).
2. AGENTS.md `[Config]` line mentions `roles` and contains no numbered chain.
3. internals.md contains the strings `omit` (fallback rule) and a pointer to `commands/LEARNINGS.md`; the LEARNINGS gotcha text is not duplicated (grep a distinctive phrase from that entry appears only in LEARNINGS.md).
4. AGENTS.md edits are additions/replacements within the `[Config]` block only (diff review).

## Task 5 — config.yaml.example roles section (`task-5`)

**File:** `build/config.yaml.example`
**Read first:** `build/config.yaml.example` (full), task-2's implementation (roles parsing)

Add a commented-out `roles:` section following the file's existing comment style: header comment explaining roles resolve at dispatch time, do NOT fall back to `default_model`, and unset roles inherit the session model; suggested starting values with one-line rationales — `developer: sonnet`, `orchestrator: sonnet`, `reviewer: sonnet`, `gitboss: haiku`, `product-manager: opus`. Do NOT touch `build/config.yaml` (live user config via symlink — post-merge user step).

**Acceptance criteria:**
1. In a scratch prefix, copying the example with the `roles:` section uncommented makes `role developer` print `sonnet`, exit 0.
2. The example with everything commented still yields `role developer` → `inherit`, exit 0.
3. `git diff` for this task touches only `build/config.yaml.example`.
4. `self-test` passes.

## Task 6 — verification-manual.md (`task-6`)

**File:** `plans/model-config-extension/verification-manual.md`
**Read first:** `plans/model-config-extension/plan.md` (Tasks → 6), `memory/entries/2026-07-21_context-diet-learnings.md` (sync gotcha wording)

Write the post-merge manual verification checklist: (1) edit live `~/.claude/build/config.yaml` — add a `roles:` section (values per the example); (2) `rm ~/.claude/commands/{build,ship,hotfix,plan-to-prd}.md && build-config sync --global` — body edits do not propagate without this; (3) live-session check — run a `/hotfix` or `/build` dispatch and confirm the completion report's `Model:` line shows the configured model; (4) from a directory outside build-os, `build-config role developer` resolves via PATH and prints the configured value.

**Acceptance criteria:**
1. File exists with the four steps, each copy-pasteable (real paths/commands, no placeholders except the user's chosen models).
2. Step 2's command lists exactly the four command files edited in task-3 (adjust if plan-to-prd was dropped there).
