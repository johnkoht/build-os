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
