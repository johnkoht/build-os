You are the Build OS developer for task-2: Extract neutral workflow and context with Claude bindings.

ALL source commands/writes must explicitly use workdir `/Users/johnkoht/.codex/worktrees/23c8/build-os`. Never touch main `/Users/johnkoht/code/build-os`, real global installations/settings or model configs. Stay on feature/multi-harness-build-os. No subagents/parallel codebase workers. Full /ship authorizes this implementation. Task 2 only.

PRD goal: one shared workflow and thin Claude/Codex/Pi adapters with truthful runtime evidence.

Description: Keep commands/ as canonical workflows and build/ as shared roles/standards. Move executable runtime details into adapters with explicit source references. Preserve lifecycle, gates, four-layer context, quality gates, memory, working memory, decision ledger, and sequential delegation.

Acceptance criteria (verbatim):
- All existing workflows retain their semantics and argument handling; canonical bodies no longer assume Claude paths/tool names except explicit compatibility documentation.
- Claude binding supplies native dispatch/worktree/invocation behavior without maintaining a forked workflow body; shared context stays concise and detailed roles load on demand.
- Root AGENTS bootstrap and Claude bridge preserve project instructions; developer/reviewer context includes standards, role and applicable project expertise.
- Runtime command collision and shared skill discovery strategy is explicit, and unavailable capabilities halt dependent steps rather than fake approval/review.
- Touched stale dev/work/plans and worktree-recommended instructions are reconciled; source lint plus fixture generation verifies bodies/reference wiring rather than just file presence.

Mandatory read list (relative to worktree):
1. build/AGENTS.md, build/standards/build-standards.md, build/agents/developer.md and ~/.claude/build/memory/collaboration.md (Layers 1–3). Layer 4: verify .build/expertise; none currently exists.
2. plans/multi-harness-build-os/{working-memory.md,plan.md,prd.md,pre-mortem.md,task-1-evidence.md,task-1-review.md}.
3. adapters/{README.md,workflow-inventory.md,runtime-evidence.md}, all adapter capabilities.json. These are established contract: Task 1 complete in 50f2030 + f220ac0. Keep all native capabilities unverified until runtime tests later.
4. Every commands/*.md and commands/LEARNINGS.md; every build/agents/*.md; build/internals.md; build/standards/build-standards.md; root CLAUDE.md; templates/project-claude.md.
5. bin/build-config and bin/LEARNINGS.md for existing frontmatter parser/serializer; bin/build-boundary and tests/test_boundary.py for new merge semantics; tests/test_adapter_contract.py for source contract tests; build/hooks/LEARNINGS.md for existing .build allowlist/fail-open policy.

Recon: Task 1 established contract but all canonical runtime coupling remains. rg confirms Claude paths, native worktree/Agent tool names, model aliases, stale dev/work/plans + dev/executions and recommended-worktree language in canonical workflows/context. No existing neutral extraction meets Task 2. Extend established files; no forked workflow copies.

Pre-mortem R4: explicit harness/surface binding and namespaced shared discovery; preserve original arguments; native model selection must not imply runtime execution. R5: independent reviewer and workspace identity are execution requirements, never self-review substitutes; preserve hotfix-only documented last-resort fallback scope. R7: audit all 14 workflows against inventory, use existing parser/serializer utilities for fixture generation where appropriate, no SDK/controller or gratuitous new executable abstraction. R8: carry all four applicable context layers, working memory, decision ledger, quality gates, user approval/merge gate, sequential roles, two-failure stop; update all touched stale statements. R2: no live sync/install; scratch HOME/config for all tests.

Architecture scope: keep commands/ as ONLY canonical workflow bodies. Move native instructions/metadata (Agent/Explore, Claude model aliases, Enter/ExitWorktree, disable-model-invocation) into adapters/claude binding with explicit call/reference wiring. A few clear shared operation names + resolved core path convention are enough; no generic execution runtime. Neutral path resolver/config and installation mechanics are Tasks 3–4; avoid implementing those now. Preserve legacy cleanup claude selector as documented compatibility alias as AGENTS shared bootstrap is added. Root AGENTS should retain existing repository instructions, CLAUDE thin bridge. Do not overwrite external custom project files. Relevant template/scaffold migration implementation belongs Task 4, but reconcile direct shared references touched now.

Task 1 learned: boundary records identify finalization before evidence commit; outstanding evidence stays merge-pending, source drift incomplete, actual merge consent still separate. Keep production ship call sites and these semantics intact. Installer Task 4 must package bin/build-boundary. .build metadata remains existing hook allowlist, no broadened source exception. Native hook coverage remains unverified outside measured surfaces.

Docs are claims: verify against code. If real AC contradiction or superseding ruling exists, stop with concrete evidence; do not rewrite ACs. Routine implementation choices are authorized. Add first-use patterns to nearest LEARNINGS and working memory.

Quality gates: source lint and meaningful fixture generation using existing production parsing/serialization to verify canonical bodies, adapter-reference wiring, argument retention, context/gate semantics and no leftover runtime coupling (apart from explicit compatibility documentation). Run new + existing unittest suite, scratch build-config self-test and relevant hook regressions. Existing scratch PyYAML venv from task1-evidence may be reused; never mutate global env. Python compile/shell syntax as relevant, git diff --check. Current baseline: 24 unittest tests, 92 hook assertions, two frontmatter fixtures. Record actual counts.

After implementation: run gates, update working memory and first-use/regression LEARNINGS, commit only task implementation files conventionally. Do NOT mark PRD complete; orchestrator does that after independent review. Return Completed, Files Changed, Documentation Updated, Quality Checks, Commit, Model and Signals. Do not proceed to task-3.
