# Task 1 evidence

Implementation: adapter operation contract, complete 14-command inventory, per-surface capability manifests, source/runtime evidence, and a read-only production merge-boundary CLI wired into `/ship`. No native shipping capability is marked verified. Codex CLI 0.166.0 and Claude Code 2.1.309 are version/help observations only; Pi absent. Official documentation references are in `adapters/runtime-evidence.md`.

## Automated checks

- `python3 -m unittest discover -s tests -v`: 24 tests passed (21 disposable Git/CLI cases, 3 inventory/manifest/caller contract cases). Tests include actual conflicting merge, declined resume, mainline inclusion after workspace removal, provenance across harnesses, missing/malformed evidence, wrong workspace/base/ref and current task drift. Tests call the production helper; no copied boundary implementation.
- Existing `bin/build-config self-test`: both frontmatter fixtures round-trip byte-identically.
- Existing hook suites: isolation 13/13; plan redirect 8/8; settings merge 37/37; worktree guard 34/34 (92 assertions total).
- Python compile checks for helper/tests and `git diff --check`: passed. No shell executable changed.

Regression checks ran with scratch HOME, BUILD_OS_CLAUDE_HOME and BUILD_OS_REPO. PyYAML 6.0.3 was installed only in scratch venv `/var/folders/rx/wg0xtbrj3rd446j2_zcr37km0000gn/T/build-os-task1-gates-n9_imldn/venv`; no live install/sync/config changes. The legacy settings test mirrors merge logic and is baseline coverage only; actual production-installer transaction checks remain Task 4.

## Limits and handoff

The boundary checker is read-only: it does not fetch, merge, authorize, change lifecycle or run build tasks. Local mainline ancestry must be refreshed by gitboss. Squash/rebase equivalence requires explicit evidence reconciliation. Missing metadata is incomplete. Installer Task 4 must package `bin/build-boundary` with the snapshot. Native runtime smoke/approval/model/role/policy evidence remains Tasks 5–7; this task establishes the contract and executable Git scenarios, not native runtime conformance.

Independent post-work review approved after one iteration; see task-1-review.md. Orchestrator accepted Task 1 after all ACs and checks passed.

## Independent-review regression iteration

The first review reproduced premature `merged` output when main included the finalization commit but the feature workspace contained later unmerged source. Added tests first: 5 of 18 boundary cases failed on the original code, reproducing committed/dirty source and evidence-only early completion. The fix reconciles surviving branch/workspace state before terminal classification. Additional cases cover staged and unstaged changes canceling each other, untracked source, pending evidence, already-merged corrections followed by evidence, complete merge with surviving workspace, removed workspace/branch, removed workspace with unmerged source, and lifecycle drift. Source corrections return incomplete; only this plan's boundary/log evidence can continue as merge-pending. No blanket path exemption or state-manager subsystem was added.

Iteration gate rerun: 24/24 targeted tests, 92/92 existing hook assertions, both config fixtures, compile and whitespace checks passed. Fresh scratch HOME/config: `/var/folders/rx/wg0xtbrj3rd446j2_zcr37km0000gn/T/build-os-task1-review-gates-68wzwaic`; reused the existing scratch PyYAML venv, without global mutations.
