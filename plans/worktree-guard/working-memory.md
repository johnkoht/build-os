# Working Memory — worktree-guard

Cross-task knowledge. Every developer reads this before starting and updates it after completing.

## Discovered Patterns
- [Setup] isolation-guard.sh is the canonical fail-open scaffold to mirror (jq locate → stdin read → self-gate → worktree detect → decision). Copy its structure verbatim.
- [Setup] install.sh merge is an inline python3 block (install.sh ~128–192) keyed on `existing_commands` (command-path set) — idempotency is free if the new hook follows the same `not in existing_commands` guard. Hook vars are argv positional; add worktree-guard as argv[4].

## Active Gotchas
- [Setup] FAIL-OPEN IS P0: hook fires on every Bash call in every repo. Only the terminal deny path writes stdout; everything else exits 0. `|| { exit 0; }` on every external call. Watch `set -euo pipefail` pipe aborts.
- [Setup] macOS symlink canonicalization + relative git-dir in main checkout — see build/hooks/LEARNINGS.md; reuse isolation-guard's exact resolution.
- [Setup] build-os itself has NO `.build/` marker → self-gate also keys on `build/hooks/isolation-guard.sh` at toplevel. If that file is renamed the self-gate silently dies.
- [Setup] Escape hatch must be anchored to START of the command string (`^BUILD_OS_ALLOW_BRANCH=1 git`), NOT read from the hook's env (inline VAR= never reaches the hook process) and NOT matched anywhere in the string (would match commit messages).

## Shared Utilities Created
*(Add: [Task N] functionName() in path/to/file)*

## Context Corrections
*(Add: [Task N] MISSING_CONTEXT: what was missing and where to find it)*
