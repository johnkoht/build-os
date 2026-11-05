## Review: Task 6 — Codex CLI adapter

**Verdict: ITERATE**

Reviewed implementation 2bc0cc2efb5e2a0c1c719bbe76e3d3173abc1c83 against d18b31c, the entire updated prompt including root adjudication, evidence, changed implementation/tests/docs, PRD, working memory, Layers 1–3 reviewer context and component LEARNINGS. No expertise profiles exist. No deletion appears in the commit range. Source, native sessions, live configuration, commits and PRD status were not changed; dirty orchestration artifacts/model-ledger lines were preserved.

### R1 — Validate duplicate discovery before reusing an owned global skill

**What was wrong:** bin/build-install.py:370–376 validates an existing owned global skill/policy and immediately continues. This bypasses the discovery scan at lines 377–386. An existing project-native, project-shared or ancestor-shared skill with the same name consequently survives a successful project sync alongside that global skill. This violates Task6's duplicate-discovery criterion and the documented pre-publication conflict behavior. Read-only diagnose detects the duplicate, but sync silently reports success rather than the required actionable conflict.

**Production evidence:** After an actual disposable `install.sh --targets codex`, create authored `consumer project/.codex/skills/build-os-plan/SKILL.md`, then invoke actual `build-config sync --project --harness codex`. It exits 0 with `unchanged: 0 operations`, no warning, and retains the duplicate. The same result occurs with `consumer project/.agents/skills/build-os-plan/SKILL.md` and ancestor `.agents/skills/build-os-plan/SKILL.md`. In all three cases diagnose confirms two discovery paths. Original bytes remain preserved; the defect is successful acceptance of ambiguous discovery, not destructive overwrite.

**What to do:** Perform the complete duplicate scan before the owned-global reuse shortcut. Exempt only the selected unchanged recorded global output and any currently owned project output that is safely retiring as part of the same transaction; preserve and reject authored duplicates. Retain valid global/project reuse, idempotence and mixed Codex/Pi behavior. Do not delete or adopt unknown files.

**Files to check:** bin/build-install.py projection, tests/test_codex_binding.py, nearest bin/LEARNINGS.md and Task6 evidence as applicable.

**Re-verify:** Add production-entrypoint regressions for owned global output plus each duplicate location above, asserting nonzero conflict and complete tree equality. Include an owned project-to-global retirement case so the correction does not reject legitimate reconciliation. Run all required scratch gates again.

Reproduction driver and sanitized results: `/private/var/folders/rx/wg0xtbrj3rd446j2_zcr37km0000gn/T/task6-independent-review-1p4vllrt/extra.py` and `extra-results.json`.

### Native evidence and claim assessment

No additional native acceptance blocker identified under the explicit root adjudication. The scoped evidence distinguishes actual explicit-context worker/reviewer execution from unverified native custom-file application. Retained reports show separate task/workspace/commit association, operator-created workspace/commit handoffs, planning stop/direct approval and cancellation with no valid report. Actual conflicting dispatch ran; missing effective-model telemetry and absent instruction marker establish no observed winner. The ordinary README route uses the proven explicit binding/context route and does not depend on the unverified file override. Automatic AGENTS.override evidence is initialization-only; authenticated inference explicitly loads scratch context. App, interception, automatic Git workspace creation/commit and blanket shipping are not claimed; shippingVerified remains false. No paid/native session was duplicated during review.

### Technical, reuse and documentation assessment

The new bindings and policy sidecar reuse the captured validated inventory, parser/serializer and ownership transaction; roles stay thin and dynamic. Native identities are parsed from TOML names, authored config/overrides remain preserved, and installed launcher/interpreter continuity has actual-entrypoint coverage. Optional tomllib fails Codex publication before mutation and role resolution warns/inherits while legacy behavior remains available. Component LEARNINGS captures the non-obvious native limitations and interpreter behavior. No new executable service or workflow-body fork was introduced.

### Independent quality gates

All required scratch gates pass at `/private/var/folders/rx/wg0xtbrj3rd446j2_zcr37km0000gn/T/task6-independent-review-1p4vllrt`: **97/97 unittest methods in 146.530 seconds**, **92/92 hook assertions** (13 isolation, 8 plan redirect, 34 worktree guard, 37 historical settings merge), **2/2 byte-identical round-trip fixtures**, compilation of the four Python executables and all tests, install.sh shell syntax and worktree whitespace. Commit-range whitespace also passes. Driver/environment/results and logs 0–8 retain exact commands and zero exits. These reuse the documented existing Python 3.14/PyYAML interpreter, with new scratch HOME/core/preferences/native/bin/bytecode roots and disabled Git global/system config. No dependencies were installed. The three additional actual-entrypoint scenarios above expose a gap beyond the passing committed suite; green gates do not resolve R1.

