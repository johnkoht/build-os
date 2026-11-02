## Sanity Check: Task 4 — Staged installation and conservative project migration

**Verdict**: NEEDS REFINEMENT

**Issues**:

1. The final preservation instruction says custom AGENTS/CLAUDE/memory/quality gates “must not be rewritten by scaffold, retrofit or cleanup,” while the existing `commands/cleanup.md` explicitly implements approved guidance normalization and memory compaction/relocation (Targets 1–2 and Workflow steps 4–6). This is broader than the PRD requirement for non-destructive migration and conflicts with a preserved existing workflow. Clarify that automatic installer/scaffold/bootstrap/migration must preserve those bytes, while explicitly requested and reviewed cleanup/retrofit edits retain their existing approval and zero-information-loss contracts. Alternatively, explicitly authorize removing those existing cleanup behaviors; the developer should not decide that product change implicitly. Update the prompt before dispatch; no PRD AC rewrite is necessary for the narrower interpretation.

**Other checks**: The six ACs are concrete and testable. Task3 dependencies are accepted at `3acf180` + `a1b2e25`, tracked by `c7e651b`; its shared parsing, path, conflict, model and diagnostics interfaces exist. Source inspection confirms actual missing work: install.sh publishes checkout symlinks and mutates settings/preferences, global sync preserves installed bodies, project sync infers ownership from a marker and can delete changed files, and new-project overwrites guidance/memory/config. This is not phantom work.

The prompt adequately requires trusted prior provenance rather than filename/marker/hash-of-unknown-content adoption, and permits conservative conflicts for materialized legacy files lacking a trusted baseline. Real installer validation failures, interrupted multi-target activation, persisted ownership consistency, recovery, edited-file protection, removal and rollback have explicit production-entrypoint coverage requirements. The developer may choose the compact journal schema and narrow transaction/recovery contract, but must document it and prove it through the real installer; copied merge tests cannot satisfy it.

Task4 can establish selected-target staging/generation foundations and neutral shared skill bindings. Tasks6–7 still own full native role/runtime integration and real discovery/dispatch evidence. The prompt explicitly excludes native shipping/parity claims; capability manifests must remain truthful. Mixed-target tests must exercise actual selected-target filesystem behavior, without treating staged artifacts as runtime verification.

**Review scope**: Read the complete Task4 prompt, PRD Task4 and adjacent native tasks, working memory, Task2/3 acceptance/evidence, installer/scaffold sources, relevant build-config generation/config interfaces, project template, retrofit/cleanup instructions, adapter contract/manifests and component LEARNINGS. Read-only pre-work review; no source, live configuration, PRD status or commit changes. Tests not run because no implementation was reviewed or changed.

**Model:** Explicitly configured `gpt-6.1-sol` per dispatch; independent runtime identity telemetry is unavailable.
