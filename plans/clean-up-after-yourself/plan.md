---
title: Clean up after yourself: agents remove their own scratch
slug: clean-up-after-yourself
status: in-progress
revision: r2 (Opus review ITERATE on r1 @68865d3: fixed roots only, no env widening; the CDPATH false-success and nested-worktree cases fixed in the reference helper; install adopts the existing ~/.local/bin helper; worktree rules dropped, because /ship Phase 6 already removes the ship worktree; cleanup.md item dropped; the /wrap row is scratch-only with a defined lookup; the test is Python so the suite runs it; one runtime.md line covers Codex and Pi; no Construct rm-ban wording)
created: 2026-12-02
has_pre_mortem: false
has_review: true
review: APPROVED 5639f58 (Opus, pass 2); r2.1 folds BACKLOG 1 (unittest) and 2 (plain clones removable)
has_prd: false
---

# Clean up after yourself

## What John sees

Nothing changes in how he works. Agents stop leaving gigabytes of review and sabotage copies behind, so the Mac doesn't fill up. `/wrap` shows one more checklist row, which only warns:

```
| Scratch clean-up | the session scratchpad's direct children still present (du -sh) | done, N/A (harness has no scratchpad), or ⚠️ with the list |
```

## Problem

On 2026-12-02 John's Mac Data volume reached 117 MB free and every session stopped: no command could run, and a deploy failed mid-check. About 42 GB was Claude session scratch (old review and sabotage copies). Nothing told agents to remove their own copies.

John (12-02): "can we make sure to update build-os instructions or claude.md etc so that agents are cleaning up after themselves." Construct already has a project-level version (its agent defs, QA's closing step, and a disk alarm in Prime's watchdog). This plan puts the general part in build-os, so every project gets it.

## Goal

An agent that makes scratch copies removes them when it finishes, with one safe command. `/wrap` reminds, never blocks. Worktrees are out of scope: `/ship` Phase 6 already removes the ship worktree after a confirmed merge.

## Changes

1. **`bin/scratch-done`, new**, adopted from the reference at `~/.local/bin/scratch-done`, which is already fixed for the review's findings 2 and 9.
   - Usage: `scratch-done <dir>...` removes each dir only if it resolves (`CDPATH= cd -- … && pwd -P`) to a child of a fixed root:
     - `/private/tmp/claude-$(id -u)/<project>/<session>/scratchpad/<child>` (Claude);
     - `/private/tmp/claude-$(id -u)/scratch-*/<child>` (shared review scratch, used by Construct);
     - `$TMPDIR/<child>` only when TMPDIR is set, non-empty, resolves, and isn't `/`, `/tmp`, `/private/tmp` or `$HOME`.
   - No environment variable can add roots in v1.
   - It refuses:
     - a root, a scratchpad or a session dir itself;
     - `claude-<uid>` itself;
     - any dir holding a linked worktree (a `.git` FILE anywhere inside it; that goes through `git worktree remove`). Plain clones (a `.git` dir) are scratch and are removed;
     - anything outside the roots.
   - After `rm`, it checks the path is really gone and only then reports success with the size; otherwise it exits non-zero.
2. **`build/agents/developer.md` and `reviewer.md`, Constraints:** one line each. "Make scratch and sabotage copies under a `mktemp -d` dir in your session scratchpad (else `$TMPDIR`), and remove each with `scratch-done <dir>` when you finish, unless your report names it as evidence. Never touch another session's files."
3. **`build/runtime.md`, Shared operations:** one line saying where scratch goes for each harness. "Scratch: `mktemp -d` under the harness scratchpad if it has one, else `$TMPDIR`; remove with `scratch-done`." This covers Codex and Pi without editing each adapter.
4. **`commands/wrap.md`:** the scratch-only checklist row above. It looks at the direct children of the current Claude session scratchpad. When the harness has none, the row says N/A. It is ⚠️ only and never ✗, so `/ship` 5.4 notes it and proceeds.
5. **Install:** `bin/build-install.py` manages `~/.local/bin/scratch-done`. The existing hand-made copy is adopted: the migration step replaces it only when its content matches the reference sha. Otherwise the installer stops and reports, per its existing unowned-conflict rule.

Not in scope (v2): extra roots by env or for other harnesses, a backstop sweep in `/cleanup`, worktree reaping, binding the helper to the calling session, and a disk alarm (per project; Construct has one).

## Acceptance

- `tests/test_scratch_done.py`, run like the existing suites (`python3 -m unittest tests.test_scratch_done`); tests make unique fake project dirs under the real `/private/tmp/claude-<uid>/` and remove them, covers:
  - a removal, plus a path with spaces;
  - refusals of: a root, a scratchpad, `claude-<uid>`, a symlink out of the roots, `..` back to a root, a nested linked worktree (and a plain clone is removed), `TMPDIR` unset, `TMPDIR=/tmp`, and `TMPDIR=$HOME`;
  - with `CDPATH` set, it reports the real outcome.
  - Each refusal goes red when its guard is removed (sabotage).
- `/wrap` on a session with a leftover scratch dir shows the ⚠️ row with its size. With none, it shows done.
- The installer adopts the existing helper on John's Mac with no conflict error.
- No existing test changes behaviour.

## Risks

- **Deleting the wrong thing.** Mitigated by fixed roots, real-path resolution, root and `.git` refusals, the post-delete check, and sabotage tests.
- **Another session's scratch is still deletable by path.** That is v2 (binding to the calling session). The role text says to remove only your own.
- **The unpushed main checkout.** This plan is a worktree off HEAD 6bf3d8f. The main checkout's uncommitted hooks work, including the isolation-guard pause John chose to keep (queue 103), is untouched. Pushing build-os is John's call.

## Needs John

- Approve the plan (queue).
