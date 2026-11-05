# Task 2 review

Pre-work: APPROVED by independent GPT-6.1 Sol. Dependencies and extraction scope/context sufficient.

## Post-work attempt 1 — ITERATE

Independent GPT-6.1 Sol reviewed `925828e6a6bd044945b1d1634e9635fced890419`. Blocking production failure: global sync copies raw canonical approve.md before metadata validation/projection. With missing entrypoints.json and empty commands target, production CLI exits 1 but leaves approve installed without disable-model-invocation. Symlink materialization likewise publishes raw bodies first.

Required bounded fix: validate required metadata before target mutation, project missing files before publication, and preserve existing entrypoints on failure. No full installer transaction in this task. Add real CLI missing/malformed metadata cases across empty/materialized/symlink targets, asserting no unrestricted newly published approve. Update LEARNINGS.

Independent baseline gates: 31/31 tests, 92/92 hook assertions, 2/2 config fixtures, compilation and commit-range whitespace pass. Other workflow/context extraction, binding, scope and native-evidence checks pass.

## Post-work attempt 2 — APPROVED

Independent GPT-6.1 Sol reviewed `f9992217dc3e47a1d5d84043eebabe68a726d4bc`. Metadata validation precedes mutation; global projections prepared before publication, symlink staging is projected, project failure preserves existing owned files. Original reproduction exits unsuccessfully with no target files created. All Task 2 criteria pass. Independently verified 34/34 tests (including twelve global metadata-failure cases), 92/92 hook assertions, 2/2 config fixtures, compilation and whitespace. No reviewer mutations or native-support claim.
