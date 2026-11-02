## Review: Task 5 — Claude binding partial implementation

**Source verdict: APPROVED**

**Overall Task5 verdict: INCOMPLETE — external native usage-limit prerequisite.** This review accepts the bounded source correction in `ffe6db4ae2f875338a7526ad7acdff7354a5af90` against `6caa0e9`; it does not accept Task5 or mark its native ACs fulfilled.

Read the full Task5 prompt/evidence, changed implementation/tests/documentation, working-memory updates, operating instructions, standards, reviewer role and component LEARNINGS; prior Task4 review/context was retained. No expertise profiles exist. No deletion appears in the commit range. The pre-work sanity artifact is preserved. No source, live settings/configuration, credentials, commit or PRD status was changed by this review; only this review artifact was written.

### Technical and reuse review

No must-fix source findings. The production installer settings merge now recognizes the exact known legacy/canonical absolute path after shell tokenization, expected matcher and command type. It consolidates standard transports once, retains unrelated hooks within mixed entries, removes emptied duplicates and preserves wrappers, different matchers and unrelated same-basename paths. Extra fields on an otherwise known command transport cause a validation conflict before publication, protecting custom behavior. The change stays inside the existing installer/sync transaction and exact prior-state journal rather than creating a second hook policy or ownership system. Policy scripts, fail-open ambiguity, directory exceptions and accepted parser gaps are unchanged.

Three new actual-installer regression methods exercise the reported duplicate transport and lifecycle/customization boundaries. Existing validated-inventory, mode, metadata-before-publication, config-shape and interruption/recovery coverage remains enabled. The source behavior and documented conservative reconciliation boundary agree.

The explicit neutral Claude role selector clarification preserves no-selector legacy calls. Current inline-model guidance follows the orchestrator's dated adjudication of official documentation; historical outcomes remain intact with superseding pointers. Documentation distinguishes current documented semantics from unobserved installed-runtime behavior. LEARNINGS documents the regression and its production call path. All six capability states remain procedural and shippingVerified remains false.

### Independent verification

All required scratch gates passed at `/private/var/folders/rx/wg0xtbrj3rd446j2_zcr37km0000gn/T/task5-independent-review-04_rcgyy`: **87/87 unittest methods in 106.976 seconds**, **92/92 hook assertions** (13 isolation, 8 plan redirect, 34 worktree guard, 37 historical settings merge), **2/2 byte-identical config fixtures**, Python compilation of four executables and all tests, install.sh syntax and worktree whitespace. The commit-range whitespace check also passed. The driver/results/logs retain exact commands and zero exits. Existing disposable PyYAML interpreter reused; HOME/core/config/Claude/bin/Codex/Pi roots and bytecode outputs were scratch, Git global/system configuration disabled, no dependencies installed.

Two additional bounded actual-installer cases passed (`extra.py` in that gate root): differently quoted legacy-first/canonical-second commands consolidate to one transport while preserving PostToolUse hooks, deny permissions, mode 0640 and byte/mode-exact rollback; a known legacy transport with an entry-level async customization conflicts with complete before/after tree equality. These add independent boundaries beyond the committed timeout fixtures.

Sanitized extraction of the recorded prerequisite JSON independently confirms the scratch-auth attempt exited 1 as not logged in, and the authorized retained-auth attempt exited 1 with HTTP 429 / usage_limit_reached; both report zero API duration, tokens and cost, with empty model usage. No raw credential/account/session identifiers are reproduced here. No native session was retried during review. Safe mode bypasses adapter customization, so the retained-auth failure proves a prerequisite blocker only.

### Remaining acceptance gap

Mandatory native command discovery/arguments, planning and user approval, actual independent worker/reviewer contexts, effective role/projects models, committed-HEAD workspace/artifact/child cwd and actual policy events remain unfulfilled. Successful source tests and prerequisite attempts cannot replace them. Missing native evidence is **INCOMPLETE**, not a fabricated pass or an implementation failure. Resume only after an authorized usable native allowance and demonstrated disposable-session isolation; do not change limits or retry providers/models as a workaround. No Task6 work or ordering decision is part of this review.

**Required source changes:** None identified.

**Model:** Explicitly configured `gpt-6.1-sol` per reviewer dispatch; independent runtime identity telemetry unavailable.

**Signals:** REUSE; BLOCKER_RESOLVED (duplicate transport source defect); OTHER (native acceptance externally incomplete).
