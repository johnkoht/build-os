---
name: build-os-retrofit
description: Audit an existing project for build-os gaps and bootstrap missing pieces — expertise profiles, memory/, shared project guidance.
bucket: execution
triggers:
  - retrofit this project
  - my project missing profiles
  - bootstrap build-os here
  - audit my build-os setup
  - fill in expertise profiles
---

# Build OS Retrofit

**Runtime:** Resolve `BUILD_OS_HOME` to an absolute path (default `$HOME/.local/share/build-os`), then load `$BUILD_OS_HOME/build/runtime.md` and the explicitly selected adapter before this workflow; preserve the original invocation arguments.

For projects where build-os was added after the project was already underway, or where the scaffolding has rotted. Audits the project against the build-os structure and proposes specific fixes.

## When to Use

- ✅ Project has `.build/expertise/{domain}/` dirs with only `.gitkeep` files
- ✅ Project has `.build/expertise/` but no domains identified yet
- ✅ Project predates build-os and was retrofitted without filling in profiles
- ✅ Profiles drifted so far they need a full re-pass
- ❌ Brand-new project — use `new-project` CLI instead
- ❌ Single profile needs refresh — just edit it directly, or let `/wrap` flag it

---

## Phase 1: Audit

Walk the project and produce a gap report. Check:

**Build OS scaffold**
- [ ] `.build/` exists with `expertise/` and `agents/` subdirs
- [ ] `.build/README.md` exists
- [ ] Each `.build/expertise/{domain}/` has a populated `PROFILE.md` (not `.gitkeep`)
- [ ] Each populated PROFILE.md has valid frontmatter (`domain`, `scope`, `last_validated`)

**Project memory**
- [ ] `plans/` exists
- [ ] `memory/MEMORY.md` exists
- [ ] `memory/entries/` exists

**Project guidance wiring**
- [ ] Project `AGENTS.md` (or existing authored `CLAUDE.md`) references `$BUILD_OS_HOME/build/AGENTS.md`
- [ ] Project `AGENTS.md` (or existing authored `CLAUDE.md`) has the slash-command workflow table
- [ ] Project `AGENTS.md` (or existing authored `CLAUDE.md`) declares `QUALITY_GATES`

**Adapter policy + worktree isolation**
- [ ] `.build/` exists at the git root to opt into project policy
- [ ] The selected adapter’s workspace ignore rules are present where needed
- [ ] Native policy bindings and workspace-base behavior are inspected using that adapter’s diagnostics
- [ ] Unavailable interception is labeled procedural/unavailable, never reported as enforcement

For each ✗, classify severity:
- **blocker** — subagents can't function correctly (e.g., no shared core guidance reference)
- **gap** — feature works but Layer 4 missing (e.g., empty expertise dirs)
- **migration** — exists but needs upgrade (e.g., PROFILE.md missing frontmatter)
- **hook-gap** — native binding is configured but its project opt-in marker or supported event is missing

---

## Phase 2: Domain Detection

Identify the project's natural domains. Prefer in order:

1. **Existing per-service guidance** — `AGENTS.md` or existing `CLAUDE.md` under `services/*/`, `packages/*/`, `apps/*/`
2. **Top-level concern dirs** — `api/`, `mobile/`, `web/`, `worker/`
3. **Existing empty stubs** — `.build/expertise/{name}/` dirs without PROFILEs hint at domains the user already named
4. **Ask the user** — if none of the above are clear

Each detected domain gets a **source quality** rating:
- **strong** — domain guidance exists at the domain root, >50 lines, has architecture detail
- **weak** — domain guidance exists but is thin or generic
- **absent** — no domain-level docs

Source quality drives Phase 4 routing (strong → Path A, weak/absent → Path B).

---

## Phase 3: Propose

Output the gap table and proposed fixes. Get user confirmation before any write.

```markdown
## Retrofit audit: {project}

### Gaps found

| Area | Status | Severity | Proposed fix |
|------|--------|----------|--------------|
| .build/ scaffold | ✅ exists | — | — |
| Expertise profiles | 0 of 3 populated | gap | Draft via Path A from services/*/CLAUDE.md |
| PROFILE.md frontmatter | N/A (no profiles yet) | — | — |
| memory/MEMORY.md | ✅ exists | — | — |
| Project guidance → shared core ref | ✅ present | — | — |
| Adapter workspace ignore rule | ✅ present | — | — |
| Native edit-policy binding | ✅ present | — | — |
| Native plan-policy binding | ✅ present | — | — |

### Domains detected

| Domain | Source | Quality | Path |
|--------|--------|---------|------|
| receiver | services/receiver/CLAUDE.md (188 lines) | strong | A (pointer) |
| strategy | services/strategy/CLAUDE.md (240 lines) | strong | A (pointer) |
| backtest | services/backtest/CLAUDE.md (52 lines) | strong | A (pointer) |

### Plan

1. Create `.build/expertise/receiver/PROFILE.md` (pointer to services/receiver/CLAUDE.md)
2. Create `.build/expertise/strategy/PROFILE.md` (pointer)
3. Create `.build/expertise/backtest/PROFILE.md` (pointer)

Proceed? (yes / adjust / abort)
```

