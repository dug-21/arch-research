// opencode-002 W5: Unimatrix adapter plugin for OpenCode v2.6.7 (native v2 server plugin).
// Grown from the W2 injection plugin (poc/w2/project/.opencode/plugins/unimatrix-inject.js). Two jobs:
//
// 1. Telemetry parity (W1 F7): maps OpenCode plugin hooks onto the 8 Claude Code hook events and hands each one
//    to the OFFICIAL Unimatrix hook client (`unimatrix hook <Event> --provider opencode`), which resolves the
//    store from UNIMATRIX_BUNDLE (pinned cert, bearer) exactly as it does for Claude Code. No store logic here.
//      SessionStart        <- first experimental.step of a root session
//      UserPromptSubmit    <- admission / resume / post-compaction step of a root session (stdout = retrieval)
//      SubagentStart       <- first experimental.step of a child session        (stdout = retrieval)
//      PreToolUse          <- tool execute.before, context_cycle only (Claude Code matcher parity)
//      PostToolUse(Failure)<- tool execute.after, completed / error
//      PreCompact          <- session compaction hook
//      Stop                <- experimental.idle
//    Child events carry the ROOT session id plus extra.agent_type, as Claude Code subagent hooks do.
//    Every event carries model_id = "<providerID>/<modelID>" and extra.harness = "opencode".
//
// 2. Context delivery (W2 placement): whatever the hook client prints for UserPromptSubmit / SubagentStart is real
//    testplatform retrieval. It is pushed onto event.messages with a fresh canary (W2 commitment scheme: only
//    sha256(canary) is ledgered). UMX_W5_MODE=off computes + ledgers but injects nothing (control).
import { createHash, randomBytes } from "node:crypto"
import { appendFileSync } from "node:fs"
import { spawn } from "node:child_process"

const MODE = process.env.UMX_W5_MODE ?? "on"
const LEDGER = process.env.UMX_W5_LEDGER ?? "/dev/null"
const UMX = process.env.UMX_W5_BIN ?? `${process.env.HOME}/.unimatrix/bin/unimatrix`
const BOOT = process.env.UMX_W5_BOOT ?? String(Date.now())
const BOOT_MS = Date.now()
const PREFIX = { admission: "ADM", child: "CHD", resume: "RES", postcompact: "PCP" }
const canary = (phase) => `UMX-${PREFIX[phase]}-${randomBytes(6).toString("hex")}`
const sha = (v) => createHash("sha256").update(v).digest("hex")
const log = (rec) => appendFileSync(LEDGER, JSON.stringify({ t: new Date().toISOString(), boot: BOOT, mode: MODE, ...rec }) + "\n")

let chain = Promise.resolve() // serialise hook-client calls so event order is preserved
function hook(event, input, dir) {
  const run = () =>
    new Promise((resolve) => {
      const t0 = Date.now()
      const p = spawn(UMX, ["hook", event, "--provider", "opencode"], { cwd: dir, env: process.env })
      let out = "", err = ""
      p.stdout.on("data", (d) => (out += d))
      p.stderr.on("data", (d) => (err += d))
      p.on("close", (rc) => {
        log({ ev: "hook", event, session_id: input.session_id, agent_type: input.agent_type, model_id: input.model_id,
              tool: input.tool_name, rc, ms: Date.now() - t0, out_bytes: out.length, out_ids: [...new Set(out.match(/id:(\d+)/g) ?? [])],
              err: err.replace(/[0-9a-f]{64}/g, "<redacted>").slice(0, 300) })
        resolve(out)
      })
      p.on("error", (e) => { log({ ev: "hook-spawn-error", event, err: String(e) }); resolve("") })
      p.stdin.end(JSON.stringify({ hook_event_name: event, ...input }))
    })
  const next = chain.then(run)
  chain = next.catch(() => {})
  return next
}

