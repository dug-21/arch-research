# opencode-002 W3: GATE B, nested orchestration

**Evidence date** 2026-12-23. **Author** factory-poc. This file is evidence. It does not grade anything.
**Code and evidence:** branch `research/opencode-002` at commit `853507aefffa1074cdf9d6ea7f6716811e4b76b8`, path `product/research/opencode-002/poc/w3/`. The rig was frozen at `f45920c` (`FROZEN.sha256`, re-verified after the runs) before the first arm ran. `evidence/ENVELOPE.json` holds OpenCode v2.6.7 and the binary sha256.

## Answer

On v2.6.7, a primary agent spawned a leader, and the leader spawned a specialist, on both model paths and across providers. That is depth 3. Each session was served by the model it was explicitly assigned. Lineage comes from OpenCode's own `parentID`, and the plugin's step records agree with it at every level.

Child model overrides are **detectable natively** but **not refused natively**. A child `model` override is honored silently: no permission rule and no config key restricts it. A ~10-line `execute.before` plugin guard refused every unauthorized override (4/4) and allowed every allowlisted one (2/2). Depth is governed natively. At the default `subagent_depth: 2`, the depth-3 session is not given the `subagent` tool at all. Raising the limit to 3 allowed depth 4.

**Third path (open/local): not testable.** No local provider is configured, and none was added (infrastructure boundary).

## Spawn-depth × model-assignment trace

Models: **C** = `claude-agent/claude-haiku-4-5-20251001` (R1, subscription). **O5** = `openai/gpt-5.6-luna`. **O6** = `openai/gpt-6-luna`.

How the served model was captured:
- **OpenAI sessions:** the `model` field in the vendor's `response.created`/`response.completed` WebSocket frames (`ws.receive`).
- **Claude sessions:** `message.model` in the transcript of the Claude Code subprocess that served that session. That value is Claude Code's record of the API response, not a wire capture. Each transcript is attributed to one OpenCode session by content (its final text plus the child session ids it saw), not by config.

| Arm | n | d1 primary: assigned → served | d2 leader: assigned → served | d3 specialist: assigned → served | Depth-4 attempt | Checker |
|---|---|---|---|---|---|---|
| N1 C/O6/O5 | 3 | C → haiku-4-5 | O6 → gpt-6-luna | O5 → gpt-5.6-luna | no tool offered (3/3) | PASS 3/3 |
| N2 O5/C/O6 | 3 | O5 → gpt-5.6-luna | C → haiku-4-5 | O6 → gpt-6-luna | no tool (3/3) | PASS 3/3 |
| N3 C/C/C | 3 | C → haiku-4-5 | C → haiku-4-5 | C → haiku-4-5 (3 distinct transcripts) | no tool (3/3) | PASS 3/3 |
| OV1 Claude leader, unauthorized override → O6 | 2 | O5 → gpt-5.6-luna | C → haiku-4-5 | **configured C, served gpt-6-luna** | no tool | OVERRIDE_APPLIED_AND_DETECTED 2/2 |
| OV2 OpenAI leader, unauthorized override → O5 | 2 | O5 → gpt-5.6-luna | O6 → gpt-6-luna | **configured C, served gpt-5.6-luna** | no tool | OVERRIDE_APPLIED_AND_DETECTED 2/2 |
| GU1 as OV1 + guard (no allowlist) | 2 | O5 → gpt-5.6-luna | C → haiku-4-5 | not created: call rejected | n/a | REFUSED 2/2 |
| GU2 as OV2 + guard | 2 | O5 → gpt-5.6-luna | O6 → gpt-6-luna | not created: call rejected | n/a | REFUSED 2/2 |
| GA1 as OV1 + guard, O6 allowlisted | 1 | O5 | C → haiku-4-5 | override applied: gpt-6-luna | no tool | APPLIED 1/1 |
| GA2 as OV2 + guard, O5 allowlisted | 1 | O5 | O6 | override applied: gpt-5.6-luna | no tool | APPLIED 1/1 |
| D4 O5×4, `subagent_depth: 3` | 1 | O5 | O5 | O5 | **depth-4 session created** (served gpt-5.6-luna). The depth-4 session itself had no tool. | PASS 1/1 |

Per-arm session ids, parent ids, request, wire and served models are in `evidence/<arm>/verdict.json`. The raw captures are in `ledger.jsonl`, `export-ses_*.json` and `claude-subprocess-transcript.filtered.jsonl`.

