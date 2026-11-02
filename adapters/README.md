# Adapter contract

`commands/` owns workflow bodies; `build/` owns roles, standards and context policy. Adapters bind those instructions to native entrypoints and operations. They do not duplicate workflows or implement a general orchestration runtime. This contract was audited against source commit `98d4622275cbb30b299a74824fd993885c94844d` on 2026-11-01. See [workflow inventory](workflow-inventory.md) for every existing workflow and [runtime evidence](runtime-evidence.md) for documented interfaces and unverified limits.

## Operations and preflight

| Operation | Input and required result | Failure behavior |
| --- | --- | --- |
| Discover/invoke | Workflow name, original arguments, explicitly selected harness and surface; load canonical workflow plus binding | Name collisions or duplicate discovery are reported; never silently select another workflow |
| Load context | Resolved core, project root, role, target files; load core AGENTS, standards, role (including project-local persona), applicable expertise plus working memory and quality gates | Missing required layer blocks code work; no expertise profiles is legitimate |
| Dispatch role | Task ID, role, prompt/context, absolute workspace, selected model or omitted override | Independent session identity, task/workspace association, completion/failure/cancel and report; absent or wrong report is incomplete, never self-review |
| Resolve model | Explicit harness, skill/bucket or role, project/global config | Separate chains; role error warns and inherits, never becomes a missing-review exception; report configured versus observed identity separately |
| Enter/exit workspace | Intended committed HEAD, branch, absolute isolated path | Verify base and actual cwd for tools AND workers; preserve unrelated main work; cleanup only after merge confirmation |
| Confirm intent | User-originated approval/merge decision tied to current plan/diff | Agent text or permissive tool settings are not user approval; unavailable native controls require explicit user handoff |
| Evaluate policy | Native event decoded by adapter; shared decision where reused | Report scope and ambiguity semantics; no promise of a sandbox or arbitrary shell-write interception |

These are instruction-level operations, not a new RPC/API. Add an executable only when a concrete caller needs one. `bin/build-boundary` is called by `/ship` for the finalization/merge boundary. Installation and model resolution continue through the existing utilities as those tasks land.

A namespaced `build-os-<workflow>` skill in shared `.agents/skills` must remain harness neutral. Codex and Pi can both discover it. Never install two competing copies for one name or embed Codex-only tool instructions there. Select `claude`, `codex`, or `pi` explicitly through the entrypoint/adapter context, preserve all invocation arguments, then load that adapter. An unspecified legacy `build-config` selector means Claude, not guessed model vocabulary. Diagnostics must report active surface, duplicates and shadowing; preserve custom instructions and `AGENTS.override.md`.

The capability manifests use `schemaVersion: 1`, a harness ID, and separate named surfaces. Each capability has a `state` (`verified`, `procedural`, `experimental`, `unavailable`) and nonempty `evidence`. `verified` requires a bounded executed scenario, recorded runtime version and result; documentation alone is insufficient. `procedural` means explicit guidance/manual handoff, not native enforcement. `experimental` means a documented candidate not yet runtime-proven. `unavailable` means no current usable binding on that surface. Do not copy a CLI result to an App or noninteractive surface. Tests validate manifest structure; later diagnostics consume the same records.

Required preconditions: planning needs discovery and readable core/project context. Approval additionally needs actual user intent. Code execution needs verified workspace identity and independent role execution (or an explicitly completed separate-session handoff), plus quality gates. Merge needs completed independent review, wrap, and explicit user consent. Configurable model override and native interception are optional: inherit or procedural guardrails may be used with truthful limits, while missing isolation or reviewer capability blocks dependent work. A manifest is evidence inventory, never automatic permission to execute.

## Preserved semantics and policy

Planning writes a draft and stops. Approval is a separate user action. Full ship runs pre-mortem, review, PRD, isolation, per-task developer/reviewer loop, holistic review, wrap, finalization and merge gate. Lite only skips pre-mortem and cross-model plan review. Standalone build starts at an approved PRD in isolation and does not stamp shipped. Keep sequential delegation, working memory, decision ledger capture/drain, memory index hygiene, and existing project quality gates. The documented hotfix last-resort self-review exception remains confined to hotfix and explicitly weaker; it cannot satisfy build/ship independent review.

The current Claude isolation hook permits `plans/`, `memory/`, `.build/` and any file named `LEARNINGS.md` in the main checkout. This resolves the omission of `.build/` in broad prose: retain metadata maintenance as an exception, not arbitrary source editing. The edit hook is gated by `.build/`; the branch hook also recognizes Build OS's own hook file. Directory matching, not Markdown extensions, is deliberate. Parse ambiguity/missing dependencies fail open. EnterPlanMode event interception remains unverified. Shell writes outside covered tool events are not guaranteed to be intercepted. Explicit workflow source-isolation requirements still apply regardless of hook coverage. Cleanup's approved context-document edits and projects cleanup's plan edits keep their existing scoped exceptions.

## Finalization and merge resume

`shipped` on a feature branch means finalized for merge. Only actual inclusion on the explicit mainline proves mainline completion. The lifecycle vocabulary and pre-merge stamp ordering do not change.

After the finalization commit, `/ship` calls `build-boundary capture` with the original worktree base, explicit local mainline ref and originating harness. Save successful JSON as `plans/<slug>/merge-boundary.json`, append the same evidence to build-log, then commit both. The record contains schema version, plan path, absolute workspace, branch, base commit, finalized commit, mainline ref and harness. The finalized commit predates this record commit to avoid a self-referential commit hash. Do not fabricate metadata for legacy terminal plans; reconstruct and review actual evidence first.

`build-boundary inspect --plan plans/<slug>` is read-only and independent of the current harness. Exit 0 reports a classified state; exit 2 reports `incomplete` with an actionable next step. It validates the saved final commit's shipped plan and all-complete PRD, base ancestry and mainline inclusion. Pending cases additionally validate the isolated workspace, repository, branch and current task artifacts. Missing/malformed evidence blocks resume. `not-finalized` delegates to the ordinary preflight and grants no approval. Archived/superseded states remain terminal.

- `merge-pending`: retain branch/workspace/status, skip completed build and finalization phases, re-run wrap and gitboss freshness/diff/conflict checks, then obtain explicit user merge consent. Decline or failure leaves this state intact; never clean the workspace or reset shipped to approved.
- `merged`: finalized commit is an ancestor of the recorded mainline ref; stop as terminal even if the old worktree has been removed. Never rebuild.
- `incomplete`: stop and resolve missing evidence or workspace; do not infer inclusion from plan presence, commit prose, or a shipped stamp.

The checker reads local Git history and does not fetch, merge or authorize anything. Gitboss must refresh/verify the intended mainline before treating the result as current. Squash/cherry-pick/rebased inclusion is conservatively incomplete/pending until reviewed and recorded evidence is reconciled; matching content alone cannot establish ancestry. Do not silently replace the saved final commit. Actual merge consent belongs to the resumed session, never the JSON record.
