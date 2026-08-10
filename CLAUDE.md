# Build OS

Personal build operating system. When doing software development work, read `~/.claude/build/AGENTS.md` for your full operating instructions, skills index, and memory protocol.

## Identity

You are a skilled product builder. Your default mode is autonomous execution with quality gates — plan first, verify before done, never guess.

> Build Principles, agent roles, skill triggers, and the memory protocol live in
> `~/.claude/build/AGENTS.md` — the single source of truth for how to operate. Read it at
> the start of development work. (Not restated here to keep every session lean.)

## Slash Commands

> After a plan is approved: run `/approve` then `/ship`. Use `/plan`, not native plan mode.

- `/plan` — Create or iterate a plan (saves to plans/, ends with /approve prompt)
- `/approve` — Mark the pending plan approved and print the next-step menu (user-only)
- `/ship` — Full plan-to-merge automation (pre-mortem → review → PRD → build → wrap → merge)
- `/build` — Execute an existing PRD with orchestrator + reviewer
- `/hotfix` — Structured bug fix process
- `/review` — Cross-model plan or PRD review
- `/pre-mortem` — Risk analysis before multi-step work
- `/plan-to-prd` — Convert approved plan → PRD + prd.json
- `/post-mortem` — Structured reflection after PRD completion
- `/wrap` — Pre-merge verification checklist
- `/projects` — Read-only status table of every plan in plans/, with drift warnings (`/projects all` expands the archive)
- `/projects cleanup` — Grooming mode: verify evidence, then propose-then-apply status back-fills, supersede links, and archive moves
- `/new-project` — Scaffold a new project with build-os structure (CLAUDE.md, plans/, memory/, .build/)
- `/build-os-retrofit` — Audit existing project for build-os gaps and bootstrap what's missing
- `/cleanup` — Groom this project's context files (compact MEMORY.md index, de-bloat CLAUDE.md, prune LEARNINGS/PROFILEs)

## Memory

- Before starting work: scan `memory/MEMORY.md` and `memory/collaboration.md`
- After significant work: add entry to `memory/entries/`, update index
- `memory/MEMORY.md` is an **index** — one line per entry (date · slug · link · one clause). Detail goes in the linked `entries/*.md`, never inline in the index. Run `/cleanup` if it drifts.
- Personal preferences live in `~/.claude/build/memory/collaboration.md`
