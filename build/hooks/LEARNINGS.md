# LEARNINGS — build/hooks/

Gotchas and invariants for the build-os PreToolUse guardrail hooks.

## Invariants (do not break)

- **Fail-open, always.** Every hook must `exit 0` on ANY ambiguity: no `jq`, empty/malformed stdin,
  not a git repo, missing `file_path`, relative path with no `cwd`, path outside the toplevel.
  These hooks run on EVERY matching tool call in EVERY repo — a non-fail-open bug breaks editing
  machine-wide. Never emit `exit 2` except via the intended decision path (and the decision path
  uses stdout JSON + `exit 0`, not exit 2).
- **Self-gate by `.build/` marker.** Do nothing (exit 0) unless the file's git toplevel has a `.build/`
  dir. This keeps the hooks inert in non-build-os repos and in build-os itself (which has no `.build/`).
- **Allowlist by DIRECTORY, never by file extension.** build-os's own source is markdown, so an
  extension-based allowlist would be a no-op here. Allowlist: `plans/`, `memory/`, `.build/`, `LEARNINGS.md`.

## Gotchas

- **macOS symlink canonicalization.** `mktemp -d` yields `/var/folders/...` (a symlink) while
  `git rev-parse --show-toplevel` yields the canonical `/private/var/folders/...`. To compute the
  repo-relative path, canonicalize the file's dir with `cd "$dir" && pwd -P` BEFORE stripping the
  toplevel prefix — otherwise the prefix never matches and allowlisting silently fails.
- **git-dir is relative in the main checkout.** `git rev-parse --git-dir` returns `.git` (relative) in
  the main checkout but an absolute `.../.git/worktrees/<name>` in a linked worktree. Resolve to
  absolute (`cd "$file_dir" && cd "$git_dir" && pwd -P`) before the `*/worktrees/*` substring test.
- **`EnterPlanMode` hookability is unverified.** `plan-redirect.sh` is built defensively; whether a
  PreToolUse matcher on `EnterPlanMode` actually fires in a given Claude Code version must be checked
  manually (see README.md). Fallback: the CLAUDE.md `/plan` callout.
- **Absolute paths in settings.json.** The staged installer uses shell-quoted absolute `$BUILD_OS_HOME/build/hooks/...` paths, so core paths containing spaces execute correctly. Legacy compatibility aliases remain available. Never use literal `~`; native expansion is undocumented.

## worktree-guard.sh specifics

- **Branch-vs-pathspec disambiguation.** `git checkout <arg>` is ambiguous (branch switch vs. file restore). The hook resolves it the way git itself does: `--` anywhere → PASS (pathspec); `-b`/`-B`/`--orphan`/bare `-` → BLOCK; otherwise count positional args — exactly ONE positional that `git -C "$cwd" rev-parse --verify --quiet` resolves as a ref → BLOCK (a switch). **Two+ positionals (`git checkout <ref> <pathspec>`) → PASS** — a trailing pathspec makes it a file restore from that ref, HEAD does not move, even without `--`. Zero positionals or rev-parse error → PASS. `git switch` is an unconditional BLOCK (no read-only form) except `--help`/`-h`.
- **Fail-open on hard-to-parse commands (accepted gap).** The hook only analyzes when the token IMMEDIATELY after the first exact `git` token is `checkout`/`switch`. A global option before the subcommand (`git -C <path> checkout …`, `git -c k=v switch …`) → fail-open (PASS). Likewise git buried in `&&`/subshells/quotes beyond simple whitespace tokenization → fail-open. Deliberate: never mis-parse into a wrong `deny`. Covers the overwhelmingly common direct forms.
- **Escape hatch is parsed, not env-read.** `BUILD_OS_ALLOW_BRANCH=1 git …` must be anchored to the START of the command string. It is matched from `tool_input.command`, NOT read from the hook's own environment — an inline `VAR=1 git …` exports the var only to the spawned command, never to the hook process. Anchoring to start prevents a quoted mention (e.g. in a commit message) from disabling the guard.
- **build-os self-gate marker coupling.** build-os has no `.build/` dir, so the self-gate also fires when `build/hooks/isolation-guard.sh` exists at the toplevel. **If that file is ever renamed/moved, update the marker in `worktree-guard.sh` too** — otherwise the guard silently stops firing in build-os itself.

## Tests

Each hook has a `test-*.sh` harness using temp git repos. Run them after any change; they assert the
fail-open cases + the allowlist both directions. Never let a hook change ship without green tests.
