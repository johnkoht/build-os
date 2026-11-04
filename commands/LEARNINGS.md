# LEARNINGS — commands/ (build-os slash-command bodies)

Component-local gotchas for authoring and syncing the slash-command skill files.

## Editing prd.json with Python's json module: use `ensure_ascii=False`

The default `json.dump(..., ensure_ascii=True)` re-escapes every non-ASCII character in the file — em-dashes and arrows in *unrelated* tasks' text become `\uXXXX` sequences, turning a 3-field status update into a whole-file diff. Caught in the decision-ledger build (2026-08-10) before commit; every subsequent task prompt carried the mitigation. Any command that prescribes a programmatic prd.json update should assume `ensure_ascii=False` + verify the diff touches only the intended fields.

## Canonical sync requires recorded provenance

**What**: Task4 regenerates bodies from commands/, with last-generated digests rather than installed-body reuse or managed-marker adoption.
**Why this matters**: Source updates must propagate without erasing personalized commands. A filename, marker or known link target does not establish an untouched generated baseline.
**Details**: Unknown/edited targets conflict before writes; legacy links and generated child files require a trusted prior manifest. Preserve those originals and reconcile explicitly, never delete an unknown target to make sync succeed. Shared Codex/Pi skills require explicit harness selection. Accepted Codex CLI evidence is bounded; Pi1.5 print roles/policy, regular-TUI exact-plan approval, saved-boundary continuity and evolving-context correction are independently accepted in Task7/Task8 native reviews. Broader Pi scope remains experimental and full shipping is unverified. Automatic scaffold/bootstrap creates missing files; cleanup/retrofit retain explicit proposal/review/approval and zero-information-loss maintenance scope. Shared starters live only in templates/project-agents.md.
**Source**: multi-harness-build-os Task4, 2026-11-01.

## /wrap runs BEFORE the /ship finalize stamp — `in-progress` is correct at wrap time

`/wrap` is ship Phase 5.4; the `shipped` stamp is Phase 5.5 (finalize). So when `/wrap`'s "Plan status sync" row runs, `in-progress` is the CORRECT value and must NOT warn. A naive "status == shipped?" check here would false-fire on every single ship. Warn only on `draft`/`approved` (start stamp never fired) or a prd.json/completion mismatch.

## Plan status is pipeline-maintained — stamp at always-execute phase boundaries

The lifecycle (`draft → approved → in-progress → shipped`, + terminal `archived`/`superseded`) is defined ONCE in `plan.md`; every other command references it. Stamps must sit at phase entry/exit points that always run on the happy path (ship Phase 0, ship Phase 5.5), never inside a phase a `/ship resume` might skip — otherwise a shipped plan stays stuck at `in-progress`.

## Verifier subagents: state what is NOT evidence (plan artifacts land on main pre-build)

