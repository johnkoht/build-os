# Build OS — Internals

Reference detail split out of `AGENTS.md` to keep the always-loaded system prompt lean.
Read a section here only when you're doing the thing it describes (loading expertise
profiles, or wiring per-skill model config). `AGENTS.md` keeps a one-line summary of each
and points here.

---

## Expertise auto-load

The procedure the main agent and subagents follow to load Layer-4 expertise profiles
(`.build/expertise/{domain}/PROFILE.md`) before code-modifying work.

- **trigger** — Load when (a) the caller has resolved target file paths AND (b) at least
  one Edit/Write/code-modifying Bash call is imminent. Mechanical — not based on
  "behavioral change" or "familiarity."
- **skip** — (a) single-token change the user named explicitly, (b) documentation-only
  edits (`*.md`, `docs/**`), (c) test-only changes with no domain-logic files in scope.
- **discovery** — If `.build/expertise/` doesn't exist or is empty, skip silently. No warning.
- **match** — For each PROFILE.md, read frontmatter `scope:` globs; compare to target paths.
  Specificity = longest glob match wins.
- **cap** — Load at most 3 profile bodies per task. If more match, load the 3 with the
  longest scope-glob matches; surface a one-line note listing the rest.
- **fallback** — If a PROFILE.md has no frontmatter, load its body ONLY if any target path
  contains a substring matching the profile's directory name (e.g. `node-api/` matches paths
  containing `api/`; `react-native/` matches `mobile/` or `app/`). If no heuristic match, skip
  the body and surface ONE end-of-session ⚠️ suggesting `/build-os-retrofit` — not mid-task.
- **load** — Only scope-matched (or heuristic-matched) bodies are loaded; non-matches stay on disk.

---

## Config

Skill and role selection resolve independently. Native identifiers, CLI syntax and dispatch parameters belong to the selected adapter; see `build/runtime.md` for path/context resolution and `adapters/{harness}/README.md` for the binding.

### Skills

- Project configuration remains `<project>/.build/config.yaml`.
- Neutral global configuration is `$BUILD_OS_CONFIG_HOME/config.yaml`; writable preferences stay outside the core snapshot.
- Precedence: `project.skills → project.task_models[bucket] → project.default_model → global.skills → global.task_models[bucket] → global.default_model → inherit` within the explicitly selected harness.
- Buckets are `planning | execution | mechanical`, declared in canonical frontmatter.
- Preserve explicit `inherit`; omit a native override. Configured selection is not proof of the model used for inline or child execution.

### Roles

- Precedence: `project.roles.<name> → global.roles.<name> → inherit`. Never fall back to skill defaults or buckets.
- Invalid/missing configuration, dependencies or model values warn and inherit; the adapter omits its model override parameter rather than forwarding literal `inherit`.
- Missing reviewer or workspace capability does not inherit away: stop the dependent operation or complete an explicit separate-session handoff.
- The deliberate `projects` mechanical worker selection belongs to each adapter, separate from configured build-pipeline roles.

### CLI and schema

`build-config --harness <claude|codex|pi> show [skill]`, `role <name>`, `init --global|--project` and `diagnose` select neutral configuration explicitly. Selectors can appear before or after the subcommand; `--surface` identifies a diagnostic surface (default `cli`, or `interactive` for Pi). No selector retains legacy Claude config, aliases and source discovery. Explicit selection never comes from the model name or installed tools. `diagnose` emits read-only JSON, including adapter/surface, absolute roots, configured selection/source, effective override, missing/shadowed guidance, duplicate discovery and capability evidence. `observedModel: null` deliberately means no native execution observed. Missing binding evidence remains unavailable; capability records do not grant permission.

