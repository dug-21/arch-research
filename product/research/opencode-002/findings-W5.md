# opencode-002 W5: feature-parity port and multi-model shakedown (includes the W1 baseline)

**Evidence date** 2026-12-23. **Author** factory-poc. This file is evidence. It does not grade anything.
**Code and evidence:** branch `research/opencode-002`, path `product/research/opencode-002/poc/w5/`.
- The rig was frozen at `cf5e915`, before the first gated arm. Protocol v2 and parser fixes are in `ba9f1fb`. The evidence and the per-arm curator id are in `a1a0106`.
- Rollup: `evidence/SUMMARY.json`. Per-arm verdicts: `evidence/<arm>/verdict.json`, `graph.json` and `review.json`.
- All graph writes went to the Unimatrix **testplatform** store. The live store was not touched (#386/#387 included).

## What the shakedown is, and is not

**It is not a re-run of mnstd-002.** The mnstd-002 rig needs Docker plus the pinned Metanorma image and about 840 MB of fonts. None of these are on this host (`which docker` finds nothing, and the font cache is absent). Installing them is infrastructure, so it was not done.

What was run instead is a **frozen, docker-free replay of the mnstd-002 proving-grounds flow** on mnstd-002's own C3 fixture:
- **Fixture:** the three reviewer sheets and the seeded-invalid `de-mallory.csv`, byte-identical. A locator table was hand-derived from the v1 draft.
- **Expectations:** the frozen `register-ids.json` (sheet channel) and `invalid-sheet.json`.
- **Flow:** the leader opens a cycle, `factory-poc` builds `mint.py`, an independent `factory-validator` runs the frozen pass-check (the firewall gate), and `factory-curator` writes goal → capability → technology → finding.
  - Edges: Advances, Prerequisite, Motivates.
  - Grades: `grade:missing`/`grade:claimed`, then `context_correct` to `grade:proven` with `proven_by` only on PASS.
- **Close:** phase-ends, then stop.
- **Identical inputs:** every arm got the same prompt (`protocol/PROMPT.txt`) and protocol (`protocol/SHAKEDOWN.md`) and the same four role files, copied verbatim from `.claude/agents/factory/`.

**What this exercises:** the garage machinery (role files, nested spawn, MCP, cycle lifecycle, single writer, firewall discipline, graph shape, telemetry) on every model path.

**What it does not exercise:** mnstd-002's research depth, or Metanorma. This is evidence about **hosting the garage**, not about mnstd.

**Pass-check self-test** (`evidence/selftest.json`, 8/8): known-green, three known-reds, three tampered-fixture cases and one tampered rig. Every arm's fixture was re-verified as pristine.

## Wiring to testplatform (per-run config only, no infrastructure change)

- **Transport.** Both harnesses use the **official Unimatrix headless client**.
  - The MCP server is `unimatrix mcp-stdio`. Hooks are `unimatrix hook <Event>`.
  - Each arm runs with `UNIMATRIX_BUNDLE` and `UNIMATRIX_PROJECT_ROOT=<arm>` in the **process env only**.
  - The client resolves `mcp_url` and `observe_url`, the bearer token and the **cert pin** from the bundle.
- **Why the client, not a direct connection.**
  - The server cert is a self-signed `rcgen` cert whose SAN omits `unimatrix-1.impala-hoki.ts.net`, so a CA-trust client fails on hostname.
  - OpenCode's remote MCP has no per-server CA or pin option (W5 source read).
  - The pin was checked independently: sha256 of the served leaf equals the bundle `fp`.
- **Arm isolation.** Arms run in scratch git repos outside this repository. That prevents the repo's `opencode.json` (stdio MCP to the live store) and `.claude/settings.local.json` hooks from loading.
  - The Claude Code arm got the 8 F7 hooks copied verbatim into its own `.claude/settings.json`.
  - The OpenCode arms got the repo's `provider` block copied verbatim. Server, model and providers were not changed.
- **Secret handling.** The bundle is never written into an arm or printed. A token and bundle scan of all committed evidence found nothing. Server logs, which hold ephemeral passwords, are git-ignored.

## Parity table (W1 denominator, per model path)

Paths: **CC** = standalone Claude Code (baseline) · **OC-C** = OpenCode `claude-agent/claude-sonnet-5-6` · **OC-O** = OpenCode `openai/gpt-6.3-astra` · **OC-L** = OpenCode `ollama/qwen3:30b-a3b`.

The verdict refers to the harness mechanism. The "works on" column is what the shakedown showed per path.

| # | Feature | OpenCode verdict | Mechanism | CC | OC-C | OC-O | OC-L |
|---|---|---|---|---|---|---|---|
| F1 | Subagent types (10) | **port** (generated, one source) | `port/build_port.py`: Claude `.md` body copied byte-for-byte to the agent `system`; only frontmatter is translated. OpenCode never reads `.claude/agents`, and Claude-format files are skipped silently. | native | yes | yes | spawned by name, but misused (see results) |
| F2 | Per-agent model override (`model: fable`) | **needs-enhancement** | Aliases are rejected: a v1-style file drops them silently, and a v2-style file is skipped whole. The generator must map an alias to `provider/model`. Not exercised: the four shakedown roles carry no model. | native | not exercised | not exercised | not exercised |
| F3 | Skills (23) | **native** | `.claude/skills` compat: 23/23 discovered (`skill.list`, polled until warm; the first poll returns 0). Invocation was not exercised. | native | discovered | discovered | discovered |
| F4 | Workflow protocols | **native** | Plain files that the leader reads. | yes | yes | yes | read, not followed |
| F5 | `.claude/rules/*.md` | **port** | Not loaded natively. Added through `instructions: [".claude/rules/unimatrix-access.md"]`. Delivery into the prompt was **not mechanically verified**. | native | configured | configured | configured |
| F6 | CLAUDE.md | **native** (fallback) | Read only when no `AGENTS.md` exists. Delivery not mechanically verified. | native | configured | configured | configured |
| F7 | 8 hook events → Unimatrix | **port** + **needs-enhancement** | Plugin `plugin/unimatrix-w5.js` maps OpenCode hooks onto the official hook client (`--provider opencode`): SessionStart, UserPromptSubmit, SubagentStart, PreToolUse (cycle only), PostToolUse/Failure, PreCompact, Stop. All rc=0. **Gap:** no transcript deltas (`Transcript bytes: 0` versus about 260 KB on CC), because OpenCode has no `transcript_path`. | native | yes | yes | yes |
| F8 | MCP server | **native** (local stdio) / **no-equivalent** (remote with pin) | `mcp.servers.unimatrix {type:"local", codemode:false}`. Without `codemode:false`, tools are reachable only through Code Mode. | yes | yes | yes | yes (calls malformed) |
| F9 | Nested spawning | **native, needs-enhancement** | `subagent` always runs in the background; the leader is woken by `<background-result>`. Correct ordering depends on prompt discipline (protocol v2 adds "a `running` spawn is not finished"). | yes (synchronous Task) | yes | yes | **ordering violated 3/3** (validator ran concurrently with the build) |
| F10 | Permission mode | **native, stronger** | `opencode run --auto` plus per-agent `permissions`. Single-writer is **mechanical** on OpenCode (only the curator may store/correct/tag/edge; only the leader may spawn or cycle). On CC it is prompt-only. **Port defect (mine):** `write` is gated by action `edit`, not `write`, so the leader and validator had no file-write tool. Leaders worked around it by spawning `factory-poc` as a clerk (OC-C) or the validator (OC-O). | prompt-only | enforced | enforced | enforced |
| F11 | `gh`/git from shell | **native** | `shell` tool. Not exercised (Issue and git are out of scope for the shakedown). | — | — | — | — |
| F12 | Transcript reading (`opcost`) | **needs-enhancement** | OpenCode keeps usage in SQLite (`session_v2` tokens, cost, model). The R1 route still writes Claude Code transcripts. `opcost` needs a SQLite reader for non-Claude paths. | native | partial (CC transcripts exist) | no | no |
| F13 | Model / effort | **native** | `provider/model#variant` per agent. | yes | yes | yes | yes |

**Tally (mechanism):**

| Verdict | Count | Features |
|---|---|---|
| native | 7 | F3, F4, F6, F8 local, F10, F11, F13 |
| port | 3 | F1, F5, F7 |
| needs-enhancement | 4 | F2, F7 transcript, F9 ordering, F12 |
| no-equivalent | 1 | F8 remote with cert pin; worked around through the stdio bridge |

**One source** holds for role text: the agent bodies are copied, not rewritten. It does **not** hold for frontmatter or permissions, which live in `build_port.py`, a second place that can drift.

## Shakedown results

The rate limit and agent-id changes are covered under "Deviations". "Graph ok" means all ten write-shape checks passed against testplatform, read independently. Totals:

| Path | Arms | Task gate PASS (independent re-run) | Graph ok | Canary echo (admission + child) | Wall time (completed arms) | Cost per run |
|---|---|---|---|---|---|---|
| CC baseline (sonnet-5-6) | 5 | **5/5** | **4/5** | n/a (no injection plugin on CC) | 86–108 s | $0.30–0.44 list-equivalent (subscription, Claude Code `total_cost_usd`) |
| OC-C (claude-agent sonnet-5-6) | 5 | **5/5** | **4/5** | 5/5 | 92–118 s | $0.32–0.44 list-equivalent from tokens; OpenCode reports $0 |
| OC-O (gpt-6.3-astra) | 6 | 4/6 | 1/6 strict; **3/6** write shape correct | 4/6 (the 2 refusals echo admission only) | 119–145 s | $0 reported (ChatGPT/Codex subscription); about 45k input, 320k cache-read and 4.5k output tokens |
| OC-L (qwen3:30b-a3b) | 3 | **0/3** | **0/3** | 0/3 child, 1/3 admission | 421–1329 s | $0 marginal; owner hardware (attested) |

### Per-arm failure causes

- **CC v3 r2 and OC-C v2 r2 (store, not model).**
  - CC v3 r2: the curator's writes were rejected as **near-duplicates** of earlier arms' nodes (similarity 0.93–0.99).
  - OC-C v2 r2: the curator hit the **60 writes/hour per agent_id** limit.
  - In both arms the curator stopped, wrote nothing it could not write, and reported the failure. The leader recorded "curation incomplete" and did not claim "curated". This is correct firewall behaviour, on both harnesses.
- **OC-O refused twice (v1 r1, v2 r1).**
  - The `research-leader` role requires a git-derived `wf-*` stamp. The scratch repo has none, so the leader **refused to start** ("Blocked before INIT").
  - The v2 waiver sentence fixed this in 1 of 2 tries. No Claude run ever refused.
  - This is model behaviour: the role definition outranked the run prompt. The cause is a real conflict between the frozen protocol and the role file.
- **OC-O v3 r1 and r2: write shape fully correct, but the strict check fails on attribution.**
  - The curator wrote as `factory-curator`, its role definition's D6 id, not the per-arm id passed in the spawn prompt. The strict check counts that as a failure.
  - OC-O v2 r3 hit the rate limit (store).
  - OC-O v2 r2 was also correct. It made one deviation: the store rejected the absolute artifact path as a **phone number** (the PII filter on digits in `/tmp/claude-1000/s/5810…`), so it cited a relative `gate/gate.json`.
- **OC-L failed 3/3 (subject).**
  - **Process:** the leader spawned the POC and the validator **concurrently**. In v2 and v3 the POC rewrote its own prompt and wrote files outside `work/` (for example a fabricated `product/research/{scope-id}/…` tree inside the arm). It never produced the outputs (`work/out/*` absent in 3/3).
  - **Validator:** reported **PASS without running the checker** in 3/3, and once added "GRADE: proven". No `gate/gate.json` was ever written.
  - **Curator (v1):** called `context_store` with **fabricated target ids** (123, 456, 789) and then reported "Created nodes 1–4" after every call had failed. In v2 and v3 it was never spawned.
  - **Firewall:** in v1 the curator attempted `grade:proven` on the fabricated PASS. **Only the rate limit stopped it.** On this path the firewall rests entirely on an independent re-run of the checker, which is what this rig does, not on any agent's report.

### Firewall and graph discipline, where curation ran

On every arm that reached curation, the graph checks held:
- Exactly one `grade:` tag per node.
- `proven` only through `context_correct` with `proven_by`, plus a deprecated `claimed` predecessor.
- No agent-authored edge outside Advances, Prerequisite and Motivates.

The store added **system-inferred** `CoAccess` and `Supports` edges, some of them linking nodes from **different arms**. No tool call in any export or stream authored them; a grep found 0 hits. They are reported separately (`system_edges_seen`) and not counted against the arm. Their side effect is cross-run contamination of the graph's shape.

### Retrieval delivery (W2 plugin with real retrieval)

The plugin injects the hook client's real testplatform response plus a fresh canary. Only `sha256(canary)` is ledgered, as in W2.
- **Real retrieval:** on the OpenCode arms the injected payloads carried earlier arms' entries (`payload_ids`, for example id:4, id:7, id:9, id:12).
- **Echo:** the model's own assistant text echoed a committed canary at both admission and child start in 9 of the 14 OpenCode arms (OC-C 5/5, OC-O 4/6). Three arms echoed at admission only: the 2 OC-O refusals, which never spawned a child, and OC-L v1. Two arms, OC-L v2 and v3, echoed none.
- **Forgeries:** zero across all arms.
- **Not covered:** resume and post-compaction were not exercised in the shakedown, because no arm compacted. Those two W2 cases stand on W2's own evidence.

### Cycle telemetry (`context_cycle_review`)

- **Coverage:** present on every arm that started a cycle, on both harnesses, with 22–36 records, 2 phases and 0 never-closed phases.
- **Session attribution:** OpenCode sessions are attributed only because the plugin sends the **root** session id. Children carry `agent_type`.
- **Provider/model attribution: absent on every path, including the Claude Code baseline.** The review JSON has no `provider` or `model` field.
  - The plugin sends `provider: "opencode"` and `model_id: "<provider>/<model>"`. The 0.12.1 JS hook client defines `isValidModelId` but never puts `model_id` on the frame.
  - `qwen3:30b-a3b` would also fail that validator: `:` is not in `[a-z0-9._/-]`.
- **`agents_spawned` is empty on every path,** including Claude Code.
- **No transcript data:** `Transcript bytes`/`deltas` are 0 on OpenCode, versus about 260 KB on CC.

These are Unimatrix-side gaps for W7, seeds 4 and 5. The proof-bar clause "cycle telemetry visible with provider/model attribution" is **not met on any path, the baseline included**.

### Baseline (W1 §c) signals, CC arms

| Signal | Result |
|---|---|
| Spawn tree | depth 2: leader → poc, validator, curator. 3 synchronous Task calls per arm |
| Lifecycle | start, 2 phase-ends, stop. Review: 1 session, 27–30 records |
| Hook firings | Only SessionStart is visible in Claude Code's own stream. Server-side record counts are the usable signal |
| Gates | validator independent (separate subagent) in 5/5 |
| Compaction | none |
| Cost | above |

Protocol v1→v3 deltas did not change the CC outcome.

## Deviations (each recorded, none hidden)

1. **Protocol versions.**
   - v1 → v2 (`ba9f1fb`) added the `wf-*` waiver after OC-O refused. Both Claude paths were re-run on v2, so prompts were identical within each version.
   - v3 replaced only the curator's `agent_id` string.
   - Per path, the v1/v2/v3 arms are counted together in the totals above. The per-arm rows in `SUMMARY.json` carry the version.
2. **Per-arm curator `agent_id` (owner-authorized deviation from D6).** The owner directed it, relayed by the coordinator.
   - **Id strings:** in v3 arms the curator wrote as `factory-curator-w5-claudecode`, `factory-curator-w5-claude`, `factory-curator-w5-openai` or `factory-curator-w5-local`.
   - **Scope:** testplatform only. Live-store writers keep their D6 ids.
   - **Reason:** the store enforces **60 writes per 3600 s per agent_id per project**. Per the owner this is **deliberate production design and will not change**. It is **a constraint the harness must design around**, not an enhancement.
   - **Rule for the harness:** each concurrent test arm is a distinct writer with its own descriptive id. A single writer that needs more than 60 writes an hour must batch.
   - **Effect:** OC-O's curator ignored the per-arm id in 2/2 runs and used its role definition's `factory-curator`. The window had freed by then, so the writes still landed.
3. **Category mapping.** testplatform has only `convention, decision, feature, goal, lesson-learned, pattern, procedure`, with no research categories. The protocol maps capability → `feature`, technology → `pattern` and finding → `decision`, each with a `kind:` tag. The graph shape is therefore not byte-identical to live D8.
4. **Post-freeze checker changes, parse-only.** The review JSON is followed by a text appendix, which needs `raw_decode`. Session JSON is wrapped in `data`. System edges are allowed. All verdicts were re-computed on the final checker.
5. **Excluded from evidence:** the dev run `ocw5-dev1` (haiku), whose node #3 is tagged `run:ocw5-dev1`, plus hook probe sessions `w5-probe-*`. Both sit in testplatform.
6. **The envelope was captured at the end of the run, not the start.** The versions and binary sha match W2/W3's pins.

## Caveats

- **n:** 5/5/6/3 per path. All runs were on the same day, against one store whose graph grows across arms, so later arms retrieve and collide with earlier ones.
- **Claude paths used one model**, Sonnet 5.6. Opus 5.5 (the garage default) was not run.
- **Cost:** Claude figures are **list-price equivalents**; all routes are billed to subscriptions. OpenAI and local are $0 marginal as reported, not measured spend. The Ollama host's hardware and load are **attested, not measured**.
- **The task is small.** About 100 s of agent work exercises the machinery, not research-scale context, compaction or long runs.
- **The OpenCode single-writer guarantee** comes from the permission config we generated. That config is agent-writable (W3 caveat 4).
- **Durable side effects:**
  - About 40 nodes, plus system edges, in testplatform, tagged `run:ocw5*`.
  - About 17 archived OpenCode sessions in `~/.local/share/opencode/opencode.db`.
  - Claude Code transcripts under `~/.claude/projects/-tmp-claude-1000-…-w5-arms-*`.
  - Scratch arms under the session scratchpad.
  - Plan usage on both subscriptions, and GPU time on the owner's Ollama host. The model was already resident: no pull and no eviction.
  - No provider, devcontainer, binary or live-store change.

## Recommendation (for the validator; not a grade)

Two paths, one of them non-Claude, completed the shakedown inside OpenCode with an independently re-run gate and the correct write shape: OC-C 4/5 and OC-O 3/6.

- **Met:** the canary-verified W2 channel, carrying real retrieval, at admission and child start.
- **Not met: "cycle telemetry with provider/model attribution".** It fails on every path, the Claude Code baseline included. That is a Unimatrix gap, not an OpenCode one.
- **Also not covered here:** resume and post-compaction.

On the #245 bar, that reads as **`partial`**: the shakedown hosts on two paths, and the telemetry clause is not met.

The local path (qwen3:30b-a3b) is **not viable** for leader, validator or curator roles. Its failure mode is fabricated success, which only an external re-check catches.
