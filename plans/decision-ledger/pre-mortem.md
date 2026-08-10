# Pre-Mortem: Decision Ledger & Write-Back

Docs-only change to five build-os instruction files. No expertise profiles exist in this repo (`.build/expertise/` absent — auto_load skipped). `commands/LEARNINGS.md` loaded; three of its lessons apply directly and are cited below.

### Risk 1: Ledger format defined in multiple places, divergently

**Problem**: The ledger entry format (date · ruling · docs affected · status) will be touched by four tasks (plan-to-prd template, build.md capture/drain, wrap.md gate, and implicitly hotfix). If each file restates the format, they drift — the exact failure mode LEARNINGS documents for plan status ("lifecycle defined ONCE in plan.md; every other command references it").

**Mitigation**: The canonical format lives ONLY in plan-to-prd.md's working-memory template. build.md, wrap.md say "append/read entries per the `## Decision Ledger` format in the working-memory template" — they may show the trigger and threshold, never a second full format spec.

**Verification**: Reviewer greps all edited files; the entry format string appears exactly once (plan-to-prd.md).

---

### Risk 2: Task 6 (sync) scheduled as a build task inside the worktree — HIGH

**Problem**: Task 6 is post-merge-only, but /build's gate requires all prd.json tasks complete before wrap/merge. If task 6 becomes a userStory, either a subagent runs it pre-merge from the worktree (installs stale bodies per LEARNINGS — sync reads the main checkout) or the build stalls on an unrunnable task.

**Mitigation**: At PRD generation, EXCLUDE task 6 from prd.json userStories. Record it in build-log.md as a post-merge ship step, executed by the main session from the main checkout after Phase 5.7 merge (delete targets + `bin/build-config sync` + diff verification).

**Verification**: prd.json has 5 userStories; build-log.md lists sync as a post-merge step; ship report shows the diff results.

---

### Risk 3: Subagents reformat or rewrap surrounding content

**Problem**: These files are dense instruction docs (AGENTS.md is compressed pipe-format; command files have exact tables/templates other commands parse by convention). A developer subagent "tidying" while inserting could corrupt format or renumber referenced steps/lines (hotfix.md's review prompt cites post-mortem.md by line numbers; build.md steps are referenced elsewhere).

**Mitigation**: Every task prompt: additive edits only, exact insertion anchors (quote the neighboring lines), match AGENTS.md pipe-format exactly for new principle lines, do NOT renumber/rewrap/reflow anything outside the insertion.

**Verification**: Reviewer diffs each file — changed hunks contain only insertions plus minimal anchor context; no unrelated lines touched.

---

### Risk 4: Pushback instruction overcorrects into AC relitigation

**Problem**: A loosely-worded "push back if the AC seems wrong" line invites subagents to challenge valid ACs on vibes, stalling builds (review.md flagged this too).

**Mitigation**: Wording requires concrete evidence — shipped code at a specific path, or a dated superseding ruling — and routes to the orchestrator for adjudication ("report and stop" not "refuse and rewrite"). Threshold sentence appears verbatim wherever pushback is described.

**Verification**: Reviewer checks the build.md prompt template includes both the evidence requirement and the orchestrator-adjudicates route.

---

### Risk 5: Context gaps for developer subagents

**Problem**: Subagents in the worktree have none of this conversation — not the kohbo incident, not the threshold rationale, not the review's placement flag (`docs_are_claims` → `[Expertise]` vs `[Build Principles]`). Under-specified prompts produce plausible-but-off wording for what are load-bearing instruction sentences.

**Mitigation**: Task prompts carry the exact text to insert (drafted by the orchestrator, informed by plan + review), not a description of it. The `docs_are_claims` placement decision is made by the orchestrator BEFORE dispatch and stated in the prompt. One-sentence incident summary included for intent.

**Verification**: Each dispatch prompt contains fenced blocks of the literal insertion text.

---

### Risk 6: Wrap gate breaks conventions for old plans

**Problem**: Plans created before this change have no `## Decision Ledger` section; a naive wrap row that warns on absence would false-fire on every legacy plan — the same class of false-positive LEARNINGS documents for the wrap status check.

**Mitigation**: Wrap row is N/A when the section is absent or empty; severity is ⚠️ only, never ✗ (matches existing wrap convention).

**Verification**: wrap.md row text explicitly states the N/A condition and ⚠️-only severity.

---

### Risk 7: Documentation debt — changelog and skill index

**Problem**: Repo convention adds a CHANGELOG.md entry per ship (see git log). AGENTS.md `[Skills]` one-liners for wrap/build/hotfix describe behaviors that this change extends; leaving them stale contradicts the very supersession discipline being shipped.

**Mitigation**: At wrap: CHANGELOG.md entry; update the wrap skill one-liner in AGENTS.md `[Skills]` to mention the decision-ledger gate (single line, pipe-format). Dogfood note: any ruling made mid-build on this ship (e.g., final `docs_are_claims` placement) gets recorded in this build's own working-memory ledger.

**Verification**: /wrap checks changelog entry exists; ledger section of working-memory.md non-empty or explicitly "no rulings".

## Summary

Total risks identified: 7
Categories: dependency ordering, integration, context gaps, scope drift, backward compatibility, documentation debt
CRITICAL risks (must address before proceeding): none — Risk 2 is HIGH and is fully mitigated at PRD-generation time (task 6 excluded from prd.json).

Proceeding per ship gate (no CRITICAL risks).
