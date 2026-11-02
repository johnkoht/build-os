# Task 3 evidence

Neutral paths, explicit harness selection, scoped native models, graceful role resolution and read-only diagnostics extend the existing build-config parser/serializer and separate skill/role functions. No-selector calls remain legacy Claude. Explicit harnesses use neutral global config; project config stays .build/config.yaml. Null/invalid selected values stop fallback and omit overrides. Personal neutral/legacy conflicts never reconcile implicitly.

## Verification

- 58 unittest methods passed: 34 baseline and 24 new production-CLI methods. New coverage includes all six skill precedence steps, distinct project/global role chains, explicit inherit, scalar/list/dict/null/bool values, malformed top-level/nested scopes, corrupt YAML, unknown roles, selector positions with missing PyYAML, CLI/catalog absence, catalog shape/model errors, Claude-only aliases, resolved default/override paths, conflicts, read-only guidance/discovery reports and legacy round-trip regression.
- Diagnostics with malformed global+valid project or malformed project+valid global suppress effective overrides consistently with role output. Invalid skill values never reach generated frontmatter, including --force. Task2 metadata-publication regressions remain passing.
- Existing hook suites passed 92 assertions: isolation 13, plan redirect 8, settings merge 37, worktree guard 34.
- Both build-config self-test fixtures round-trip byte-identically. Python compilation and git diff --check passed.
- Gate logs/results: /private/var/folders/rx/wg0xtbrj3rd446j2_zcr37km0000gn/T/build-os-task3-gates-wsw7ec8x. Reused the Task1 scratch PyYAML venv, without global installation. Tests isolate HOME, neutral roots, legacy Claude root and repository source; new native fixtures also isolate runtime homes/catalogs and use PATH availability fixtures.

## Boundaries and handoff

No global settings/config/preferences or live installation changed. Snapshot migration/transactions remain Task4. Codex/Pi sync fails explicitly before target writes until native generation lands. Explicit catalog paths are nonsecret, offline native catalog exports; they do not configure the runtime or prove authentication, model execution or effective custom-agent precedence. Capability manifests remain unchanged and unverified native support remains unverified. References are recorded in adapters/runtime-evidence.md.

Configured execution model: gpt-6.1-sol per builder instruction; no separate model-identity telemetry is exposed to the worker. Independent post-work review is pending.
