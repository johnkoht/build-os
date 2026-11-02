## Review: Task 4 — Staged installation and conservative project migration

**Verdict: ITERATE**

Reviewed implementation `f0d487a8234242e502bec5b55b2dbe85bdea4911` against `c7e651b`, the entire refined prompt, Task4 PRD ACs, prior context/acceptance, changed source/tests/docs and component LEARNINGS. No expertise profiles exist. Source, live installation/config, commits and PRD completion remain untouched. Existing orchestration artifacts are preserved.

**Technical review:** Two must-fix preservation/coherence failures below. The transaction implementation otherwise has concrete production callers (`install.sh`, `build-config staged_sync`) and meaningful actual-process tests, including every recorded fresh/legacy/upgrade publication boundary. This is not copied merge-logic verification.

**AC review:** Not complete. Untracked checkout content escapes the declared snapshot input boundary through native generation, and existing private file modes are widened during settings merge/personal-file migration.

**Quality/reuse:** Shared frontmatter/config/model logic and neutral canonical workflows are reused. Filename/managed-marker ownership was replaced with recorded generated descriptors; legacy parent and workflow-child provenance are separate. The single template rename to project-agents.md is explicitly authorized; no unexplained deletion or second template exists. Cleanup/retrofit retain approved maintenance gates following the pre-work refinement.

**Documentation impact:** Installation/sync/removal/recovery, neutral preferences and missing-only scaffolding are documented. Codex/Pi output remains generation foundations; native runtime verification and shipping claims remain correctly unverified for later tasks.

### R1 — Generate native outputs from the same validated tracked inventory as the snapshot

**What was wrong:** `bin/build-install.py:projection` independently calls read_skills over the whole checkout commands directory, whereas `source_files` filters snapshot inputs through Git-tracked paths. Compatibility generation also iterates every checkout build child, rather than the validated inventory. The activated snapshot and public managed targets can therefore disagree, and installation publishes untracked developer material that the prompt expressly excludes.

**Production evidence:** In a disposable source initialized exactly like InstallationTests, create an untracked `commands/private-local.md` with valid workflow frontmatter and body `PRIVATE UNTRACKED USER CONTENT`. Actual `bash <source>/install.sh` succeeds: `<scratch-claude>/commands/private-local.md` contains those bytes, while `<active-core>/commands/private-local.md` does not exist. A separate untracked `build/local-user.txt` produces an owned `<scratch-claude>/build/local-user.txt` symlink whose active-core target does not exist. Reproduction roots: `/private/var/folders/rx/wg0xtbrj3rd446j2_zcr37km0000gn/T/build install spaces ohzmidpe` and `.../build install spaces hvypk5bp` (TemporaryDirectory cleanup may remove them; commands/results are recorded here).

**What to do:** Build installation projections and compatibility entries from the same validated included-input set used for the staged snapshot. Exclude untracked workflow/support content from native publication as well as snapshot copying. Preserve canonical source updates for included files, and preserve installed sync without Git. Do not solve this by including arbitrary untracked user content in snapshots. Ensure snapshot sourceVersion/origin and generated outputs describe one coherent input set.

**Files to check:** `bin/build-install.py` source_files/projection/compatibility generation, `tests/test_installation.py`, `bin/LEARNINGS.md`, installation evidence/docs as needed.

**Re-verify:** Add actual installer tests with untracked valid command content and untracked build support files/directories. Assert neither bytes nor aliases are published or owned, the source remains unchanged, and installed sync remains stable. Run all quality gates again.

### R2 — Preserve existing private file modes during merge and migration

**What was wrong:** `merge_settings` returns encoded bytes with the default `0644` mode (`bin/build-install.py:370`). `Transaction.missing` likewise assigns default `0644` when copying legacy personal files (`:204–206`, called by the personal migration loop). Original descriptors record modes, but the newly active files ignore them. This silently broadens access to existing private configuration/preferences.

**Production evidence:** With an existing scratch Claude settings.json containing custom permissions and mode `0600`, actual install succeeds and changes its mode to `0644`; rollback restores `0600`, confirming that the original mode is recorded but discarded for activation. A trusted legacy config.yaml with mode `0600` likewise migrates to neutral config.yaml mode `0644`. Both used actual install.sh and isolated HOME/core/config/native/bin roots; no live settings were involved.

**What to do:** Preserve the existing settings file mode when merging. Preserve legacy personal config/preferences modes when creating the neutral authority, and choose a private default for newly seeded personal files. Keep exact journal/ownership modes and edit-protection comparisons consistent.

**Files to check:** `bin/build-install.py` encoded/missing/merge_settings/personal migration, `tests/test_installation.py`, nearest LEARNINGS and evidence.

**Re-verify:** Add real-entrypoint settings/config/collaboration cases using restrictive modes such as `0600`; verify mode preservation on install, unchanged repeat, rollback/recovery and removal as applicable, alongside existing custom JSON keys/permission rules. Run all quality gates again.

