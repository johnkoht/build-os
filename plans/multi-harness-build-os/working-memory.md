# Working Memory — multi-harness-build-os

## Discovered Patterns

- [Task 1] Contract/inventory: adapters/README.md and workflow-inventory.md own operation boundaries and all 14 workflows; runtime manifests separate six capabilities per surface, with no native shipping verification yet.
- [Task 1] Merge boundary: ship finalization precedes merge consent; read-only bin/build-boundary captures/inspects saved evidence, preserving pending state and checking actual mainline ancestry.

- Existing build-config role chain is distinct from skill defaults; preserve it.
- Installed command bodies can be stale; canonical source plus provenance must drive sync.

## Active Gotchas

- [Task 1] Codex native custom-agent model can supersede spawn model; Task 6 must test actual conflict. Pi current official package namespace is @earendil-works/pi-coding-agent; verify/pin installed version in Task 7.
- [Task 1 review iteration] Finalization ancestry alone is insufficient: reconcile surviving branch/workspace drift. Only this plan's boundary/log files count as evidence; outstanding evidence stays pending, source corrections are incomplete until reviewed. Inspect staged and unstaged changes separately to avoid cancellation.
- [Task 1] Boundary metadata SHA is the finalization commit before the separate record/log commit. Mainline ancestry is local evidence; gitboss refreshes it. Never manufacture a missing legacy baseline or infer squash equivalence.

- Do not modify real global installations or stage unrelated main-checkout changes.
- Original main HEAD: 9bb1d00. Initial unrelated dirty-file hashes: /var/folders/rx/wg0xtbrj3rd446j2_zcr37km0000gn/T/build-os-ship-baseline-c1zk__je/unrelated-files.json.
- No .build expertise profiles exist. Read component LEARNINGS and shipped code instead.
- Legacy sonnet role preference is not a supported model override in this runtime; inherit rather than invent a mapping. User explicitly requested GPT-6.1 Sol for independent review.
- A native managed worktree is available; its returned path must be used in every implementation tool call.

## Shared Utilities Created

- [Task 1] bin/build-boundary: stdlib-only capture/inspect CLI, production caller commands/ship.md. Installer Task 4 must include this bin helper in snapshots. No YAML dependency for lifecycle safety.

## Context Corrections

- Plans live under plans/, not stale dev/work/plans references.
- Full /ship already authorizes noncritical pre-mortem/PRD/build steps. Preserve actual critical-risk, structural-blocker, task-failure and final merge gates.

## Decision Ledger

No open builder rulings. Review refinements were folded into plan/PRD before execution.
