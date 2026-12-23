# opencode-002 W6: two-repo isolation and enrollment

**Evidence date** 2026-12-23. **Author** factory-poc. This file is evidence. It does not grade anything.
**Code and evidence:** branch `research/opencode-002` at commit `7e255605f4d61b5e1c8a5bc758ada3aad421a6f1`, path `product/research/opencode-002/poc/w6/`.
**Envelope** (captured at run start, `evidence/ENVELOPE.json`): OpenCode v2.6.7 (binary sha256 `e92f7128…6d34f`, the same as W2). Unimatrix client and server 0.12.1. Model `claude-agent/haiku`. Private `opencode serve` processes with a scrubbed environment (`env -i`). The owner's background service was not used.

## Setup

- **Repo A** is `/workspaces/arch-research`, on the **live** slug `arch-research`. It is bound by the existing cwd-hash credential `~/.unimatrix/416a3d71d27ae1c1/remote.json`. Its `opencode.json` (untracked, owner-provided) was used unchanged.
- **Repo B** is the throwaway repo at commit `1a6999a`, on slug `testplatform`. It is wired by one file, `opencode.json`:
  - `mcp.unimatrix.environment` sets `UNIMATRIX_BUNDLE` to `{file:~/.unimatrix/testplatform/host.bundle}`, so the secret stays out of the file and is resolved by OpenCode at spawn.
  - It also sets `UNIMATRIX_PROJECT_ROOT` to `<repo B>`, which selects the shim's headless tier.
  - A snapshot is in `evidence/repo-b-snapshot/`.
- There is no global OpenCode MCP entry.
- **Write guard:**
  - `OPENCODE_CONFIG=task/overlay.readonly.json` denies every Unimatrix write tool.
  - It was verified effective on repo B with `deny-probe.r1`. A store requested through `execute` failed with `Unknown tool 'unimatrix.context_store'`, and no entry was created.
  - Only the repo B reconnect arms used `overlay.b-store.json`, which allows store.
- **Canary:** the synthetic canary `W6CANARY-B-16d9a3b77919` was stored in testplatform as #1, written directly by `bin/mcp_probe.py`.
- **Live marker:** the title of the existing live entry #22 ("connection-resilience"). It is read-only, and nothing was written to live.

## Results

