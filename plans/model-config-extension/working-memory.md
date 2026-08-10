# Working Memory — model-config-extension

Cross-task knowledge. Every developer reads this before starting and updates it after completing.

## Discovered Patterns
*(Add: [Task N] pattern-name: description at file:line)*

## Active Gotchas
- [Pre-seed] Global sync path (`cmd_sync_global`) has NO hand-edit protection and mutates target frontmatter in place; `_build_managed_content`/`_managed_file_hand_edited` are project-sync-only. Don't assume symmetry.
- [Pre-seed] `yaml.safe_dump` rejects `Dumper=`; use `yaml.dump(..., Dumper=_IndentDumper)`.
- [Pre-seed] `build/config.yaml` is the live user config via the `~/.claude/build` symlink — never edit it from the worktree (silent no-op at merge). Scratch prefixes (`BUILD_OS_REPO`/`BUILD_OS_CLAUDE_HOME`) for everything.

## Shared Utilities Created
*(Add: [Task N] functionName() in path/to/file)*

## Context Corrections
*(Add: [Task N] MISSING_CONTEXT: what was missing and where to find it)*
- [Task 1] The scratch `BUILD_OS_CLAUDE_HOME` prefix needs `claude/commands` seeded (symlink to `$REPO/commands`, matching real installs) before `sync --global` will run — otherwise it exits 4 with "run install.sh first". Not called out in the task prompt; discovered via the AC1 run.
- [Task 3] `plan-to-prd.md` has no dispatch site; product-manager role config consumed only if/when it dispatches — file dropped from task-3 scope. Confirmed by full read: the workflow (slug derivation, expertise load, prd.md/prd.json/working-memory.md creation, summary) all runs inline in the current session — no Agent-tool dispatch of a product-manager subagent anywhere in the file.

NOTHING_NOVEL — Task 1 (no new patterns beyond the above scratch-prefix detail; AC3 pre/post `show` comparison was recovered after-the-fact via `git show HEAD:bin/build-config` since edits were made before capturing the baseline — worked fine but future tasks should capture the pre-change baseline literally first as instructed).

## Task 2 additions

- [Task 2] Project-layer resolution for `role`/roles needs no `scope` parameter (unlike `resolve_model`, which takes an explicit `scope` arg to decide whether to include the project chain at all). `project_config_path()` = `Path.cwd() / ".build" / "config.yaml"`; `load_yaml_file()` already returns `{}` when the path doesn't exist, so a plain "check project dict first, then global dict" in `resolve_role()` naturally degrades to global-only when no project config is present — no `scope` plumbing needed. To exercise the project-override AC, `cd` into a scratch project dir containing `.build/config.yaml` and run `bin/build-config` via absolute path (repo-relative `bin/build-config` won't resolve once cwd changes) with `BUILD_OS_REPO` still pointing at the worktree.
- [Task 2] Missing-pyyaml handling for `role` had to special-case the module-level `try: import yaml / except ImportError: ... sys.exit(2)` block: the existing block runs unconditionally at import time, before argparse even sees the subcommand, so a generic "role never blocks" requirement can't be satisfied by touching `cmd_role()` alone. Fix: peek at `sys.argv[1] == "role"` inside the except branch (before argparse parses anything) and short-circuit to `print("inherit"); print(PYYAML_MISSING_MSG, file=sys.stderr); sys.exit(0)` instead of the normal `sys.exit(2)`. Other subcommands are untouched (still hard-fail with exit 2 + the install hint, as before task-2).
- [Task 2] AC6 (simulate missing pyyaml) method used: `python3 -c` script that overrides `builtins.__import__` to raise `ImportError` only for `name == "yaml"`, sets `sys.argv`, then `exec(compile(open('bin/build-config').read(), ..., 'exec'), {'__name__': '__main__'})`. Reliable, no PYTHONPATH/venv juggling needed since pyyaml is presumably importable from site-packages regardless of `-S`/`PYTHONPATH` tricks in this environment.
- [Task 2] `resolve_role()` deliberately kept as a separate function from `resolve_model()` (own vocabulary: `roles:` only, no `default_model`/`task_models` fallback), per the pre-mortem mitigation. Source strings follow the same `"{layer}.roles.{name}"` convention `resolve_model()` uses for skills (`"global.skills.{name}"` etc.) for display consistency in `show`.
- [Task 2] `inherit` as an explicitly-configured role value must be checked *before* the `DISPATCHABLE_MODELS` membership check in `cmd_role()` — `DISPATCHABLE_MODELS = KNOWN_MODELS - {"inherit"}` by design (task-1), so `"inherit" not in DISPATCHABLE_MODELS` is true and would otherwise trip the "unknown model" warning path incorrectly (AC5 requires no warning for explicit `inherit`).

## Task 2 iteration (review round 2 — crash-path fixes)

