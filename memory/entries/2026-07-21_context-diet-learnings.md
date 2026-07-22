# context-diet — Learnings

Date: 2026-07-21

Effort to shrink what auto-loads at session start across projects + the shared build-os layer.

## What shipped

- **`/cleanup` skill** (`a904b42`) — recurring hygiene loop: compacts a bloated `MEMORY.md` index, relocates reference material out of always-load `CLAUDE.md`, prunes stale LEARNINGS/PROFILEs. Audit → diff → approve → apply, zero information loss. This is the fix for *drift with no maintenance loop* (the root cause of the bloat below).
- **A1 dedupe** (`a904b42`) — removed the Build Principles restatement from global `CLAUDE.md`; canonical copy lives in `AGENTS.md`.
- **Index-hygiene rule** codified in global `CLAUDE.md` + `AGENTS.md [Memory]`: `MEMORY.md` is a one-line-per-entry index; detail lives in `entries/*.md`.
- **A3** (`3410e52`) — split the expertise `auto_load` state machine + `[Config]` precedence detail out of always-loaded `AGENTS.md` into `build/internals.md`, leaving one-line summaries + anchored pointers.
- **A4** (`3410e52`) — normalized the project `## Build OS` stanza to one canonical form across both emitters (`templates/project-claude.md` + `bin/new-project`); `/cleanup` enforces it.

## Non-obvious decisions (why, so a future session doesn't re-litigate)

- **A2 was reframed from a token cut to stanza-normalization.** The original plan was "make `collaboration.md` + `build-standards.md` load-on-demand to save ~2,700 tok." Reality on inspection: `build-standards.md` was *already* on-demand (only a soft "see …" pointer in AGENTS.md, never a "read before starting" directive), and **John chose to keep `collaboration.md` boot-loaded** (it's his working preferences — wanted every session). So there were ~no always-load tokens left to cut. A4 kept its value as *consistency + killing the "recent project decisions and learnings" phrasing* that had invited index bloat — not savings.
- **The kohbo MEMORY.md bloat (~4,400 tok) was format drift, not config.** `/post-mortem` already specifies a one-line index; kohbo's `rooms-*` arc started dumping full post-mortems into the index line, duplicating detail already in `entries/`. Fix = compact the index (via `/cleanup`), not new tooling.
- **Biggest fixed-layer win was A1**, not A2. The per-project wins came from `/cleanup` on each project's own `MEMORY.md`.

## Process notes

- Two commits went to build-os: `a904b42` (direct to main — flagged as a workflow bypass) and `3410e52` (this one, done on branch `context-diet-globals` per John's ask, reviewed READY, ff-merged).
- **Sync gotcha reconfirmed:** editing a `commands/*.md` body doesn't propagate — `rm ~/.claude/commands/<skill>.md && bin/build-config sync`. AGENTS.md / CLAUDE.md / internals.md are live via the `~/.claude` symlinks.
