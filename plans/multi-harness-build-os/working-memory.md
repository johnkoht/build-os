# Working Memory — multi-harness-build-os

## Discovered Patterns

- Existing build-config role chain is distinct from skill defaults; preserve it.
- Installed command bodies can be stale; canonical source plus provenance must drive sync.

## Active Gotchas

- Do not modify real global installations or stage unrelated main-checkout changes.
- Original main HEAD: 9bb1d00. Initial unrelated dirty-file hashes: /var/folders/rx/wg0xtbrj3rd446j2_zcr37km0000gn/T/build-os-ship-baseline-c1zk__je/unrelated-files.json.
- No .build expertise profiles exist. Read component LEARNINGS and shipped code instead.
- Legacy sonnet role preference is not a supported model override in this runtime; inherit rather than invent a mapping. User explicitly requested GPT-6.1 Sol for independent review.
- A native managed worktree is available; its returned path must be used in every implementation tool call.

## Shared Utilities Created

None yet.

## Context Corrections

- Plans live under plans/, not stale dev/work/plans references.
- Full /ship already authorizes noncritical pre-mortem/PRD/build steps. Preserve actual critical-risk, structural-blocker, task-failure and final merge gates.

## Decision Ledger

No open builder rulings. Review refinements were folded into plan/PRD before execution.