`/projects cleanup`'s per-plan verifiers judge whether a plan actually SHIPPED. Trap: ship Phase
2.3 commits `plan.md`/`prd.md`/`review.md` to main BEFORE any build runs, so every plan — even
one only ever planned — looks partly-present in git. A verifier that checks "does the slug appear
in `git log`" or "do the plan's files exist" returns false `shipped-confirmed`. `git log --grep
{slug}` also matches unrelated prose (e.g. a commit saying "until {slug} ships"). Fix: the
verifier prompt carries an explicit **NOT-evidence** block — plan-artifact commits, plan-file
existence, and bare grep-prose hits don't count; `shipped-confirmed` must cite a real TARGET
artifact AND a `feat`/`fix`/merge implementation commit. Put the exclusion IN the prompt template,
not just the pre-mortem — mitigations only in the doc don't reach the subagent.

## Classification stages may only key off inputs they actually have at that stage

`/projects cleanup` Stage 1 (deterministic scan) first tried to bucket terminal plans as
`archive-candidate` "if a verifier confirmed it" — but that's a Stage-2 result. It left
cleanly-shipped no-drift plans in no bucket, so they never reached the archive flow. Fix: route
ALL terminal-status plans into Stage 2 for confirmation; `archive-candidate` is a Stage-2 *outcome*,
not a Stage-1 bucket. General rule for staged specs: a stage's classification rule cannot reference
a later stage's output.

## Inline model behavior is versioned; explicit projects workers stay mechanical

**What**: The historical assertion that inline Claude commands always ignore `model:` is superseded by the current [skills reference](https://code.claude.com/docs/en/skills), checked 2026-11-01: model frontmatter is documented to override the current turn, subject to native model policy, then restore the session selection on the next prompt. This documentation is not an observed execution result for installed Claude 2.1.309; Task5 native smoke was blocked by the account usage limit.
**Why this matters**: Neither a generated header nor an old cost-control anecdote proves which model ran. Keep configured selection separate from native telemetry.
**Details**: Preserve the deliberate projects mechanical worker selection in the Claude adapter (explicit Explore/haiku at dispatch). Keep the interactive cleanup parent inline so it can propose changes and wait for the builder. Do not add context: fork to that mixed interactive workflow. Build-pipeline roles still resolve their separate configured chain at the actual dispatch boundary; projects workers do not consume role defaults. Runtime identity and effective override behavior require a successful bounded native scenario.
**Source**: multi-harness-build-os Task5 documentation audit, 2026-11-01; supersedes the earlier inline-frontmatter claim. November2 native print acceptance supersedes the historical quota blocker for bounded child-role scenarios; inline-frontmatter execution itself remains unverified (see Task5 evidence).

## Scan-style commands: two zsh traps in prescribed shell snippets

Read-only "scan every plan dir" commands (`/projects`) prescribe shell one-liners the model runs in the user's shell — which is zsh here. Two traps, both invisible on a read and only caught by actually running the snippet:

- **Bare unmatched glob aborts the loop.** `for d in plans/*/ plans/archive/*/` fails with `no matches found` in zsh the moment `plans/archive/` is absent — *before* any `[ -d "$d" ] || continue` guard runs (bash with nullglob-off would instead pass the literal string, which the guard catches; zsh does neither by default). Fix: enumerate with `find plans -mindepth 1 -maxdepth 1 -type d` (+ a second `find plans/archive … 2>/dev/null`) — no shell glob, missing dir skipped silently in any shell.
- **`status` is a read-only special var in zsh** (`$status` == `$?`). `status=$(grep …)` dies with `read-only variable: status`. Never name a scan var `status` (or `path`, `argv`, `cdpath`, `fpath` — all zsh specials). Use `pstatus` etc.

## A feature-branch shipped stamp is not proof of merge

**What**: `/ship` finalizes before the user merge gate; declined or failed merges retain a finalized branch.
**Why this matters**: Terminal-only preflight previously prevented safe resume and invited rerunning completed work.
**Details**: Save `merge-boundary.json` after finalization; `bin/build-boundary inspect` checks commit ancestry plus surviving branch/workspace drift before any completion claim. Unmerged or dirty boundary/log evidence remains merge-pending; source corrections require review and reconciliation. Resume only wrap/gitboss and explicit user consent. Missing evidence is incomplete, never a reason to reset lifecycle status. The finalization commit precedes the boundary-record commit to avoid self-reference.
**Source**: multi-harness-build-os task-1, 2026-11-01.

## Canonical operations and native metadata stay separate

**What**: Workflow bodies load the shared runtime convention and call the selected adapter’s operations; Claude-specific approval metadata lives in adapters/claude/entrypoints.json.
**Why this matters**: Removing a native flag from shared YAML without reapplying it during generation weakens the real user-only entrypoint.
**Details**: Production global/project generation reapplies approve’s disable-model-invocation and a thin explicit adapter prefix while preserving the canonical body. Metadata validation must precede any publication: copying raw approve.md then failing projection leaves an unrestricted native command. Production sync prepares projected output before writing, including symlink materialization. Runtime path variables must be resolved to absolute values before passing worker read lists. All fourteen workflows retain their own arguments, gates and reports. The existing hotfix self-review fallback remains hotfix-only.
**Source**: multi-harness-build-os Task 2, 2026-11-01.
