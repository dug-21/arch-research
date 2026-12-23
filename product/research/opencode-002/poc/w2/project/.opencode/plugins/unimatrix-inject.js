// opencode-002 W2 POC: native v2 server plugin that auto-injects "Unimatrix context" at
// admission, first child step, resume, and post-compaction, via the `experimental.step` hook.
//
// The injected payload carries a fresh random canary (crypto.randomBytes) that exists only in plugin
// memory and in the injected message. The ledger records only a commitment, sha256(canary), keyed by
// (sessionID, phase, boot). The checker hashes canary-shaped tokens in the MODEL's response text and
// matches them to the commitment, so nothing on disk or in env lets a model (or the rig) forge one.
//
// UMX_W2_MODE=on   inject (treatment)
// UMX_W2_MODE=off  compute + ledger the would-be canary, inject nothing (negative control)
import { createHash, randomBytes } from "node:crypto"
import { appendFileSync } from "node:fs"

const MODE = process.env.UMX_W2_MODE ?? "off"
const LEDGER = process.env.UMX_W2_LEDGER ?? "/dev/null"
const BOOT = process.env.UMX_W2_BOOT ?? String(Date.now())
const BOOT_MS = Date.now()

const PREFIX = { admission: "ADM", child: "CHD", resume: "RES", postcompact: "PCP" }

const canary = (phase) => `UMX-${PREFIX[phase]}-${randomBytes(6).toString("hex")}`
const commit = (value) => createHash("sha256").update(value).digest("hex")

const log = (rec) => appendFileSync(LEDGER, JSON.stringify({ t: new Date().toISOString(), boot: BOOT, mode: MODE, ...rec }) + "\n")

export default {
  id: "unimatrix-w2-inject",
  setup: async (ctx) => {
    const seen = new Set() // sessions stepped in this boot
    const compacted = new Set() // sessions with a compaction not yet followed by injection
    const done = new Set() // `${sessionID}|${phase}` injected (or would-be) this boot
    log({ ev: "setup", location: ctx.location?.directory })

    await ctx.session.hook("compaction", (e) => {
      compacted.add(e.sessionID)
      log({ ev: "compaction-hook", sessionID: e.sessionID })
    })

    // Wire capture (diagnostic + evidence for HTTP-backed providers): every canary present in the outbound body.
    await ctx.session.hook("http.request", async (e) => {
      let body = ""
      try {
        body = await e.request.clone().text()
      } catch {}
      log({
        ev: "http.request",
        sessionID: e.sessionID,
        kind: e.kind,
        model: e.model,
        url: e.request.url,
        bytes: body.length,
        canaries: [...new Set(body.match(/UMX-[A-Z]{3}-[0-9a-f]{12}/g) ?? [])],
      })
    })

    // Wire capture for WebSocket-backed providers (OpenAI primary requests go over a socket, not http.request).
    await ctx.session.hook("experimental.ws.send", (e) => {
      log({
        ev: "ws.send",
        sessionID: e.sessionID,
        kind: e.kind,
        model: e.model,
        bytes: e.frame.length,
        canaries: [...new Set(e.frame.match(/UMX-[A-Z]{3}-[0-9a-f]{12}/g) ?? [])],
      })
    })

    await ctx.session.hook("experimental.step", async (e) => {
      let info
      try {
        info = await ctx.session.get({ sessionID: e.sessionID })
      } catch (err) {
        log({ ev: "get-failed", sessionID: e.sessionID, err: String(err) })
      }
      const parentID = info?.parentID
      const created = info?.time?.created
      let phase
      if (compacted.has(e.sessionID)) phase = "postcompact"
      else if (!seen.has(e.sessionID) && parentID) phase = "child"
      else if (!seen.has(e.sessionID) && created && created < BOOT_MS) phase = "resume"
      else if (!seen.has(e.sessionID)) phase = "admission"
      seen.add(e.sessionID)
      log({ ev: "step", sessionID: e.sessionID, first: e.first, parentID, created, phase: phase ?? null })
      if (!phase || done.has(`${e.sessionID}|${phase}`)) return
      done.add(`${e.sessionID}|${phase}`)
      compacted.delete(e.sessionID)
      const value = canary(phase)
      log({ ev: MODE === "on" ? "inject" : "control-withheld", sessionID: e.sessionID, phase, commitment: commit(value) })
      if (MODE !== "on") return
      e.messages.push({
        text:
          `<unimatrix-context source="unimatrix-w2-inject" phase="${phase}">\n` +
          `Project knowledge delivered by the Unimatrix adapter.\n` +
          `UNIMATRIX_CANARY=${value}\n` +
          `</unimatrix-context>`,
        metadata: { source: "unimatrix-w2", phase },
      })
    })
  },
}
