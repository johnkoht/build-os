---
name: projects
description: Read-only status table of every plan in plans/ — grouped by lifecycle status, with per-plan artifacts, task progress, and ⚠️ drift warnings when frontmatter disagrees with the evidence. Entry point for grooming via /projects cleanup.
bucket: mechanical
---

# Projects

Print a portfolio view of every plan under `plans/` (and `plans/archive/`): one grouped,
readable table answering "what's in flight, what's done, what's stale?" at a glance.

**This command is strictly read-only.** It runs cheap shell checks, assembles a table, and
phrases warnings. It **never writes, never edits frontmatter, never "fixes" drift** — the only
job is to report. Grooming (the actual back-fill / verification) belongs to `/projects cleanup`.

## When to Use

- `/projects` — grouped table of the working set (draft / approved / in-progress / shipped);
  archived + superseded collapse to a single count line.
- `/projects all` — same, but expand archived + superseded to full rows.
- `/projects cleanup` — hand off to the grooming command (verifies evidence, then stamps).
  Until the `projects-cleanup` plan has shipped, this prints `⚠️ /projects cleanup is not yet
  available (projects-cleanup plan not shipped)`.

---

## Hard Rules

1. **No writes.** No `plan.md`, `prd.json`, or any file is modified. No `git` state changes.
2. **No fixes.** Disagreement between frontmatter and evidence renders as a ⚠️ warning with a
   one-clause explanation — it never silently reclassifies a plan into a different group.
3. **Warnings are evidence, not verdicts.** Phrase every drift note as "evidence suggests …",
   because the signals are heuristic (a `git --grep` can match an unrelated commit). The
   authoritative check is `/projects cleanup`.

---

## Scan Procedure

Run the checks below per plan directory. They are deterministic-first: prescribed shell
one-liners, not open-ended "read the whole plan". Use `python3` for JSON (guaranteed on the
platform); `jq` is optional.

### 1. Enumerate plan directories

Use `find`, not a shell glob — a bare `plans/archive/*/` glob **aborts the loop in zsh**
(`no matches found`) when the archive dir is absent, before any `[ -d ]` guard can run. `find`
with stderr suppressed skips a missing `plans/archive/` silently in any shell:

```bash
{ find plans -mindepth 1 -maxdepth 1 -type d
  find plans/archive -mindepth 1 -maxdepth 1 -type d 2>/dev/null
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
- If invoked as `/projects cleanup` and the `projects-cleanup` plan has **not** shipped
  (no `commands/projects-cleanup.md` / no shipped marker), print instead:
  `⚠️ /projects cleanup is not yet available (projects-cleanup plan not shipped).`