export default {
  id: "unimatrix-w5",
  setup: async (ctx) => {
    const dir = ctx.location?.directory ?? process.cwd()
    const info = new Map() // sessionID -> {parentID, root, agent, model_id, created}
    const seen = new Set(), compacted = new Set(), done = new Set(), prompts = new Map()
    log({ ev: "setup", location: dir })

    async function meta(sessionID) {
      if (info.has(sessionID)) return info.get(sessionID)
      let s
      try { s = await ctx.session.get({ sessionID }) } catch (e) { log({ ev: "get-failed", sessionID, err: String(e) }) }
      const m = s?.model
      const model_id = m ? `${m.providerID ?? m.provider ?? "?"}/${m.modelID ?? m.id ?? m.model ?? "?"}` : null
      const parentID = s?.parentID ?? null
      const root = parentID ? (await meta(parentID)).root : sessionID
      const r = { parentID, root, agent: s?.agent ?? null, model_id, created: s?.time?.created ?? null }
      info.set(sessionID, r)
      return r
    }
    // Non-named HookInput keys are TOP-LEVEL (the hook client folds every unnamed key into `extra` itself).
    const base = (m, sessionID, extra = {}) => ({
      session_id: m.root, cwd: dir, provider: "opencode",
      harness: "opencode", opencode_session: sessionID, model_id: m.model_id, ...(m.parentID ? { agent_type: m.agent } : {}), ...extra,
    })

    await ctx.session.hook("prompt", (e) => {
      try { prompts.set(e.sessionID, JSON.stringify(e.prompt).slice(0, 4000)) } catch {}
    })
    await ctx.session.hook("context", (e) => {
      // refresh served-model attribution per request (an override or fallback changes it)
      const r = info.get(e.sessionID)
      const model_id = `${e.model?.providerID}/${e.model?.modelID ?? e.model?.id}`
      if (r && r.model_id !== model_id) { log({ ev: "model-change", sessionID: e.sessionID, from: r.model_id, to: model_id }); r.model_id = model_id }
    })
    await ctx.session.hook("compaction", async (e) => {
      compacted.add(e.sessionID)
      const m = await meta(e.sessionID)
      hook("PreCompact", base(m, e.sessionID), dir)
    })
    await ctx.session.hook("experimental.idle", async (e) => {
      const m = await meta(e.sessionID)
      hook("Stop", base(m, e.sessionID), dir)
    })
    await ctx.tool.hook("execute.before", async (e) => {
      if (!/context_cycle$/.test(e.tool)) return
      const m = await meta(e.sessionID)
      await hook("PreToolUse", { ...base(m, e.sessionID, { tool_name: "mcp__unimatrix__context_cycle", tool_input: e.input, opencode_tool: e.tool }) }, dir)
    })
    await ctx.tool.hook("execute.after", async (e) => {
      const m = await meta(e.sessionID)
      const tn = e.tool.startsWith("unimatrix_") ? `mcp__unimatrix__${e.tool.slice(10)}` : e.tool
      let resp
      try { resp = e.status === "completed" ? JSON.stringify(e.result).slice(0, 2000) : String(e.error?.message ?? e.error).slice(0, 2000) } catch {}
      hook(e.status === "completed" ? "PostToolUse" : "PostToolUseFailure",
           base(m, e.sessionID, { tool_name: tn, tool_input: e.input, tool_response: resp, opencode_tool: e.tool }), dir)
    })

    await ctx.session.hook("experimental.step", async (e) => {
      const m = await meta(e.sessionID)
      let phase
      if (compacted.has(e.sessionID)) phase = "postcompact"
      else if (!seen.has(e.sessionID) && m.parentID) phase = "child"
      else if (!seen.has(e.sessionID)) phase = "admission"
      const first = !seen.has(e.sessionID)
      seen.add(e.sessionID)
      log({ ev: "step", sessionID: e.sessionID, first: e.first, parentID: m.parentID, root: m.root, agent: m.agent, model_id: m.model_id, phase: phase ?? null })
      if (!phase || done.has(`${e.sessionID}|${phase}`)) return
      done.add(`${e.sessionID}|${phase}`)
      compacted.delete(e.sessionID)
      if (first && !m.parentID) await hook("SessionStart", base(m, e.sessionID), dir)
      const prompt = prompts.get(e.sessionID) ?? ""
      const retrieved = phase === "child"
        ? await hook("SubagentStart", base(m, e.sessionID, { prompt_snippet: prompt.slice(0, 500) }), dir)
        : await hook("UserPromptSubmit", { ...base(m, e.sessionID), prompt }, dir)
      const value = canary(phase)
      log({ ev: MODE === "on" ? "inject" : "control-withheld", sessionID: e.sessionID, phase, commitment: sha(value),
            payload_sha256: sha(retrieved), payload_bytes: retrieved.length, payload_ids: [...new Set(retrieved.match(/id:(\d+)/g) ?? [])] })
      if (MODE !== "on") return
      e.messages.push({
        text:
          `<unimatrix-context source="unimatrix-w5" phase="${phase}">\n` +
          (retrieved.trim() ? retrieved.trim() + "\n" : "(no Unimatrix entries matched)\n") +
          `UNIMATRIX_CANARY=${value}\n` +
          `</unimatrix-context>`,
        metadata: { source: "unimatrix-w5", phase },
      })
    })
  },
}