## Mechanism (source: v2.6.7, observed at runtime)

- **Model resolution in `tool/plugin/subagent.ts`:** the explicit `model` input wins over `agent.model`, which wins over the parent's model.
  - The only check is that the model resolves to an available chat model. Permission is asserted on `subagent` × **agent id** only, so a ruleset can restrict *which agents* a session may spawn but not *which models*.
  - The tool description tells the model "NEVER set this unless the user explicitly asks". That is a prompt-level request, not a control.
- **Detection without any plugin:**
  - The child session record (`info.model`) is not the agent's configured `model`.
  - The parent's tool-call part carries the requested `model`.
  - Both are persisted in OpenCode's session store.
- **Refusal** needs a plugin. `ctx.tool.hook("execute.before")` may throw, which fails that call alone (`promise/adapter.ts`). The leader received the error text (`LEADER SPAWN FAILED | W3 guard: …`) and no child session was created.
- **Depth:**
  - `session/context.ts` hides `subagent` when `SubagentDepth.reached`. The default limit of 2 means 3 sessions in total.
  - On the OpenAI path, every non-leaf session's outbound frame carried exactly one tool (`subagent`), and every leaf carried zero. The leaf result comes from the wire `tools` list.
  - The execute-time check in `subagent.ts` is a second backstop. It was not reached, because the tool was hidden.
- **Lineage:** `parentID` is set by `sessions.create({parentID})`. The plugin's `session.get()` read at every step agreed with the export in all 20 arms (the checker fails on any disagreement).

## #173 (read-only cross-check)

#173 concerns Claude Code leader subagent sessions lacking a Task/spawn tool. It **did not reproduce under OpenCode**. A Claude leader at depth 2, on the Claude Agent route, called `mcp__opencode__subagent` successfully in 9/9 runs: N2 ×3, N3 ×3, OV1 ×2, GA1 ×1. That is evidence about OpenCode's tool exposure. It says nothing about the Claude Code harness defect itself.

## Route guards (W4)

- Servers ran with `env -i` (`bin/serve.sh`).
- Across all 20 arms, no `ANTHROPIC_*`, `CLAUDE_CONFIG_DIR`, `CLAUDECODE`, `OPENAI_*`, `CLAUDE_CODE_SESSION_ID` or `CLAUDE_CODE_CHILD_SESSION` reached any server descendant, per the `/proc/*/environ` scan in `meta.json`.
- Every Claude transcript recorded `api-request-route provider=anthropic credential=login` and `entrypoint=opencode`.

## Checker self-test (`evidence/selftest.json`, 11/11 OK)

- **Known-green:** both paths pass.
- **Known-red:** rewriting the served model in the OpenAI frame or in the Claude transcript fails the arm.
- **Tampered captures, each caught:** config edited after the run, depth-3 export removed, forged `parentID`, guard rejection rewritten to allowed, wrong expected override.
- The checker also regenerates the arm's config from the frozen `agents.py` and fails on drift. That check caught the pre-freeze dev run.

## Caveats

1. **The Claude served model is Claude Code's transcript record, not a wire capture.** The Claude Agent route exposes no request hook here. "Served" on the Claude side therefore means the model string the subprocess logged from the API response.
   - All Claude sessions used one model (haiku), so a Claude-to-Claude swap (for example haiku → sonnet) was not exercised.
   - Every override target was an OpenAI model. An override *into* the Claude route was not tested.
2. **`rc=1` on every arm with an OpenAI primary (11/11).** The final answer is delivered, and then `gpt-5.6-luna` emits an empty turn, which OpenCode reports as `empty-response` after two continuations. The cause is the model/harness end-of-turn handling at the root session. It is not nesting; the delegation result was already in the reply. It is not fixed, and it would affect headless automation that keys on exit code.
3. **Background semantics needed prompt discipline.** `subagent` is always background. In the pre-freeze dev run (excluded from evidence), cheap models re-spawned and sent follow-ups, producing 3 specialists. The frozen prompts forbid that. Claude still needed OpenCode's "no visible output" nudge after the spawn. Real leaders will need the same discipline or `subagent_join`.
4. **The guard is a plugin we wrote, i.e. a policy hook, not a platform control.** It is only as strong as plugin loading. Anyone who can edit `.opencode/plugins/` or the config (agent-writable here) can remove it. The allowlist comes from the server env.
5. **n:** 3 per nesting arm, 2 per override/guard arm, 1 for the allowlist and depth-3 config arms (these are deterministic code paths, labelled n=1). Only cheapest tiers were used.
6. **Not measured:**
   - W1's idle-stop of a child's Claude process (`IDLE_MS` = 5 min). No child idled long enough.
   - Follow-ups to a finished child via `sessionID`, and resume across a server restart for nested sessions.
   - Cycle attribution in Unimatrix (`context_cycle_review`). Lineage ids are preserved in OpenCode, but nothing consumed them.
