## Review: Task 7 — Pi adapter and minimal role bridge

**Source verdict: ITERATE**

**Overall Task7: INCOMPLETE / experimental.** The external authenticated native gap is separate from the source blocker below. No PRD completion or native acceptance is granted.

Reviewed e517b362c6c29b666d87beadac3436c27b385b7f against c3ac51c: all changed source/tests/docs, the entire Task7 prompt including root rulings, evidence and sanitized native results, PRD/working memory, Layers1–3 reviewer guidance and component LEARNINGS. No expertise profiles exist. No deleted files occur in this range.

### R1 — Cancellation leaves a nested developer/reviewer alive

**What was wrong:** adapters/pi/role-bridge.ts:118 creates every role subprocess with detached:true on POSIX. Lines120–126 cancel only that process group, then report that the child process group stopped. The supported execution orchestrator can itself call runRole for a developer/reviewer; that nested role starts another detached process group. Killing the coordinator group bypasses its cancellation handlers and leaves the nested source-writing worker alive after the parent reports INCOMPLETE. This violates the explicit cancellation/child-cleanup requirement and sequential role ownership.

**Production evidence:** A fully scratch test invokes the actual runRole twice: the outer request is an execution orchestrator; its native fixture calls the same production runRole for a developer, whose fixture records its PID and waits. The outer AbortController cancels after two seconds. The outer bridge returns INCOMPLETE with error "Cancelled; child process group stopped", while os.kill(nestedPid,0) still succeeds. The reviewer explicitly killed that scratch orphan process group afterward. This is a deterministic process-ownership reproduction with native fixtures, not authenticated Pi evidence. Driver/result are nested-cancel.py and nested-cancel-result.json under the independent gate root recorded below.

**What to do:** Keep supported nested worker/reviewer processes under the top-level cancellation owner, or add an equivalently bounded cancellation propagation mechanism that survives coordinator termination. Preserve both root-coordinator cancellation and cancellation of an individual nested worker/reviewer. Merely setting detached:false while still calling kill(-child.pid) is invalid when that PID is not a process-group leader. Scope ownership to this role invocation/process group; do not accept arbitrary caller-supplied PIDs or introduce a global registry, daemon or durable runtime. State ordinary native-tool descendant limits honestly. Never report complete cancellation while a descendant role continues writing.

**Files to check:** adapters/pi/role-bridge.ts process-group/cancellation handling; tests/test_pi_binding.py; adapters/pi/README.md and nearest LEARNINGS/evidence as appropriate.

**Re-verify:** Add a production two-level orchestrator→developer/reviewer cancellation regression that proves all descendant PIDs stop and no delayed write occurs after cancellation returns. Also exercise nested-worker cancellation independently of root-coordinator cancellation; retain single-role cancellation and no-recursive-coordinator behavior, then rerun required scratch gates and independent review.

### Other source and claim assessment

The all-five-role phase/readlist interface preserves canonical lifecycle ownership: planning uses read-only tools before PRD/worktree requirements, execution validates linked workspace/base/branch and applicable supplied planning context, hotfix need not invent PRD files. Fresh role subprocesses validate native header, final identity/report/checks and settlement; parent provider/id scope is distinct from configured role override, and unknown parent or observed mismatch blocks. Gitboss remains a checks/report worker; COMPLETE never grants user intent or merge permission. The minimal extension has concrete role and shared policy callers without a production SDK, transcript backend or fleet platform.

Shared skill content remains neutral, approve gets portable explicit-only metadata, and Pi-native discovery paths join the complete collision scan before global reuse. No discoverable extension wrapper or new retirement family is introduced; snapshot opt-in loading reuses captured inputs and accepted ownership/origin/current/prior-state safety. Existing explicit remove/rollback and Claude restoration semantics remain separate.

The evidence correctly distinguishes fully scratch CLI/TUI/load/trust/discovery/header/default-conflict/installed-snapshot checks from the private API zero-resource control. The initial real-HOME help incident and unknown complete prior mutation/settings state are disclosed; no preservation/cleanup baseline is invented. One owning Anthropic readiness failed invalid_grant at zero usage. No review auth call, retry, login, secret access or cleanup occurred. Authenticated independent worker/reviewer, accepted canonical approval update and actual model-origin tool policy remain mandatory INCOMPLETE. Discovery-only verification and shippingVerified:false do not convert that gap into a native pass. Source correction does not authorize repeating paid/auth scenarios.

### Independent quality gates

