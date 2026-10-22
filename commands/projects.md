---
name: projects
description: Read-only status table of every plan in plans/ — grouped by lifecycle status, with per-plan artifacts, task progress, and ⚠️ drift warnings when frontmatter disagrees with the evidence. Entry point for grooming via /projects cleanup.
bucket: mechanical
---

# Projects

Print a portfolio view of every plan under `plans/` (and the archive dir — `plans/archive/`, or `plans/_archive/` in
projects that use that name): one grouped,
readable table answering "what's in flight, what's done, what's stale?" at a glance.

**This command is strictly read-only.** It runs cheap shell checks, assembles a table, and
phrases warnings. It **never writes, never edits frontmatter, never "fixes" drift** — the only
job is to report. Grooming (the actual back-fill / verification) belongs to `/projects cleanup`.

## When to Use

- `/projects` — grouped table of the working set (draft / approved / in-progress / shipped);
  archived + superseded collapse to a single count line.
- `/projects all` — same, but expand archived + superseded to full rows.
- `/projects cleanup` — the grooming mode: verifies evidence with read-only subagents, then
  presents a propose-then-apply change set (status back-fills, supersede links, fast-follow
  extractions, archive moves). See **Cleanup Mode** below.

---

## Hard Rules

1. **No writes.** No `plan.md`, `prd.json`, or any file is modified. No `git` state changes.
2. **No fixes.** Disagreement between frontmatter and evidence renders as a ⚠️ warning with a
   one-clause explanation — it never silently reclassifies a plan into a different group.
3. **Warnings are evidence, not verdicts.** Phrase every drift note as "evidence suggests …",
   because the signals are heuristic (a `git --grep` can match an unrelated commit). The
   authoritative check is `/projects cleanup`.

---

## Execution Model (Table Mode)

> **Skills/commands that run inline ignore their `model:` frontmatter** — it is only honored
> inside a forked subagent. `/projects` can't use `context: fork` (cleanup mode below needs to
> pause for builder approval, which a fork can't do), so table mode gets its cost control a
> different way: by dispatching the scan itself to a cheap subagent via the Agent tool.

When invoked as plain `/projects` or `/projects all` (i.e. **not** `cleanup`): dispatch the
entire **Scan Procedure** + **Table Format** + **Drift Rules** work below as **ONE subagent
call** via the Agent tool — `subagent_type: "Explore"`, `model: "haiku"` — passing those three
sections verbatim as the subagent's instructions, plus the invoking arg (`all` or not, to decide
whether archived/superseded rows expand). The subagent is strictly read-only and returns the
assembled table exactly as specified in **Table Format**.

The main session then **relays the returned table verbatim** — no re-running the shell checks,
no re-deriving drift warnings, no re-formatting — and appends the **Next-Actions Footer** (cheap,
stays inline).

Cleanup mode (`/projects cleanup`) does **not** use this dispatch: its Stage 1 runs the same Scan
Procedure inline in the main session (see **Stage 1** below), because the raw per-plan evidence
feeds directly into that stage's classification pass rather than a table.

---

## Scan Procedure

Run the checks below per plan directory. They are deterministic-first: prescribed shell
one-liners, not open-ended "read the whole plan". Use `python3` for JSON (guaranteed on the
platform); `jq` is optional.

### 1. Enumerate plan directories

Use `find`, not a shell glob — a bare `plans/archive/*/` glob **aborts the loop in zsh**
(`no matches found`) when the archive dir is absent, before any `[ -d ]` guard can run. `find`
with stderr suppressed skips a missing `plans/archive/` silently in any shell.

Some projects name the archive `plans/_archive/` instead. Accept either name: enumerate both,
and exclude both from the top-level pass so the archive dir itself never renders as a
`⚠️ empty/stub` plan row:

```bash
{ find plans -mindepth 1 -maxdepth 1 -type d -not -name archive -not -name _archive
  find plans/archive plans/_archive -mindepth 1 -maxdepth 1 -type d 2>/dev/null
} | while read -r d; do
  slug=$(basename "$d")
  echo "$slug :: $d"
done
```

