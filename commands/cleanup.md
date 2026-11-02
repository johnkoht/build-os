---
name: cleanup
description: Groom a project's own context files — compact a bloated MEMORY.md index, move reference material out of always-load project guidance, prune stale LEARNINGS/PROFILEs. Audits first, shows diffs, applies on approval. Zero information loss.
bucket: planning
---

# Cleanup

**Runtime:** Resolve `BUILD_OS_HOME` to an absolute path (default `$HOME/.local/share/build-os`), then load `$BUILD_OS_HOME/build/runtime.md` and the explicitly selected adapter before this workflow; preserve the original invocation arguments.

Keep a project's **always-loaded context lean** so every session starts with orientation, not reference dumps. This is the maintenance loop that stops context files from drifting into bloat (the way a MEMORY.md index turns into a pile of inline post-mortems).

**Core rule: zero information loss.** Nothing is deleted — bloat is *relocated* (to `entries/`, `docs/`, or expertise `PROFILE.md`) and linked. Compaction moves detail down a layer; it never destroys it.

## When to Use

- `/cleanup` — full pass over this project's context files.
- `/cleanup memory` · `/cleanup agents` (legacy `/cleanup claude` alias) · `/cleanup learnings` · `/cleanup profiles` — one target.
- Periodically, or when a session feels front-loaded with reference material, or as an optional step after `/wrap`.

Always **audit → report → approve → apply**. Never rewrite silently. Shared bootstrap guidance lives in `AGENTS.md`, using `$BUILD_OS_HOME/templates/project-agents.md`; preserve thin native bridges and `$BUILD_OS_CONFIG_HOME/collaboration.md` pointers. Automatic installation/scaffold is missing-only; explicitly approved normalization and compaction below remain permitted with zero information loss.

---

## What "always-loaded" should be

Every file below is injected (or directive-loaded) at session start. Judge each block by one test:

> **Altitude test:** would a *fresh agent* need this block to *act correctly this session* — or only when it happens to touch a specific thing?

- **Keep (always-load):** identity / what-it-is, safety-critical hard rules, quality gates, the dev-workflow, a short architecture *summary*, and load-bearing standing directives (e.g. "this is a UI project — use the component library before building"). Orientation + rules an agent acts on every time.
- **Relocate (load-on-demand):** exhaustive tables (env vars, ports, hosts), per-file test manifests, long ASCII flow diagrams, historical notes, and any enumerated list an agent reads *only when doing that specific thing*. → move to `docs/` or the relevant `PROFILE.md`, leave a one-line pointer.

When unsure, keep it — but flag it in the report so the builder decides.

---

## Targets

### 1. `memory/MEMORY.md` — the index

The index is a **pointer list**: one line per entry — `- [YYYY-MM-DD] [slug](entries/…​.md) — one clause`. Detail lives in the linked `entries/*.md`.

For each entry line longer than ~1 line / ~40 words:

1. **Protect the detail first.** Open the linked `entries/*.md`. If the index line contains information *not* present in the entry file, move it into the entry file **before** compacting the line. Never compact detail that exists only in the index.
2. **Compact to a hook** that keeps: date · slug · link · one clause of "what it was" · **any load-bearing status** an agent needs without opening the file (e.g. `NOT merged`, `visual gate outstanding`, `disabled by gate`, `paper-only`).
3. Leave order and links unchanged.

If an entry has **no** linked file, that's a real finding — propose creating the entry file (move the detail there), don't just truncate.

### 2. Project guidance — `AGENTS.md` and existing `CLAUDE.md`

- Apply the altitude test to each section. Propose relocating reference-heavy blocks to `docs/<topic>.md` or the matching `.build/expertise/{domain}/PROFILE.md`, replaced by a one-line pointer.
- **Never touch safety-critical rules** (hard rules, "never" constraints, auth/securing invariants). If in doubt whether a rule is safety-critical, keep it and flag it — don't move it.
- Remove content that merely **restates the build-os global layer** (principles already in `$BUILD_OS_HOME/build/AGENTS.md`); replace with the AGENTS.md pointer.
- Preserve standing directives that shape *how* work is done here even if verbose in spirit — keep their actionable core inline, move only rationale/history to a profile.

