# Task5 evidence — partial Claude binding correction; native verification INCOMPLETE

**Status: INCOMPLETE.** Source/regression work is reviewable, but mandatory native scenarios did not execute. No PRD completion, native capability promotion, shipping support, live installation/sync, merge or push is claimed. Implementation stayed in `/Users/johnkoht/.codex/worktrees/23c8/build-os`; disposable installer/gate roots were used. Task5-sanity.md is preserved as an orchestration artifact.

## Recon and bounded source change

Tasks1–4 already provide canonical fourteen-workflow generation, native user-only approve metadata, separate role resolution, immutable validated-inventory installation, and instruction bindings for Agent/worktree/policy. Those mechanisms were reused. No role executor, SDK, new policy engine, Codex/Pi adapter, or workflow-body fork was created.

Actual installation reproduced a remaining migration bug: settings containing standard legacy Claude build/hooks paths received additional canonical core paths, although compatibility aliases kept the legacy paths active. The first regression failed with two transports instead of one. The existing production merge now recognizes the exact expected matcher, command type and shell-tokenized legacy/canonical absolute path, consolidating standard transports to one canonical quoted command. Unrelated same-basename paths, shell wrappers/arguments and different matchers remain untouched; mixed entries retain unrelated hooks, and emptied duplicate entries disappear. Customized hook/entry fields on a known transport produce a pre-publication conflict for explicit reconciliation. This avoids silently losing custom behavior or accepting a second active standard transport.

Three new actual-installer regression methods cover all three legacy hooks, canonical-plus-legacy duplicates, mixed user hooks, unrelated same basenames, wrapper arguments, other matchers, custom-option conflicts at both known roots, paths with spaces, private modes, dry-run tree equality, unchanged repeat, and byte-exact rollback/removal. The existing journal, provenance, captured-input boundary and policy scripts are unchanged. Production caller: install.sh → build-install.py execute → merge_settings; installed global sync uses the same path. These are configuration/installer observations, not native hook-execution evidence.

## Native prerequisite results

Observed local binary: `/opt/homebrew/bin/claude`, **2.1.309 (Claude Code)**. Local `--help` was read before testing. Surface attempted: CLI print only; no TUI/App parity is implied.

Both bounded commands used a disposable project, `-p` with a no-tools readiness prompt, `--model haiku`, `--max-budget-usd 0.05`, `--no-session-persistence`, `--output-format json`, empty `--setting-sources`, and `--strict-mcp-config`. Auto-updates/nonessential traffic were disabled. The readiness prompt requested a fixed token and no file/tool work. No dependency installation or account provisioning occurred.

1. Disposable HOME plus CLAUDE_CONFIG_DIR: exit 1, not logged in; zero API duration/tokens/cost, no children. This describes the new scratch profile only, not the existing user's account.
2. Explicit orchestrator-authorized credential-preserving prerequisite: retained default native authentication, added `--safe-mode` to disable customizations (no tool executed). Exit 1, **HTTP 429**, **`usage_limit_reached`**; zero API duration/tokens/cost and no children. Safe mode bypasses adapter discovery/hooks, so this result cannot count as adapter conformance. No model/provider retries or account-limit changes followed.

The driver never read, printed or copied credentials. Real installation/config/settings were not edited. The retained-auth route allowed ordinary CLI-owned account/cache/log bookkeeping; exact native internal filesystem effects were not audited, and this is not a claim of no native bookkeeping writes. Session persistence was disabled. Raw runtime results remain only in local scratch; this committed record deliberately omits account identity, session identifiers and account reset wording.

Local raw evidence root: `/private/var/folders/rx/wg0xtbrj3rd446j2_zcr37km0000gn/T/build-os-task5-native-l3nceu0e` (prerequisite.json, retained-auth-prerequisite.json). These logs are ephemeral and are not installed or committed. Retained-auth command flags are the same as the first readiness command with `--safe-mode`; no credentials are embedded in argv.

## Documentation versus observed behavior

