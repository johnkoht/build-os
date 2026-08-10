# 2026-08-10 — decision-ledger

Shipped the decision-ledger + write-back mechanism: builder rulings that supersede documented rules get captured (working-memory `## Decision Ledger`), drained by `/build`, gated by `/wrap` (⚠️/N/A row), same-turn write-back via AGENTS.md `decision_writeback`, read-time skepticism via `docs_are_claims`, subagent pushback in `/build`'s prompt template, and a `/hotfix` Phase 4 supersession check. Motivated by a kohbo-dashboard incident: three wrong ACs quoted from a partially-superseded 679-line PROFILE.

## Metrics

- 5/5 tasks complete, 100% first-attempt approval (attemptCount 1 across the board), 0 reviewer iterations.
- 5 developer + 5 reviewer + 1 holistic-review dispatches, all sonnet (per `build-config role`); sequential.
- Docs-only: 5 instruction files, ~25 inserted lines, 0 deletions.

## Pre-mortem effectiveness

- 7 risks identified, 0 materialized. Highest-value calls: excluding the sync task from prd.json (post-merge-only — would have failed the all-tasks-complete gate or installed stale bodies), and format-defined-once (reviewers verified via `grep "none-yet"` that the ledger format never leaked past plan-to-prd.md).
- Literal insertion text in every prompt (Risk 5 mitigation) is why first-attempt approval was 100% — for instruction-file edits, drafting exact text at orchestration time beats describing intent.

## What worked / didn't

- (+) Dogfooding: the build recorded its own placement ruling (`docs_are_claims` → `[Expertise]`) in its own ledger and drained it — the wrap gate passed on itself.
- (+) Per-task reviewers caught real signal beyond ACs: the `ensure_ascii` prd.json pitfall (task 1 developer self-caught, propagated via working-memory), commitSha process drift, completedTasks metadata lag.
- (−) Reviewer-report encoding false alarm: agent reports HTML-escape angle brackets (`&lt;`), which mimicked a real content bug; had to verify the file directly. Trust files, not report rendering.

## Recommendations

- **Continue**: literal-text prompts for doc edits; embedding known gotchas in every subsequent task prompt via working-memory.
- **Start**: record per-task `commitSha` in prd.json at completion (build.md asks for it; only 2 of 6 past PRDs have it).

## Follow-ups

- Accepted gap (plan Risks): rulings outside a build have no ledger backstop — only same-turn write-back. If it bites, add a `memory/entries/` fallback ledger.
- Post-merge step pending at ship close: delete + `bin/build-config sync` + diff-verify for the four edited commands.
