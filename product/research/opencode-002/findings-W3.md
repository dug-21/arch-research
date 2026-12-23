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