**Model:** Explicitly configured gpt-6.1-sol per reviewer dispatch; independent runtime identity telemetry unavailable.

**Signals:** REUSE; ITERATION_REQUIRED; OTHER (native claims accurately scoped under root adjudication).


## Post-work attempt 2 — ITERATE

**Final verdict: ITERATE**

Reviewed correction a106693819e74d285dd26650376ec15bbc1e23a7 atop 2bc0cc2, preserving the initial findings and native claim assessment above. The reported shared-skill R1 is corrected: duplicate scanning now precedes global reuse; the exact validated global output and unchanged exact-origin project output with absent previous state are the only skill exemptions. New actual-entrypoint tests cover authored native/shared/ancestor locations, mixed Pi selection, edited outputs, prior-file restoration rejection and legitimate retirement/idempotence. LEARNINGS and evidence capture the fix. However, the analogous native-agent global reuse shortcut still permits a retirement that restores a duplicate native identity.

### R2 — Do not restore a same-name native agent during global reuse

**What was wrong:** bin/build-install.py:417–419 validates the global native agent then continues without validating whether retiring the project agent restores another discoverable agent. The subsequent owned-output retirement restores its recorded previous state. A legitimate trusted prior baseline can therefore reappear under the same native name, leaving two active definitions after a successful sync. This fails native collision handling and the claimed safe retirement boundary.

**Production evidence:** In a disposable project, create valid `.codex/agents/build_os_developer.toml` with TOML name `build_os_developer`, description and developer_instructions. Record its trusted prior descriptor through the existing legacy-manifest fixture, then actual `build-config sync --project --harness codex --targets codex,pi` adopts it. Generate global output from outside the project through the actual global sync. The next actual project sync exits 0 (`activated: 21 operations`) and restores the prior project definition alongside the global `build_os_developer`. Actual diagnose lists six agents including that duplicated name and warns `duplicate native agent name build_os_developer`. The tree changed; no conflict prevented publication. The test uses existing supported trusted provenance, not fabricated adoption by filename.

**What to do:** Before the native global-reuse continue, validate the project role's retirement against the resulting discovery state. A same-name prior native definition must produce a pre-publication conflict while retaining all bytes; do not restore it into duplicate discovery, delete it or adopt it silently. Preserve valid unchanged-owned retirement with absent previous state and authored/edited agent protection. Reuse transaction ownership/provenance rather than a second policy mechanism.

**Files to check:** bin/build-install.py native role projection/global reuse, tests/test_codex_binding.py, bin/LEARNINGS.md, Task6 evidence.

**Re-verify:** Add an actual-entrypoint trusted-prior native role case asserting conflict and complete pre/post tree equality. Retain the existing safe project→global skills/policy/roles retirement and repeat tests, then run required scratch gates.

Exact bounded reproduction driver and sanitized result: `/private/var/folders/rx/wg0xtbrj3rd446j2_zcr37km0000gn/T/task6-rereview-yfoz_2qt/extra.py` and `extra-results.json`. No native paid call or Claude call was made. Native claims/root adjudication remain unchanged; R2 is a source behavior finding, not a telemetry dispute.

This is the second post-work attempt with a remaining source blocker. Return to the orchestrator's pause gate; this review does not authorize another automatic correction loop or PRD acceptance.

### Independent re-review checks

All required gates pass in `/private/var/folders/rx/wg0xtbrj3rd446j2_zcr37km0000gn/T/task6-rereview-yfoz_2qt`: **102/102 unittest methods in 151.165 seconds**, **92/92 hook assertions** (13/8/34/37), **2/2 byte-identical fixtures**, compilation of four Python executables/all tests, install.sh shell syntax and worktree whitespace. Driver/environment/results and logs 0–8 retain exact commands and zero exits, using the documented existing Python 3.14/PyYAML interpreter with fresh scratch roots and Git global/system configuration disabled. Five additional actual Python 3.9 legacy/missing-parser CLI checks independently passed (`old-python.py`, `old-python-results.json`). Correction-range whitespace passes. The additional native-agent retirement reproduction exposes R2 beyond these passing suites. Source/live configuration/commits/PRD were not edited; orchestration/model-ledger artifacts were preserved.

