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

### Migration boundary

The neutral configuration contract above is the target consumed by the adapter work. Until the path/config migration is installed, existing unscoped configuration and no-selector CLI calls remain legacy Claude behavior; its exact compatibility paths and model vocabulary are documented in `adapters/claude/README.md`. Never infer another harness from a model alias. Sync/generation must preserve one canonical command body and track ownership; the installation task owns migration and activation. Do not run live sync while developing this refactor.
