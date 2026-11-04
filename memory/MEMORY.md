# Build OS — Project Memory Index

Project-local memory for the build-os meta-system. Cross-project preferences live at `$BUILD_OS_CONFIG_HOME/collaboration.md`; legacy Claude retains its compatibility preference path until migration.

## Entries

- [2026-11-04] [multi-harness-build-verification](entries/2026-11-04_multi-harness-build-verification.md) — 8/8 accepted; final review/wrap passed; finalized branch awaits merge consent, PII activation held

- [2026-11-03] [pi-native-acceptance](entries/2026-11-03_pi-native-acceptance.md) — isolated production roles/policy and corrected TUI approval accepted; later native handoff recorded in November4 verification

- [2026-11-03] [pi-adapter-source](entries/2026-11-03_pi-adapter-source.md) — historical Pi source checkpoint; native gap superseded by pi-native-acceptance; incident unknown state retained

- [2026-11-02] [claude-native-smoke](entries/2026-11-02_claude-native-smoke.md) — fourteen bounded print scenarios independently accepted for Task5; TUI/full shipping remain unverified

- [2026-11-01] [multi-harness-build-os](entries/2026-11-01_multi-harness-build-os-learnings.md) — 8/8 accepted; native continuity/context correction verified; see November4 finalization/merge checkpoint

- [2026-11-01] [claude-binding-partial](entries/2026-11-01_claude-binding-partial.md) — historical hook correction/usage-limit checkpoint; superseded by November2 native print acceptance

- [2026-08-10] [decision-ledger](entries/2026-08-10_decision-ledger-learnings.md) — supersession-proofing docs: Decision Ledger in working-memory (capture in /build, drain before done, ⚠️ gate in /wrap), `decision_writeback` + `docs_are_claims` AGENTS.md principles, subagent "this AC is wrong" pushback, /hotfix supersession check. Key: literal insertion text in prompts → 100% first-attempt; ledger format defined ONCE (plan-to-prd template); sync is post-merge-only
- [2026-08-09] [model-config-extension](entries/2026-08-09_model-config-extension-learnings.md) — dispatch-time role model config: `roles:` in config.yaml + `build-config role <name>` (never-blocks: any failure → inherit/warn/exit 0, skills omit the Agent model param), dispatch rule + `Model:` report line in build/ship/hotfix + all personas, fable in allowlist; fork cut (no consumer). Headline: opus plan-review caught the plan targeting a dead code path — review against the code, not the mental model; never-blocks contracts need input-*shape* matrices in ACs
- [2026-07-31] [projects-cleanup](entries/2026-07-31_projects-cleanup-learnings.md) — `/projects cleanup` grooming mode (write-capable counterpart to the read-only table): scan→classify, parallel read-only verifier subagents + one cross-plan supersession agent, then one propose-then-apply change set (status back-fills, supersede links, fast-follow extraction, archive `git mv`); zero information loss; runs direct on main (`plans/` allowlist, no branch). Key: verifiers must be told plan-artifact commits / plan-file existence / bare slug-grep are NOT ship evidence; `archive-candidate` is a Stage-2 outcome not a Stage-1 bucket
- [2026-07-31] [projects-command](entries/2026-07-31_projects-command-learnings.md) — read-only `/projects` slash command: grouped, drift-aware status table of all `plans/` dirs; deterministic shell signals (frontmatter grep + prd.json python3 counts + build-log marker + git --grep); trust-but-verify (frontmatter groups, evidence flags `⚠️`, never auto-reclassify); `/projects all` expands archive, `/projects cleanup` stubbed; zsh gotchas (glob nomatch, read-only `status` var) → commands/LEARNINGS.md
- [2026-07-31] [plan-status-lifecycle](entries/2026-07-31_plan-status-lifecycle-learnings.md) — plan.md `status` is now pipeline-maintained (draft→approved→in-progress→shipped + terminal archived/superseded); vocabulary defined once in plan.md, each command stamps its own transition; ship Phase 5.5 finalize stamps `shipped`+reconciles prd.json on the branch pre-merge (worktree-guard prd.json drift fix, self-applied); gotchas → commands/LEARNINGS.md
- [2026-07-26] [worktree-guard](entries/2026-07-26_worktree-guard-learnings.md) — 3rd PreToolUse guardrail (matcher Bash): hard-denies git branch create/switch in shared main checkout so one agent's `checkout -b` can't yank other panes. git-native branch-vs-pathspec ladder; escape hatch parsed from command string (inline env never reaches hooks); self-gate special-cases build-os; fail-open is P0 for any Bash-matcher hook
- [2026-07-21] [context-diet](entries/2026-07-21_context-diet-learnings.md) — shrink session-start auto-load: /cleanup skill + A1 principle dedupe + index-hygiene rule + A3 AGENTS.md→internals.md split + A4 stanza normalize. Key call: A2 became consistency-not-savings (collaboration.md stays boot-loaded; build-standards.md was already on-demand)
- [2026-07-12] [protocol-guardrails](entries/2026-07-12_protocol-guardrails-learnings.md) — harness-enforced guardrails so agents can't skip /ship: PreToolUse edit-guard + plan-mode redirect hooks, /plan + /approve skills, /ship lite, native EnterWorktree; prose-fixes-fail → hooks; materialized-commands dark-code gotcha
- [2026-07-08] [skill-model-config](entries/2026-07-08_skill-model-config-learnings.md) — layered per-skill model config: bin/build-config CLI, ~/.claude/build/ + .build/ YAML layering, symlink break-out on first global sync
- [2026-07-08] [profile-auto-load-followups](entries/2026-07-08_profile-auto-load-followups-learnings.md) — close eng-lead follow-ups: /build auto_load wiring, agent role active framing, hotfix precision
- [2026-06-17] [profile-auto-load](entries/2026-06-17_profile-auto-load-learnings.md) — close expertise lifecycle gaps: main-agent auto_load + /hotfix routing + skill defer-to-AGENTS.md pattern