| # | Test | Topology | n | Result |
|---|---|---|---|---|
| 1 | Mechanical: bridge launched as OpenCode would, from A / B / B subdir | n/a (stdio probe) | 1 each | A→live (370 active), no canary. B and B/sub/deeper→testplatform, canary present, #22 "not found" |
| 2 | Mechanical: B checkout with no binding (no env) | n/a | 1 | Bridge exits, 0 tools (fails closed) |
| 3 | Mechanical: A cwd with B's bundle env leaked (root=B) | n/a | 1 | The shim strips the env and A resolves **live**. No canary |
| 4 | Mechanical: copied config with a stale root (repo C cwd, root=B) | n/a | 1 | Bridge exits, 0 tools (fails closed) |
| 5 | Model-mediated positive + negative, both directions | **per-repo** (one server per repo) | 3 | **3/3 pass**: A sees #22 and not the canary, B sees the canary and not #22, in tool outputs and model echo |
| 6 | Same | **shared server**, sequential | 3 | **3/3 pass**. One bridge per `location`, each with the correct cwd and env (`meta.json` → `bridges`) |
| 7 | Same | **shared server**, A and B prompts concurrent | 4 | **3/4 pass**. c1: A's model gave up after a catalog search that did list `context_search` (model compliance). No isolation negative was violated in any rep |
| 8 | Reconnect/resume: store in B, **SIGKILL the server** right after the store returns, restart, `--session` resume, then MCP `disconnect`→`connect`, then a resume prompt again | per-repo (B) | 3 | **0 tool re-executions** on resume or after reconnect (3/3). The completed tool result persisted in the session in 3/3. The marker entry exists exactly once (#2). r2 and r3 stores were **refused by Unimatrix as near-duplicates of #2** (similarity 0.95–0.96), so they created no entries |
| 9 | Enroll repo C onto a **running** shared server, without a restart, then repeat, then check that A is still usable | shared | 3 | 3/3: C sees the canary and not #22, the repeat is idempotent, and A still resolves live. One C arm (r2/C2) is audit-indeterminate, because the model resolved the tool dynamically. The isolation checks held |
| 10 | Cross-slug credential: testplatform token presented to the live URL (read-only `context_status`) | n/a | 1 | **Connected and returned the live store.** `tokens_identical: true`: the testplatform bundle carries the same token as live |

Checker self-test: `evidence/selftest-check_mech.json` passed. It covers a known-green case, a known-red case (canary injected into an A record) and a wrong-canary case. The iso checker reads tool **outputs** from the raw event stream, and model text only as a second signal.

## Manual steps to enroll a third repo (measured on repo C)

1. **Write `<repo>/opencode.json`.** Use the repo-B template with `UNIMATRIX_PROJECT_ROOT` set to the checkout's absolute path. This is one file and one edited value (`bin/enroll_c.sh`, about 5 ms).
2. **That is all, for an existing slug.** No server restart was needed: the running shared server spawned C's bridge on C's first request. A repeat attempt is idempotent.

Not counted, because it is outside per-repo config:

- **Attested:** a *new* slug needs the owner to create it server-side and issue a bundle (`unimatrix client-bundle`). That was not measured.
- **Not measured:** the alternative `unimatrix init --bundle` route, which writes `~/.unimatrix/<hash>/remote.json` and harness config. It was not run because it goes beyond per-repo config.
- **Failure mode:** forgetting to edit the root fails closed (row 4), not open.

## Interpretation limits (what this is and is not evidence for)

- **Retrieval isolation was tested, not model-visible injection.** The W2 injection plugin was not loaded. Isolation of *auto-injected* context is therefore not measured. It should follow from the same bridge binding, but that is inference.
- **Isolation is URL routing on one server, not credential scoping (row 10).** Both slugs sit on the same host with the same TLS fingerprint and the **same token**.
  - Repo B is kept off live only because its bundle's URL path says `testplatform`.
  - If a repo B process can construct a request, for example with bash and the readable bundle, it can reach live. Write access to live was not attempted, because the firewall forbids it.
  - The negative-isolation results above hold for correctly configured clients only. Opencode-001 stage 3's "cross-slug access with a scoped credential" check **cannot pass with this provisioning**.
- **"Duplicate credit"** is measured as duplicate tool execution and duplicate store entries only.
  - Observation and cycle credit were **not measured**. testplatform is shared with a concurrent W5 run: entry #3 is "W5 shakedown goal ocw5-dev1", and there are 80 observation records from `ocw5-cc-sonnet-r1`. Store-wide counts are therefore contaminated. Only marker-specific counts are used.
  - This run did not re-verify whether OpenCode's MCP-only route emits observations at all (#396 says it does not).
- **Server-side semantic dedup confounds the resume test.** Unimatrix refused distinct-marker entries as duplicates. That would hide a harness replay of an *identical* store, and it is also a false-positive collapse of genuinely distinct entries (a W7 candidate). The no-replay conclusion rests on the event streams (0 tool calls after resume), not on the store count.
- **Kill point.** The kill happened after the store returned and before the step finished. A kill *during* an in-flight call was not tested.
- **The static tool audit is weak under code-mode.** v2.6.7 wraps MCP tools in a JS `execute` tool, and models can resolve tools dynamically (enroll r2/C2). The real control is catalog removal, shown by the deny probe, not the audit.
- **`mcp.list` reads `location` and not cwd.** In shared-topology arms `meta.json` `mcp_list` shows the server's neutral default location and an empty list. The bridge process table is the evidence for those arms.

## Caveats and side effects

1. **Owner action recommended:** the testplatform bundle reuses the live token (row 10). Issue a distinct slug-scoped token, if the server supports one, before relying on two-store isolation.
2. **Live store:** context_search, get, lookup and status reads only. Before and after: 370 active. No W6 markers are on live (`evidence/final-live.json`). These reads may update server-side access or co-access statistics. That was not measured.
3. **testplatform now holds** #1 (the canary) and #2 (the resume probe). They were left in place for the validator.
4. **Bugs found and discarded:** three discarded reconnect attempts (`reconnect.r0*`) where the kill trigger fired on a catalog search, not on the store. They are kept for audit. The trigger was fixed to inspect the tool *input*.
5. **Durable side effects:**
   - Archived OpenCode sessions were added to `~/.local/share/opencode/opencode.db` for repos A, B and C.
   - Claude Code subprocess transcripts were written under `~/.claude/projects/` for each cwd. That includes the **arch-research** project directory, so `opcost` for this repo now counts them.
   - Throwaway repos `w6-repo-c-r{1,2,3}`, `w6-neutral` and `w6-xslug` were created in the scratchpad.
   - `opencode.json` remains in repo B, which is uncommitted there.
   - No infrastructure, provider or devcontainer changes were made.
6. **Single model.** Haiku on the Claude Agent route only, with no OpenAI arm. Isolation is a property of the bridge binding, not the model, but that is not demonstrated per path.
