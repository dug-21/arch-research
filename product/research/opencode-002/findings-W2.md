# opencode-002 W2: GATE A, Unimatrix context delivery on OpenCode

**Evidence date** 2026-12-23. **Author** factory-poc. This file is evidence. It does not grade anything.
**Code and evidence:** branch `research/opencode-002` at commit `654dcc58bcd9ea416efb1b791c60c06ee17f91c7`, path `product/research/opencode-002/poc/w2/`.

## Matrix (4 cases × 2 paths)

| Case | claude-agent/haiku (R1, subscription) | openai/gpt-6.3-astra |
|---|---|---|
| A. First prompt admission | **pass** 3/3 · control 2/2 clean | **pass** 3/3 · control 2/2 clean |
| B. First child start (subagent) | **pass** 3/3 · control 2/2 clean | **pass** 3/3 · control 2/2 clean |
| C. Resume (new server process, `--session`) | **pass** 3/3 · control 2/2 clean | **pass** 3/3 · control 2/2 clean |
| D. Post-compaction (manual `session.compact`) | **pass** 3/3 · control 2/2 clean | **pass** 3/3 · control 2/2 clean |

Each cell has n=3 treatment arms (`on.r1–r3`) and n=2 negative-control arms (`off.r1–r2`). Each case is a separate session step. Verdicts are in `evidence/<arm>/verdict.json`. The checker's self-tests are in `evidence/selftest-{claude,openai}.json`, and both pass.

**Pass** means the model's own reply contains a canary that only the plugin could have produced. Specifically, a canary-shaped token in the model's assistant text hashes to the sha256 commitment that the plugin wrote to its ledger for that case's (session, phase, server boot). Injected, user and synthetic text are excluded from the search.

**Control clean** means the same plugin was loaded with `UMX_W2_MODE=off`. The hook fired and a commitment for a would-be canary was ledgered, but nothing was injected. The model answered `NONE` in every case, and no committed canary appeared.

## Placement that works

A native v2 server plugin with a default export `{id, setup}`. It is auto-discovered from `<project>/.opencode/plugins/unimatrix-inject.js` and registers **`ctx.session.hook("experimental.step", …)`** that pushes onto `event.messages`.

- **Phase detection inside the hook:**
  - **child**: `session.get().parentID` is set on the session's first step in this boot.
  - **resume**: the session's `time.created` is earlier than plugin boot, on its first step in this boot.
  - **post-compaction**: a `compaction` hook has fired for the session since the last injection.
  - **admission**: none of the above.
- Messages pushed in the hook become `synthetic` messages that persist in history. Both providers receive them as user-role content.
  - **Claude:** in the Claude Code subprocess transcript the block arrives as a user `text` content block ahead of the prompt (`claude-subprocess-transcript.filtered.jsonl`).
  - **OpenAI:** the block appears in the outbound WebSocket frame (`ledger.jsonl` `ws.send` records, r2 and r3).
