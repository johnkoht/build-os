# Pi adapter source checkpoint

Task7 adds a thin Pi1.5.0 extension and native role subprocess bridge while keeping canonical workflows/shared skills and Pi-owned TUI/history. All five roles have explicit planning/execution scope; source/code-review execution requires linked isolation, while read-only planning supports pre-PRD and multi-plan work. Native parent model scope is carried separately from role override.

The first help invocation accidentally inherited real HOME and provisioned configured packages. It was disclosed immediately; full prior mutation/settings state remains unknown, and no speculative cleanup or credential inspection occurred. Pi resolves packages before noExtensions filtering, so CLI isolation requires scratch HOME and agentDir, not flags alone.

Subsequent native scratch loading/trust/discovery/model-scope/TUI-decline checks passed, but owning Anthropic readiness failed invalid_grant with zero usage. Authenticated worker/reviewer and native tool-event acceptance remain incomplete; Pi stays experimental. See [Task7 evidence](../../plans/multi-harness-build-os/task-7-evidence.md) for exact scopes, incident and quality checks. No PRD completion or full-shipping claim.
