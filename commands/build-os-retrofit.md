---
name: build-os-retrofit
description: Audit an existing project for build-os gaps and bootstrap missing pieces — expertise profiles, memory/, CLAUDE.md wiring.
bucket: execution
triggers:
  - retrofit this project
  - my project missing profiles
  - bootstrap build-os here
  - audit my build-os setup
  - fill in expertise profiles
---

# Build OS Retrofit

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

**CLAUDE.md wiring**
- [ ] Project `CLAUDE.md` references `~/.claude/build/AGENTS.md`
- [ ] Project `CLAUDE.md` has the slash-command workflow table
- [ ] Project `CLAUDE.md` declares `QUALITY_GATES`

**Guardrail hooks + worktree isolation**
- [ ] `.build/` exists at the git root (the isolation-guard hook fires on this marker)
- [ ] `.gitignore` contains `.claude/worktrees/` (prevents worktree noise in `git status`)
- [ ] `~/.claude/settings.json` has the `isolation-guard` hook wired (via `install.sh`)
- [ ] `~/.claude/settings.json` has the `plan-redirect` hook wired (via `install.sh`)

For each ✗, classify severity:
- **blocker** — subagents can't function correctly (e.g., no CLAUDE.md AGENTS.md ref)
- **gap** — feature works but Layer 4 missing (e.g., empty expertise dirs)
- **migration** — exists but needs upgrade (e.g., PROFILE.md missing frontmatter)
- **hook-gap** — guardrail hooks present in settings.json but `.build/` missing means they don't fire for this project

---

## Phase 2: Domain Detection

Identify the project's natural domains. Prefer in order:

1. **Existing per-service CLAUDE.md files** — `services/*/CLAUDE.md`, `packages/*/CLAUDE.md`, `apps/*/CLAUDE.md`
2. **Top-level concern dirs** — `api/`, `mobile/`, `web/`, `worker/`
3. **Existing empty stubs** — `.build/expertise/{name}/` dirs without PROFILEs hint at domains the user already named
4. **Ask the user** — if none of the above are clear

Each detected domain gets a **source quality** rating:
- **strong** — CLAUDE.md exists at the domain root, >50 lines, has architecture detail
- **weak** — CLAUDE.md exists but is thin or generic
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
| CLAUDE.md → AGENTS.md ref | ✅ present | — | — |
| .gitignore → .claude/worktrees/ | ✅ present | — | — |
| isolation-guard hook wired | ✅ present | — | — |
| plan-redirect hook wired | ✅ present | — | — |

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

If the project is missing `.build/` or the gitignore entry, fix those before writing expertise profiles — the edit-guard hook fires on the `.build/` marker, so it must exist before the project is protected.

**Step 1: Create `.build/` if absent**

```bash
mkdir -p .build/expertise .build/agents
```

Then create `.build/README.md` with a brief description of the build-os structure (copy the scaffold from `new-project` or write a one-liner). Commit with: `chore: add .build/ — enable build-os guardrail hooks`.

**Step 2: Add `.claude/worktrees/` to `.gitignore`**

If not already present, add:

```
# Native worktrees created by Claude Code EnterWorktree (/ship, /build)
.claude/worktrees/
```

**Step 3: Verify hooks are wired in `~/.claude/settings.json`**

Check that both guardrail hooks are present. Run from the build-os repo root:

```bash
python3 -c "
import json, os
home = os.path.expanduser('~')
d = json.load(open(os.path.join(home, '.claude/settings.json')))
pre = d.get('hooks', {}).get('PreToolUse', [])
cmds = [h['command'] for e in pre for h in e.get('hooks', [])]
isolation = os.path.join(home, '.claude/build/hooks/isolation-guard.sh')
plan = os.path.join(home, '.claude/build/hooks/plan-redirect.sh')
print('isolation-guard:', 'PRESENT' if isolation in cmds else 'MISSING')
print('plan-redirect:  ', 'PRESENT' if plan in cmds else 'MISSING')
print('worktree.baseRef:', d.get('worktree', {}).get('baseRef', 'MISSING'))
"
```

If either shows MISSING, run `install.sh` from the build-os repo root to add them.

**Step 4: Verify the hook fires for this project**

In a Claude Code session on the **main** checkout of this project, ask the agent to edit a source file (not in `plans/`, `memory/`, or `.build/`). You should see an `ask` prompt routing to `/ship` or `/hotfix`. If not, check that `.build/` exists at the git root.

For each domain, branch on source quality:

### Path A — strong source exists

The domain already has a substantive CLAUDE.md. Don't paraphrase it — that creates a sync burden. The PROFILE.md becomes a thin pointer that declares scope and defers to the source:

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
- Hold subagent-specific architectural notes that don't belong in the human-facing CLAUDE.md (add below as you discover them)

## Subagent-specific notes

_(Add architectural learnings here as `/post-mortem` routes them.)_
```

Scope globs come from the actual paths you found in Phase 2 — don't invent them.

### Path B — weak or absent source

No good source to defer to. Build the profile interactively, section by section. Follow the structure of `~/.claude/build/agents/`-flavored profiles (Stack, Architecture Map, Rules, Anti-Patterns, Required Reading).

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
- `.build/` present: ✅ (isolation-guard hook will fire for this project)
- `.gitignore` has `.claude/worktrees/`: ✅
- `isolation-guard` hook wired in `~/.claude/settings.json`: ✅ / ⚠️ MISSING — run install.sh
- `plan-redirect` hook wired in `~/.claude/settings.json`: ✅ / ⚠️ MISSING — run install.sh
- `worktree.baseRef: head`: ✅ / ⚠️ MISSING — run install.sh

### Next

- Run `/wrap` on a recent feature branch to validate the new profiles fire correctly
- As you build new features, `/post-mortem` will route architectural learnings into the profiles automatically
- Verify edit-guard fires: on main checkout, ask Claude to edit a source file — expect `ask` prompt routing to `/ship`
```

---

## Rules

- **Never overwrite** existing populated content. Migrations add frontmatter; they don't rewrite bodies.
- **Always show the diff** before writing. The user confirms each file.
- **Mark every generated file** with `> Generated by /build-os-retrofit on {date}. Review and refine.`
- **`last_validated` defaults to today** for new and migrated profiles.
- **Don't backfill LEARNINGS.md.** Those emerge from work, not retroactive invention.
- **Don't extract sections** from a domain's CLAUDE.md into its PROFILE.md (Path A). The pointer model means CLAUDE.md stays the single source of truth.

---

## Out of Scope

- **New-project bootstrapping** → use the `new-project` CLI
- **Single-profile refresh** → just edit it directly; bump `last_validated`
- **PRD/plan archeology** → only touches `.build/`, `memory/`, and CLAUDE.md wiring
- **LEARNINGS.md generation** → emerges from work, not retrofit
- **build-os itself** → intentionally NOT given `.build/`. Adding it would make isolation-guard and plan-redirect fire during framework development (editing build-os source = the normal workflow, not an ad-hoc violation). Deferred to backlog.