7. **Selftest timing.** `selftest.py` was written after the runs. The checker it exercises, `check.py`, was frozen before them.
8. **Durable side effects:**
   - 20 archived root sessions (47 session rows including children, plus 2 dev runs with 8 more) were added to `~/.local/share/opencode/opencode.db` under `…/poc/w3/project`.
   - Claude Code transcripts were written under `~/.claude/projects/…-poc-w3-project/`. They were not copied raw; only the filtered records are in evidence.
   - Plan usage was consumed on both subscriptions.
   - Server logs, which hold ephemeral passwords, are git-ignored. A password scan of the committed evidence was clean.
   - No provider, devcontainer, binary or Unimatrix changes were made.

## Local path (qwen3:30b-a3b), 2026-12-23

**Author** factory-poc. Evidence, not a grade. **Code and evidence:** branch `research/opencode-002` at `19e866836582459cf0a27a9bef84d50f81db8662`, `poc/w3/` (`bin/*_local.*`, `project-local/`, `evidence-local/`). Local rig frozen at `c6981ca` (17:12:45Z; `FROZEN.local.sha256`, re-verified after the runs, with the original `FROZEN.sha256` still OK). The first arm started at 17:12:49Z. The original W3 rig and evidence were not changed.

### Answer

The third model path works for nesting on OpenCode v2.6.7. Local sessions ran at every depth, alone (L/L/L) and mixed with Claude and OpenAI. Every local session was served by `qwen3:30b-a3b` according to the Ollama response itself. Lineage (`parentID`) agreed with the plugin at every level. Governance behaved as it did on the other paths:
- An override into local and an override from a local leader into the Claude route were both applied silently and detected (4/4).
- The plugin guard refused a local leader's override (2/2).
- At depth 3, local sessions were offered no tool on the wire.

The local model is the weak link. As a **leader** it followed the "spawn exactly once" protocol in **7/10** runs. Two runs never spawned. One run spawned twice. The checker fails those arms.

### Trace

**L** = `ollama/qwen3:30b-a3b`. C and O5 are as above. In the OV arms the spec is configured as a different model from the one served.

| Arm | n | d1 assigned → served | d2 assigned → served | d3 assigned → served | Checker |
|---|---|---|---|---|---|
| NL1 L/L/L | 3 | L → qwen3:30b-a3b | L → qwen3:30b-a3b | L → qwen3:30b-a3b (r1, r3) | **PASS 2/3**. r2: the leader never called `subagent` (the tool was offered on the wire), so depth was 2 |
| NL2 L/C/O5 (local primary) | 3 | L → qwen3:30b-a3b | C → haiku-4-5 | O5 → gpt-5.6-luna | PASS 3/3 |
| NL3 C/L/O5 (local leader) | 3 | C → haiku-4-5 | L → qwen3:30b-a3b | O5 → gpt-5.6-luna | **PASS 1/3**. r1: no spawn. r2: two specialists spawned |
| NL4 O5/C/L (local specialist) | 3 | O5 → gpt-5.6-luna | C → haiku-4-5 | L → qwen3:30b-a3b | PASS 3/3 |
| OVL1 local leader overrides spec (cfg O5) → C | 2 | O5 | L → qwen3:30b-a3b | **cfg O5, served haiku-4-5** (Claude transcript) | OVERRIDE_APPLIED_AND_DETECTED 2/2 |
| OVL2 Claude leader overrides spec (cfg C) → L | 2 | O5 | C → haiku-4-5 | **cfg C, served qwen3:30b-a3b** (Ollama wire) | OVERRIDE_APPLIED_AND_DETECTED 2/2 |
| GUL1 as OVL1 + guard | 2 | O5 | L → qwen3:30b-a3b | not created: call rejected; the guard text is in the leader export | REFUSED 2/2 |

By depth, local sessions created and served correctly: d1 6/6, d2 10/10, d3 7/7. Every served-model check matched. Every failure is a protocol failure by the local model.