Current official [skills reference](https://code.claude.com/docs/en/skills), [subagent reference](https://code.claude.com/docs/en/sub-agents), [hooks reference](https://code.claude.com/docs/en/hooks), [worktree workflows](https://code.claude.com/docs/en/common-workflows), [CLI reference](https://code.claude.com/docs/en/cli-reference), [settings](https://code.claude.com/docs/en/settings) and [authentication](https://code.claude.com/docs/en/authentication) were checked on 2026-11-01. Local help corroborates the exposed CLI controls, not their successful execution semantics.

The orchestrator adjudicated the stale absolute ignored-inline-frontmatter claim against current official docs. Commands accept native skill fields except name/paths; model frontmatter is documented as a current-turn override with native policy exceptions, with session selection resuming on the next prompt. Current commands/LEARNINGS and Claude binding now distinguish that documented behavior from installed-runtime evidence. Historical reports retain their historical outcomes. Projects still deliberately selects sequential Explore/haiku workers at actual dispatch, keeps its interactive cleanup parent inline, and does not consume build role defaults. Neutral selected role instructions now explicitly call `build-config --harness claude role <role>`; no-selector sessions retain legacy calls. None of these instruction corrections proves an executed model identity.

## Acceptance evidence and remaining prerequisite

| Task5 requirement | Source/config evidence | Mandatory native status |
| --- | --- | --- |
| Familiar commands, original arguments, canonical updates and role model at dispatch | Fourteen workflows and existing projection/resolver regressions retained; explicit neutral role selector clarified | INCOMPLETE: native discovery/arguments and actual role override not run |
| Intended committed HEAD with plan artifacts; actual tools/child worktree cwd; no live sync | Existing workspace binding preserved; no live installer or global sync | INCOMPLETE: native EnterWorktree/base/artifact/child-cwd scenarios not run |
| Config self-test, committed hook suites, fail-open/allowlist | Required scratch gates below; no policy script changes | INCOMPLETE: actual reachable policy events and EnterPlanMode hookability not run |
| Projects mechanical model, inline interactive parent, independent reviewer and approval controls | Existing explicit Explore/haiku binding, inline parent, user-only approve projection and independent-review gates retained | INCOMPLETE: actual projects dispatch, user-origin behavior and genuine reviewer/worker contexts not run |
| Runtime version/surface and truthful smoke evidence | Binary/help plus two real bounded readiness results recorded | Prerequisite only; no inference/model/guard/workflow execution confirmed |

A usable authorized Claude inference allowance is required before native smoke can continue. Then use a disposable authenticated configuration (user-provisioned login at the scratch CLAUDE_CONFIG_DIR) or a documented credential-preserving route whose initialization demonstrates clean settings/skills/hooks isolation. Do not copy auth files or alter account limits. Run the omitted native scenarios sequentially in tiny disposable committed projects with bounded budgets, record actual worker/reviewer reports and native model/event telemetry where exposed, and distinguish configured choices from observed identity. An unavailable telemetry field remains unobservable. Until those required scenarios pass, all six Claude CLI capability records remain procedural and shippingVerified stays false. Task5 cannot be accepted on this partial commit.

## Quality gates

Final gate root: `/private/var/folders/rx/wg0xtbrj3rd446j2_zcr37km0000gn/T/build-os-task5-gates-296b_uzh`; driver.py, results.json and logs 0–8 record exact commands/zero exits. Existing disposable PyYAML interpreter: `/var/folders/rx/wg0xtbrj3rd446j2_zcr37km0000gn/T/build-os-task1-gates-n9_imldn/venv/bin/python`. HOME and every Build OS/native/bin root were scratch, source was the explicit isolated worktree, Git global/system config was disabled and bytecode output was directed to scratch. Default macOS TMPDIR was retained; no dependencies were installed.

- `python -m unittest discover -s tests -v`: **87/87 methods**, 107.694 seconds (84 accepted baseline plus three installer regressions). Metadata-before-publication/config-shape matrices, captured inventory/private modes and all interruption/recovery regressions retained.
- Production `python bin/build-config self-test`: **2/2** byte-identical round-trip fixtures.
- Four committed hook suites: **92/92 assertions** (isolation 13, plan redirect 8, worktree guard 34, historical settings merge 37). Actual production transport migration is covered independently in the three installer methods.
- `python -m py_compile` of build-config, build-boundary, build-install.py, new-project and all tests: passed, output scratch.
- `bash -n install.sh`: passed; no shell file changed.
- `git diff --check`: passed; final documentation/staged whitespace checks repeated before commit.

Native prerequisites are separate from successful automated gates and cannot be converted into a passing test. Independent review of this bounded source correction remains pending; Task5 native acceptance remains INCOMPLETE.

**Model:** Explicitly configured gpt-6.1-sol per builder/orchestrator dispatch; independent runtime identity telemetry unavailable. **Signals:** REUSE; NEW_PATTERN; OTHER (external native allowance prerequisite).

## Independent source review

Source correction `ffe6db4` APPROVED with 87 independent unittest methods, 92hookassertions, two fixtures,compile/syntax/whitespace and two additional actual-installer checks. Overall Task 5 remains INCOMPLETE due external native allowance; required native scenarios are not accepted. See task-5-review.md.
