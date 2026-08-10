# PRD — Decision Ledger & Write-Back

## Goal

Rulings that supersede documented rules (PROFILE.md, LEARNINGS.md, project CLAUDE.md) get captured the moment they land, drained back into the docs before a build completes, and gated at /wrap; subagents treat documented rules as claims to verify and push back on ACs that contradict shipped code.

**Note:** Plan task 6 (sync `commands/*.md` → `~/.claude/commands/`) is deliberately NOT a PRD task — it is post-merge-only (pre-mortem Risk 2) and runs as a ship step from the main checkout after merge.

## Tasks

### Task 1 — AGENTS.md: write-back + docs-are-claims principles

**File:** `build/AGENTS.md`

Add two principle lines and update one skill one-liner. All edits are single pipe-format lines matching the file's existing compressed style; no other lines change.

**Acceptance Criteria:**
- `[Build Principles]` contains a new `decision_writeback:` line: when a builder ruling supersedes or refines a documented rule, grep PROFILE.md / LEARNINGS.md / project CLAUDE.md for EVERY statement of the old rule and update them all in the same turn, dating the ruling — never assume a rule lives in one place.
- `[Expertise]` contains a new `docs_are_claims:` line: accumulated docs (PROFILEs, LEARNINGS) are claims to verify against shipped code, not uniformly-current ground truth — a `last_validated` date covers the file, not every line. <!-- placement ruling: [Expertise] not [Build Principles], per review concern 4 — recorded in Decision Ledger -->
- `[Skills]` wrap one-liner mentions the decision-ledger gate (e.g. "…expertise profile drift, decision-ledger drain").
- New lines follow the exact `|key:value` pipe-format of neighboring lines; diff shows only insertions + the one edited wrap one-liner.

### Task 2 — plan-to-prd.md: canonical ledger section + AC posture

**File:** `commands/plan-to-prd.md`

**Acceptance Criteria:**
- The working-memory.md template (step 5) gains a `## Decision Ledger` section with entry format: `[YYYY-MM-DD] ruling — docs affected: <paths or none-yet> — status: open|folded`.
- The section includes the threshold inline: ledger-worthy = a builder ruling an agent would later quote the old version of and be wrong — changed invariants, behaviors, standards; not micro-preferences.
- The AC quality check (step 3) gains one line: documented rules cited in ACs are claims — verify against shipped code before quoting, especially from accumulated PROFILEs.
- This is the ONLY file containing the full ledger entry format (pre-mortem Risk 1); no other file restates it.

### Task 3 — build.md: capture, drain, pushback, holistic check

**File:** `commands/build.md`

**Acceptance Criteria:**
- Phase 2 (orchestrator level, near the fix-routing note): when a builder ruling lands mid-build, append it to `plans/{slug}/working-memory.md` `## Decision Ledger` immediately (format per the plan-to-prd template — referenced, not restated); drain each open entry by folding it into the affected PROFILE/LEARNINGS now or attaching it as an AC to the next relevant task, then mark `folded`.
- Step 2 subagent prompt template gains a pushback block: if an AC contradicts shipped code, or a loaded PROFILE/LEARNINGS line appears superseded, STOP and report "this AC is wrong" with concrete evidence (file path + behavior, or a dated superseding ruling) — do not silently comply, do not rewrite the AC; the orchestrator adjudicates.
- Phase 3 Holistic Review gains a check: Decision Ledger drained (no `open` entries)?
- Edits are additive; no renumbering or reflow of existing steps.

### Task 4 — wrap.md: decision-ledger gate

**File:** `commands/wrap.md`

**Acceptance Criteria:**
- Checklist table gains row: `Decision ledger | read plans/{slug}/working-memory.md ## Decision Ledger | no open entries, or N/A`.
- Check logic stated below the table: N/A when working-memory.md or the section is absent or empty (legacy plans must not warn — pre-mortem Risk 6); ⚠️ (never ✗) when any entry has `status: open`, listing each open ruling and its affected docs.
- Severity language matches the existing profile-check convention ("Severity is always ⚠️ … False positives need to be cheap to dismiss").

### Task 5 — hotfix.md: supersession check in close phase

**File:** `commands/hotfix.md`

**Acceptance Criteria:**
- Phase 4 Close step 1 (routing decision) is EXTENDED — not a new parallel step: alongside applying PROFILE/LEARNINGS routing, ask "did any ruling in this conversation supersede a documented rule?" — if yes, grep PROFILE.md / LEARNINGS.md / project CLAUDE.md for every statement of the old rule, update them all, and date the change.
- The Phase 4 report template's PROFILE/LEARNINGS lines accommodate the supersession outcome (e.g. "superseded rule updated at N sites / none").
- No restatement of the ledger entry format (hotfix has no working-memory.md; it uses the same-turn write-back rule only).