**Model:** Explicitly configured gpt-6.1-sol per reviewer dispatch; independent runtime identity telemetry unavailable.

**Signals:** REUSE; ITERATION_REQUIRED; OTHER (remaining native-agent retirement source blocker; pause gate).


## Post-work attempt 3 — APPROVED

**Final verdict: APPROVED**

Independently reviewed user-authorized correction a19939831aed55c666cccce735a72f795c8279ea against source baseline a106693 and tracking authorization 784bfd8, including the entire focused diff, correction prompt/sanity, pre-edit path audit, updated evidence/pause/working memory, prior review history and reviewer context. R1 and R2 are resolved; no remaining must-fix finding. Historical ITERATE verdicts remain above. No expertise profiles exist.

The correction checks all analogous consumers together: neutral SKILL global reuse, approve policy, native TOML reuse and common automatic selected-output retirement. Global reuse requires the exact canonical origin as well as expected owned/current descriptors. Shared can_retire/require_retirement require exact local origin, unchanged generated state and previous absent. The common retirement path derives expected origin from the scoped artifact path, independently of the stored label, protecting stale cross-family metadata. Unknown/authored/edited outputs and prior file/link/malformed/different-name states conflict before publication. The entire transaction remains planned/validated before staging or publication, so late retirement failure cannot publish earlier queued source updates. Native identity remains TOML name. This reuses existing transaction/provenance and adds no platform, parser or native runtime behavior.

Claude equal-model retirement and explicit remove/rollback remain outside the conservative automatic neutral reconciliation guard; their exact prior-state restoration semantics are preserved. LEARNINGS documents both the regression and missed-sibling-path audit. Installation documentation and evidence describe the actual conservative boundary. Saved before-fix output confirms ten faithful actual CLI subcases failed as (exit 0, tree changed), not setup failures. The final 9-method/97-scenario matrix exercises the required families, all five names, pure/mixed selection, provenance/current/prior variations, source propagation/late failure, safe retirement, rollback and Claude compatibility.

Independent required gates pass at `/private/var/folders/rx/wg0xtbrj3rd446j2_zcr37km0000gn/T/task6-attempt3-review-stvabv8g`: **111/111 unittest methods in 263.825 seconds**, **92/92 hook assertions** (13 isolation, 8 plan redirect, 34 worktree guard, 37 historical settings merge), **2/2 byte-identical round-trip fixtures**, Python compilation of four executables/all tests, install.sh syntax and worktree whitespace. Correction-range whitespace also passes. Existing documented Python 3.14/PyYAML interpreter reused with fresh scratch HOME/core/config/native/bin/bytecode and Git global/system configuration disabled; no dependency installed. Driver/environment/results and logs 0–8 retain exact commands and zero exits. **5/5 actual Python 3.9 legacy/missing-parser checks** passed independently (old-python.py/results).

Two additional bounded actual-CLI scenarios pass beyond the committed matrix: a provenance-backed prior native role file mode 0640 and an actual prior native-role symlink to a mode-0600 file both produce automatic project-sync conflict with complete tree equality; subsequent explicit project removal restores the exact prior file/link descriptor. `extra.py` and `extra-results.json` retain those cases. These validate both conservative reconciliation and the preserved explicit restoration boundary without synthetic prior-state changes.

Task6 native evidence/claim assessment from attempt 1 remains valid under the recorded root adjudication: explicit role-context worker/reviewer and operator handoffs are proven; native custom-file application/precedence remain unverified, effective identity absent, App/interception/automatic Git creation and blanket shipping unclaimed. This source-only correction changes none of those bindings or observations; no paid/native/Claude call was repeated. Accepted Task5 scope is unchanged. This approval does not promote those unverified sub-capabilities or authorize live activation.

Only this review artifact was written; no source/live settings/configuration, commit or PRD completion marking was performed. Existing orchestration prompt/sanity and Task7/8 changes were preserved.

**Model:** Explicitly configured gpt-6.1-sol per reviewer dispatch; independent runtime identity telemetry unavailable.

**Signals:** REUSE; BLOCKER_RESOLVED; OTHER (native capability scopes retained).