- **Answers to the three W1 (b)4 questions:**
  - (i) Child sessions do fire `experimental.step` with `first: true` at their first step, on both paths.
  - (ii) The block reaches Claude over the Claude Agent route, which demonstrates delivery despite `disableAllHooks` and the system-message skip (#395).
  - (iii) The hook is still experimental. Every result here is pinned to v2.6.7, binary sha256 `e92f7128…6d34f`.

## Evidence index (`poc/w2/evidence/`)

- `<arm>/A-admission|B-child|C-resume|D-postcompact.events.jsonl`: raw `opencode run --format json` response streams.
- `<arm>/export-*.json`: full session exports from OpenCode's `experimental.session.export`. They include the injected synthetic messages, and the child session for case B.
- `<arm>/claude-subprocess-transcript.filtered.jsonl`: request-side evidence for Claude. It keeps only user and assistant records and `api-request-route` from the Claude Code subprocess transcript. Request blobs and account records were dropped.
- `<arm>/ledger.jsonl`: the plugin ledger. It records hook firings, phase, commitments, and request-side canaries from `http.request` and `ws.send`.
- `<arm>/meta.json`: session IDs, return codes, and the env of every server descendant (names only).
- `ENVELOPE.json`, `FROZEN.sha256` (r2 and r3), `FROZEN.r1.sha256` (r1).

## Route guards (W4)

Every process descending from the server was scanned through `/proc/*/environ` while the runs were live.

- In all 10 arms, no `ANTHROPIC_*`, `CLAUDE_CONFIG_DIR`, `CLAUDECODE`, `CLAUDE_CODE_SESSION_ID` or `CLAUDE_CODE_CHILD_SESSION` reached any descendant (`verdict.json` → `route_guard`).
- The Claude subprocess carried `CLAUDE_CODE_ENTRYPOINT=opencode`, and its transcript records `api-request-route provider=anthropic credential=login` in every Claude arm.
- The servers were started with `env -i` because this research session itself exports `CLAUDE_CODE_*` and `CLAUDECODE`. Without the scrub, the parent session's identity would have leaked into the subprocess.
- The multi-account `configDir` fallback was not configured. No account config was touched, but its "off" state is only what the config files show. It was not probed.

## Binary

`~/.opencode/bin/opencode` (v2.6.7) was driven directly. `opencode2` is a 47-byte sh wrapper (`exec "$(dirname "$0")/opencode" "$@"`) around the same binary, so it adds nothing. Every arm ran a private `opencode serve` on 127.0.0.1:4918. The owner's background service was not used.

## Caveats

1. **The payload is synthetic, not retrieved.** The plugin injects a canary block. It does not yet call Unimatrix (`context_search`/briefing) to build the payload. What W2 proves is the delivery channel at all four points. Retrieval → delivery → model correlation (W7 seed 3) is not built.
2. **Post-compaction covers manual compaction only.** Case D used `POST /api/session/:id/compact` between turns, and the injection lands on the next prompt's first step. The in-step auto-compaction path ("again right after a compaction inside a step") was **not measured**, because triggering it means filling the context window. The earlier admission canary also survived compaction in the summary on both paths. That is why D uses a distinct post-compaction canary that only re-injection can supply.
3. **Re-injection risk.** Synthetic messages persist in history, so every phase adds another block. A real adapter needs dedup and a size budget. It was not tested here.
4. **Resume means a new server process with `--session`.** Reconnecting a live client, and resume after event-stream loss (W6 / W7 seed 6), were not tested.
5. **One model per path, cheapest Claude tier.** Haiku was used on Claude. Opus and Sonnet were not run, but the delivery mechanism does not depend on the model. Each child ran on its parent's model (confirmed in the exports). Title requests on OpenAI go to `gpt-6-luna`, which is OpenCode's own choice.
6. **Tool use.** The prompts forbid tools except the one `subagent` call in case B. The tool audit is mechanical (`tool_audit: OK` in all arms).
7. **The rig changed between r1 and r2.** A `ws.send` capture was added after r1, because OpenAI primary requests go over WebSocket and `http.request` showed only title and compaction calls. The injection logic and the pass-check did not change. In r1 the request-side flag is therefore false for OpenAI cases B–D, but the echo passes there too. The pre-freeze dev runs (`evidence/dev/`, an older secret-based canary scheme) and the server debug logs (ephemeral passwords) were excluded from the commit.
8. **Durable side effects.**
   - About 30 archived sessions were added to the owner's `~/.local/share/opencode/opencode.db`. All are under the project path `…/poc/w2/project` and created with `--archived`.
   - 25 Claude Code transcripts were written under `~/.claude/projects/-workspaces-arch-research-product-research-opencode-002-poc-w2-project/`. They contain account-scoped request records that were deliberately not copied into the repo.
   - Plan usage was consumed on both subscriptions. OpenCode reports $0 for both routes, because OpenAI runs through the ChatGPT Codex backend. Token totals per arm are in the exports, roughly 150k cache-read per Claude arm and about 45k input per OpenAI arm.
   - No providers, devcontainer, binaries or Unimatrix entries were changed.