> The row count of the final table must equal the number of plan directories enumerated here
> (one row per dir; none silently dropped).

### 2. Frontmatter (status, title, created, superseded_by)

```bash
p="$d/plan.md"
if [ -f "$p" ]; then
  # NB: avoid the name `status` — it is a read-only special variable in zsh ($status == $?).
  pstatus=$(grep -m1 '^status:'        "$p" | sed 's/^status:[[:space:]]*//')
  title=$(  grep -m1 '^title:'         "$p" | sed 's/^title:[[:space:]]*//')
  created=$(grep -m1 '^created:'       "$p" | sed 's/^created:[[:space:]]*//')
  supby=$(  grep -m1 '^superseded_by:' "$p" | sed 's/^superseded_by:[[:space:]]*//')
fi
```

- No `plan.md` → this is a stub directory. Render a single row `⚠️ empty/stub` and skip the
  remaining checks (e.g. `context-diet-globals`).
- Missing `title` → fall back to the dir name. Missing `created` → `?`.
- `status` empty/unknown → render the raw value and group under an "Unknown" bucket.
- Legacy `status: planned` → treat as `draft` (group there); note it as legacy.

### 3. prd.json task counts (python3)

```bash
j="$d/prd.json"
if [ -f "$j" ]; then
  python3 - "$j" <<'PY'
import json, sys
j = json.load(open(sys.argv[1]))
us = j.get("userStories", [])
done = sum(1 for s in us if s.get("status") == "complete" or s.get("passes") is True)
print(f"{done}/{len(us)}" if us else "0 tasks")
PY
fi
```

- Missing `prd.json` → tasks column is `—`.
- Empty `userStories` (`[]`) → `0 tasks ⚠️` (a PRD with no stories is itself suspicious).
- If `python3` is somehow unavailable → degrade the tasks column to `—` rather than fail.

### 4. build-log ship marker

```bash
grep -qiE 'shipped|merged' "$d/build-log.md" 2>/dev/null && echo "ship-marker: yes"
```

### 5. git merge evidence

```bash
git log --oneline --grep "$slug" | head    # any hits → merge evidence exists
```

### 6. Artifact flags

Presence of `pre-mortem.md`, `review.md`, `prd.md` → `PM ✓ R ✓ PRD ✓` (use `·` for absent).

---

## Table Format

Group by status in **lifecycle order**: `Draft → Approved → In Progress → Shipped`, then the
terminal states. Within a group, list plans in any stable order (dir name is fine).

Lead with a one-line summary, e.g.:

```
6 plans: 1 draft · 1 approved · 1 in progress · 3 shipped  (+2 archived/superseded)
```

Then a section per non-empty group:

```
### Shipped
| slug | title | created | artifacts | tasks | drift |
|------|-------|---------|-----------|-------|-------|
| plan-status-lifecycle | Plan Status Lifecycle … | 2026-07-31 | PM ✓ R ✓ PRD ✓ | 7/7 | |
| worktree-guard | Worktree Guard … | 2026-07-26 | PM ✓ R ✓ PRD ✓ | 0/7 | ⚠️ evidence suggests shipped but prd.json tasks unreconciled — /projects cleanup |
```

Columns: **slug · title · created · artifacts** (`PM ✓ R ✓ PRD ✓`) **· tasks** (`5/7`) **· drift**.

- Omit empty groups.
- **Archived + superseded** collapse to a single count line by default
  (`Archived/superseded: 2 (run /projects all for rows)`); render full rows only under
  `/projects all`.

---

## Drift Rules

Cross-check each row's frontmatter `status` against the cheap evidence. Each check maps to a
fixed one-clause warning string (phrased as evidence, ending with a `/projects cleanup`
pointer). Never reclassify — the row stays in its frontmatter group and just carries the ⚠️.

