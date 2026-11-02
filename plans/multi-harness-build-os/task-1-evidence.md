# Task 1 evidence

Implementation: adapter operation contract, complete 14-command inventory, per-surface capability manifests, source/runtime evidence, and a read-only production merge-boundary CLI wired into `/ship`. No native shipping capability is marked verified. Codex CLI 0.166.0 and Claude Code 2.1.309 are version/help observations only; Pi absent. Official documentation references are in `adapters/runtime-evidence.md`.

## Automated checks

- `python3 -m unittest discover -s tests -v`: 15 tests passed (12 disposable Git/CLI cases, 3 inventory/manifest/caller contract cases). Tests include actual conflicting merge, declined resume, mainline inclusion after workspace removal, provenance across harnesses, missing/malformed evidence, wrong workspace/base/ref and current task drift. Tests call the production helper; no copied boundary implementation.
- Existing `bin/build-config self-test`: both frontmatter fixtures round-trip byte-identically.
- Existing hook suites: isolation 13/13; plan redirect 8/8; settings merge 37/37; worktree guard 34/34 (92 assertions total).
- Python compile checks for helper/tests and `git diff --check`: passed. No shell executable changed.

Regression checks ran with scratch HOME, BUILD_OS_CLAUDE_HOME and BUILD_OS_REPO. PyYAML 6.0.3 was installed only in scratch venv `/var/folders/rx/wg0xtbrj3rd446j2_zcr37km0000gn/T/build-os-task1-gates-n9_imldn/venv`; no live install/sync/config changes. The legacy settings test mirrors merge logic and is baseline coverage only; actual production-installer transaction checks remain Task 4.

## Limits and handoff

The boundary checker is read-only: it does not fetch, merge, authorize, change lifecycle or run build tasks. Local mainline ancestry must be refreshed by gitboss. Squash/rebase equivalence requires explicit evidence reconciliation. Missing metadata is incomplete. Installer Task 4 must package `bin/build-boundary` with the snapshot. Native runtime smoke/approval/model/role/policy evidence remains Tasks 5–7; this task establishes the contract and executable Git scenarios, not native runtime conformance.

Independent post-work review is pending; PRD status remains unchanged until the orchestrator accepts it.
