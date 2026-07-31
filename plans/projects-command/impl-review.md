# Implementation Review: projects-command

**Type**: Implementation · **Review Path**: Full · **Complexity**: Small (1 new file, doc-only)
**Reviewed**: 2026-07-31 (ship, mandatory pre-merge Implementation review)

Scope: `commands/projects.md` (new read-only slash command) + supporting memory/LEARNINGS.
LEARNINGS scanned: `commands/LEARNINGS.md` (sync gotcha, wrap-timing, lifecycle-stamp rules) — all respected.

## Implementation Checklist

| Concern | Finding |
|---------|---------|
| Intent match | ✓ Matches plan: read-only, deterministic-first shell signals, trust-but-verify grouping with ⚠️ evidence flags, cleanup handoff. |
| Acceptance criteria | ✓ task-1..task-5 fully met in the file; task-6 (sync + acceptance) is the ship's post-merge step, executed by the orchestrator. |
| Code quality | ✓ Snippets are POSIX-portable; JSON via python3 (jq-optional); every edge case from plan task 3 has an explicit branch. Two zsh traps found + fixed during the 4.2 dry-run. |
| Test coverage | ✓ Doc/command file — "test" is the acceptance dry-run against real `plans/` (9 dirs → 9 rows), which exercised enumerate/frontmatter/prd-count/drift paths and matched ground truth. |
| Backward compatibility | ✓ New file only; touches no existing command or code path. Read-only by construction. |
| Documentation | ✓ Memory entry + MEMORY.md index + commands/LEARNINGS.md (zsh scan traps) added. |

## AC Validation

All ACs are testable/specific/bounded (they name concrete files, columns, and fixed warning
strings). No "works correctly" anti-patterns. Drift rules enumerate exact conditions → exact
strings, which is what makes runs reproducible.

## Findings

1. **(Suggestion, addressed)** The transition-note hardcoded "six legacy plan dirs" — a stale
   count carried over from the plan-status-lifecycle plan; the repo now has more. Generalized to
   "the legacy plan dirs whose frontmatter predates the lifecycle field". No hardcoded number.
2. **(Accepted, from plan review)** Determinism still depends on model discipline running the
   snippets verbatim. Contained by fixed warning strings + the row-count guard (rows must equal
   dir count). A `bin/` script is the documented v2 if output wobbles.
3. **(Accepted)** `git log --grep {slug}` can match unrelated commits — already phrased as
   "evidence suggests", never auto-reclassifies. Cleanup does the authoritative check.

No Revise-level findings.

## Devil's Advocate

**If this fails, it will be because...** a model improvises the scan and silently drops a plan
row, or a legacy frontmatter shape breaks a grep. Mitigated: the file mandates the row-count
guard (dirs in == rows out) and the acceptance run confirmed 9/9 with the real inconsistent
frontmatter.

**The worst outcome would be...** low — read-only command; worst case is a misleading table, and
the "evidence suggests" phrasing bounds even that.

## Verdict

- [x] **Approve with suggestions** — the one suggestion (finding 1) was applied. No blocking
  concerns; safe to merge.