| # | Condition | Fixed warning string |
|---|-----------|----------------------|
| 1 | status is pre-`shipped` (draft/approved/in-progress) **and** prd.json is all-complete | `⚠️ evidence suggests shipped: all prd.json tasks complete — /projects cleanup` |
| 2 | status is pre-`shipped` **and** build-log has a ship marker or `git --grep` shows a merge | `⚠️ evidence suggests shipped: build-log/git shows a merge — /projects cleanup` |
| 3 | status is `shipped` **and** no git merge evidence found | `⚠️ marked shipped but no git merge evidence found — /projects cleanup` |
| 4 | status is `superseded` **and** no `superseded_by` field | `⚠️ superseded but no superseded_by set — /projects cleanup` |

Additional non-drift flags (rendered in the tasks/row itself, not the drift column):

- No `plan.md` → `⚠️ empty/stub`.
- Empty `userStories` → `0 tasks ⚠️`.
- `shipped` **and** prd.json tasks not all complete → `⚠️ evidence suggests shipped but prd.json
  tasks unreconciled — /projects cleanup` (the worktree-guard case).

> During the transition period (before `/projects cleanup` back-fills the legacy plan dirs whose
> frontmatter predates the lifecycle field), **most rows will legitimately carry a ⚠️**. That is
> correct behavior, not a bug — the warning is the motivation to run cleanup.

---

## Next-Actions Footer

After the table, print:

```
Next:
- Ask me about any plan for detail (I'll open its plan.md / prd.json / build-log).
- /projects cleanup to verify the evidence and groom stale frontmatter.
```

- If any ⚠️ drift warnings are present, add: `The ⚠️ rows above are what /projects cleanup will
  resolve.`
- If invoked as `/projects cleanup`, do NOT stop at the table — proceed into **Cleanup Mode**
  below.

---

# Cleanup Mode

`/projects cleanup` grooms the portfolio: it verifies each drifting plan against reality with
read-only subagents, then presents ONE consolidated proposal and applies it **only on explicit
approval**. It is the write-capable counterpart to the read-only table above.

## Contract (state this up front, every run)

- **Propose-then-apply.** Audit → show the full change set → apply only after the builder
  approves. Nothing is written during the scan or verify stages.
- **Zero information loss.** Nothing is deleted. Archiving is a **move** (`git mv`), supersession
  is an **annotation** (frontmatter). **Sole exception:** an *empty stub directory* (no
  `plan.md`) may be deleted — and only with explicit, per-item builder approval.
- **Execution context — direct commit on main, no branch/worktree.** Cleanup writes to `plans/`
  in the shared main checkout. `plans/` is the sanctioned direct-commit surface: isolation-guard
  allowlists it and worktree-guard hard-blocks branch creation in the shared checkout. So
  cleanup **MUST NOT** create a branch or worktree — doing so gets denied. Direct-commit-on-main
  is the only sanctioned path here, not a workflow bypass.

---

## Stage 1 — Scan & classify (inline, cheap)

Run the `/projects` Scan Procedure above, then classify each plan directory deterministically
into exactly one bucket from its cheap signals (no "read the whole plan" judgment here):