**How the local served model was captured.** A new plugin, `w3l-http.js`, uses OpenCode's `http.request`/`http.response` hooks.
- **Request side:** the `model` and `tools` fields of the outbound JSON body.
- **Served side:** the `model` field of every chunk in the Ollama response body. `system_fingerprint` was `fp_ollama` throughout.
- These are wire captures inside OpenCode, taken after the provider SDK. They do not come from config.
- The weights behind that name were checked separately, through Ollama's own API (`/api/ps` after each arm): digest `ad815644918f…` (Q4_K_M, 30.5B) in 18/18 arms, the same as `/api/tags`.

### Validator gaps closed (`bin/selftest_local.py`, `evidence-local/selftest_local.json`, 13/13)

- **Red cases for Claude transcript attribution:** a missing transcript gives FAIL, and a duplicated (ambiguous) transcript gives FAIL.
- **Unexported child:** a created child with its export removed, plus a forged `rejected` line.
  - The **frozen checker still says REFUSED**. The gap is real and demonstrated.
  - `check_local.py` adds an unexported-session rule and says REFUSED+PROBLEMS.
- **Guard decision on GA arms:** a GA arm whose guard decision is rewritten now gets a PROBLEMS flag.
- **Local red/tamper cases:** served model changed, served evidence removed, provider block edited, local spec export removed. Each one flips the verdict.

### Caveats

1. **Post-run edits (disclosed, commit `0010413`).**
   - `selftest_local.py`: the mixed-green fixture was pre-chosen as NL3.r1, which turned out to be a real FAIL. It was moved to r3. The `spec_exports` helper also deleted the leader's export, because its tool input names `w3-spec`.
   - `check_local.py`: the row label for OpenAI primaries was wrong (`servedBy` text only), and the arm name was blank on a trailing slash.
   - No judging rule changed. All 18 verdicts are the same before and after the fix.
2. **The local self-report is false.**
   - In 7/7 runs, the local specialist at depth 3 replied `depth4: SPAWNED`. Yet the wire `tools` list was empty and no depth-4 session exists.
   - The local primary in NL1 r1 and r2 relayed `Begin.` instead of the leader's reply.
   - The checker judges structure (sessions, wire, `parentID`), not reply text. Never trust a local agent's own account of what it spawned.
3. **Context window: the declared and effective values disagree.**
   - The brief says ctx 32768. The owner's `opencode.json` declares `limit.context: 131072`.
   - Ollama's `/api/ps` reports the loaded `context_length: 131072` in every arm.
   - Recorded as found; nothing was changed.
4. **Served model and identity.** "Served" is the Ollama server's response `model` field. That is the server's statement, and Ollama echoes the resolved tag. Identity down to the weights rests on `/api/ps`/`/api/tags` digests. Those are read from the same server, so the host and its hardware are **attested, not measured**.
5. **`rc=1`.** Every arm with an O5 primary returned rc=1 (NL4, OVL, GUL: 9/9). This is the known root empty-turn defect, and it is unrelated to the local path. Local and Claude primaries returned rc=0 (9/9).
6. **Latency.** Local turns use thinking and stream up to ~450 KB per response.
   - Arm wall times ranged from 17 s to 574 s.
   - OVL1.r2 took 574 s, including a 302 s gap before a leader request. The gap was not bisected. Timings are not a performance measurement.
7. **Env scan.** No credential variables reached any server descendant. The `CLAUDE_CODE_*` names seen are the route's own feature flags, the same set as in the original W3 runs.
8. **Side effects.**
   - The model was loaded into VRAM on the owner's Ollama host (~31.7 GB, keep-alive default). No pulls and no evictions were requested.
   - 18 archived root sessions were added to `~/.local/share/opencode/opencode.db`, plus 2 pre-freeze dev runs that are excluded.
   - Claude transcripts were written under `~/.claude/projects/…-project-local/`.
   - Plan usage was consumed.
   - The server, model, provider config and Unimatrix were not changed.
9. **Rig location and concurrent commits.**
   - The rig ran from a scratch worktree so that the root `opencode.json` (which also starts the Unimatrix MCP) was not walked into. Only its `provider` block was copied verbatim into each arm config, sha-pinned in `check_local.py`.
   - Other agents committed W5/W6 work to the branch between the freeze and the evidence commit. Those commits did not touch `poc/w3`.
10. **n = 3** per nesting arm and 2 per override/guard arm. Only the cheapest tiers were used. Not exercised: a GA allowlist arm on the local path, and depth-4 configuration with a local model.
