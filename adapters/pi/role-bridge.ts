/** One native Pi subprocess per assigned role. No session/transcript storage. */
import { spawn, spawnSync } from "node:child_process";
import { existsSync, realpathSync, readFileSync } from "node:fs";
import { isAbsolute, join, relative, resolve } from "node:path";

export type Role = "developer" | "reviewer" | "orchestrator" | "gitboss" | "product-manager";
const ROLES: string[] = ["developer", "reviewer", "orchestrator", "gitboss", "product-manager"];
export interface RoleRequest {
  task: string;
  phase: "planning" | "execution";
  role: Role;
  workspace: string;
  base: string;
  branch: string;
  prompt: string;
  readFiles: string[];
}
export interface RoleResult {
  state: "COMPLETE" | "INCOMPLETE";
  task?: string;
  role?: string;
  workspace?: string;
  session?: string;
  configuredModel?: string;
  observedModel?: string;
  report?: unknown;
  output?: string;
  error?: string;
}
function git(cwd: string, ...args: string[]): string {
  const result = spawnSync("git", ["-C", cwd, ...args], { encoding: "utf8" });
  if (result.status !== 0) throw new Error(`Git identity unavailable: ${args.join(" ")}`);
  return result.stdout.trim();
}
export function validateRequest(value: unknown, currentWorkspace: string): RoleRequest {
  if (!value || typeof value !== "object" || Array.isArray(value)) throw new Error("Role request must be an object");
  const request = value as Record<string, unknown>;
  if (Object.keys(request).some(k => !["task", "phase", "role", "workspace", "base", "branch", "prompt", "readFiles"].includes(k))) throw new Error("Unknown role request field");
  for (const key of ["task", "workspace", "base", "branch", "prompt"]) {
    if (typeof request[key] !== "string" || !request[key].trim()) throw new Error(`Missing ${key}`);
  }
  if (request.phase !== "planning" && request.phase !== "execution") throw new Error("Select planning or execution phase explicitly");
  if (request.phase === "planning" && request.role === "developer") throw new Error("Developers require isolated execution phase");
  if (typeof request.role !== "string" || !ROLES.includes(request.role)) throw new Error("Use a known shared Build OS role");
  if (process.env.BUILD_OS_PI_ROLE_CHILD === "orchestrator" && !["developer", "reviewer"].includes(request.role)) throw new Error("Coordinator children are limited to sequential developer/reviewer assignments");
  if (!Array.isArray(request.readFiles) || !request.readFiles.length || request.readFiles.some(p => typeof p !== "string" || !isAbsolute(p) || !existsSync(p))) throw new Error("readFiles must contain existing absolute task/context paths");
  const result = request as unknown as RoleRequest;
  if (!isAbsolute(result.workspace) || realpathSync(result.workspace) !== realpathSync(currentWorkspace)) throw new Error("Assigned workspace must match the current absolute workspace");
  if (git(result.workspace, "rev-parse", "--show-toplevel") !== realpathSync(result.workspace)) throw new Error("Use the Git workspace root");
  if (result.phase === "execution") {
    const gitDir = realpathSync(git(result.workspace, "rev-parse", "--absolute-git-dir"));
    const commonDir = realpathSync(resolve(result.workspace, git(result.workspace, "rev-parse", "--git-common-dir")));
    if (gitDir === commonDir) throw new Error("Role execution requires an isolated linked worktree");
  }
  if (!/^[a-f0-9]{40,64}$/.test(result.base) || git(result.workspace, "rev-parse", result.base) !== result.base) throw new Error("Supply the intended committed base hash");
  git(result.workspace, "merge-base", "--is-ancestor", result.base, "HEAD");
  if (git(result.workspace, "branch", "--show-current") !== result.branch) throw new Error("Assigned branch does not match workspace");
  if (result.phase === "execution") {
    // The original workspace base anchors governing plan/PRD existence, not
    // every future review, correction or boundary. Existing context may evolve;
    // newly introduced ancillary context needs a committed HEAD presence proof.
    // Hotfix/review may have no PRD. Canonical callers own workflow lifecycle.
    for (const path of result.readFiles) {
      const local = relative(result.workspace, path);
      if (!local.startsWith("plans/")) continue;
      const recordedAt = (commit: string) => spawnSync("git", ["-C", result.workspace, "cat-file", "-e", `${commit}:${local}`], { stdio: "ignore" }).status === 0;
      if (recordedAt(result.base)) continue;
      if (["plan.md", "prd.md", "prd.json"].includes(local.split("/").at(-1) ?? "")) {
        throw new Error(`Initial governing planning context missing at original base: ${path}; restore the required planning evidence without changing the recorded base`);
      }
      if (!recordedAt("HEAD")) {
        throw new Error(`Commit required execution context before dispatch: ${path}; it is absent from original base and current HEAD. Keep the original base unchanged`);
      }
    }
    const prdPath = result.readFiles.find(p => p.endsWith("/prd.json"));
    if (result.role === "developer" && prdPath) {
      const prd = JSON.parse(readFileSync(prdPath, "utf8")) as { userStories?: { id?: unknown }[] };
      if (!Array.isArray(prd.userStories) || !prd.userStories.some(task => task.id === result.task)) throw new Error("Task is absent from assigned PRD");
    }
  }
  return result;
}
export function roleArguments(request: RoleRequest, core: string, model: string, parentModel?: string): string[] {
  const required = ["build/AGENTS.md", "build/standards/build-standards.md", `build/agents/${request.role}.md`, "build/runtime.md", "build/internals.md", "adapters/pi/README.md"].map(p => join(core, p));
  if (required.some(p => !existsSync(p))) throw new Error("Required core context missing; install a coherent Build OS snapshot");
  const prompt = `Select pi print, phase ${request.phase}. You are a fresh independent ${request.role} for task ${JSON.stringify(request.task)}.\nWorkspace ${request.workspace}; intended base ${request.base}; branch ${request.branch}. Verify actual tool cwd/Git root/branch/base before work.\nRead every absolute file: ${JSON.stringify([...required, ...request.readFiles])}.\nLoad project AGENTS/deeper guidance, memory/MEMORY.md, personal/project collaboration, component LEARNINGS, project-local persona under ${join(request.workspace, ".build/agents")} and up to three scope-matched expertise profiles under ${join(request.workspace, ".build/expertise")} using ${join(core, "build/internals.md")}. Missing required context is INCOMPLETE. ${request.phase === "execution" && request.role === "orchestrator" ? "You may call build_os_role sequentially for developer/reviewer PRD tasks with exact identity/context; no coordinator fanout." : "No further delegation."} Reviewer never implements and cannot review its own conversation. Do not approve plans or merge.\n${request.phase === "planning" ? "Planning is READ-ONLY. Root/base/branch were validated by the bridge; corroborate native context with read/ls. Return proposals to the parent for sanctioned plan/memory metadata writes; no code edits or approval. A draft plan or PRD need not exist yet." : "Execution requires actual tool cwd/Git identity before source work and an independently reported reviewed diff/commit."}\nAssignment (preserve verbatim):\n${request.prompt}\nReturn a final JSON object ONLY with task,phase,role,workspace,base,branch,state (COMPLETE or INCOMPLETE),checks (array),summary (nonempty string). Use these exact assigned identities, but verify them through actual tools first. Include review verdict and reviewed diff/commit in summary for reviewer. Missing checks/report or inability to verify is INCOMPLETE.`;
  const args = ["--print", "--mode", "json", "--no-session", "--no-extensions", "--extension", join(core, "adapters/pi/extension.ts"), "--no-mcp", "--no-skills", "--no-prompt-templates", "--no-themes", "--no-context-files"];
  if (request.phase === "planning") {
    args.push("--tools", "read,grep,find,ls");
  }
  if (model !== "inherit") args.push("--model", model);
  else {
    if (!parentModel || !/^[^/\s]+\/[^\s:]+$/.test(parentModel)) throw new Error("Parent native model identity unavailable; explicit separate-session handoff required");
    args.push("--models", parentModel); // Native fresh-session scope, not a role override.
  }
  return [...args, "--", prompt];
}
export function collectResult(request: RoleRequest, stdout: string, code: number | null, model: string): RoleResult {
  const result: RoleResult = { state: "INCOMPLETE", task: request.task, role: request.role, workspace: request.workspace, configuredModel: model, output: stdout };
  try {
    const events = stdout.split("\n").filter(Boolean).map(line => JSON.parse(line) as Record<string, unknown>);
    const header = events[0];
    if (header?.type !== "session" || typeof header.id !== "string" || header.cwd !== realpathSync(request.workspace)) throw new Error("Missing/mismatched native session header");
    result.session = header.id;
    const settled = events.filter(e => e.type === "agent_settled").at(-1);
    if (code !== 0 || !settled || settled.aborted !== false) throw new Error("Worker failed/cancelled or did not settle; inspect preserved output");
    const messages = events.filter(e => e.type === "message_end").map(e => e.message).filter((m): m is Record<string, unknown> => !!m && typeof m === "object");
    const message = messages.filter(m => m.role === "assistant").at(-1);
    if (!message || message.stopReason === "error" || message.stopReason === "aborted" || !Array.isArray(message.content)) throw new Error("Missing successful final assistant report");
    if (typeof message.provider === "string" && typeof message.model === "string") result.observedModel = `${message.provider}/${message.model}`;
    const text = message.content.filter((c): c is {type: string; text: string} => !!c && c.type === "text" && typeof c.text === "string").map(c => c.text).join("\n");
    const report = JSON.parse(text) as Record<string, unknown>;
    result.report = report;
    for (const field of ["task", "phase", "role", "workspace", "base", "branch"] as const) if (report[field] !== request[field]) throw new Error(`Report ${field} mismatch`);
    if (report.state !== "COMPLETE" || !Array.isArray(report.checks) || !report.checks.length || typeof report.summary !== "string" || !report.summary.trim()) throw new Error("Missing complete report/checks; obtain an independent valid report before continuing");
    result.state = "COMPLETE";
  } catch (error) { result.error = error instanceof Error ? error.message : "Invalid native output"; }
  return result;
}
export async function runRole(value: unknown, workspace: string, core: string, parentModel?: string, signal?: AbortSignal): Promise<RoleResult> {
  let request: RoleRequest;
  try { request = validateRequest(value, workspace); } catch (error) { return { state: "INCOMPLETE", error: String(error) }; }
  try {
    const python = process.env.BUILD_OS_PYTHON || "python3";
    const resolved = spawnSync(python, [join(core, "bin/build-config"), "--harness", "pi", "role", request.role], { cwd: workspace, encoding: "utf8" });
    const model = resolved.status === 0 ? resolved.stdout.trim() : "inherit";
    if (!model || (model !== "inherit" && !/^[^/\s]+\/[^\s:]+$/.test(model))) throw new Error("Invalid model resolver output; retry with valid catalog/config or inherit");
    const args = roleArguments(request, core, model, parentModel);
    if (signal?.aborted) return { state: "INCOMPLETE", error: "Cancelled before spawn" };
    return await new Promise(resolveResult => {
      // Only the outer invocation creates/owns a POSIX group. Its coordinator's
      // developer/reviewer joins that group, so killing the coordinator cannot
      // strand a separately detached role. No caller-supplied group ID is used.
      const ownsGroup = process.platform !== "win32" && process.env.BUILD_OS_PI_ROLE_CHILD !== "orchestrator";
      const child = spawn(process.env.BUILD_OS_PI_EXECUTABLE || "pi", args, { cwd: workspace, env: { ...process.env, BUILD_OS_PI_ROLE_CHILD: request.phase === "execution" ? request.role : "planning" }, detached: ownsGroup, stdio: ["ignore", "pipe", "pipe"] });
      let stdout = "", stderr = "", cancelled = false;
      let cleanupError: string | undefined;
      const graceMs = 500;
      let deadline: number | undefined;
      let forceTimer: ReturnType<typeof setTimeout> | undefined;
      const stopOwned = (terminationSignal: "SIGTERM" | "SIGKILL") => {
        try {
          if (ownsGroup && child.pid) process.kill(-child.pid, terminationSignal);
          else child.kill(terminationSignal); // Nested PID is not a group leader.
        } catch (error) {
          if (!(error instanceof Error && "code" in error && error.code === "ESRCH")) cleanupError = String(error);
        }
      };
      const groupAlive = () => {
        if (!ownsGroup || !child.pid) return false;
        try { process.kill(-child.pid, 0); return true; }
        catch (error) {
          if (!(error instanceof Error && "code" in error && error.code === "ESRCH")) cleanupError = String(error);
          return false;
        }
      };
      const cancel = () => {
        cancelled = true;
        deadline = Date.now() + graceMs;
        stopOwned("SIGTERM"); // Let native Pi clean its tracked shell groups.
        forceTimer = setTimeout(() => stopOwned("SIGKILL"), graceMs);
      };
      signal?.addEventListener("abort", cancel, { once: true });
      if (signal?.aborted) cancel();
      child.stdout.on("data", data => { stdout += data.toString(); });
      child.stderr.on("data", data => { stderr += data.toString(); });
      child.on("error", error => { signal?.removeEventListener("abort", cancel); resolveResult({ state: "INCOMPLETE", error: `Pi unavailable: ${error.message}; install pinned 1.5.0 or complete separate native handoff` }); });
      child.on("close", async code => {
        signal?.removeEventListener("abort", cancel);
        const abandonedRoles = !cancelled && groupAlive();
        // Also clean joined roles if a coordinator crashes/exits without
        // awaiting them. The group remains ours after its leader exits.
        if (ownsGroup && groupAlive()) {
          if (!cancelled) { deadline = Date.now() + graceMs; stopOwned("SIGTERM"); }
          while (groupAlive() && Date.now() < (deadline ?? 0)) await new Promise(done => setTimeout(done, 10));
          if (groupAlive()) stopOwned("SIGKILL");
          const reapDeadline = Date.now() + graceMs;
          while (groupAlive() && Date.now() < reapDeadline) await new Promise(done => setTimeout(done, 10));
          if (groupAlive()) cleanupError = "owned role group termination could not be confirmed";
        }
        if (forceTimer) clearTimeout(forceTimer);
        const result = collectResult(request, stdout, code, model);
        const selected = model === "inherit" ? parentModel : model;
        if (result.observedModel && result.observedModel !== selected) {
          result.state = "INCOMPLETE";
          result.error = "Native reported model differs from requested role/inherited scope; stop before dependent work";
        }
        if (cancelled || cleanupError || abandonedRoles) {
          result.state = "INCOMPLETE";
          result.error = cleanupError ? `Role cleanup failed: ${cleanupError}; stop and reconcile owned processes` : cancelled ? "Cancelled; owned role process stopped" : "Coordinator exited with active owned roles; stopped before dependent work";
        }
        if (stderr) result.output = `${stdout}\nDiagnostics:\n${stderr}`;
        resolveResult(result);
      });
    });
  } catch (error) { return { state: "INCOMPLETE", error: String(error), task: request.task, workspace }; }
}

