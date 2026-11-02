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

Configured execution model: gpt-6.1-sol per builder instruction; no separate model-identity telemetry is exposed to the worker. Initial independent review requested R1; the correction below awaits independent re-review.

## Independent review correction R1

The reviewer reproduced a valid project override bypassing malformed global nested mappings while diagnostics blocked it or omitted role entries. Before the fix, the new production CLI matrix failed all 80 subcases: nested roles/skills/task_models/harnesses/selected-harness scalar/list/null/bool values, legacy Claude and explicit Codex, with and without project skill defaults. Both existing precedence chains now validate all selected mapping scopes before any successful override return. A resolution error preserves the candidate/source strictly as diagnostic data; dispatch warns and inherits. Diagnostics handle entries independently, retaining all five role entries and configured/source/error/effective fields even when skills lack a default or fail resolution. Explicit inherit/value precedence and separate chains remain intact.

Final correction gates: 60/60 unittest methods (58 previous +2 regression methods, including the 80-case matrix), 92/92 hook assertions (13 isolation, 8 plan, 37 settings, 34 worktree), 2/2 byte-identical round-trip fixtures, Python compilation and whitespace passed. Logs: /private/var/folders/rx/wg0xtbrj3rd446j2_zcr37km0000gn/T/build-os-task3-r1-gates-sz7nwceu. No source/metadata regression was removed, no live configuration changed, and PRD completion remains unmodified pending independent re-review.

## Independent acceptance

Task3 approved after one iteration: implementation `3acf180`, correction `a1b2e25`. Independent Sol re-review passed all 60 tests, 92 hook assertions, two fixtures, compilation/whitespace and 16 additional production CLI cases. See task-3-review.md for preserved initial finding and final approval. Native execution remains intentionally unclaimed in this config task.
