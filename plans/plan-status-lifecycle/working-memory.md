# Working Memory — plan-status-lifecycle

Cross-task knowledge. Every developer reads this before starting and updates it after completing.

## Discovered Patterns
- Lifecycle vocabulary (single source of truth in commands/plan.md): draft → approved → in-progress → shipped; terminal archived, superseded (requires superseded_by: {slug}). Legacy `planned` == `draft`.
- Transition ownership: /plan writes draft; /approve sets approved; /ship Phase 0 sets in-progress and Phase 5 finalize sets shipped; /build standalone sets in-progress; archived/superseded are set by /projects cleanup (future).

## Active Gotchas
- [sync] bin/build-config sync reads the BODY from the EXISTING ~/.claude/commands/ target file, not repo source. To propagate body edits you MUST delete the target first (forces copy2 of repo source), then run sync (re-adds model: line). Verified in bin/build-config lines ~346-354.
- [wrap ordering] /wrap runs at ship Phase 5.4, BEFORE the 5.5 finalize `shipped` stamp. So `in-progress` is the CORRECT wrap-time value — the wrap check must NOT warn on it. Warn only on draft/approved or prd.json mismatch.

## Shared Utilities Created
*(none — doc-only change)*

## Context Corrections
*(none yet)*
