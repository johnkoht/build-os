# [Project Name]

<!-- 
  Shared project-guidance template. Native bridges defer to this file.
  Fill in the sections below, then delete this comment block.
  Preserve existing authored instructions; do not overwrite a custom project file.
-->

## Build OS

Resolve `BUILD_OS_HOME` (default `$HOME/.local/share/build-os`) and read `$BUILD_OS_HOME/build/runtime.md` for adapter selection and config-path defaults.

For legacy Claude only, if no explicit root was supplied and that default is absent (not a broken symlink), resolve the existing `$HOME/.claude/build` symlink (or `BUILD_OS_CLAUDE_HOME/build`). Its target must be named `build`, contain `runtime.md`, and have `adapters/claude/README.md` in its parent; use that parent as the core. Retain compatibility `memory/collaboration.md` and no-selector build-config calls until personal migration. Never guess another checkout or apply this fallback to Codex/Pi. Missing required core stops development.

**At the start of development work, read `$BUILD_OS_HOME/build/AGENTS.md`** (operating instructions, skills index, agent roles, memory protocol) and the selected personal preference file (how to work with this builder): `$BUILD_OS_CONFIG_HOME/collaboration.md` after migration, or the known legacy Claude compatibility path's `memory/collaboration.md` before migration.

`memory/MEMORY.md` is the project's **index** — one line per entry (date · slug · link · one clause). Open the linked `entries/*.md` for detail.

## Project Context

<!-- 1-2 sentences: what this project is and what it does -->

## Quality Gates

<!-- The exact commands to run typecheck + tests for this project -->

```bash
QUALITY_GATES="npm run typecheck && npm test"
```

Examples:
- TypeScript: `npm run typecheck && npm test`
- Ruby on Rails: `bundle exec rubocop && bundle exec rspec`
- Python: `ruff check . && pytest`
- Go: `go vet ./... && go test ./...`

## Tech Stack

<!-- 
  Language, frameworks, key libraries.
  Agents use this to make appropriate implementation choices.
-->

- Language: 
- Framework: 
- Testing: 
- Key libraries: 

## Development Workflow

| Situation | Command |
|-----------|---------|
| New feature or task | Discuss → `/plan` → user `/approve` → `/ship` |
| Bug or regression | `/hotfix` |
| Review a plan before approving | `/review` |
| Have a PRD + worktree ready | `/build` |
| Risk-check before a big change | `/pre-mortem` |
| After significant work completes | `/post-mortem` |
| Before merging | `/wrap` |

For non-trivial work (3+ steps): plan first, don't just start coding.

## Project Structure

```
src/           ← application code
test/          ← tests
plans/         ← plans/{slug}/ per feature (plan.md, prd.md, prd.json, working-memory.md)
memory/        ← MEMORY.md index + entries/
.build/        ← expertise profiles + project-specific agents
```

## Domain Expertise

**Before non-trivial code work in this project, follow the `auto_load` procedure in `$BUILD_OS_HOME/build/AGENTS.md` `[Expertise]`** — scan `.build/expertise/*/PROFILE.md` `scope:` frontmatter and load profiles whose globs match the files you're about to touch. This is reinforcement of AGENTS.md's auto_load (the actual behavior is driven there); the explicit hint here helps builders reading the project's own AGENTS.md understand the loading model.

<!-- 
  If this project has domain profiles for subagents, document them here.
  Profiles live at: .build/expertise/{domain}/PROFILE.md
  
  Example:
  - api: .build/expertise/api/PROFILE.md — HTTP routes, middleware, auth
  - models: .build/expertise/models/PROFILE.md — data models, validations
-->

## Conventions

<!-- 
  Project-specific patterns agents should follow.
  Only list things that are non-obvious or differ from defaults.
  Code patterns live in the code — point to them.
-->

## Out of Scope

<!-- Anything agents should explicitly NOT do without asking -->
