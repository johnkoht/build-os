# build-os

A personal build operating system with one workflow source (`commands/`), shared roles/context (`build/`), and thin Claude Code, Codex and experimental Pi adapters. Plans, PRDs, memory and merge evidence stay in the project across saved-boundary handoffs.

Non-trivial work follows `/plan` → user `/approve` → `/ship`, `/ship lite`, or `/build`. Full ship includes pre-mortem, independent review, PRD, isolated execution, per-task review, wrap, finalization and fresh merge consent. Lite skips only pre-mortem and plan review. Hotfix has its own bounded review flow. A feature-branch `shipped` stamp is finalization, not proof of merge; declined/failed merges retain the workspace and resume from the saved boundary without rebuilding completed tasks.

## Runtime evidence and limits

| Surface | Recorded evidence | Remaining limits |
| --- | --- | --- |
| Claude Code 2.1.309 CLI print | Fourteen bounded native scenarios: generated command/argument discovery, draft-stop/direct approval/native automatic-approve rejection, separate worker/reviewer/context/models, exact committed-HEAD native worktree/child cwd, reachable policy hooks | No TUI/App/full ship/ExitWorktree/global-discovery or inline-frontmatter execution claim; EnterPlanMode absent from print tool pool |
| Codex CLI 0.166.0 | Generated skills/arguments, draft/approval, separate explicit-role-context worker/reviewer and cancellation, operator-created exact-base worktree with native child use | Native custom-definition application/model precedence unverified; no Build OS hook interception or automatic worktree creation claim |
| Codex App | No distinct smoke | Unsupported |
| Pi 1.5.0, Node >=22.19 | Isolated authenticated print developer/fresh reviewer, task/workspace/context/models and policy events; corrected regular-TUI exact-plan approval; bounded saved-boundary ship resume | Broad TUI/print parity and full shipping unverified; explicit extension loading, documented guard/cancellation limits remain |

All `shippingVerified` flags remain false. Static tests, configuration, initialization and native inference are separate evidence scopes. See [capability contract](adapters/README.md), each [Claude](adapters/claude/README.md), [Codex](adapters/codex/README.md), [Pi](adapters/pi/README.md) binding and [dated runtime evidence](adapters/runtime-evidence.md). One continuous native Claude draft→Codex approval/build/fresh review→Pi declined-merge resume fixture now has recorded evidence, with operator Git/PRD/finalization actions labeled explicitly; independent Task8 acceptance is pending. This bounded slice does not establish a fully automated ship/merge cycle. See [handoff results](plans/multi-harness-build-os/task-8-handoff-results.json). No adapter promises a sandbox or arbitrary shell-write interception.

## Install and migrate

Use an explicitly selected reviewed source and an existing Python interpreter with PyYAML. Claude/core retain Python 3.9 compatibility; Codex generation/validation requires Python 3.11+ (`tomllib`). No installer command installs a runtime or configures providers/authentication.

```bash
BUILD_OS_PYTHON=/absolute/python ./install.sh --source-root /absolute/build-os --targets claude,codex --dry-run
BUILD_OS_PYTHON=/absolute/python ./install.sh --source-root /absolute/build-os --targets claude,codex
```

The active core defaults to `~/.local/share/build-os`, personal config/preferences to `~/.config/build-os`, Claude targets to `~/.claude`, CLI launchers to `~/.local/bin`. Installation stages a coherent tracked-file snapshot, preserves personal bytes/modes, journals publication and refuses unknown/edited targets before activation. The installed build-config launcher retains the installer interpreter. Normal installed sync verifies the snapshot and works without Git or the original checkout. [Installation/migration/recovery](build/installation.md) defines selectors, ownership, trusted prior manifests, recover/rollback and exact post-merge activation targets. Preview first; unknown commands must be preserved and explicitly reconciled, never deleted to make migration pass. Real activation is on HOLD until the personal untracked PII hook and its legacy-alias transport are separately preserved/reconciled; see the installation handoff.

Legacy source-linked support/CLI can change immediately when their checkout changes, before installer migration. The bounded known Claude compatibility-link fallback keeps bootstrap available when the default neutral core is absent; explicit roots and Codex/Pi never use it. Legacy no-selector calls retain legacy personal authority. Snapshot isolation begins only after a successful staged install. One additional Claude2.1.309 print check executed the source-upgraded legacy bridge through scratch project discovery and verified actual CLI/legacy preference authority with preserved files; real global bootstrap discovery remains untested (see Task8 evidence).

## Project setup and invocation

`new-project NAME --dir /absolute/project --lang python --harness claude --yes --dry-run` previews a missing-only scaffold. Omit dry-run to create shared `AGENTS.md`, a thin Claude bridge, plans, memory and `.build/` directories. Existing guidance, memory, config, ignore files and quality gates retain their bytes. For an existing project, `/build-os-retrofit` proposes migration and guard setup; cleanup/retrofit require their explicit maintenance approval. Respect native `AGENTS.override.md` and deeper authored guidance.

| Workflow | Claude | Codex CLI | Pi |
| --- | --- | --- | --- |
| Any canonical NAME | `/NAME ORIGINAL ARGUMENTS` | `$build-os-NAME ORIGINAL ARGUMENTS` | `/skill:build-os-NAME ORIGINAL ARGUMENTS` |
| Approval | Direct user `/approve` | Direct user `$build-os-approve` | Direct TUI `/build-os-approve SLUG` with exact-plan confirmation |
| Ship example | `/ship lite SLUG` | `$build-os-ship lite SLUG` | `/skill:build-os-ship lite SLUG` (execution pending native acceptance) |
| Portfolio example | `/projects all` or `/projects cleanup` | `$build-os-projects all` or `cleanup` | `/skill:build-os-projects all` or `cleanup` |

Canonical names: `plan`, `approve`, `ship`, `build`, `hotfix`, `review`, `pre-mortem`, `plan-to-prd`, `post-mortem`, `wrap`, `projects`, `new-project`, `build-os-retrofit`, `cleanup`. Native `/plan` and `/review` in other harnesses are not Build OS workflows. Preserve original arguments/quotes and explicitly select harness/surface before loading shared skills. Pi requires explicit `pi --extension /absolute/core/adapters/pi/extension.ts`; bare-Pi automatic extension activation is not claimed. Native resource trust/tool consent never approves a plan or merge.

## Configuration and guards

`build-config --harness claude|codex|pi show|role|diagnose` selects neutral configuration; no selector means legacy Claude. Project config stays `.build/config.yaml`. Skill precedence and role precedence are separate; malformed roles warn/inherit, while missing independent review or isolation blocks dependent execution. See [internals](build/internals.md#config) and [example config](build/config.yaml.example). Report configured, native-selected and observed models distinctly.

Claude PreToolUse hooks and the experimental Pi decoder reuse the same shell checks. They fail open on ambiguity, self-gate on opted-in projects, and allow metadata directories `plans/`, `memory/`, `.build/` and files named `LEARNINGS.md`. Branch parsing has documented gaps. Codex safeguards are procedural. Actual workspace identity and an independent reviewer remain mandatory regardless of interception coverage. Personal collaboration lives outside the replaceable snapshot; project memory remains `memory/MEMORY.md` plus `memory/entries/`.
