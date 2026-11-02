# Claude binding

Select `claude` explicitly. This binds the shared operations in `build/runtime.md`; it never replaces the canonical `commands/<name>.md` body. The `cli` capability record distinguishes procedural/documented behavior from real native verification; Task 5 records smoke results. Do not treat this binding as blanket support evidence.

## Entrypoints and legacy compatibility

Keep every familiar slash name (`/plan`, `/approve`, `/ship`, etc.) and preserve `$ARGUMENTS` exactly. Claude command files live in `~/.claude/commands/` (or the explicit test override `BUILD_OS_CLAUDE_HOME/commands`); project overrides historically live in `.claude/commands/`. `entrypoints.json` contains native metadata only. The generator applies `disable-model-invocation: true` to approve while retaining the shared user-intent check. Missing this native restriction is a generation error, never grounds for automatic approval. Inline parent workflows stay interactive; do not emit `context: fork` for workflows that need user decisions.

Legacy `build-config` calls without a harness selector mean Claude. These calls keep global configuration at `~/.claude/build/config.yaml` (override `BUILD_OS_CLAUDE_HOME/build/config.yaml`) and personal collaboration preferences live beside it under `memory/`. Unscoped native model aliases are `opus`, `sonnet`, `haiku`, `fable` and `inherit`. These are never identifiers for another harness. Existing `~/.claude/build` compatibility remains until migration; do not change real global files during development. If neutral and legacy personal files differ, report the conflict without choosing or overwriting either. Explicit `--harness claude` selects `$BUILD_OS_CONFIG_HOME/config.yaml` and optional `harnesses.claude` fields. Neutral path/config resolution and staged snapshot installation are implemented; see `build/installation.md` for trusted prior provenance, external preference aliases and explicit recovery. Native runtime verification remains Task 5. `build-config diagnose` reports the active path and conflicts read-only.

## Dispatch role and Load context

Use Claude’s Agent tool for a separate worker. At the dispatch boundary, call `build-config role <role>` for developer, reviewer, orchestrator, gitboss or product-manager. The current legacy command is PATH-installed; if missing, nonzero or `inherit`, omit Agent’s `model` parameter. Never pass literal `inherit`. Otherwise pass the supported native model value. Always attach the resolved four-layer context from `build/runtime.md`, actual absolute worktree, task identity and required report. Project-local personas are prompt context, not a reason to omit core standards. Read-only roles receive read/bash/grep/find/ls access; developer gets editing access as required. Do not rely on the parent’s cwd being inherited correctly—verify it in the child.

For `/projects` table scan, per-plan verification and cross-plan pass, preserve the deliberate mechanical choice: Agent `subagent_type: "Explore"`, `model: "haiku"`; use `general-purpose` only when broader access is needed while retaining the read-only constraint. These workers are not role-configured. Pass the canonical procedure and original mode argument. Keep the interactive cleanup parent inline and dispatch workers sequentially. Model metadata alone is not execution evidence: inline workflows do not become a different model merely because a generated header names one. Report configured selection separately from runtime-observed identity.

## Enter / Exit workspace

Prefer native `EnterWorktree(name: "{slug}")`. Its `.claude/worktrees/{slug}` workspace must start from intended current HEAD, including the committed planning artifacts. `worktree.baseRef: head` is the legacy installation setting; verify the actual base, not just that setting. If unavailable or wrong, stop and report the supported isolated-workspace handoff rather than begin source edits on main. After entering, bind every tool and child to the returned absolute path and verify actual Git root/branch/base. Add `.claude/worktrees/` to project ignore rules only through an approved non-destructive project change.

Only after merge-boundary confirmation and clean-state checks use `ExitWorktree(action: "remove")`. Declined/failed merge retains workspace, branch and evidence. New-session nudge may use `/clear`; do not clear context or remove work automatically.

## Confirm intent and policy

Approve’s native `disable-model-invocation` blocks automatic model invocation; still require the real user’s request. Native tool permission consent is separate from plan/merge consent. Human merge confirmation remains interactive in gitboss after wrap and review.

Legacy transport is `PreToolUse`: Edit/Write/MultiEdit/NotebookEdit → `build/hooks/isolation-guard.sh`, EnterPlanMode → `plan-redirect.sh`, Bash → `worktree-guard.sh`. New settings contain shell-quoted absolute hook paths through the active core snapshot path; the compatibility build directory remains available for legacy callers. Keep existing JSON payload/permissionDecision behavior and fail-open ambiguity; do not duplicate policy logic here. EnterPlanMode hookability remains unverified. See `build/hooks/README.md` and LEARNINGS for coverage, `.build` self-gating, directory allowlist and accepted shell-parsing gaps.

Retrofit diagnostics inspect those existing settings and the worktree base setting read-only, report each missing binding, and show the proposed selected-target installation separately. Do not silently run a global installer as part of a project audit. Native smoke must use a disposable opted-in project and record actual behavior before reporting enforcement; a settings entry alone proves only configuration.
