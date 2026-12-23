// opencode-002 W3 local path: wire capture for HTTP (openai-compatible) providers, e.g. Ollama.
// http.request: model + tool names from the outbound JSON body. http.response: model the SERVER put in its
// response (SSE chunks / JSON body), plus the response's x-ollama-* style headers if any. Read-only: clones only.
import { appendFileSync } from "node:fs"
const LEDGER = process.env.W3_LEDGER ?? "/dev/null"
const log = (rec) => appendFileSync(LEDGER, JSON.stringify({ t: new Date().toISOString(), ...rec }) + "\n")
const ref = (m) => (m ? `${m.providerID}/${m.id}${m.variant ? "#" + m.variant : ""}` : undefined)
export default {
  id: "w3l-http",
  setup: async (ctx) => {
    await ctx.session.hook("http.request", async (e) => {
      let wireModel = null, tools = null, host = "?"
      try { host = new URL(e.request.url).host } catch {}
      try {
        const j = JSON.parse(await e.request.clone().text())
        wireModel = j.model ?? null
        if (Array.isArray(j.tools)) tools = j.tools.map((x) => x.function?.name ?? x.name ?? x.type)
      } catch {}
      log({ ev: "http.send", sessionID: e.sessionID, agent: e.agent, kind: e.kind, model: ref(e.model), host, wireModel, tools })
    })
    await ctx.session.hook("http.response", (e) => {
      const base = { ev: "http.receive", sessionID: e.sessionID, agent: e.agent, kind: e.kind, model: ref(e.model),
                     status: e.response.status }
      const c = e.response.clone()
      c.text().then((body) => {
        const served = [...new Set([...body.matchAll(/"model"\s*:\s*"([^"]+)"/g)].map((m) => m[1]))]
        const fp = [...new Set([...body.matchAll(/"system_fingerprint"\s*:\s*"([^"]+)"/g)].map((m) => m[1]))]
        log({ ...base, servedModels: served, systemFingerprint: fp, bytes: body.length })
      }).catch((err) => log({ ...base, error: String(err) }))
    })
  },
}