| Bucket | Deterministic condition (from the scan / Drift Rules table) | Routing |
|--------|-------------------------------------------------------------|---------|
| `stub` | No `plan.md` in the directory (Drift: `⚠️ empty/stub`). | → Stage 3 disposition (no subagent). |
| `verify` | Any of: (a) a ⚠️ drift warning fired (Drift Rules #1–#4, or `shipped`+unreconciled prd.json); (b) frontmatter status is pre-`shipped` while prd.json is all-complete / build-log has a ship marker (completion *suggested but not confirmed*); **(c) frontmatter status is already terminal (`shipped` / `superseded`)** — a terminal plan still in the working set must be *confirmed* before it is archived, so it too needs a verifier. | → Stage 2 (per-plan verifier). |
| `clean` | No drift warning **and** status is non-terminal **and** matches evidence. | → **skip** (no subagent, no proposal row). |

`archive-candidate` is **not** a Stage-1 bucket — it is a Stage-2 *outcome*: any `verify` plan
whose verdict comes back `shipped-confirmed` (or a `superseded`/`shipped` plan the verifier
confirms is terminal) becomes an archive move in the Stage-3 proposal. Deciding it needs the
verifier's confirmation, which Stage 1 does not have — hence terminal-status plans route through
Stage 2 via rule (c) rather than being pre-judged here.

So: `verify` plans → Stage 2 subagents; `stub` plans → Stage 3 disposition directly (no
subagent); `clean` plans are dropped from the rest of the flow.

---

## Stage 2 — Verify (parallel, read-only subagents)

All writes happen in Stage 3 from the main session. Stage 2 subagents are **strictly
read-only** (Explore / general-purpose with no Edit/Write) and every Agent call in this stage
MUST set `model: "haiku"` explicitly — verification is read-only evidence-gathering, not
judgment work, and a skill/command's own `model:` frontmatter is ignored for inline execution, so
the override has to be passed on the Agent tool call itself. Dispatch every per-plan verifier
**in a single message** so they run in parallel, plus the one cross-plan agent.

### 2a. Per-plan verifier (one subagent per `verify` plan)

Dispatch via the Agent tool with `subagent_type: "Explore"` (or `general-purpose` if the verifier
needs broader tool access) and `model: "haiku"`.

**Prompt template** (fill `{slug}`, `{goal}`, `{acceptance_criteria}`):

> You are a **read-only** verifier. Do not edit any file. Determine whether the plan `{slug}`
> was actually **implemented and shipped** — not merely planned.
>
> **Plan goal:** {goal}
> **Acceptance criteria:** {acceptance_criteria}
>
> **Required checks — cite concrete evidence for each:**
> 1. **Target artifacts on main.** Do the files / hooks / command-sections the plan was meant to
>    *build* actually exist on `main`? (e.g. the new script, the new command section, the hook.)
>    Cite exact paths.
> 2. **Implementation commit.** Does `git log` show a `feat`/`fix`/refactor or merge commit that
>    *implements* the plan? Cite the commit hash(es) and subject.
> 3. **Build-log conclusion.** Does `plans/{slug}/build-log.md` conclude shipped/merged?
>
> **⚠️ CRITICAL — what is NOT evidence of shipping** (ship Phase 2.3 commits plan artifacts to
> main *before any build runs*, so every plan looks partly present in git):
> - `plan: {slug} - artifacts` commits — these commit `plan.md`/`prd.md`/`review.md`, not code.
> - The mere existence of `plan.md` / `prd.md` / `review.md` / `pre-mortem.md` in the plan dir.
> - Bare slug mentions in unrelated commit prose — e.g. `git log --grep {slug}` matching a commit
>   whose message only says "…until {slug} ships". A grep hit is NOT an implementation commit.
>
> A verdict of `shipped-confirmed` MUST cite a real **target artifact** (check 1) **and** an
> **implementation/merge commit** (check 2) — never a plan-artifact commit or a prose grep-hit.
>
> **Output (structured):**
> - `verdict:` one of `shipped-confirmed` / `partially-done (open items: …)` / `not-done` /
>   `superseded-by {other-slug}`
> - `evidence:` bullet list — target paths that exist, implementation/merge commit hashes,
>   build-log conclusion. If `partially-done`, list the specific open items.
>
> Only emit `superseded-by` if **this plan's own `plan.md` frontmatter/body already declares
> supersession** — you see one plan, so you cannot discover cross-plan supersession. Detecting
> *undeclared* duplication/supersession across plans is the job of the cross-plan pass (2b).

### 2b. Cross-plan supersession pass (ONE separate subagent)

Supersession needs *all* plans in one context, so it is a single agent, not bolted onto the
per-plan verifiers. Read-only; its output is proposal input only — supersession **never
auto-applies**. Dispatch via the Agent tool with `subagent_type: "Explore"` and `model: "haiku"`
— same reasoning as 2a, this is evidence cross-referencing, not judgment work.

**Prompt template:**

> You are a **read-only** analyst. Given the title, goal, and Stage-2 verdict of every plan
> below, identify pairs where one plan **supersedes or duplicates** another (later plan replaces
> an earlier one's intent; two plans target the same outcome).
>
> **Inputs:** `[{slug, title, goal, verdict} for every plan]`
> **Output:** candidate pairs as `{superseded-slug} ← superseded-by ← {winner-slug}: rationale`.
> Only flag pairs with a concrete overlap in goal/target; when unsure, say so rather than guess.

---

## Stage 3 — Propose, then apply

Consolidate all verdicts into **one proposal**, grouped by action. Apply only after approval.

### Fast-follow extraction (before building the proposal)

For each `shipped-confirmed` plan, scan for un-shipped follow-up work in three places:
- the plan's `build-log.md` **open items** (unchecked boxes, "follow-up"/"TODO" lines),
- a `backlog.md` in the plan dir (e.g. `protocol-guardrails/backlog.md`),
- `review.md` **deferred** items.

For each item found, offer the builder a **three-way choice**: **keep open** (leave it in place),
**extract** (create a new draft plan stub), or **drop** (explicitly discard). Extraction is
opt-in per item — never automatic.

**Extracted-stub template** — `plans/{new-slug}/plan.md`:

```markdown
---
title: {short title}
slug: {new-slug}
status: draft
created: {today}
parent_plan: {source-slug}
---

# {short title}

## Problem
{the open item, quoted from its source: source-slug/build-log.md or backlog.md}

## Approach
{one line, or "TBD — needs planning"}

On approval → /approve → /ship {new-slug}
```

> **`parent_plan:` is the standard key** for linking a follow-up to its origin. The older
> `parent_prd:` key (used by `profile-auto-load-followups`) is a **legacy synonym** — read either
> wherever this link is consumed, write `parent_plan:` going forward.

### Archive mechanics

For each `archive-candidate` (terminal status, verifier-confirmed):
- Use the project's existing archive dir — `plans/_archive/` if that is what the project
  already has, else `plans/archive/` (create `plans/archive/` on first use). Never start a
  second archive dir alongside an existing one.
- `git mv plans/{slug} plans/{archive-dir}/{slug}` — move the **whole** directory.
- Leave frontmatter `status` at its terminal value (`shipped`/`superseded`) — the move is the
  archival signal, not a status change.
- **Reference-grep before moving:** `grep -rn "plans/{slug}" memory/ plans/` (a moved slug's old
  path may be referenced by memory entries or another plan's `parent_plan:`/`parent_prd:` link).
  Include any needed path/link updates in the same proposal + commit.

`/projects` already collapses the archive dir's contents into a single count line (`/projects all` expands
them), so archived plans stay visible as a summary without cluttering the working set.

### Proposal + apply format

Present ONE consolidated, diff-style change set grouped by action:

```
## Proposed cleanup — {N} plans

### Status stamps  (bulk-approve)
- {slug}: {old} → shipped   — evidence: {target path}, {impl commit}
- worktree-guard: prd.json userStories → complete (0/7 → 7/7)   — evidence: {…}

### Supersede links  (per-item)
- {slug} → superseded_by: {winner}   — rationale: {…}

### Fast-follow extractions  (per-item: keep / extract / drop)
- [{source-slug}] "{open item}" → propose extract as plans/{new-slug}/  (draft, parent_plan: {source-slug})

### Archive moves  (bulk-approve)
- git mv plans/{slug} → plans/{archive-dir}/{slug}   (+ ref updates: {files})

### Stub dispositions  (per-item)
- context-diet-globals: empty stub — keep / delete?  (delete needs explicit approval)
```

- **Status stamps and archive moves**: bulk approval (evidence shown per item).
- **Fast-follow extractions and stub dispositions**: per-item approval (each needs a judgment).
- **On approval:** apply the writes directly on main, then **re-run `/projects`** to show the
  clean table as confirmation, and commit:
  `git commit -m "chore(plans): back-fill statuses + archive shipped plans"`.

> **Sync note (for edits to THIS command file, not to plans).** `commands/projects.md` edits do
> not propagate to `~/.claude/commands/projects.md` on their own — `bin/build-config sync` reads
> the body from the existing target. To propagate: delete the target first, then
> `bin/build-config sync --global`, then `diff` (only the `model:` line should differ). Grooming
> `plans/` never touches this file, but a future edit to the cleanup mode does.
