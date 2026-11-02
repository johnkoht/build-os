# LEARNINGS — bin/

## build-config: never-blocks contracts need shape guards, not just value guards

`role <name>`'s contract is "any failure → print `inherit`, warn, exit 0" — bad config must never
crash a build. The first implementation validated bad *values* (`sonnett`) but crashed on bad
*shapes*: `roles: {developer: [a, b]}` hit `value not in DISPATCHABLE_MODELS` with an unhashable
type (TypeError), and `roles:` authored as a YAML list broke dict indexing in `resolve_role`.
Both were plausible hand-edit mistakes in a user-authored YAML file — precisely what the contract
exists to survive. Guards: `isinstance(value, str)` before any set-membership check on YAML data;
`isinstance(layer, dict)` before indexing (`cfg.get(...) or {}` only catches falsy, not
wrong-typed truthy). When testing a graceful-degradation contract, enumerate input shapes
(int/bool/list/dict/null/non-mapping), not just bad values of the expected type.

## build-config: two model vocabularies, deliberately distinct

`KNOWN_MODELS` = legal *config* values (includes `inherit`). `DISPATCHABLE_MODELS` =
`KNOWN_MODELS - {"inherit"}` = values a skill may pass as the Agent tool's `model` parameter
(the tool's enum has no `inherit`; passing it fails the dispatch — skills omit the param
instead). Derived, not a second hardcoded list. Keep it that way; if they ever diverge further
(frontmatter vocabulary vs dispatch vocabulary), split explicitly, don't overload one set.

## Testing build-config: scratch prefixes + one seeding gotcha

All testing runs under `BUILD_OS_REPO=<repo> BUILD_OS_CLAUDE_HOME=<scratch>/claude` (never the
real `~/.claude`). Gotcha: sync-dependent subcommands exit 4 ("run install.sh first") unless
`<scratch>/claude/commands` exists — seed it as a symlink to `$REPO/commands` first. The
missing-pyyaml path is testable by overriding `builtins.__import__` to raise ImportError for
`yaml` only, then exec'ing the script source.

## Merge boundaries use Git ancestry, not plan presence

**What**: `build-boundary` is a small stdlib-only diagnostic called by ship before merge/resume.
**Why this matters**: Planning artifacts already exist on main before implementation, while model config dependencies may be unavailable. Neither plan presence nor optional YAML parsing should decide merge state.
**Details**: Validate full commit IDs, base ancestry, finalized plan/PRD and explicit local mainline. Pending resumes require the recorded linked worktree and branch; confirmed ancestry remains terminal after workspace cleanup. The checker never fetches, writes, merges or authorizes. Squashed/rebased histories require explicit evidence reconciliation rather than guessed equivalence.
**Source**: multi-harness-build-os task-1, 2026-11-01.
