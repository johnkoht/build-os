# Review: clean-up-after-yourself

Command run: /ship (build of approved plan, Changes 1-5); reviewer: Opus, one pass, sha a437df6, base a4e5f7a.

## /wrap

- Working tree: clean except untracked tests/__pycache__ (not committed)
- Quality gates: `python3 -m unittest discover tests` 174 tests OK (with PYTHONUSERBASE set, because suites override HOME); tests.test_scratch_done 34 OK
- Scratch clean-up: reviewer scratch removed with scratch-done

## Verdict: APPROVED

Reviewer ran sabotage on the worktree guard (red without it) and confirmed every SabotageTests case.

BACKLOG (not fixed, per plan scope):
1. (FOLDED in 14569e3) TMPDIR root may still be a dir inside $HOME (e.g. $HOME/code); consider requiring TMPDIR outside $HOME or pinning to /private/var/folders/*/T. The old reference was stricter.
2. (FOLDED in 14569e3, plus no-arg usage exit 2) The reference's `*/line-*|*/qa-*` QA-tree refusal is not in the plan; a plain-clone QA tree under scratch-* would be removable. Construct to confirm.
3. A name ending in a newline resolves to its parent name via $(...); stays inside roots.
4. tmpdir-home sabotage removes both home guards; no-arg call exits 0 silently; find errors ignored.
5. 6 errors reported when running all modules in one unittest call without discover; same at base.

## Delta review (14569e3)

Adds: TMPDIR equal to or under $HOME refused; line-*/qa-* path components refused; no arguments prints usage, exit 2; each with a test and a sabotage twin. tests.test_scratch_done 40 OK; `discover tests` 180 OK (PYTHONUSERBASE set for the HOME-overriding suites). Reviewer re-ran and sabotaged the new guards in a scratch copy: red without them. No DEFECTs.

Final reviewer: APPROVED 14569e3
