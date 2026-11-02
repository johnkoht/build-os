# Staged installation and migration

Run only from an explicitly selected source checkout after review. Development uses scratch HOME and all BUILD_OS roots; activating a real installation remains a separate post-merge action.

```bash
./install.sh --source-root "/absolute/source checkout" --targets claude,codex,pi --dry-run
./install.sh --source-root "/absolute/source checkout" --targets claude,codex,pi
```

Targets are explicit comma-separated `claude`, `codex`, `pi` selections (default Claude). `BUILD_OS_HOME` names the active core path; `BUILD_OS_CONFIG_HOME` names the writable personal store; `BUILD_OS_CLAUDE_HOME` and `BUILD_OS_BIN_HOME` override Claude and CLI destinations. `BUILD_OS_PYTHON` selects an existing interpreter with PyYAML, without installing dependencies. Quoted paths with spaces are supported. Native settings, providers, credentials and permissions are never configured for Codex/Pi.

The installer copies only tracked regular files from root bootstrap/install files and bin/, build/, commands/, adapters/ and templates/. It excludes .git, plans, tests, untracked files, caches, local build/config.yaml and build/memory/collaboration.md. A content-addressed snapshot sits beside the active core under `.NAME-snapshots/DIGEST`; the active core is a managed symlink. Snapshot contents are never updated in place. Source checkout edits do not change active files; reinstallation activates a newly validated snapshot. Snapshot reuse checks exact bytes and modes. Each snapshot has a versioned input manifest, allowing the installed CLI to sync configuration without Git or the original checkout; it verifies that manifest before reuse. Old and abandoned staged snapshots are retained for recovery; garbage collection is deliberately manual. This is source isolation and integrity checking, not an OS write-protection boundary.

Configuration and collaboration preferences live once under the external config root. Claude compatibility aliases point to that store; core/support aliases point to the active snapshot. Existing real compatibility directories retain custom files. A legacy directory symlink can migrate only with prior provenance. Different old/new config or preference bytes, malformed settings/config, differing worktree.baseRef, unknown files and edited generated files produce conflicts before activation. Existing custom guidance is left untouched. The error names the original retained file and the required explicit reconciliation. No conflict backup is needed to protect those bytes because conflict detection performs no writes.

## Ownership and first migration

`installation.json` (or project `.build/generated.json`) is schemaVersion 1. Each exact owned path records generated file/link state, SHA256 of that state, canonical origin, source version and previous state. The last-generated digest distinguishes a normal source update from a personal edit; filename and `managed:` markers grant no ownership. `--force` never bypasses this check. Removal restores only recorded previous states and rejects edited files before changing anything. Writable personal files remain after removal.

An explicitly supplied `--legacy-manifest /path/prior-record.json` (or BUILD_OS_LEGACY_MANIFEST) must come from a trusted previously recorded baseline. Its format is `{"schemaVersion":1,"outputs":{"/absolute/prior/path":"SHA256"}}`, where SHA256 hashes Python's UTF-8 `json.dumps(file_state, sort_keys=True)` representation. File state is `{"kind":"file","data":"BASE64_BYTES","mode":420}`; symlink state is `{"kind":"link","target":"RECORDED_LINK_TEXT"}`. The decimal mode preserves the original permission bits. A recorded directory symlink establishes its link provenance; migration copies its non-workflow support files without claiming ownership of them and projects workflow files into a real directory. Both commands and build symlinks require their own prior records; every generated workflow child under a commands link also requires its prior file digest, so a personalized linked child cannot be adopted through parent provenance. A materialized file needs its own recorded state digest. Personalized changes fail baseline comparison. **Do not manufacture this manifest by hashing unknown current files**: if no trusted record exists, preserve the original and resolve migration explicitly outside automatic installation.

## Transaction and recovery contract

All selected metadata, configuration, settings, generated projections, ownership conflicts and snapshot inputs validate before public activation. Snapshot staging precedes activation. `pending-transaction.json` records every exact before/after file/link state, including the ownership file, before the first publication. File writes use fsynced temporary files and rename; journal replacement uses the same mechanism. Activation is sequential across locations, not an atomic multi-directory switch. An interrupted process can temporarily leave mixed output; stop using the installation and recover before continuing. No runtime parity is implied by a staged skill or hook.

```bash
./install.sh recover --dry-run
./install.sh recover
./install.sh rollback --dry-run
./install.sh rollback
./install.sh remove --dry-run
./install.sh remove
```

Caught activation errors automatically reverse the journal. Hard interruption leaves the pending journal and blocks further installation/sync. Explicit recover first validates all current paths against the recorded before/after states, then reverses operations, restoring the prior snapshot, entrypoints, compatibility/settings and ownership record. Repeated recovery is safe, including interrupted legacy directory-link reversal. User changes since interruption block recovery without overwriting them. Empty created directories and staged snapshots may remain. The contract covers process failure/interruption with persisted local files; it does not claim power-loss durability of directory metadata, simultaneous installers, or recovery after arbitrary external journal/file edits.

A successful transaction becomes `last-transaction.json`. Rollback reverses that single most recent changing transaction and restores its previous ownership state; an unchanged repeat does not replace rollback history. Rollback also rejects later user edits. Removal is a new owned-file transaction; it never recursively deletes commands/skills or snapshots. Exact prior settings bytes are restored when unchanged since generation. Personal modifications to settings require reconciliation before update/rollback/removal; the installer does not overwrite them to force hook installation.

Production test seams are BUILD_OS_INSTALL_FAIL_VALIDATION, BUILD_OS_INSTALL_FAIL_AFTER=N and BUILD_OS_INSTALL_INTERRUPT_AFTER=N. The first fails before snapshot publication; the others fail or hard-exit after the Nth journaled operation. BUILD_OS_INSTALL_FAIL_PUBLISH_PATH exercises failure before an atomic replacement; BUILD_OS_INSTALL_INTERRUPT_DIRECTORY_PATH exits inside a known directory-link conversion gap. They exist to test real installer activation and persisted recovery, not copies of merge logic.

## Sync and project bootstrap

`build-config sync --global|--project --harness claude|codex|pi --targets claude,codex,pi --source-root PATH --dry-run` uses the same transaction and ownership code. No selector retains Claude configuration/source compatibility. Once a snapshot installation exists, global sync refreshes the snapshot through the installer path too. Standalone sync generates owned entrypoints from an explicit source without installing a core. `--all` prevalidates both scopes and runs separate global/project transactions; it is not atomic across scopes. `build-config recover|rollback|remove [--project] [--dry-run]` manages the corresponding journal. Project sync emits only divergent Claude model overrides and retires only unchanged recorded output when divergence ends.

Codex/Pi selection generates one neutral namespaced `.agents/skills/build-os-NAME/SKILL.md` per canonical workflow. Mixed selection shares those files; project generation omits a duplicate when the neutral global skill already exists; their content requires explicit harness/surface selection and loads that adapter before proceeding. These are generation foundations. Native discovery, role dispatch, model application, policy events and shipping support remain unverified until Tasks 5–7 record real runtime evidence. Capability manifests are unchanged.

`new-project NAME --dir PATH --lang python --harness claude --yes --no-git --dry-run` previews a missing-only scaffold; omit --dry-run to create it. Shared guidance comes from templates/project-agents.md; Claude gets a thin bridge. Custom AGENTS, CLAUDE, config, memory, .gitignore and quality gates retain their bytes. Git initialization never commits existing project files. Automatic scaffold/bootstrap does not normalize existing guidance. Explicit cleanup/retrofit retain their proposal, review, approval and zero-information-loss maintenance rules.
