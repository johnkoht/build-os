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

Model selection for build-os slash commands (skills) and for role subagents dispatched via the
Agent tool (roles). Both read the same two layered YAML files but resolve independently — roles
have their own vocabulary and do not fall back into the skills chain.

### Skills

Config → skill frontmatter is bridged by `bin/build-config sync` (not runtime).

- **global** — `~/.claude/build/config.yaml` (gitignored)
- **project** — `<project>/.build/config.yaml` (committable)
- **precedence** — `project.skills → project.task_models[bucket] → project.default_model →
  global.skills → global.task_models[bucket] → global.default_model → (session model)`
- **buckets** — `planning | execution | mechanical` — declared in each skill's `bucket:` frontmatter.
- **sync** — `bin/build-config sync` writes `model:` into `~/.claude/commands/*.md`. The first
  global sync replaces the `~/.claude/commands` symlink with a materialized directory; re-run
  after `git pull` in build-os.
- **values** — `opus`, `sonnet`, `haiku`, `fable`, or `inherit` (use session model).

### Roles

Config → role model is resolved at dispatch time by `bin/build-config role <name>` — nothing is
synced into a file for roles.

- **precedence** — `project.roles.<name> → global.roles.<name> → unset`. Roles never fall back
  to `default_model` or `task_models` — those are skill-only vocabulary.
- **failure modes all collapse the same way** — unset role, unknown role name, a configured value
  outside the model allowlist, and a missing `pyyaml` install all resolve identically: `role`
  prints `inherit` on stdout, warns on stderr, and exits 0. The dispatching skill reacts by
  **omitting** the Agent tool's `model` parameter for that dispatch — it does not pass the literal
  string `inherit`.
- **why omit instead of passing `inherit`** — the Agent tool's `model` parameter has a fixed enum
  with no `inherit` value; passing it fails the dispatch outright. Omitting the parameter is the
  only way to get session-model (inherited) behavior.

### Why frontmatter isn't enough

Claude Code applies a skill's `model:` frontmatter only when that skill is dispatched as a forked
subagent — plain inline execution (how most build-os skills run today) ignores it entirely. Full
incident write-up and the `/projects` case that surfaced it: `commands/LEARNINGS.md`, the
"frontmatter is ignored for inline execution" entry — not repeated here.

### Two working cost-control patterns

1. **Body-level Agent dispatch with an explicit `model` param** — for interactive skills that
   can't fork (e.g. `/projects` cleanup mode: propose-then-apply, pauses mid-flow for approval).
   The skill pushes the expensive work into subagents dispatched via the Agent tool and passes
   `model` explicitly on each call.
2. **Configured role models via `build-config role <name>`** — for build-pipeline subagents
   (`/build`, `/ship`, `/hotfix` dispatching developer/reviewer/orchestrator/gitboss). The skill
   resolves the role's model at dispatch time and passes it as the Agent tool's `model` parameter,
   per the omit-param rule above. (`product-manager` is configurable for when `/plan-to-prd` gains
   a dispatch site; today it runs inline.)

### Notes

- `/projects` cleanup verifiers stay hardcoded to `haiku` deliberately — they are not
  role-configured.
- Fork emission (`sync` writing `context: fork` into a command) is deferred to the backlog.
  Trigger to revisit: a non-interactive skill exists that would actually consume it.