Preserve authored instructions in both files. Propose moving shared rules into root `AGENTS.md` and a thin native bridge only as an explicit reviewed migration; never overwrite either file or quality gates. The legacy `claude` selector audits this same shared guidance surface.

**Normalize the `## Build OS` stanza** to the canonical form below (normalize terse stanzas *up* and verbose ones *down* — projects drift both ways):

```markdown
## Build OS

Resolve `BUILD_OS_HOME` (default `$HOME/.local/share/build-os`) and load `$BUILD_OS_HOME/build/runtime.md` for adapter selection and personal config-path defaults.

**At the start of development work, read `$BUILD_OS_HOME/build/AGENTS.md`** (operating instructions, skills index, agent roles, memory protocol) and `$BUILD_OS_CONFIG_HOME/collaboration.md` (how to work with this builder).

`memory/MEMORY.md` is the project's **index** — one line per entry (date · slug · link · one clause). Open the linked `entries/*.md` for detail.
```

- Keep `collaboration.md` in the boot-read (it stays always-loaded by design). Do **not** demote it to a "see …" pointer.
- Never describe `MEMORY.md` as "recent project decisions and learnings" — that phrasing invites index bloat. It is an **index**.
- Leave any project-specific lines in the stanza intact; only the AGENTS.md / collaboration / MEMORY wording is normalized.

### 3. `LEARNINGS.md` files

- De-duplicate repeated notes; merge near-duplicates.
- Prune entries made obsolete by the current code (verify against the file before removing — cite why it's stale).
- If a LEARNINGS note is really domain-wide (a subagent needs it *before* touching the domain), route it to the `PROFILE.md` instead (see `/post-mortem` routing test).

### 4. `.build/expertise/*/PROFILE.md`

- Reuse the `/wrap` profile check: staleness (`last_validated` missing / >90 days / >50 commits in scope) and drift. Flag ⚠️; don't rewrite architecture maps unprompted.

---

## Workflow

1. **Scope.** Determine target(s) from the argument (default: all). `git status --porcelain` first — if the tree is dirty with unrelated work, warn and offer to scope to only the context files, or stop.
2. **Measure.** For each target file, estimate current always-load size (words ×1.35 ≈ tokens). This is the baseline.
3. **Audit read-only.** Build the list of proposed changes per the target rules above. Do not edit yet.
4. **Report** (format below) with the proposed **diffs inline** and a before→after token estimate per file.
5. **Approve.** Wait for the builder. For judgment-heavy rewrites (MEMORY.md compaction especially), show the **full proposed file** or the complete set of rewritten lines — no silent or partial-and-assumed rewrites.
6. **Apply + relocate.** Make the edits. When relocating, create/append the destination (`docs/*.md` or `PROFILE.md`), add the pointer, and verify the moved content actually landed before removing it from the source.
7. **Commit in isolation.** Commit only the files this cleanup touched, as one focused commit (`chore(context): cleanup <targets>`). These are approved context-document/memory edits — allowed on `main` under the isolation gate. Do **not** sweep unrelated working-tree changes into the commit.

---

## Output

```markdown
## Cleanup: {project} — {targets}

| File | Always-load before | after | Action |
|------|-------------------:|------:|--------|
| memory/MEMORY.md | ~4,400 | ~600 | 18 index lines compacted (detail already in entries/) |
| AGENTS.md / existing CLAUDE.md | ~3,400 | ~1,300 | env/VM tables + test manifest → docs/; principles → AGENTS.md pointer |
| LEARNINGS.md (×N) | — | — | 3 dupes merged, 1 stale note pruned |
| PROFILEs | — | — | 1 ⚠️ stale (last_validated 96d) |

**Total always-load: ~X → ~Y tokens.**

### Proposed diffs
[inline diffs / full rewritten MEMORY.md for approval]

### Flags (builder's call)
- [anything ambiguous kept-in-place, or safety-adjacent content left untouched]
```

- Present, get approval, then apply. Relocations must be verified landed before source removal.
- Nothing is ever deleted outright — only compacted-in-place or moved-and-linked.
