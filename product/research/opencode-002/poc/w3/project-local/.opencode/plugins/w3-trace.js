// opencode-002 W3 POC: per-session model + lineage trace, and an optional child-model-override guard.
// Evidence, not config: for every model call it records the session, its parent, the agent, the model
// OpenCode put on the request (model.request / ws.send / http.request), and the model the VENDOR says
// served it (OpenAI: "model" in ws.receive response frames). Claude-side served model comes from the
// Claude Code subprocess transcript (drive.py), because the Claude Agent route has no wire hook here.
//
// W3_GUARD=off      record subagent calls only (detectability arm)
// W3_GUARD=enforce  reject any `subagent` call whose `model` is set and not in W3_ALLOW (comma list)
import { appendFileSync } from "node:fs"

const LEDGER = process.env.W3_LEDGER ?? "/dev/null"
const GUARD = process.env.W3_GUARD ?? "off"
const ALLOW = new Set((process.env.W3_ALLOW ?? "").split(",").filter(Boolean))
const log = (rec) => appendFileSync(LEDGER, JSON.stringify({ t: new Date().toISOString(), guard: GUARD, ...rec }) + "\n")
const ref = (m) => (m ? `${m.providerID}/${m.id}${m.variant ? "#" + m.variant : ""}` : undefined)

export default {
  id: "w3-trace",
  setup: async (ctx) => {
    log({ ev: "setup", allow: [...ALLOW] })
    const lineage = new Map()
    const info = async (sessionID) => {
      if (lineage.has(sessionID)) return lineage.get(sessionID)
      try {
        const s = await ctx.session.get({ sessionID })
        const v = { parentID: s.parentID ?? null, agent: s.agent, sessionModel: ref(s.model) }
        lineage.set(sessionID, v)
        return v
      } catch (err) {
        return { err: String(err) }
      }
    }

    await ctx.session.hook("experimental.step", async (e) => {
      log({ ev: "step", sessionID: e.sessionID, first: e.first, ...(await info(e.sessionID)) })
    })
    await ctx.session.hook("model.request", async (e) => {
      log({ ev: "model.request", sessionID: e.sessionID, agent: e.agent, kind: e.kind, model: ref(e.model),
            ...(await info(e.sessionID)) })
    })
    await ctx.session.hook("http.request", (e) => {
      log({ ev: "http.request", sessionID: e.sessionID, agent: e.agent, kind: e.kind, model: ref(e.model),
            host: (() => { try { return new URL(e.request.url).host } catch { return "?" } })() })
    })
    await ctx.session.hook("experimental.ws.send", (e) => {
      const m = e.frame.match(/"model"\s*:\s*"([^"]+)"/)
      let tools = null
      try {
        const j = JSON.parse(e.frame)
        const t = j.tools ?? j.response?.tools
        if (Array.isArray(t)) tools = t.map((x) => x.name ?? x.function?.name ?? x.type)
      } catch {}
      log({ ev: "ws.send", sessionID: e.sessionID, agent: e.agent, kind: e.kind, model: ref(e.model),
            wireModel: m ? m[1] : null, tools })
    })
    await ctx.session.hook("experimental.ws.receive", (e) => {
      if (!/"type"\s*:\s*"response\.(created|completed)"/.test(e.frame)) return
      const m = e.frame.match(/"model"\s*:\s*"([^"]+)"/)
      const ty = e.frame.match(/"type"\s*:\s*"(response\.[a-z]+)"/)
      log({ ev: "ws.receive", sessionID: e.sessionID, agent: e.agent, kind: e.kind, model: ref(e.model),
            servedModel: m ? m[1] : null, type: ty ? ty[1] : null })
    })
    await ctx.tool.hook("execute.before", async (e) => {
      if (e.tool !== "subagent") return
      const input = e.input ?? {}
      const rec = { ev: "subagent.call", sessionID: e.sessionID, agent: e.agent, callAgent: input.agent,
                    requestedModel: input.model ?? null, followup: input.sessionID ?? null }
      if (GUARD === "enforce" && input.model && !ALLOW.has(input.model)) {
        log({ ...rec, decision: "rejected" })
        throw new Error(`W3 guard: child model override "${input.model}" is not authorized for this run`)
      }
      log({ ...rec, decision: "allowed" })
    })
    await ctx.tool.hook("execute.after", (e) => {
      if (e.tool !== "subagent") return
      log({ ev: "subagent.result", sessionID: e.sessionID, status: e.status,
            child: e.status === "completed" ? e.result?.metadata?.sessionID ?? null : null,
            error: e.status === "error" ? String(e.error?.message ?? e.error) : null })
    })
  },
}
