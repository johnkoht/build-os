# Implementation Review: model-config-extension

**Type**: Implementation | **Review Path**: Full | **Complexity**: Large | **Reviewer model**: opus (cross-model) | **Date**: 2026-08-09
**Verdict**: Approve with suggestions — design correct, never-blocks holds at the skill layer, backward compat byte-verified; pre-merge doc fixes + hardening folded before merge (see below).

## Concerns (verbatim from reviewer, disposition added)

1. **`role` breaks never-blocks on malformed/non-mapping config FILES** (bad YAML indent → ParserError traceback exit 1; scalar/list top-level → AttributeError; same for broken project config). Skill-side rule still degrades correctly (non-zero → omit), but internals.md's "all failure modes exit 0" was false, and the trigger is exactly the hand-edit verification-manual Step 1 instructs. → **FIXED pre-merge** (try/except around config loads in cmd_role, non-dict coercion).
2. **AGENTS.md:64 + internals.md:55 said `bin/build-config role <name>`** — the forbidden form; a session improvising from Layer-1 docs gets not-found → omit → cost control silently never engages. → **FIXED pre-merge** (bare form).
3. **`cmd_show` lacked the dict guard** (`roles: sonnet` → six garbage rows iterating the string) **and affirmed invalid values unmarked** (`sonnett` printed clean while `role` rejects it). → **FIXED pre-merge** (guard + `— invalid, falls back to inherit` suffix).
4. **`Model:` line unanswerable as worded** ("or `inherit` if no model param was passed" — a subagent can't observe that; check passes vacuously when session model == role model). → **FIXED pre-merge** (reworded to observed model per system prompt; verification-manual Step 3 now says to set `/model` different from the role model first).
5. **build.md rule listed `orchestrator` (never dispatched in /build) and used an unbound `<role>` placeholder** one step away from the dispatches. → **FIXED pre-merge** (bound per step: 3/5 → reviewer, 4 → developer; orchestrator dropped).
6. **No permission allowlist for the new per-dispatch Bash call** → prompts in autonomous loops. → **Added as verification-manual Step 5** (user adds `Bash(build-config role:*)` to permissions.allow).
7. **`model: fable` frontmatter emission untested against the harness** (inert today; matters if fork ever lands). → **Noted in bin/LEARNINGS.md** alongside the fork trigger.

## AC spot-audit
T1.1/T1.2/T2.2/T2.5/T2.6/T2.7/T3.4/T5.1/T5.2: Pass (independently re-run). T3.2: pass-as-written but insufficient scope (→ Concern 2). T4 "all failure modes exit 0": FAIL pre-fix (→ Concern 1, now fixed).

## Test coverage gaps (recorded for future work of this shape)
- Broken config *file* cases (not just broken section) belong in never-blocks matrices.
- `show` needs the same malformed-input matrix as the resolver it fronts.
- No end-to-end contact test between `role` output and the Agent-tool enum (checked manually against the live schema: matches today).

## Strengths (reviewer's)
- Omit-the-param is the correct read of the Agent tool contract; two-vocabulary split documented at definition site by *why*.
- Backward compat verified byte-identical against the origin/main binary (show stdout/stderr + full sync tree), not asserted.
- Adversarial inputs better than ACs suggest: YAML anchors/aliases/merge keys, unicode names, argparse-collision names (`role sync`) all behave.
- pyyaml argv-peek short-circuit well-judged and correctly scoped to `role` only.
- working-memory + bin/LEARNINGS unusually honest root-cause records.

## Devil's advocate (recorded)
Failure mode to watch: the feature silently never engaging (stale materialized commands, forgotten rule, wrong invocation form) — every path degrades to full-price-and-continue by design. The `Model:` line is the tripwire; it only signals when session model ≠ role model. Post-merge verification deliberately sets them different.