The bounded schema is a mapping with optional `harnesses` mapping keyed by `claude`, `codex`, `pi`. Each harness has optional `default_model`, `task_models`, `skills` and `roles`; the latter three must be mappings. Unscoped versions of those four fields belong exclusively to Claude. A scoped Claude mapping replaces the unscoped fields in that file; scopes never merge implicitly. Skill and role precedence traverse the selected scope in the project, then global file. Presence of a selected key stops fallback, including `inherit`, null or an invalid value. Invalid values warn and resolve inherit; malformed mappings cannot crash dispatch. Known roles are developer, reviewer, orchestrator, gitboss and product-manager; custom project personas remain prompt context. Arbitrary configured role names do not become dispatch roles.

`BUILD_OS_HOME` defaults to `$HOME/.local/share/build-os`, `BUILD_OS_CONFIG_HOME` to `$HOME/.config/build-os`; both expand home/relative paths to absolute paths. Writable global config is `config.yaml`, preferences are `collaboration.md` under the config root. Project config remains `.build/config.yaml`. `BUILD_OS_REPO` explicitly selects a source root for framework tests/development; selected-harness calls otherwise use the core root. No-selector legacy calls default source discovery to the utility's checkout and retain `BUILD_OS_CLAUDE_HOME`. For legacy Claude only, an absent default neutral core may resolve through its known existing build symlink; explicit roots, broken neutral links and Codex/Pi never fall back. This changes core resolution only, not selected personal config authority. See build/runtime.md and the Claude binding for the exact validation and compatibility locations. Diagnostics report source and core separately, including missing required context; callers must stop on missing core context rather than guess a checkout.

### Native model validation

Claude retains its bounded native vocabulary in its binding. Codex accepts exact native model slugs; Pi accepts exact `provider/id` strings, without fuzzy aliases or thinking suffixes. Non-inherit selected-harness values require the selected CLI on PATH. Codex/Pi also require an explicitly supplied nonsecret local catalog: `BUILD_OS_CODEX_MODEL_CATALOG` uses the native `{"models": [{"slug": "..."}]}` structure; `BUILD_OS_PI_MODEL_CATALOG` uses the native providers/models structure `{"providers": {"provider": {"models": [{"id": "..."}]}}}`. Supply a current catalog export for the intended runtime/provider; these paths do not configure the runtime itself. The resolver inspects identifiers only and never executes credential/config commands or reads auth files. Missing/unreadable/malformed catalogs or unknown models warn and inherit. Catalog membership proves only a listed identifier, not runtime authentication, effective custom-agent precedence or successful model execution. Source references and validation limits are recorded in adapters/runtime-evidence.md.

### Migration boundary

Neutral and legacy personal config/preferences are compared read-only when both exist. Different bytes are a conflict: role resolution warns and inherits, diagnostics report both paths and block effective overrides, and init/show/sync fail before mutation. Even `--force` does not reconcile personal conflicts. Identical compatibility copies are allowed. Explicit-harness calls do not fall back to legacy global configuration when the neutral file is missing; no-selector calls retain legacy behavior. Installation owns migration and activation, not this resolver.

Sync reuses the shared parser, serializer and selected model chains with staged ownership-aware publication. Claude metadata validates before any mutation; Codex/Pi share neutral skills requiring explicit adapter selection. Codex additionally generates owned explicit-only approve metadata and namespaced thin standalone custom-agent bindings; model resolution remains at actual dispatch, without a static model in the generated file. Codex native binding validation uses stdlib tomllib on Python 3.11+; missing parser stops generation and warns/inherits at role resolution, while legacy Claude/core retain older-Python compatibility. The installed build-config launcher retains the selected install interpreter and honors BUILD_OS_PYTHON; direct source calls must choose a suitable interpreter explicitly. Diagnostics report native names/model settings and conflicts as configuration, never executed identity. See the Codex binding for current native evidence and handoff limits. Invalid models omit overrides, including under `--force`; force never bypasses ownership protection. See [installation and recovery](installation.md) for exact installer/sync, trusted legacy baseline, removal and rollback contracts. Do not run live sync while developing this refactor.
