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

NOTHING_NOVEL — Task 1 (no new patterns beyond the above scratch-prefix detail; AC3 pre/post `show` comparison was recovered after-the-fact via `git show HEAD:bin/build-config` since edits were made before capturing the baseline — worked fine but future tasks should capture the pre-change baseline literally first as instructed).

## Task 2 additions

- [Task 2] Project-layer resolution for `role`/roles needs no `scope` parameter (unlike `resolve_model`, which takes an explicit `scope` arg to decide whether to include the project chain at all). `project_config_path()` = `Path.cwd() / ".build" / "config.yaml"`; `load_yaml_file()` already returns `{}` when the path doesn't exist, so a plain "check project dict first, then global dict" in `resolve_role()` naturally degrades to global-only when no project config is present — no `scope` plumbing needed. To exercise the project-override AC, `cd` into a scratch project dir containing `.build/config.yaml` and run `bin/build-config` via absolute path (repo-relative `bin/build-config` won't resolve once cwd changes) with `BUILD_OS_REPO` still pointing at the worktree.
- [Task 2] Missing-pyyaml handling for `role` had to special-case the module-level `try: import yaml / except ImportError: ... sys.exit(2)` block: the existing block runs unconditionally at import time, before argparse even sees the subcommand, so a generic "role never blocks" requirement can't be satisfied by touching `cmd_role()` alone. Fix: peek at `sys.argv[1] == "role"` inside the except branch (before argparse parses anything) and short-circuit to `print("inherit"); print(PYYAML_MISSING_MSG, file=sys.stderr); sys.exit(0)` instead of the normal `sys.exit(2)`. Other subcommands are untouched (still hard-fail with exit 2 + the install hint, as before task-2).
- [Task 2] AC6 (simulate missing pyyaml) method used: `python3 -c` script that overrides `builtins.__import__` to raise `ImportError` only for `name == "yaml"`, sets `sys.argv`, then `exec(compile(open('bin/build-config').read(), ..., 'exec'), {'__name__': '__main__'})`. Reliable, no PYTHONPATH/venv juggling needed since pyyaml is presumably importable from site-packages regardless of `-S`/`PYTHONPATH` tricks in this environment.
- [Task 2] `resolve_role()` deliberately kept as a separate function from `resolve_model()` (own vocabulary: `roles:` only, no `default_model`/`task_models` fallback), per the pre-mortem mitigation. Source strings follow the same `"{layer}.roles.{name}"` convention `resolve_model()` uses for skills (`"global.skills.{name}"` etc.) for display consistency in `show`.
- [Task 2] `inherit` as an explicitly-configured role value must be checked *before* the `DISPATCHABLE_MODELS` membership check in `cmd_role()` — `DISPATCHABLE_MODELS = KNOWN_MODELS - {"inherit"}` by design (task-1), so `"inherit" not in DISPATCHABLE_MODELS` is true and would otherwise trip the "unknown model" warning path incorrectly (AC5 requires no warning for explicit `inherit`).
