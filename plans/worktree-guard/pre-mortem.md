---
title: Pre-Mortem — Worktree Guard
slug: worktree-guard
created: 2026-07-26
---

# Pre-Mortem: Worktree Guard

Expertise loaded: `build/hooks/LEARNINGS.md` (fail-open invariant, `.build/` self-gate, macOS symlink canonicalization, relative git-dir in main checkout, literal-absolute-path wiring). No PROFILE.md for `build/hooks/`.

---

## Risk 1: Non-fail-open bug blocks all shell commands machine-wide (CRITICAL)

**Problem**: The hook fires on EVERY Bash call in EVERY repo. Any code path that emits `deny` (or a non-zero exit interpreted as block) on malformed stdin, missing `jq`, a non-git `cwd`, an unparseable command, or an unexpected `set -e` abort would block all shell commands everywhere — not just git. `set -euo pipefail` (copied from isolation-guard) is itself a hazard: a failing command in a pipe under `-e` exits non-zero mid-script instead of hitting the intended `exit 0`.

**Mitigation**: Every early-return path exits 0. Guard every external call with `|| { exit 0; }` (isolation-guard's pattern). The `deny` JSON is emitted ONLY at the single terminal decision point, never as a side effect. Write the P0 fail-open tests FIRST (TDD): malformed stdin, empty stdin, missing jq (simulate by PATH stripping), non-git cwd, command with no git token — each must assert `exit 0` and empty stdout. Do not let the hook ship if any P0 test is red.

**Verification**: `test-worktree-guard.sh` P0 block runs green; manually pipe `echo '{}' | worktree-guard.sh` and `echo 'garbage' | worktree-guard.sh` → exit 0, no output.

---

## Risk 2: Disambiguation ladder over-blocks file restores / under-blocks branch switches (HIGH)

**Problem**: `git checkout <arg>` is ambiguous. `rev-parse --verify --quiet <arg>` run in the wrong directory (command `cd`s first, or `cwd` differs from repo) resolves incorrectly. A file named like a branch (`git checkout main` where `main` is also a file) → git warns, hook may mis-decide. Over-blocking file restores trains users to reflexively use the escape hatch (Devil's-advocate failure from review).

**Mitigation**: Run `rev-parse` with `git -C "$cwd"`. `--` anywhere in args → PASS unconditionally (covers `checkout <ref> -- file`). `-b/-B` → BLOCK before rev-parse. Only the no-`--`/no-`-b` residual reaches rev-parse. On rev-parse ambiguity or error → fail-open (PASS), never block. Test both directions incl. `checkout .`, `checkout src/`, `checkout file.txt` (non-ref) as PASS and `checkout main`, `checkout <sha>`, `checkout -` as BLOCK.

**Verification**: Test cases for every ladder branch green; `checkout HEAD -- x.md` PASSES (has `--`).

---

## Risk 3: Escape-hatch token parsed too loosely (HIGH)

**Problem**: Grepping the command string for `BUILD_OS_ALLOW_BRANCH=1` anywhere could match inside a quoted string, a commit message, or a later subcommand — accidentally disabling the guard. Too strict and the documented form doesn't match.

**Mitigation**: Match only a LEADING token: command (after optional whitespace) begins with `BUILD_OS_ALLOW_BRANCH=1` followed by whitespace and `git`. Anchor the regex to start-of-string. Document the exact accepted form in README + the deny reason text. Test: leading form → PASS; `git commit -m "BUILD_OS_ALLOW_BRANCH=1"` → still BLOCK.

**Verification**: Two targeted tests (leading PASS, embedded-in-message BLOCK) green.

---

## Risk 4: install.sh merge overwrites existing PreToolUse matchers (HIGH)

**Problem**: Adding a third PreToolUse entry could overwrite the array (clobbering isolation-guard/plan-redirect) or produce a duplicate on re-run of `install.sh` (idempotency). Wrong path form (`~` not expanded) silently no-ops the hook (LEARNINGS).

**Mitigation**: Follow the existing merge pattern exactly; append to the PreToolUse array keyed by matcher, idempotent on re-run (no dup if already present). Wire with `$HOME`-expanded literal absolute path. Extend `test-settings-merge.sh` to assert all THREE matchers coexist after merge AND after a second merge (idempotency).

**Verification**: `test-settings-merge.sh` green; run `install.sh` twice against a temp settings.json → exactly one Bash entry, three matchers total.

---

## Risk 5: build-os self-gate marker drift (MEDIUM)

**Problem**: Self-gate keys on `build/hooks/isolation-guard.sh` existing at toplevel. If that file is renamed/moved, the guard silently stops firing in build-os with no error.

**Mitigation**: Document the coupling in `build/hooks/LEARNINGS.md` ("this marker must move with isolation-guard.sh"). Add a test asserting the build-os repo self-gate fires (via a temp repo containing `build/hooks/isolation-guard.sh` but no `.build/`).

**Verification**: LEARNINGS note present; self-gate test green.

---

## Risk 6: cwd-vs-worktree mismatch (MEDIUM)

**Problem**: The hook detects worktree via `cwd`. If `cwd` is the main checkout but the agent is conceptually in a worktree flow (or vice versa), detection is wrong. Same relative-git-dir gotcha as isolation-guard.

**Mitigation**: Reuse isolation-guard's exact worktree detection (resolve git-dir to absolute, `*/worktrees/*` substring). Inside a worktree → PASS (branch switches there only move that worktree's HEAD, which is safe). Test: `checkout -b` with a worktree cwd → PASS.

**Verification**: Worktree pass-through test green.

---

## Summary

Total risks identified: 6
Categories: fail-open/robustness, correctness (disambiguation), config/parsing, integration (install.sh merge), documentation debt, environment (cwd detection)
CRITICAL risks (must address before proceeding): **Risk 1 — non-fail-open machine-wide block.** Mitigated by TDD-first P0 fail-open tests + `|| { exit 0; }` on every external call + single terminal deny point. Not a blocker to proceeding *given* those mitigations are enforced during build.

**Ready to proceed with these mitigations?**
