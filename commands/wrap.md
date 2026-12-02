---
name: wrap
description: Pre-merge verification checklist. Quality gates, working tree, memory entry, LEARNINGS.md.
bucket: mechanical
---

# Wrap

**Runtime:** Resolve `BUILD_OS_HOME` to an absolute path (default `$HOME/.local/share/build-os`), then load `$BUILD_OS_HOME/build/runtime.md` and the explicitly selected adapter before this workflow; preserve the original invocation arguments.

Pre-merge verification. Run before merging or as the final step in /ship Phase 5.4.

---

## Checklist

| Check | Command | Pass |
|-------|---------|------|
| Working tree | `git status --porcelain` | empty |
| Quality gates | from project `QUALITY_GATES` | all pass |
| Memory entry | `ls memory/entries/` | entry for this work exists |
| MEMORY.md indexed | check memory/MEMORY.md | entry listed |
| LEARNINGS.md | check working-memory.md signals | regressions/first-use documented |
| Expertise profiles | scope-filtered drift + stale check | up to date, N/A, or ⚠️ |
| Decision ledger | plans/{slug}/working-memory.md `## Decision Ledger` | no `open` entries, N/A, or ⚠️ |
| PRD complete | check `plans/{slug}/prd.json` | all tasks `"complete"` |
| Plan status sync | plan.md `status` vs. lifecycle stage; prd.json vs. build completion | `in-progress` (correct at wrap time — see note); ⚠️ on `draft`/`approved` or prd.json mismatch |
| Commit hygiene | `git log origin/main..HEAD --oneline` | no "wip"/"temp" commits |
| Branch sync | `git fetch && git merge-base --is-ancestor origin/main HEAD` | up to date |
| Scratch clean-up | the current Claude session scratchpad's direct children still present (`du -sh`) | done, N/A (harness has no scratchpad), or ⚠️ with the list |

---

> **Plan status sync — ordering caveat (read before wiring a warning).** `/wrap` runs at `/ship` Phase 5.4, BEFORE the 5.5 finalize `shipped` stamp. So `in-progress` is the CORRECT wrap-time value and must NOT warn. Warn (⚠️, never ✗) only when: plan.md status is still `draft`/`approved` (the `in-progress` start stamp never fired), or prd.json `userStories[].status` don't match the build's actual completion state. `shipped` at wrap time would be unusual (finalize hasn't run yet) — note it but don't block.

---

### Expertise profile check

For each `.build/expertise/*/PROFILE.md`:

1. **Scope match.** Read the profile's `scope` frontmatter (list of git-pathspec globs). Compute the branch diff: `git diff --name-only origin/main...HEAD`. If no changed path matches any scope glob → **N/A**, skip the rest.
2. **Drift check** (only if scope matched). Compare the diff against the profile's Architecture Map, Required Reading, and Anti-Patterns sections. Emit ⚠️ if any of:
   - A new file appeared in the scope that isn't listed in Architecture Map
   - An invariant changed (auth flow, ordering rule, lifecycle state machine)
   - A new anti-pattern was discovered (the user should add a row)
   - A required-reading file was renamed or moved
3. **Staleness check.** If `last_validated` is missing OR older than 90 days OR there have been >50 commits in the scope since `last_validated` → ⚠️ "validate-and-refresh the profile."
4. **Missing frontmatter.** If the PROFILE.md lacks `scope`/`last_validated` frontmatter at all → ⚠️ "add frontmatter (one-time migration)." Suggest running `/build-os-retrofit` in migration mode.

After updating any profile in response to a ⚠️, bump its `last_validated:` to today's date.

If a touched domain has no PROFILE.md → ⚠️ "consider `/build-os-retrofit` to bootstrap."

Severity is always ⚠️ (warning, builder's call) — never ✗. False positives need to be cheap to dismiss.

### Scratch clean-up check

Look at the direct children of this session's scratchpad (the Claude harness gives it in the system prompt; `ls` it with `du -sh`). Only that directory is checked.

- Harness has no scratchpad → **N/A**.
- No children left, or each one is named as evidence in your report → done (✅).
- Otherwise → ⚠️ listing each leftover dir with its size: remove with `scratch-done <dir>`.

Severity is always ⚠️ (warning) — never ✗, so `/ship` 5.4 notes it and proceeds.

### Decision ledger check

Read `plans/{slug}/working-memory.md` → `## Decision Ledger` (entry format defined in the plan-to-prd working-memory template).

- working-memory.md absent, section absent, or section empty → **N/A**. Legacy plans predate the ledger and must not warn.
- Any entry with `status: open` → ⚠️ listing each open ruling and its affected docs: fold them back before merge — update EVERY statement of the old rule in the affected PROFILE.md/LEARNINGS.md, not just one.

Severity is always ⚠️ (warning, builder's call) — never ✗. False positives need to be cheap to dismiss.

---

## Output

```markdown
## Wrap: feature/{slug}

| Check | Status | Notes |
|-------|--------|-------|
| Working tree | ✅/✗ | |
| Typecheck | ✅/✗ | |
| Tests | ✅ (N)/✗ | |
| Memory entry | ✅/⚠️ | path |
| MEMORY.md | ✅/⚠️ | |
| LEARNINGS.md | ✅/⚠️ | files updated |
| Expertise profiles | ✅/⚠️/N/A | domains touched + drift/staleness findings |
| Decision ledger | ✅/⚠️/N/A | open rulings + affected docs |
| PRD complete | ✅/⚠️/N/A | |
| Plan status sync | ✅/⚠️ | `in-progress` = ✅; draft/approved or prd.json mismatch = ⚠️ |
| Commit hygiene | ✅/⚠️ | |
| Branch sync | ✅/⚠️ | |
| Scratch clean-up | ✅/⚠️/N/A | leftover scratch dirs with sizes; remove with `scratch-done` |

**Status**: ✅ Ready / ⚠️ Warnings / ✗ Fix required
```

- All ✅ → proceed to Gitboss merge gate
- ⚠️ → your call — review and decide if acceptable
- ✗ → fix before merging
