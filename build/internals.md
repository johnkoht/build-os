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

Per-skill model selection for build-os slash commands. Layered YAML controls which Claude
model each skill runs on. Config → skill frontmatter is bridged by `bin/build-config sync`
(not runtime).

- **global** — `~/.claude/build/config.yaml` (gitignored)
- **project** — `<project>/.build/config.yaml` (committable)
- **precedence** — `project.skills → project.task_models[bucket] → project.default_model →
  global.skills → global.task_models[bucket] → global.default_model → (session model)`
- **buckets** — `planning | execution | mechanical` — declared in each skill's `bucket:` frontmatter.
- **sync** — `bin/build-config sync` writes `model:` into `~/.claude/commands/*.md`. The first
  global sync replaces the `~/.claude/commands` symlink with a materialized directory; re-run
  after `git pull` in build-os.
- **values** — `opus`, `sonnet`, `haiku`, or `inherit` (use session model).
