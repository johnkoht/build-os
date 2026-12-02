---
title: Clean up after yourself: agents remove their own scratch and finished worktrees
slug: clean-up-after-yourself
status: draft
created: 2026-12-02
has_pre_mortem: false
has_review: false
has_prd: false
---

# Clean up after yourself

## What John sees

Nothing changes in how he works. Agents stop leaving gigabytes of review copies, sabotage copies and finished worktrees behind, so the Mac doesn't fill up. `/wrap` shows one more checklist row:

```
| Clean-up | own scratch dirs removed; own worktree removable once merged | done, N/A, or ⚠️ (lists what's left and its size) |
```

## Problem

On 2026-12-02 John's Mac Data volume reached 117 MB free and every session stopped: no command could run, and a deploy failed mid-check. The space was about 42 GB of Claude session temp files (old review and sabotage copies) plus about 7.5 GB of finished worktrees in one repo alone. The guidance said "leave scratch files for the janitor", and nothing made the janitor run often enough.

John (12-02): "can we make sure to update build-os instructions or claude.md etc so that agents are cleaning up after themselves." Construct already has the fix (its agent defs, RULES block, QA's closing step and Prime's disk alarm). This plan puts the general part in build-os so every project gets it.

## Goal

Every agent that makes scratch removes its own scratch when it finishes, with one safe command. The agent that merges or abandons a branch removes that branch's worktree. `/wrap` checks both. Nothing new blocks work: the `/wrap` row warns and never fails.

## Changes

1. **`bin/scratch-done`, new.** The one allowed delete, moved from John's `~/.local/bin` into build-os so every install has it.
   - `scratch-done <dir>...` removes a dir only if it resolves under a session scratchpad (`/private/tmp/claude-<uid>/<project>/<session>/scratchpad/<child>`) or system temp (`$TMPDIR/<child>`, `/private/var/folders/*/T/<child>`). Extra roots come from `BUILD_OS_SCRATCH_ROOTS` (colon-separated) for other harnesses.
   - It refuses: a scratchpad or session root itself; anything holding `.git` (a worktree goes through `git worktree remove`); QA trees (`line-*`, `qa-*`); anything outside those roots.
   - It prints each dir removed and its size, and exits non-zero if it refused anything.
   - Test: `tests/test_scratch_done.sh` covers a removal, the four refusals, a symlink pointing outside the roots, and a path with spaces.
2. **`build/agents/developer.md`, Constraints.** Add "Clean up after yourself":
   - Make every copy under a `mktemp -d` dir in your scratchpad, and remove it with `scratch-done` when you finish.
   - Remove your own worktree with `git worktree remove <path>` (never `--force`) once its branch is merged or abandoned, never while a reviewer or merger still needs the head.
   - Put what you freed in your final report. Never touch another session's files.
3. **`build/agents/reviewer.md`.** Each sabotage or scratch copy goes under a `mktemp -d` dir and is removed with `scratch-done` once the verdict is written. Keep one only when the report names it as evidence.
4. **`build/agents/gitboss.md`.** Whoever merges removes the merged, clean worktree in the same step (`git worktree remove`, `git branch -d`, never `-D` or `--force`).
5. **`commands/wrap.md`, one checklist row, "Clean-up".**
   - It lists the session's own scratch dirs that still exist, with sizes (`du -sh`), and says whether this branch's worktree is clean and merged, so it can be removed after the merge.
   - Pass: none left, or N/A. Otherwise ⚠️ with the list. It never fails a wrap.
6. **`commands/cleanup.md`.** Note that agents now clean their own scratch, and the janitor's scratch sweep is the backstop, using `scratch-done`.

Not in scope: a disk alarm. That lives in each project's watchdog (Construct has one in prime.md). No hook, no new gate, no change to the guard hooks.

## Acceptance

- `tests/test_scratch_done.sh` passes, and each refusal case goes red when its guard is removed (sabotage).
- The `/wrap` output on a branch with a leftover scratch dir shows the ⚠️ row with the dir and its size. On a clean branch it shows done.
- `build-install.py` installs `scratch-done` on PATH (or the adapter README says where it lives) for the claude adapter.
- No existing test changes behaviour.

## Risks

- **Deleting the wrong thing.** Mitigated: the path allowlist, the `.git` refusal, the root refusal, and the sabotage tests. `rm` stays banned everywhere else.
- **Removing a worktree someone still needs.** Mitigated: only after merge or abandonment, only the agent's own, never `--force`, so git refuses a dirty tree.
- **The unpushed main checkout.** This plan's worktree is cut from HEAD (6bf3d8f). The main checkout's uncommitted hooks work is untouched. Pushing the 43 unpushed commits is John's call, not this plan's.

## Needs John

- Approve the plan (queue).
- Whether to push build-os main afterwards (43 commits are already unpushed): a separate decision.
