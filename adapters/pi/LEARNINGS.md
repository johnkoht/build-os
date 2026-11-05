# Pi adapter learnings

## Pi1.5 resource exclusion is not settings/auth isolation

**What**: Even `pi --help` initializes resources, and DefaultResourceLoader.reload resolves configured packages before applying noExtensions filtering.
**Why this matters**: Running a scratch binary with the owning HOME can provision configured packages into the real agent directory. Merely adding --no-extensions does not prove an isolated native test.
**Details**: Every native CLI test needs scratch HOME, PI_CODING_AGENT_DIR, cache and project before module startup. Retaining owning auth safely required a separately adjudicated private evidence probe using public ModelRuntime.create(authPath only, modelsPath:null, refreshOnCreate:false), in-memory settings/model store/session and explicit isolated resource loader. That private API probe is not production CLI/TUI/role evidence. Never copy/read credentials or manufacture a cleanup baseline after a mistake. The Task7 first help invocation violated the intended boundary; full prior mutation/settings state remains unknown and is explicitly recorded.
**Source**: Task7 installed1.5.0 source/types and native incident, 2026-11-03.

## Subprocess inheritance needs explicit parent session scope

**What**: Omitting --model in a new native process alone selects the child profile default, not necessarily the parent's selection.
**Why this matters**: Inherit must not silently choose an unrelated or more expensive default.
**Details**: The extension supplies its native ctx.model identity separately from role configuration. Inherit omits --model and literal inherit, using one exact --models parent scope; configured roles use their validated exact --model. Installed main.js chooses a fresh-session scoped model over an out-of-scope saved default. Native no-inference initialization confirmed Haiku5.5 against an Opus4.6 scratch default. Missing parent identity blocks before spawn; differing reported identity blocks dependent work. This is selected-context evidence, not hosted inference identity.
**Source**: Task7 native scope probe and bridge tests, 2026-11-03.

## Role bridge validates transport, not a second workflow engine

**What**: All five shared roles use explicit planning/execution phase, opaque task identity and the caller's exact read list.
**Why this matters**: A blanket linked-worktree/committed-PRD gate would break pre-PRD review, projects verifiers and lighter hotfix review.
**Details**: Planning nondevelopers get read-only native tools at the verified Git root/base/branch; drafts need not be committed and PRD need not exist. Developers/execution/code review require linked isolation. Supplied governing plan.md/prd.md/prd.json retain original-base existence proof; other context may have original-base presence with current updates, or later committed-HEAD presence. Developer PRD membership uses current content when supplied. November3 Task8 correction supersedes the earlier blanket original-base check; no blanket dirty-context ban. Canonical callers still own their actual workflow prerequisites. Only an execution orchestrator exposes sequential developer/reviewer delegation; no coordinator fanout. User intent stays with the interactive parent.
**Source**: Task7 canonical caller audit (plan/review/pre-mortem/plan-to-prd/projects/hotfix/build/ship), 2026-11-03.

## Nested role cancellation shares the root owner

**What**: Detaching every role created a second group that survived root coordinator cancellation.
**Why this matters**: A cancelled coordinator must not leave its source-writing developer/reviewer role running after INCOMPLETE returns.
**Details**: Only the outer invocation owns a newly detached POSIX group. Nested developer/reviewer joins it; root cancellation/exit cleans that group. An individual nested cancel signals its actual child PID rather than a negative nonleader PID. Ownership comes from the process this invocation spawned, never an arbitrary supplied PID/group or global registry. Two-level production regressions cover both roles and both cancellation levels, all recorded role PIDs and delayed writes. Production hierarchy tests prove bridge-owned role cleanup, including ignored TERM and premature coordinator exit. An actual pinned1.5 public createBashTool print command additionally verified native managed shell/sleep cleanup without auth or inference. Arbitrary escaped/daemonized tool descendants, authenticated model-origin tool cancellation and Windows trees remain outside the verified guarantee.
**Source**: Task7 first independent SOURCE review R1 and focused correction, 2026-11-03.

## Linked Git identity is structural

**What**: Matching `/worktrees/` inside the Git-dir pathname accepted an ordinary main repository placed beneath a directory with that name.
**Why this matters**: A suggestive directory name cannot authorize source execution in a main checkout.
**Details**: Execution now canonicalizes the actual Git-dir and Git common-dir and requires them to differ. Real linked worktrees pass; ordinary repositories (including names containing worktrees) reject before spawn. Planning remains read-only and may use the main Git root.
**Source**: Task7 root audit R2 and actual-Git production regression, 2026-11-03.

## Native TUI confirmation is not shell stdin

**What**: A real positive approval dialog received Yes, but the model ran tty inside its shell tool and treated that piped subprocess as evidence the native session lacked a UI.
**Why this matters**: A generic confirmation sentence left the adapter's actual Confirm intent outcome ambiguous and blocked the canonical status transition.
**Details**: Forward the handler-observed ctx.mode/hasUI/confirmed-Yes and exact target only after the TUI/user-only checks, native dialog and byte-for-byte post-dialog revalidation. Explain that shell tty does not attest native session mode/origin. The canonical workflow still re-reads exact approved bytes and validates lifecycle before status/menu only. Arbitrary model text, process --approve resource trust and tool consent never create this confirmation. Host handler regressions exercise the real factory with controlled native API fixtures; only an actual pinned TUI test proves the positive transition.
**Source**: Task7 authenticated native approval /hotfix, 2026-11-03.

## Original workspace base is not the lifetime of every context file

**What**: Requiring every execution plans/* path at the initial base rejected later committed task-review/correction/boundary context for otherwise valid linked workers.
**Why this matters**: Build creates task-specific context and updates memory/PRD after entry; standalone pre-mortem/review may be later, while ship creates the final boundary after finalization and dispatches gitboss afterward.
**Details**: Keep request.base, base ancestry, branch/root/linked identity and task/report matching unchanged. Supplied governing plan.md/prd.md/prd.json require presence at that original base. Other context accepts original-base presence (current working-memory/build-log and other updates remain allowed) or, when new, presence at committed HEAD. New untracked context fails actionably before native spawn: commit required context without replacing original base. Do not add schema fields, force base=HEAD, omit required read files, freeze every current file or duplicate workflow lifecycle. Planning-before-PRD and hotfix-without-PRD retain their independent contracts. Actual production matrix covers all five roles and sibling producers, not only the reported gitboss path.
**Source**: Task8 producer/consumer audit and root-approved bounded /hotfix,2026-11-03.