- Root cause of the miss: the original AC5 test only exercised a *string* bad value (`sonnett`). `value not in DISPATCHABLE_MODELS` (a set/frozenset) is only unsafe when `value` is unhashable (`list`, `dict` from YAML block/flow sequences and mappings) — scalars (str/int/bool/None) are all hashable and don't crash there, so the happy-path + single-bad-string AC gave no signal that a non-scalar `roles.<name>` value would blow up. Symmetric miss in `resolve_role()`: `global_cfg.get("roles") or {}` only guards the *absent* case (None/falsy), not the *wrong-type* case (`roles:` authored as a YAML list/string) — a non-empty list is truthy, survives the `or {}`, and then `global_roles[name]` on a list raises `TypeError: list indices must be integers` instead of `KeyError`/`in`-check semantics. Both are classic "tested the type I expected, not the type YAML can actually produce" gaps — nothing in the task-1/task-2 pre-mortem or review flagged malformed-shape fuzzing for hand-authored YAML.
- Fix: `cmd_role()` now short-circuits to the bad-value branch whenever `not isinstance(value, str)`, before the `in` check ever runs; the warning renders the value via `repr()` only for non-string values (kept the original literal-double-quote format for strings so AC5's stderr stays byte-identical). `resolve_role()` coerces `project_roles`/`global_roles` to `{}` whenever `isinstance(..., dict)` is False, mirroring the existing `cfg.get("skills") or {}` defensive style — a non-mapping `roles:` layer is now treated as "no roles configured" and falls through to the unset/inherit/warn path.
- Full malformed-config matrix re-verified (BUILD_OS_REPO=worktree, BUILD_OS_CLAUDE_HOME=scratch, `role developer`, project override tested via cd into scratch project dir per the Task 2 project-layer note above). All rows: stdout `inherit`, one stderr warning, exit 0.
  - Value shapes (`roles: {developer: <value>}`, global layer): int `5`, bool `true`, list `[a, b]`, dict `{nested: 1}`, null (blank) — all → inherit/warn/exit 0 (int/bool/list/dict via the new "bad value" warning naming the repr'd value; null via the existing "not configured" warning, since YAML `developer:` with no value parses to `None`, same as unset).
  - `roles:` layer shapes (global and project, independently): YAML list, plain string, null (blank key), empty mapping `{}` — all → inherit/warn ("not configured in roles:")/exit 0 at both layers.
- Original ACs re-verified byte-identical against the pre-fix binary (`git show 0599ac5:bin/build-config`) by diffing stdout+stderr+exit code side by side: AC1 (global sonnet), AC3 (project haiku overrides global sonnet), AC4 (unset → inherit+warning), AC5 (bad string value `sonnett` → inherit+warning naming it), explicit `roles: {developer: inherit}` (inherit, no warning) — all IDENTICAL. `show` with no roles configured and `self-test` also diffed byte-identical against the prior binary.

## Task 3 additions

- [Task 3] `plan-to-prd.md` full read confirms no Agent-tool dispatch site exists anywhere in the file — every step (slug derivation, expertise auto_load, prd.md/prd.json/working-memory.md creation, summary) runs inline in the current session. Per task-3 instructions, dropped from scope; see the Context Corrections entry above for the exact wording recorded before implementation began.
- [Task 3] `grep -c "Model:"` is a strict literal-substring check — `**Model**: value` (colon outside the closing `**`) does NOT contain contiguous `Model:` and fails the grep. Every persona insertion uses `**Model:**` (colon inside the bold delimiters) specifically so the substring survives. Future edits to these report templates should preserve that exact bolding, not "fix" it to the more common `**Word**: value` style used elsewhere in the same files.
- [Task 3] hotfix.md has exactly one subagent dispatch site (Phase 3 reviewer); it does not dispatch a developer subagent — Phase 2 implementation is done by the current session itself. build.md's single dispatch-loop insertion (before Step 3, after the Step 2 prompt template) covers developer + reviewer + orchestrator generically per the task instruction, rather than three separate insertions.
- NOTHING_NOVEL — Task 3 (pure markdown insertion task; no code, no CLI runs beyond the verification greps).

## Task 4 additions

- [Task 4] AC3's "pointer, not duplication" check is a literal-substring grep against a specific phrase from the commands/LEARNINGS.md entry ("only honored when the skill itself runs as a forked subagent"). Paraphrasing the *meaning* isn't enough if the paraphrase happens to reuse the same word run — checked by writing the internals.md sentence with a deliberately different clause order/wording ("applies... only when that skill is dispatched as a forked subagent") and grepping the exact LEARNINGS phrase against internals.md post-edit to confirm zero hits, rather than eyeballing "close enough."
- NOTHING_NOVEL — Task 4 otherwise (pure two-file markdown edit; skills chain left semantically unchanged, only value list gained `fable` per task-1; no CLI runs needed beyond text greps for AC verification).

## Task 5 additions

NOTHING_NOVEL — Task 5 (pure comment-block addition to `build/config.yaml.example`, no code touched). Wording drawn directly from `build/internals.md` ## Config → Roles (canonical, matched closely: dispatch-time resolution, project > global > unset precedence, no default_model/task_models fallback, omit-param rationale) and Task 2's `resolve_role`/`cmd_role` behavior. Verified both scratch scenarios (roles uncommented → `sonnet`; fully-commented as-shipped → `inherit` + stderr warning), both exit 0, per AC1/AC2. `git diff --name-only` confirmed only `build/config.yaml.example` changed by this task (a separate, pre-existing uncommitted change to `plans/model-config-extension/build-log.md` from task-4's orchestrator note was already dirty in the worktree before this task started — left untouched, not committed as part of task-5).
