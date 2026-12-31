import { spawnSync } from "node:child_process"
import { existsSync } from "node:fs"
import { homedir } from "node:os"
import { resolve } from "node:path"
import { fileURLToPath } from "node:url"

const root = fileURLToPath(new URL("../../", import.meta.url))

const marker = "linguistics-agents.private"

function hook(name, context, fields) {
  const result = spawnSync("Rscript", ["--vanilla", "tools/run.R", "hook", "pi"], {
    cwd: root, encoding: "utf8", timeout: 30000,
    input: JSON.stringify({ hook_event_name: name, ...context, ...fields })
  })
  if (result.error) throw result.error
  if (result.status !== 0) throw new Error(result.stderr.trim() || "The Pi project hook stopped unexpectedly.")
  return result.stdout.trim()
}

async function current(ctx, checkEndpoint = true) {
  const { model, sessionManager } = ctx
  const info = {
    cwd: ctx.cwd, session_id: sessionManager.getSessionId(),
    model: model?.provider && model.id ? model.provider + "/" + model.id : ""
  }
  if (checkEndpoint && info.model && model.api !== "pi-virtual") {
    info.provider = model.provider
    info.api = model.api
    const auth = await ctx.modelRegistry.getApiKeyAndHeaders(model)
    const azure = model.api === "azure-openai-responses" || model.provider === "azure"
    const overridden = azure && ["AZURE_OPENAI_BASE_URL", "AZURE_OPENAI_RESOURCE_NAME"]
      .some(key => auth.env?.[key] || process.env[key])
    if (auth.ok && !overridden) info.endpoint = auth.baseUrl || model.baseUrl
    else ctx.ui.notify("Cannot verify the model endpoint. Personal data remain restricted.", "warning")
  }
  return info
}

function toolPath(path, cwd, writing) {
  if (path?.startsWith("file://")) path = fileURLToPath(path)
  if (!path || writing) return path
  const home = path.startsWith("~/") || (process.platform === "win32" && path.startsWith("~\\"))
  const base = home ? homedir() : cwd
  const spelling = home ? path.slice(2) : path
  for (const value of new Set([spelling, spelling.replace(/\p{Zs}/gu, " ")])) {
    const nfd = value.normalize("NFD")
    for (const name of [value, value.replace(/ (AM|PM)\./gi, "\u202f$1."), nfd,
                        value.replaceAll("'", "’"), nfd.replaceAll("'", "’")]) {
      if (existsSync(resolve(base, name))) return resolve(base, name)
    }
  }
  return path
}

export default function setup(pi) {
  let approval
  let instructions
  let stopped = false
  let privateSession = false

  function stop(ctx, reason) {
    stopped = true
    ctx.abort()
    ctx.shutdown()
    ctx.ui.notify(reason, "error")
  }

  async function checked(ctx) {
    if (stopped) throw new Error("Private analysis has ended.")
    if (!approval) return current(ctx, false)
    try {
      const info = await current(ctx)
      if (stopped || Object.keys(approval).some(key => approval[key] !== info[key])) {
        throw new Error("The private Pi session changed. Close it before continuing.")
      }
      return { ...info, local_approval: approval }
    } catch (error) {
      stop(ctx, error.message)
      throw error
    }
  }

  pi.on("session_start", async (_, ctx) => {
    instructions = undefined
    approval = undefined
    try {
      privateSession = ctx.sessionManager.getEntries().some(entry => entry.type === "custom" && entry.customType === marker)
      if (ctx.mode === "tui" && ctx.hasUI) {
        const candidate = await current(ctx)
        const question = candidate.endpoint && hook("LocalAccess", candidate)
        if (question && await ctx.ui.confirm(question,
          candidate.model + " at " + new URL(candidate.endpoint).origin + "\n" +
          "Approve only if this model runs on this computer and the study allows access. " +
          "A server or proxy can forward requests. Tools and extensions can send data elsewhere. " +
          "Saved conversations may contain records. Never resume them with a remote model. " +
          "Approval lasts for this session only.")) {
          if (!privateSession) pi.appendEntry(marker, true)
          privateSession = true
          approval = candidate
        }
      }
      if (privateSession && !approval) throw new Error("Private history requires fresh local approval.")
      instructions = hook("SessionStart", await checked(ctx))
      ctx.ui.notify(instructions, "info")
    } catch (error) {
      stop(ctx, "Project startup failed. " + error.message)
    }
  })

  pi.on("input", () => stopped ? { action: "handled" } : undefined)
  pi.on("cache_warming_decision", () => privateSession ? { action: "stop" } : undefined)

  pi.on("before_agent_start", event => ({
    systemPrompt: event.systemPrompt + "\n" + (instructions || "Project startup failed. Do not use project files.")
  }))

  pi.on("tool_call", async (event, ctx) => {
    try {
      if (!instructions) throw new Error("Restart Pi after repairing the project hook.")
      if (privateSession && event.toolName === "codemode") {
        throw new Error("Code mode can call other models. Use the project tools directly.")
      }
      const { path, command, pattern, glob } = event.input
      const input = { path: toolPath(path, ctx.cwd, event.toolName === "write"), command, pattern, glob }
      hook("PreToolUse", await checked(ctx), { tool_name: event.toolName, tool_input: input })
    } catch (error) {
      return { block: true, reason: error.message }
    }
  })

  pi.on("before_provider_request", async (event, ctx) => {
    if (stopped) return {}
    if (!approval) return
    if (event.payload?.model && event.payload.model !== ctx.model?.id) {
      stop(ctx, "The request uses a different model.")
      return {}
    }
    try {
      await checked(ctx)
    } catch {
      return {}
    }
  })

  pi.on("session_shutdown", (event, ctx) => {
    if (approval && event.reason === "reload") stop(ctx, "Reload ends private analysis.")
  })

  pi.on("model_select", (_, ctx) => {
    if (approval) stop(ctx, "Model selection ends private analysis. Start a fresh session.")
  })

  for (const name of ["session_before_switch", "session_before_fork", "session_before_compact", "session_before_tree"]) {
    pi.on(name, (_, ctx) => {
      if (!privateSession) return
      ctx.ui.notify("Close the private session first.", "warning")
      return { cancel: true }
    })
  }

  pi.on("agent_end", async (_, ctx) => {
    if (!instructions || stopped) return
    try {
      const response = hook("Stop", await checked(ctx))
      if (response) ctx.ui.notify(JSON.parse(response).reason, "warning")
    } catch (error) {
      ctx.ui.notify(error.message, "error")
    }
  })
}
