# build/hooks — PreToolUse Hooks

These hooks fire via the Claude Code `PreToolUse` event (wired in `~/.claude/settings.json` by the staged `install.sh` transaction). All three hooks are **fail-open**: any ambiguity, parse error, or missing dependency results in `exit 0` and the tool call proceeds normally.

---

## isolation-guard.sh

**Purpose:** Catches ad-hoc source edits on the MAIN checkout of build-os-managed projects and surfaces an `ask` prompt routing to `/ship` or `/hotfix`.

**Matcher (settings.json):** `Edit | Write | MultiEdit | NotebookEdit`

**Logic:**
1. Reads `tool_input.file_path` (or `notebook_path`) from stdin JSON.
2. Resolves relative paths against `cwd`.
3. Finds the git toplevel from the file's directory.
4. **Early-exit** if no `.build/` dir at toplevel (not a build-os-managed project).
5. Exits if inside a linked worktree (`--git-dir` contains `/worktrees/`).
6. Checks repo-relative path against the allowlist: `plans/`, `memory/`, `.build/`, `LEARNINGS.md`.
7. On block: emits `permissionDecision: "ask"` with a reason routing to `/ship` (features) or `/hotfix` (bugs).

**Test harness:** `test-isolation-guard.sh`

---

## plan-redirect.sh

**Purpose:** Intercepts `EnterPlanMode` in build-os-managed projects and denies it, redirecting the agent to `/plan` instead. Native plan mode auto-jumps to execution and cannot host the `/plan → /approve` gate.

**Matcher (settings.json):** `EnterPlanMode`

**Logic:**
1. Reads `tool_name` and `cwd` from stdin JSON.
2. Defensive guard: exits 0 if `tool_name != "EnterPlanMode"`.
3. Resolves `cwd` (EnterPlanMode has no `file_path`).
4. Finds the git toplevel from `cwd`.
5. **Early-exit** if no `.build/` dir at toplevel (not a build-os-managed project — native plan mode is left untouched in non-build repos).
6. On redirect: emits `permissionDecision: "deny"` with a reason explaining `/plan` is the correct entry point, saves to `plans/`, and gates with `/approve`.

**Test harness:** `test-plan-redirect.sh`

---

## worktree-guard.sh

**Purpose:** Blocks git branch **creation** and branch **switches** in the shared MAIN checkout of a build-os-managed project (or the build-os source repo itself). When multiple agents share one working tree, a `git checkout -b` / `git switch` mutates the shared `HEAD` and drags every other session onto the new branch. Routes the agent to an isolated worktree (`EnterWorktree` / `/ship`) instead.

**Matcher (settings.json):** `Bash`

**Logic:**
1. Reads `tool_input.command` + `cwd` from stdin JSON. Fail-open on empty/malformed.
2. **Escape hatch:** if the command string *begins* with `BUILD_OS_ALLOW_BRANCH=1` (anchored to start), pass through — a deliberate per-command opt-out.
3. **Self-gate:** act only if `cwd`'s toplevel has a `.build/` dir OR contains `build/hooks/isolation-guard.sh` (the build-os source repo, which has no `.build/`). Otherwise pass through.
4. **Worktree pass-through:** if `--git-dir` resolves to `*/worktrees/*`, pass through — a branch switch inside a linked worktree only moves that worktree's HEAD, which is safe.
5. Tokenize the command, find the first exact `git` token; the token immediately after it must be the subcommand (a global option like `-C`/`-c` before the subcommand → fail-open).
6. **Decision ladder** for `checkout`/`switch`:
   - `git switch …` → BLOCK (every switch moves HEAD; `--help`/`-h` → PASS)
   - `git checkout` with `--help`/`-h` → PASS
   - `git checkout` with `-b`/`-B`/`--orphan`, or a bare `-` arg → BLOCK (create/switch)
   - `git checkout` with `--` present → PASS (pathspec/file restore)
   - `git checkout <args>` residual → count positional (non-option) args. Exactly ONE positional that resolves via `git -C "$cwd" rev-parse --verify --quiet` → BLOCK (ref switch). Two+ positionals (`git checkout <ref> <pathspec>`) → PASS (file restore from a ref; HEAD does not move). Zero positionals or rev-parse error/ambiguity → PASS (fail-open).
7. On block: emits `permissionDecision: "deny"` with a reason routing to `EnterWorktree` / `/ship` and mentioning the `BUILD_OS_ALLOW_BRANCH=1` escape hatch.

**Test harness:** `test-worktree-guard.sh`

---

## plan-redirect.sh — Manual Verification Procedure


After `install.sh` has merged the hooks into `~/.claude/settings.json`:

1. Open a project that has a `.build/` directory at its git root.
2. In a Claude Code session inside that project, ask the agent to do something that would trigger plan mode — for example: *"Plan how to add a new feature X"* or use the keyboard shortcut to enter plan mode.
3. **Expected (hook working):** The agent is redirected and responds that native plan mode is disabled here, instructing you to use `/plan` instead.
4. **If NOT redirected** (agent enters native plan mode): `EnterPlanMode` is not matchable as a `PreToolUse` event in this version of Claude Code. In that case, rely on the `CLAUDE.md` `/plan` callout (task-7) as the fallback. Note the Claude Code version in the build-log.

**Note on live verifiability:** Empirical verification that `EnterPlanMode` fires a `PreToolUse` hook cannot be automated from a subagent (mid-session settings edits may not reload; subagents cannot drive interactive plan mode). The hook is built **defensively** — it is harmless and fail-open if the matcher never fires, and helpful if it does. Treat live firing as unverified until the manual check above is completed.

Installation now validates settings before activation and journals exact previous bytes; invalid JSON and conflicting baseRef are conflicts. The historical settings-merge shell suite remains a regression fixture; actual installer failure/interruption and preservation coverage is in tests/test_installation.py. See [installation/recovery](../installation.md).

## Executed print coverage — 2026-11-02

Claude Code 2.1.309 real disposable print sessions emitted actual PreToolUse events: source Edit on opted-in main produced `ask` and was denied by the tested `dontAsk` mode; direct Bash branch creation/switch produced `deny`; native Writes to plans/, memory/, .build/ and src/LEARNINGS.md passed; a native child Edit in a linked worktree and a non-Git/non-opt-in Write passed. Initial Write to an unread existing file stopped at Claude's pre-read condition before hook evaluation; the later Read-then-Edit scenario is the actual isolation evidence. EnterPlanMode was absent from the print tool pool despite being requested, so no EnterPlanMode event/interception or interactive parity is claimed. Policy scripts, fail-open ambiguity, self-gates, allowlist and shell parsing gaps are unchanged. See [Task5 evidence](../../plans/multi-harness-build-os/task-5-evidence.md) and its sanitized results. These hooks remain guardrails, not a sandbox.