If user says "adjust", iterate on the domain list before proceeding.

---

## Phase 4: Execute

### Guardrail bootstrap (do first, before domain profiles)

If `.build/` is missing, create only the absent `.build/expertise` and `.build/agents` directories after approval. Create `.build/README.md` only if absent. Preserve existing populated files.

Propose a shared root `AGENTS.md` bootstrap referencing the resolved core and personal preferences, with the project’s existing quality gates and authored instructions preserved. Use `$BUILD_OS_HOME/templates/project-agents.md` for missing shared guidance and the selected adapter’s thin native bridge where required. Automatic bootstrap is missing-only; reviewed maintenance changes retain the approval rules below. For existing files, show a migration diff or managed-section addition; never overwrite them or the memory index. Respect and report shadowing overrides.

Use the adapter’s documented workspace ignore rules and native policy diagnostics. Show missing bindings and coverage separately. Installation/settings changes are a separate explicit action; never silently run a global installer from retrofit. Verify native events only in a disposable opted-in project before claiming enforcement. A configured hook is not evidence it fired.

For each domain, branch on source quality:

### Path A — strong source exists

The domain already has substantive authored guidance. Don't paraphrase it — that creates a sync burden. The PROFILE.md becomes a thin pointer that declares scope and defers to the source:

```markdown
---
domain: {domain}
scope:
  - services/{domain}/**
  - tests/test_{domain}*.py
last_validated: {today}
---

# {Domain} domain

> Generated by /build-os-retrofit on {today}. Review and refine.

**Source of truth:** [`services/{domain}/CLAUDE.md`](../../../services/{domain}/CLAUDE.md)

Subagents touching this domain MUST read that file. This profile exists to:
- Declare `scope` so `/wrap` knows when domain code changed
- Hold subagent-specific architectural notes that don't belong in the authored project guidance (add below as you discover them)

## Subagent-specific notes

_(Add architectural learnings here as `/post-mortem` routes them.)_
```

Scope globs come from the actual paths you found in Phase 2 — don't invent them.

### Path B — weak or absent source

No good source to defer to. Build the profile interactively, section by section. Follow the structure of `$BUILD_OS_HOME/build/agents/`-flavored profiles (Stack, Architecture Map, Rules, Anti-Patterns, Required Reading).

Propose each section, get confirmation, then move to the next. Don't write a 200-line profile in one shot — that's how slop gets shipped.

```markdown
## Drafting {domain}/PROFILE.md

### Section 1 of 5: Stack

Based on package.json / pyproject.toml / etc.:

  {drafted stack section}

Looks right? (yes / edit / skip)
```

Continue for Architecture Map, Rules, Anti-Patterns, Required Reading.

### Migration: profiles without frontmatter

If a populated PROFILE.md exists but lacks `domain`/`scope`/`last_validated` frontmatter, prompt the user to choose scope globs (suggest reasonable defaults from the profile content) and set `last_validated` to today. Prepend the frontmatter; don't touch the existing body.

---

## Phase 5: Report

```markdown
## ✅ Retrofit complete

**Profiles created**: {N}
**Profiles migrated**: {N} (frontmatter added)
**Files added**: {list}
**Skipped**: {list with reasons}

**Guardrail status**:
- `.build/` present: ✅ / missing
- Selected adapter/surface: {name}
- Workspace ignore/base checks: {evidence}
- Native policy bindings: {configured / missing / unavailable}
- Runtime enforcement: {actual disposable scenario evidence / unverified}; procedural guidance is separate

### Next

- Run `/wrap` on a recent feature branch to validate the new profiles fire correctly
- As you build new features, `/post-mortem` will route architectural learnings into the profiles automatically
- Verify supported policy events in a disposable project through the selected adapter; preserve the real project’s source and settings
```

---

## Rules

- **Never overwrite** existing populated content. Migrations add frontmatter; they don't rewrite bodies.
- **Always show the diff** before writing. The user confirms each file.
- **Mark every generated file** with `> Generated by /build-os-retrofit on {date}. Review and refine.`
- **`last_validated` defaults to today** for new and migrated profiles.
- **Don't backfill LEARNINGS.md.** Those emerge from work, not retroactive invention.
- **Don't extract sections** from a domain's CLAUDE.md into its PROFILE.md (Path A). The pointer model means authored guidance stays the single source of truth.

---

## Out of Scope

- **New-project bootstrapping** → use the `new-project` CLI
- **Single-profile refresh** → just edit it directly; bump `last_validated`
- **PRD/plan archeology** → only touches `.build/`, `memory/`, and shared project-guidance wiring
- **LEARNINGS.md generation** → emerges from work, not retrofit
- **build-os itself** → intentionally NOT given `.build/`. Its source still requires isolation; native marker/coverage details belong to the adapter. Do not add an opt-in marker as an incidental retrofit change.