### Independent verification

Gate root: `/private/var/folders/rx/wg0xtbrj3rd446j2_zcr37km0000gn/T/task4-review-gates-bz7we6il`. Interpreter: existing Task1 scratch PyYAML venv. All gates use scratch HOME and explicit core/config/Claude/bin/repo/Codex/Pi roots, with bytecode output redirected to scratch. Auxiliary gates pass: 92 hook assertions (13 isolation, 8 plan redirect, 37 settings merge, 34 worktree guard), two round-trip self-test fixtures, compilation of four executables and all tests, both changed-shell syntax checks, commit-range and current-worktree whitespace checks.

Full suite passed **80/80 methods in 101.556 seconds** using canonical scratch TMPDIR (`0-canonical-tmp.log`), including the full publication-boundary matrices. The initial default-TMPDIR run passed 79/80 methods; the symlink-provenance success fixture failed because its new baseline uses uncanonicalized `/var` keys while production resolves `/private/var`. This is a fixture portability issue; using the developer-evidence-prescribed canonical scratch TMPDIR avoids that alias. Prefer resolving the fixture base too so ordinary macOS unittest runs do not depend on that environment workaround.

Additional actual-process reverse-recovery check passes: interrupt a changed installation after publication 3, fail recovery before restoring the core link through BUILD_OS_INSTALL_FAIL_PUBLISH_PATH, then retry recovery. The prior ownership bytes and installed outputs are restored consistently. Existing regression matrices still exercise native metadata before publication and malformed selected config scopes.

**Model:** Explicitly configured `gpt-6.1-sol` per dispatch; independent runtime identity telemetry is unavailable.

**Signals:** REUSE; ITERATION_REQUIRED; NEW_PATTERN.


## Post-work attempt 2 — APPROVED

**Final verdict: APPROVED**

Independently reviewed correction `d7cccaed504a1985118a8c747fe944b5d14b6cc0` atop `f0d487a`, preserving the initial ITERATE findings above. R1 and R2 are resolved; no remaining must-fix findings.

Installation captures the validated tracked/snapshot input descriptors before projection. The existing shared read_skills parser consumes those exact captured command bytes; Claude metadata validation consumes captured metadata bytes. Compatibility child names derive from the same included inventory. Untracked workflows/support files/directories no longer become native outputs, aliases, snapshot inputs or owned records. A linked legacy untracked child conflicts without publication. This preserves source propagation for included canonical files and installed sync using the snapshot manifest without Git. Standalone source sync remains its documented separate generation path; the correction does not create a second parser or workflow authority.

Existing settings modes are retained during merge; migrated personal files retain their legacy modes; new personal files use 0600. Existing journal descriptors carry modes through idempotence, edit conflict detection, interruption recovery, rollback and removal. Four new production-installer regression methods cover both original findings, private defaults and lifecycle behavior. The macOS provenance fixture resolves its paths, and now passes with the original default /var TMPDIR rather than requiring a canonical-TMPDIR workaround. LEARNINGS and installation evidence document both corrected patterns. Native runtime support remains unverified for later tasks, with no changed capability or completion claims.

Independent required gates all pass: **84/84 unittest methods**, including every fresh/legacy/upgrade interruption boundary and all four correction regressions; **92/92 hook assertions** (13 isolation, 8 plan redirect, 37 settings merge, 34 worktree guard); **2/2 byte-identical frontmatter fixtures**; compilation of all four Python executables and tests; separate syntax checks for both changed shell files; correction-range and current-worktree whitespace checks. Gate root: `/private/var/folders/rx/wg0xtbrj3rd446j2_zcr37km0000gn/T/task4-rereview-gates-4_fy4zl8` (`driver.json`, `results.json`, logs 0–10). The existing Task1 disposable PyYAML interpreter was reused. HOME and all core/config/native/bin/source roots were explicit scratch values; bytecode output was redirected, no dependency installation occurred, and original default TMPDIR was retained to verify the fixture correction.

Three bounded independent actual-CLI checks also pass: existing settings/config mode 0640 and legacy preferences mode 0400 survive installation and removal; a trusted legacy commands link with an untracked private child produces a conflict with complete pre/post tree equality; and mixed Claude/Codex/Pi installed sync reports unchanged after the original checkout is physically moved and PATH contains no Git or other executables. Together with the committed lifecycle tests, these verify the corrected contract beyond the exact initial 0600 reproduction.

No source, live installation/configuration, commit or PRD status changes were made by this review. Existing orchestration artifacts remain preserved.

**Model:** Explicitly configured `gpt-6.1-sol` per reviewer dispatch; independent runtime identity telemetry is unavailable.

**Signals:** REUSE; BLOCKER_RESOLVED.
