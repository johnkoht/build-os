---
title: Decision Ledger & Write-Back
slug: decision-ledger
status: in-progress
created: 2026-08-09
has_pre_mortem: true
has_review: true
has_prd: true
---

# Decision Ledger & Write-Back

## Problem

Mid-conversation rulings that supersede documented rules (PROFILE.md invariants, LEARNINGS.md notes) are not reliably written back to the docs. In kohbo-dashboard, a ruling updated one PROFILE section but not another line stating the same rule; the agent later quoted the stale line as ground truth and wrote three wrong acceptance criteria. Existing safeguards miss this class: `/wrap`'s drift check compares the *code diff* against the profile (a conversational ruling that touches no scope file is invisible), and staleness checks are calendar/commit-count based (a weeks-old profile in a fast-moving project trips nothing while already being internally inconsistent). The failures were caught only by builder subagents pushing back ("this AC contradicts what's shipped") and by the builder's own eye — both currently ad-hoc, not encoded.

## Goal

Rulings that change documented rules get captured the moment they land, drained back into PROFILE/LEARNINGS before the build completes, and gated at `/wrap`. Subagents are instructed to treat documented rules as claims to verify and to push back on ACs that contradict shipped code.

## Approach

Two mechanisms, layered. **Write-back at ruling time** (global AGENTS.md rule): when a ruling supersedes a documented rule, update *every* statement of the old rule in the same turn — grep, don't trust that it lives in one place. **Decision ledger** (per-build backstop): a `## Decision Ledger` section in `working-memory.md` where rulings are appended as they land; `/build` drains open items into docs (or attaches them as ACs to the next relevant task), and `/wrap` warns if any remain open. The ledger threshold is explicit to avoid ceremony: ledger-worthy means *an agent would later quote the old rule and be wrong* — changed invariants, behaviors, standards; not micro-preferences. `/hotfix` (no working-memory.md) gets the lighter form: an explicit close-phase question. All changes are small additive edits to existing command files plus two lines in AGENTS.md — no new commands, no new file formats beyond one working-memory section.

## Tasks

1. **AGENTS.md — decision write-back rule** — Add `decision_writeback:` line to `[Build Principles]`: when a builder ruling supersedes/refines a documented rule, grep PROFILE.md / LEARNINGS.md / project CLAUDE.md for every statement of the old rule and update them all in the same turn, dating the ruling. Add `docs_are_claims:` line: accumulated docs are claims to verify against shipped code, not uniformly-current ground truth. (`build/` is a symlink, so this is live on save.)

2. **plan-to-prd.md — ledger section + AC posture** — Add `## Decision Ledger` to the working-memory.md template (entry format: date · ruling · docs affected · status open/folded; threshold note inline). Add one line to the AC quality check: documented rules cited in ACs are claims — verify against shipped code before quoting, especially from accumulated PROFILEs.

3. **build.md — capture, drain, pushback** — (a) Orchestrator loop: when a builder ruling lands mid-build, append it to the Decision Ledger immediately; drain by folding into PROFILE/LEARNINGS now or attaching as an AC to the next relevant task. (b) Subagent prompt template: add pushback instruction — if an AC contradicts shipped code or a loaded PROFILE line appears superseded, stop and report "this AC is wrong" instead of complying. (c) Phase 3 holistic review: check the ledger is drained.

4. **wrap.md — ledger gate** — New checklist row: Decision Ledger — read `plans/{slug}/working-memory.md` `## Decision Ledger`; ⚠️ (never ✗) if any entry is still open, listing the affected docs. N/A when the section is absent or empty.

5. **hotfix.md — close-phase supersession check** — Extend Phase 4 Close step 1 (the existing routing-decision step) rather than adding a parallel item: alongside applying the PROFILE/LEARNINGS routing, ask "did any ruling in this conversation supersede a documented rule?" — if yes, update every statement of it (grep PROFILE/LEARNINGS/CLAUDE.md), not just one, and date the change.

6. **Sync + verify (post-merge only)** — After merge to main, from the main checkout (NOT inside the build worktree — sync sources bodies from the repo checkout, so a pre-merge run installs stale files): delete targets in `~/.claude/commands/` + `bin/build-config sync`. Verify per commands/LEARNINGS.md: `diff commands/<name>.md ~/.claude/commands/<name>.md` for each edited command — only the `model:` line may differ.

## Risks

- **Ceremony creep** — every small preference gets ledgered, bloating working-memory.md: mitigated by the explicit threshold ("would an agent later quote the old rule and be wrong?") stated wherever the ledger is referenced.
- **Pushback overcorrection** — subagents refuse valid ACs that merely *look* unusual: mitigated by wording — pushback requires concrete evidence (shipped code or a dated superseding ruling), and the orchestrator adjudicates; it doesn't auto-drop the AC.
- **Write-back misses a statement** — grep won't find paraphrased restatements of a rule: accepted; the ledger + wrap gate is the second net, and paraphrase drift is exactly what the "docs are claims" posture defends against at read time.
- **Stale installed commands** — editing repo `commands/` without re-syncing leaves `~/.claude/commands/` on the old behavior: mitigated by task 6 with explicit post-merge ordering and diff verification.
- **Rulings outside a build (accepted gap)** — the ledger lives in `working-memory.md`, which only exists for PRD builds; a ruling in a planning conversation or ad-hoc session has only the same-turn write-back rule as protection. Accepted for now — the motivating incident was mid-build. If it recurs outside builds, add a `memory/entries/` fallback ledger.

On approval → /approve → /ship decision-ledger
