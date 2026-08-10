# Post-Merge Verification Manual — model-config-extension

Run these four steps **after** `feature/model-config-extension` merges to `main`. They can't run
during the build itself: steps 1 and 2 touch live, symlinked user state
(`~/.claude/build/config.yaml`, `~/.claude/commands/`) that the worktree deliberately never
writes to (a worktree edit to `~/.claude/build/config.yaml` would silently no-op through the
symlink — see plan.md non-goals).

Each step is copy-pasteable. The only things you fill in yourself are the model values in step 1
(suggested defaults are given).

---

## Step 1 — Configure roles in the live global config

Edit `~/.claude/build/config.yaml` (the live, gitignored global config) and add a `roles:`
section. Use the freshly-updated commented block in `~/.claude/build/config.yaml.example` as the
template — it now documents the roles vocabulary, precedence, and the omit-param fallback
alongside the existing `skills`/`task_models`/`default_model` blocks.

```bash
open ~/.claude/build/config.yaml   # or your editor of choice
```

Suggested starting values (uncomment and adjust in the live file):

```yaml
roles:
  developer:       sonnet  # implementation work — execution-bucket economics
  orchestrator:    sonnet  # dispatch loop bookkeeping
  reviewer:        sonnet  # per-task code review; bump to opus for judgment-heavy plans
  gitboss:         haiku   # mechanical pre-merge checks
  product-manager: opus    # plan/PRD shaping
```

Save the file. This step alone does nothing yet — the dispatch rule that reads it only ships in
command bodies, and those bodies don't propagate to the materialized `~/.claude/commands/` copy
on their own (step 2).

---

## Step 2 — Propagate command-body edits

**Established gotcha, confirmed 3x**: materialized command bodies in `~/.claude/commands/*.md` do
NOT update on `git pull` or merge. `bin/build-config sync` only rewrites the `model:` frontmatter
field — it does not touch the body text where the dispatch rule lives. The fix is to delete the
stale materialized files and force a resync.

```bash
rm ~/.claude/commands/build.md ~/.claude/commands/ship.md ~/.claude/commands/hotfix.md && build-config sync --global
```

That list is exactly `build.md`, `ship.md`, `hotfix.md` — matching task-3's actual scope.
`plan-to-prd.md` was **not** edited in this branch (it has no Agent-tool dispatch site; see
`working-memory.md` → Context Corrections) and does not need to be removed here.

No sync needed for `build/AGENTS.md`, `build/internals.md`, `build/agents/*.md`, or
`build/config.yaml.example` — those are live via the `~/.claude/build` symlink the moment the
merge lands on `main`; there's no materialized copy to go stale.

---

## Step 3 — Live dispatch check

Before running the live check, set `/model` in the current session to something **different**
from the role model you configured in step 1 (e.g. if step 1 set `developer: sonnet`, switch the
session to `opus` or `haiku`). The `Model:` line only proves the dispatch rule fired if the
dispatched subagent's model differs from the session's — if they happen to match, the check passes
vacuously even when the rule never engaged.

In any build-os-enabled project session, run a skill that dispatches a role subagent — e.g. `/hotfix`
on something small, or a `/build` task that reaches a developer/reviewer/orchestrator dispatch.

Confirm the completion report includes a `Model:` line, and that it shows the model you configured
in step 1 (e.g. `sonnet`) — **not** `inherit`. If it shows `inherit`, the dispatch rule fell
through to the omit-param fallback, which means either the role wasn't resolved as expected or
step 2 didn't take — recheck both before assuming a code bug.

---

## Step 4 — PATH resolution check

`build-config` must resolve roles correctly when invoked from **outside** a build-os project
directory (skills call it bare, relying on the PATH install from `install.sh`, not the
repo-relative `bin/build-config`).

```bash
cd ~ && build-config role developer
```

Expected: prints the model you configured in step 1 (e.g. `sonnet`), exit code `0`.

Then confirm the never-blocks contract for an unconfigured/unknown role:

```bash
cd ~ && build-config role nonexistent
```

Expected: stdout `inherit`, a warning on stderr, exit code `0` (never blocks a dispatch, even for
role names that don't exist).

---

## Step 5 — Permission allowlist

Autonomous loops (`/build`, `/ship`, `/hotfix`) now shell out to `build-config role <name>` once
per subagent dispatch. Without an allowlist entry, each call prompts for Bash permission,
interrupting the loop. Add an entry to `permissions.allow` in `~/.claude/settings.json`:

```json
{
  "permissions": {
    "allow": [
      "Bash(build-config role:*)"
    ]
  }
}
```

Merge this into the existing `allow` list rather than overwriting it.