Required independent scratch gates pass at `/private/var/folders/rx/wg0xtbrj3rd446j2_zcr37km0000gn/T/task7-independent-review-h25onr6q`: **123/123 unittest methods in272.794s**, **92/92 hook assertions** (13 isolation/8 plan redirect/34 worktree guard/37 settings merge), **2/2 byte-identical round-trip fixtures**, Python compilation of four executables/all tests, install.sh syntax and worktree whitespace. Commit-range whitespace passes. **5/5 actual Python3.9 legacy/missing-parser checks** pass independently, as does strict TypeScript against installed Pi1.5 declarations using the existing scratch TypeScript5.9.3 toolchain. Driver/environment/results, logs0–8, old-python.py/results and typecheck configuration/log retain exact checks. Existing documented Python3.14/PyYAML and Python3.9 interpreters were reused; all installation/native roots were scratch and no dependency was installed. No native inference/authentication was repeated.

The additional two-level production cancellation reproduction exposes R1 beyond the passing suite. Green single-level checks do not establish descendant cleanup. Its scratch fixture imports the actual bridge for both levels and preserves no user credentials or live resources. No source correction was made during review.

Only this review artifact was written in the repository. No source/live settings/configuration, commit or PRD marking was performed.

**Model:** Explicitly configured gpt-6.1-sol per reviewer dispatch; independent runtime identity telemetry unavailable.

**Signals:** REUSE; ITERATION_REQUIRED; OTHER (nested cancellation source blocker; external native evidence remains incomplete).


## Post-work attempt 2 — SOURCE APPROVED

**Source verdict: SOURCE APPROVED**

**Overall Task7 remains INCOMPLETE / experimental.** Authenticated independent worker/reviewer, positive canonical approval and actual model-origin policy evidence remain pending behind the disclosed invalid_grant prerequisite. This is source acceptance only, with no PRD marking or full-shipping claim.

Independently reviewed correction74c019f1efcd8e587a61b47dce96af75565c4487 atop e517b362, the entire correction prompt/root refinements, changed source/tests/docs, updated evidence and original review. R1 and root R2 are resolved; no remaining source must-fix finding. Historical ITERATE findings remain above.

The outer invocation now owns one POSIX process group and nested roles join it. Root cancellation addresses its actual owned group; individual nested cancellation addresses its spawned child PID, avoiding the invalid negative nonleader-PID shortcut. TERM allows Pi's native managed-shell shutdown before bounded KILL escalation. Completion waits for owned-group cleanup outcome; cleanup failure and a coordinator abandoning active roles force INCOMPLETE. Identity is derived from actual spawned processes, with no arbitrary PID input, global registry, daemon or durable subsystem. The saved hierarchy tests cover developer/reviewer at both cancellation levels, ignored TERM, premature coordinator COMPLETE, all recorded role PIDs stopped and absent delayed writes. Existing flat cancellation and coordinator fanout restrictions remain enabled.

Execution isolation now canonicalizes actual Git-dir and common-dir and requires distinct structural identity; an ordinary checkout named worktrees cannot qualify. Genuine linked execution and read-only planning on main retain their accepted behavior. No shared policy, canonical workflow, model/report/context contract or installer retirement behavior was redesigned.

The pinned native managed-shell result separately reports stopped native Pi, Bash and sleep PIDs with no delayed write under production runRole cancellation. This is unauthenticated public-tool shutdown evidence, not hosted workflow/policy proof. Arbitrary escaped/daemonized descendants, Windows containment and authenticated model-origin cancellation remain explicitly limited. No native/auth probe was repeated during this re-review.

### Independent re-review checks

Final independent required gates pass under `/private/var/folders/rx/wg0xtbrj3rd446j2_zcr37km0000gn/T/task7-correction-review-31sdwyx3`: **128/128 unittest methods in309.756s**, **92/92 hook assertions** (13 isolation/8 plan redirect/34 worktree guard/37 settings merge), **2/2 byte-identical round-trip fixtures**, Python compilation of four executables/all tests, install.sh syntax and whitespace. Correction-range whitespace also passes. **5/5 actual Python3.9 legacy/missing-parser checks** and strict TypeScript5.9.3 against pinned Pi1.5 native declarations pass independently. Existing documented scratch interpreters/toolchains were reused with fresh HOME/core/config/native/bin/bytecode roots and disabled Git global/system configuration; no dependency was installed. driver.py/environment.json/results.json and logs0–8, old-python.py/results and typecheck configuration/log retain exact commands/exits.

Two additional production edge rows pass beyond the committed matrix: a coordinator exits with crash code17 while a TERM-ignoring nested developer or reviewer remains active. Both return INCOMPLETE, stop every recorded process and prevent delayed writes. extra-crash.py/results preserve these rows. The first extra-driver attempt had an indentation error before any fixture/process was created; it was corrected as a reviewer script setup issue, not a source failure. No source was edited.

Only this review artifact was written in the repository. No source/live configuration, commit, credentials, native authentication or PRD status was changed. The initial real-HOME startup incident and unknown prior state remain disclosed, with no speculative cleanup.

**Model:** Explicitly configured gpt-6.1-sol per reviewer dispatch; independent runtime identity telemetry unavailable.

**Signals:** REUSE; BLOCKER_RESOLVED; OTHER (source accepted, mandatory authenticated native acceptance remains incomplete).
