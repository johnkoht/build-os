# Workflow and coupling inventory

Audit baseline: `98d4622275cbb30b299a74824fd993885c94844d`. No existing adapters, neutral installation, capability manifests or boundary checker were present. Existing `bin/build-config`, `bin/new-project`, installer and hooks are foundations to extend. This inventory assigns ownership; Tasks 2–7 perform extraction and runtime binding.

| Canonical command | Shared behavior and arguments to retain | Adapter-owned assumptions found in source |
| --- | --- | --- |
| `approve` | User-only draft approval, next-step menu, no execution | Claude `disable-model-invocation`; other adapters must establish explicit user intent |
| `plan` | Explore, draft/iterate, lifecycle, stop before approval | Personal memory path; native plan-mode avoidance |
| `ship` | Slug/resume/lite; gates, lifecycle, artifact commit, merge consent | Claude worktree tools, baseRef settings, Agent role/model dispatch; shared boundary checker |
| `build` | PRD dependency loop, sanity/review, two-failure pause, ledger, holistic memory | Global context paths, role dispatch/model parameters; isolation is mandatory despite stale recommended wording |
| `hotfix` | Diagnose, pre-mortem, tests, mandatory review; scoped last-resort fallback | Context paths, independent native reviewer; fallback must remain explicitly non-equivalent |
| `review` | Plan/PRD review tracks, checklist, critical gate, report | Model execution selection; stale dev/work/plans destination belongs to shared path correction |
| `pre-mortem` | Risk categories and mitigations, target profiles, critical gate | Core path lookup; stale dev/work/plans destination belongs to shared path correction |
| `plan-to-prd` | Approved plan to matching Markdown/JSON, working memory | Resolved expertise pointer; no implicit execution |
| `post-mortem` | Results, memory entry/index, learning routing | No native transport; shared canonical body |
| `wrap` | Quality gates, status consistency, ledger, profile drift, main-work preservation | Workspace and executable discovery; final shipped stamp stays after wrap |
| `projects` | Default/all status table; cleanup scan/verify/propose/apply/archive | Claude Explore/haiku dispatch at actual calls; no frontmatter-only cost claim; preserve interactive parent |
| `cleanup` | Default/memory/claude/learnings/profiles, approval and content relocation | Bootstrap/core paths; legacy claude selector remains compatible as shared guidance migration lands |
| `build-os-retrofit` | Audit/gap report/proposed bootstrap/profile changes; preserve custom content | CLAUDE bootstrap, .claude/worktrees ignore, settings hook checks and native smoke |
| `new-project` | Project name/language/path, scaffold and personas | CLI source discovery, CLAUDE template and launch instruction |

## Assumption families and owners

| Source locations / assumptions | Owner and migration obligation |
| --- | --- |
| `commands/*.md`, `build/AGENTS.md`, roles, standards, internals, templates: `~/.claude/build` pointers | Shared core resolver (`BUILD_OS_HOME`); personal config/preferences outside snapshot; Claude legacy compatibility alias |
| `bin/build-config`: global config/commands paths, model aliases and frontmatter | Shared parser/precedence/generation plus explicit harness model vocabulary; Claude owns opus/sonnet/haiku/fable and legacy no-selector behavior |
| `install.sh`: live source symlinks, settings merge, executable links | Shared staged immutable snapshot/ownership transaction; native target generation/settings owned by each adapter |
| `bin/new-project`, `templates/project-claude.md`, retrofit and cleanup | Shared non-clobbering AGENTS project bootstrap; Claude thin bridge; existing quality gates/memory preserved |
| Agent/Explore tools, role frontmatter tool lists, inline versus fork model effects | Claude binding; Codex independent subagents and native model precedence; Pi minimal separate-session bridge |
| `EnterWorktree`, `ExitWorktree`, `.claude/worktrees`, `worktree.baseRef: head` | Claude native workspace binding; Codex/Pi bind explicit isolated workspace/base/cwd; no permission to skip /ship |
| `EnterPlanMode`, `PreToolUse`, `tool_input`, stdout permissionDecision JSON | Claude event transport; shared policy meaning only where reused; Codex/Pi coverage declared per surface |
| `disable-model-invocation`, slash name collisions, original invocation args | Native entrypoint adapters; shared user approval semantics; namespace portable skills and resolve adapter explicitly |
| `projects` Explore/haiku workers and historical parallel read-only instructions | Claude mechanical selection mapping; shared current sequential collaboration preference takes precedence; never map Claude aliases by guessing |
| `build/agents/gitboss.md` git checkout/pull/merge/push, terminal `ship` preflight | Shared merge consent/freshness and boundary evidence; adapter/main-workspace handoff must preserve unrelated dirty files |
| `.build/*` hook allowlist versus abbreviated prose; hook self-gates | Shared policy contract in README; preserve actual shipped hook behavior, report procedural versus intercepted coverage |
| Stale `dev/work/plans`, `dev/executions`, optional worktree language, stale sync-body advice | Shared documentation corrections in extraction/config/generation tasks; shipped implementation decides actual behavior |

No workflow source is copied into an adapter. Memory is local artifacts, not transcript migration. There is no fleet, service, central memory backend or message bus in this contract.
