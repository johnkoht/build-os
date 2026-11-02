# Runtime evidence baseline

Observed 2026-11-01 in the isolated Build OS worktree: `codex --version` → `codex-cli 0.166.0`; `claude --version` → `2.1.309 (Claude Code)`; `command -v pi` → no executable. `codex --help` exposes exec/review and explicit working-directory/model options. These are binary/help observations only, not authentication, skill discovery, dispatch, guard or model execution tests. No global settings were changed. No native workflow smoke is claimed in Task 1.

## References checked

- [Codex project guidance](https://learn.chatgpt.com/docs/agent-configuration/agents-md): overrides can shadow AGENTS; diagnose rather than overwrite them.
- [Codex skills](https://learn.chatgpt.com/docs/build-skills): repository/user `.agents/skills` discovery; duplicate names can both appear, so generation must avoid duplicates.
- [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents): independent contexts and native custom agents are documented; custom-agent model settings can supersede spawn selection. Exercise the conflict in Task 6; a config result is not observed model identity.
- [Pi skills](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/skills.md): portable skill discovery overlaps `.agents/skills`; shared bodies must select the runtime explicitly.
- [Pi extensions](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/extensions.md): command handlers, user interaction and tool events are documented; project trust affects loading. Test the selected mode and cancellation behavior before claiming enforcement.
- [Pi scope](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/README.md): built-in subagents are omitted; a minimal separate-session bridge is required. Current docs use `@earendil-works/pi-coding-agent` and require Node 22.19 or newer; pin and inspect the installed version in Task 7.

Claude baseline behavior comes from the committed `install.sh`, `build/hooks/*.sh`, `bin/build-config`, and command sources. Native runtime coverage is still to be verified in Task 5; old prose about ignored inline model frontmatter is not fresh telemetry. Do not promote any capability based only on those source claims.

## Required later evidence

Claude CLI: discover familiar names, user-only approval, actual role model dispatch, committed-HEAD worktree and child cwd, hook scenarios. Codex CLI: neutral skill discovery/arguments, explicit approval, independent reviewer, actual custom-agent model conflict, workspace and override diagnostics. Codex App: distinct smoke before any App support claim. Pi interactive/print sessions: pinned version, trust and extension loading, distinct worker/reviewer task/workspace reports, cancellation/crash/missing output, actual policy events. Native tests use disposable projects and scratch config; credentials, if available, stay local and are never printed. Missing prerequisites mean incomplete verification.

## Task 3 model validation references (2026-11-01)

Local `codex --version` remains 0.166.0; `codex --help` confirms explicit `--model` and `--cd`. No model execution or authentication was attempted. [Codex configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference) documents the model string and optional model_catalog_json; [native catalogs](https://learn.chatgpt.com/docs/model-catalogs) document the models array and slug identity. Build OS validates an explicitly supplied nonsecret catalog export, not guessed aliases or a credential-backed fetch. It does not infer the runtime's effective catalog/profile/provider or custom-agent precedence.

[Pi model selection](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/models.md), [models configuration](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/models-configuration.md) and [CLI options](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/cli.md) document provider/id selection and providers/models/id configuration. Build OS deliberately accepts exact provider/id catalog membership only, excluding Pi fuzzy selection and thinking suffixes. A sanitized native catalog export is an explicit validation input; auth.json and credential-bearing native files are not auto-read. Pi remains absent/unverified, and fixture executables test availability handling only. No capability state or runtime support was promoted by resolver tests.