/** Native event decoder delegates decisions to the existing shared shell policy. */
export function policyDecision(toolName: string, value: unknown, cwd: string, core: string): { decision: string; reason: string } | undefined {
  if (!value || typeof value !== "object") return;
  const input = value as Record<string, unknown>;
  let hook: string, nativeInput: Record<string, string>, tool: string;
  if ((toolName === "write" || toolName === "edit") && typeof input.path === "string") {
    hook = "isolation-guard"; tool = toolName === "write" ? "Write" : "Edit";
    nativeInput = { file_path: isAbsolute(input.path) ? input.path : join(cwd, input.path) };
  } else if (toolName === "bash" && typeof input.command === "string") {
    hook = "worktree-guard"; tool = "Bash"; nativeInput = { command: input.command };
  } else return;
  const result = spawnSync("bash", [join(core, `build/hooks/${hook}.sh`)], { cwd, input: JSON.stringify({ tool_name: tool, tool_input: nativeInput, cwd }), encoding: "utf8" });
  if (result.status !== 0 || !result.stdout.trim()) return;
  try {
    const decision = JSON.parse(result.stdout).hookSpecificOutput;
    if (["ask", "deny"].includes(decision?.permissionDecision) && typeof decision.permissionDecisionReason === "string") return { decision: decision.permissionDecision, reason: decision.permissionDecisionReason };
  } catch { return; }
}
