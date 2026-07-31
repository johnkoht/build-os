# Build OS — Project Memory Index

Project-local memory for the build-os meta-system. Cross-project preferences live at `~/.claude/build/memory/collaboration.md`.

## Entries

- [2026-07-31] [plan-status-lifecycle](entries/2026-07-31_plan-status-lifecycle-learnings.md) — plan.md `status` is now pipeline-maintained (draft→approved→in-progress→shipped + terminal archived/superseded); vocabulary defined once in plan.md, each command stamps its own transition; ship Phase 5.5 finalize stamps `shipped`+reconciles prd.json on the branch pre-merge (worktree-guard prd.json drift fix, self-applied); gotchas → commands/LEARNINGS.md
- [2026-07-26] [worktree-guard](entries/2026-07-26_worktree-guard-learnings.md) — 3rd PreToolUse guardrail (matcher Bash): hard-denies git branch create/switch in shared main checkout so one agent's `checkout -b` can't yank other panes. git-native branch-vs-pathspec ladder; escape hatch parsed from command string (inline env never reaches hooks); self-gate special-cases build-os; fail-open is P0 for any Bash-matcher hook
- [2026-07-21] [context-diet](entries/2026-07-21_context-diet-learnings.md) — shrink session-start auto-load: /cleanup skill + A1 principle dedupe + index-hygiene rule + A3 AGENTS.md→internals.md split + A4 stanza normalize. Key call: A2 became consistency-not-savings (collaboration.md stays boot-loaded; build-standards.md was already on-demand)
- [2026-07-12] [protocol-guardrails](entries/2026-07-12_protocol-guardrails-learnings.md) — harness-enforced guardrails so agents can't skip /ship: PreToolUse edit-guard + plan-mode redirect hooks, /plan + /approve skills, /ship lite, native EnterWorktree; prose-fixes-fail → hooks; materialized-commands dark-code gotcha
- [2026-07-08] [skill-model-config](entries/2026-07-08_skill-model-config-learnings.md) — layered per-skill model config: bin/build-config CLI, ~/.claude/build/ + .build/ YAML layering, symlink break-out on first global sync
- [2026-07-08] [profile-auto-load-followups](entries/2026-07-08_profile-auto-load-followups-learnings.md) — close eng-lead follow-ups: /build auto_load wiring, agent role active framing, hotfix precision
- [2026-06-17] [profile-auto-load](entries/2026-06-17_profile-auto-load-learnings.md) — close expertise lifecycle gaps: main-agent auto_load + /hotfix routing + skill defer-to-AGENTS.md pattern
