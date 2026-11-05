/** Thin workflow/role/policy binding; Pi continues to own TUI and history. */
import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";
import { Type } from "typebox";
import { readFileSync } from "node:fs";
import { homedir } from "node:os";
import { join, resolve } from "node:path";
import { runRole, policyDecision } from "./role-bridge.ts";

export default function buildOS(pi: ExtensionAPI): void {
  const core = resolve(process.env.BUILD_OS_HOME || join(homedir(), ".local/share/build-os"));
  let busy = false;
  // This command is never registered as an LLM tool. Native resource trust is
  // separate from the explicit interactive confirmation of the current plan.
  pi.registerCommand("build-os-approve", {
    description: "Confirm approval of the named current Build OS plan (user only)",
    handler: async (args, ctx) => {
      if (ctx.mode !== "tui" || !ctx.hasUI || !/^[a-z0-9][a-z0-9-]*$/.test(args.trim())) {
        ctx.ui.notify("INCOMPLETE: use /build-os-approve SLUG in the interactive TUI; plan approval requires direct user confirmation.", "warning");
        return;
      }
      const path = join(ctx.cwd, "plans", args.trim(), "plan.md");
      let planBytes: Buffer;
      try { planBytes = readFileSync(path); } catch { ctx.ui.notify(`INCOMPLETE: missing plan ${path}`, "error"); return; }
      const plan = planBytes.toString("utf8");
      const confirmed = await ctx.ui.confirm("Approve Build OS plan?", `${path}\n\n${plan}`);
      if (confirmed !== true) return;
      try {
        if (!readFileSync(path).equals(planBytes)) throw new Error("plan changed");
      } catch {
        ctx.ui.notify(`INCOMPLETE: plan changed or became unavailable during confirmation: ${path}; obtain fresh confirmation.`, "warning");
        return;
      }
      const confirmation = { mode: ctx.mode, hasUI: ctx.hasUI, confirmed, command: `/build-os-approve ${args.trim()}`, planPath: path };
      // Send exact approved content so a subsequent edit cannot silently change
      // the decision target. Canonical approve still validates lifecycle/status.
      pi.sendUserMessage(`Select pi interactive. Native adapter-observed confirmation context: ${JSON.stringify(confirmation)}. This command handler already obtained the user's Yes through native ctx.ui.confirm after checking the TUI context. This is the selected adapter's Confirm intent outcome for this exact plan; it is not model-authored approval or native process --approve resource trust. A shell tool's tty describes only that subprocess, not the native session UI or this completed confirmation; do not use shell tty checks to replace the observed native context. Re-read ${path} and stop if it differs from the following approved bytes. Load ${join(core, "commands/approve.md")} and apply status/menu only, then stop.\n${plan}`);
    },
  });
  if (!process.env.BUILD_OS_PI_ROLE_CHILD || process.env.BUILD_OS_PI_ROLE_CHILD === "orchestrator") pi.registerTool({
    name: "build_os_role",
    label: "Build OS independent role",
    description: "Run one separate shared-role Pi process in the current isolated worktree; an INCOMPLETE result blocks dependent work.",
    parameters: Type.Object({ task: Type.String(), phase: Type.Union([Type.Literal("planning"), Type.Literal("execution")]), role: Type.Union([Type.Literal("developer"), Type.Literal("reviewer"), Type.Literal("orchestrator"), Type.Literal("gitboss"), Type.Literal("product-manager")]), workspace: Type.String(), base: Type.String(), branch: Type.String(), prompt: Type.String(), readFiles: Type.Array(Type.String(), { minItems: 1 }) }),
    async execute(_id, params, signal, _update, ctx) {
      if (busy) return { content: [{ type: "text", text: "INCOMPLETE: another Build OS role is running; wait for it." }], details: { state: "INCOMPLETE" }, isError: true };
      busy = true;
      try { const result = await runRole(params, ctx.cwd, core, ctx.model ? `${ctx.model.provider}/${ctx.model.id}` : undefined, signal); return { content: [{ type: "text", text: JSON.stringify(result) }], details: result, isError: result.state !== "COMPLETE" }; }
      finally { busy = false; }
    },
  });
  pi.on("tool_call", async (event, ctx) => {
    const decision = policyDecision(event.toolName, event.input, ctx.cwd, core);
    if (decision?.decision === "deny") return { block: true, reason: decision.reason };
    if (decision?.decision === "ask") {
      const ok = ctx.hasUI && await ctx.ui.confirm("Build OS source isolation", decision.reason);
      if (!ok) return { block: true, reason: `${decision.reason} INCOMPLETE: enter the approved isolated workspace or obtain interactive tool confirmation; tool confirmation does not approve a plan.` };
    }
  });
}
