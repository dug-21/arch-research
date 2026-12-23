# W4 — Claude access route

**Evidence date** 2026-12-23. **Scope:** documentation, vendor terms and pinned source (OpenCode v2.6.7). **No runtime evidence for the API-key route** (W2b dormant, no Anthropic key provider configured; `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`, `ANTHROPIC_BASE_URL`, `CLAUDE_CODE_USE_BEDROCK/VERTEX`, `CLAUDE_CONFIG_DIR` all unset in the container, checked by presence only). Nothing here moves status. Prior art: opencode-001 W1/W4, Unimatrix #395 (Claude Agent disables user hooks), #86 (routing/egress belongs to a gateway), #253 (`@opencode-ai/llm` wire layer).

## Routes available to OpenCode v2.6.7

1. **R1 Claude Agent, subscription login.** `claude-agent/*` launches the installed, unmodified Claude Code binary through the Agent SDK; auth is the owner's own Claude plan OAuth. Installed and `stored` in `opencode auth list`; models enumerated from the Claude process (e.g. `claude-agent/claude-opus-5-5`).
2. **R2 Claude Agent, API key.** Same subprocess, but `apiKey`/`authToken`/`baseURL` provider settings are mapped to `ANTHROPIC_API_KEY`/`ANTHROPIC_AUTH_TOKEN`/`ANTHROPIC_BASE_URL` (query-options.ts L49-51). Metered as API usage.
3. **R3 Direct Anthropic API provider** (`anthropic/*` via OpenCode's own wire layer, #253). No subprocess; OpenCode makes the HTTP calls. This is the W2b route.
4. **R4 Cloud credential** (Bedrock / Vertex / Foundry, through R3-style providers or the Claude Code env switches). Billed by the cloud provider.

## Route matrix

| Criterion | R1 Claude Agent + plan | R2 Claude Agent + API key | R3 Direct Anthropic API | R4 Cloud (Bedrock/Vertex/Foundry) |
|---|---|---|---|---|
| **Vendor terms** | Permitted for this use: an end user signing in to the unmodified binary with their own subscription is expressly not restricted. OpenCode does not collect the OAuth token; sign-in completes in Claude Code. Consumer Terms (Pro/Max/Ultra) or Commercial (Team/Ent). Advertised limits "assume ordinary, individual usage". Not usable for a hosted/multi-user garage. *Doc-claim.* | Permitted; key owner billed under Commercial Terms. *Doc-claim.* | Permitted; the route Anthropic directs developers/products to. *Doc-claim.* | Permitted under the cloud agreement. *Doc-claim.* |
| **Cost per run** | No marginal $; debits plan limits (5-hour/weekly). Source comment says the `opencode` entrypoint label avoids the SDK default `sdk-ts` label, which "uses the 5-hour plan limit about 1.8x faster" (unverified; cites anthropics/claude-code#97074). | API list price. Max/Ultra/Team monthly API credits apply to SDK/`claude -p` with a linked Console key. | API list price; same credits apply only if the key is from the linked Console org. | Cloud list price; regional endpoints +10%. |
| **Hooks** | User/project Claude Code hooks **off** (`settingSources: []`, `disableAllHooks: true`, #395). OpenCode server hooks run around OpenCode tool calls, not around Claude's internal turns. | Same as R1. | No Claude Code in the loop; only OpenCode plugin hooks, including request-level hooks (opencode-001 W4). | As R3. |
| **Context injection** | Through OpenCode system prompt and context-hook mutations, reconciled into the subordinate Claude transcript (#395: not every mutation reaches the model). | Same as R1. | Direct: OpenCode composes the request, so every context hook reaches the wire. | As R3. |
| **Tool-execution owner** | OpenCode. Native Claude tools disabled (`tools: []`), only `mcp__opencode__*` allowed, `strictMcpConfig: true`. Unimatrix reaches Claude only via OpenCode's MCP config. | Same as R1. | OpenCode. | OpenCode. |
| **Consistency with Claude Code baseline** | Highest model/system parity short of Claude Code: real Claude Code runtime and model id, but OpenCode prompt and toolset. | Same as R1. | Lower: different system prompt, tool schemas, caching and compaction behavior. | As R3. |
| **Usage attribution** | Vendor side: claude.ai Settings → Usage (plan limit meters); not per-session. Local: Claude Code transcripts tagged with entrypoint `opencode` (separable from ordinary use, though shared with the owner's daily login per SCOPE accepted risk). OpenCode reports $0 estimates for subscription. | Console usage/cost by key and workspace; a dedicated key gives clean vendor-side separation. | Same as R2, plus OpenCode's own token accounting. | Cloud billing; Console only for Anthropic-operated marketplaces. |
| **Main risk** | Attribution is weak: shared login, plan meters only. Silent switch to API billing if any `ANTHROPIC_*` var is ever inherited (the launcher inherits host env). `configDir` multi-account fallback must stay off. | Spend; key in OpenCode config is infra (owner-only). | Loses the Claude Code runtime entirely; consistency becomes "same model", not "same harness". | Extra account/setup; no benefit for a single owner. |

## Cost per run (estimate, for the W5 budget)

No measured token counts exist for an mnstd-002 shakedown inside OpenCode. **Illustrative only**, Opus 5.5 at list price ($4 in / $5 5m-cache-write / $0.20 cache-read / $20 out per MTok): a run of 0.3M uncached input + 0.3M cache write + 1.7M cache read + 0.1M output ≈ $1.20 + $1.50 + $0.34 + $2.00 ≈ **$5 per Claude path run** on R2/R3. Sonnet 5.6 ($2/$2.50/$0.10/$10) halves that. R1 costs $0 marginal but consumes plan headroom shared with daily work. W5 must replace this with measured tokens (`opcost` for R1 transcripts; Console for R2/R3) before the budget is approved.

## Recommendation for "Claude for consistency"

**R1 (Claude Agent on the owner's subscription), with attribution guards.** It is the only route that keeps the Claude Code runtime in the loop, it is expressly permitted for a single owner on the unmodified binary, it is already installed, and it costs nothing marginal. The determining constraint is **attribution, not terms or cost**: plan meters are not per-session, so vendor-side corroboration is coarse.

Required guards (W2/W5, not yet demonstrated):
- Assert before each run that no `ANTHROPIC_API_KEY`/`AUTH_TOKEN`/`BASE_URL`/`CLAUDE_CONFIG_DIR` reaches the subprocess, and record the auth class. A pass with any of those set does not count as R1 evidence.
- Corroborate with a before/after read of claude.ai usage meters around an isolated run, plus Claude Code transcripts filtered by entrypoint `opencode` and the `opencode-002` topic.
- Keep the multi-account `configDir` fallback off.

**Dissent / counter-case.** If the goal is model-level consistency across harness comparisons (same prompt, same wire, clean $ per run), R3 is the better instrument: R1's Claude Code runtime is itself a confound when comparing to OpenAI and local models, which run without it. Recommend R1 as the default Claude path and keep R3 (W2b) as the owner-activated control for clean cost attribution; R2 adds nothing R3 lacks except the subprocess. R4 is park for a single-owner garage. Any hosted or multi-user use of the garage invalidates R1 on terms.

## Flags
- API-key routes (R2, R3) are documentation-only; no runtime evidence.
- The 1.8x plan-burn figure is an OpenCode source comment, not vendor documentation.
- Anthropic's Agent SDK plan article (updated 2026-10-30) notes that previously announced changes to Agent SDK metering were paused on 2026-06-15. Metering may change; recheck before W5.
- The Unimatrix-delivery behavior under R1 is W2's question and is not answered here.

## Citations

| type | ref | title | org | year |
|---|---|---|---|---|
| docs | https://code.claude.com/docs/en/legal-and-compliance | Legal and compliance (authentication and credential use; offering Claude Code in products) | Anthropic | 2026 |
| docs | https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan | Use the Claude Agent SDK with your Claude plan | Anthropic | 2026 |
| docs | https://platform.claude.com/docs/en/about-claude/pricing | Pricing | Anthropic | 2026 |
| standard | https://www.anthropic.com/legal/consumer-terms | Consumer Terms of Service | Anthropic | |
| standard | https://www.anthropic.com/legal/commercial-terms | Commercial Terms of Service | Anthropic | |
| repo | https://github.com/anomalyco/opencode/blob/v2.6.7/packages/core/src/plugin/provider/claude-agent/claude/query-options.ts | OpenCode v2.6.7 Claude Agent query options | Anomaly | 2026 |
| repo | https://github.com/anomalyco/opencode/tree/v2.6.7/packages/core/src/plugin/provider/claude-agent/claude/accounts.ts | OpenCode v2.6.7 Claude Agent account fallback | Anomaly | 2026 |
| docs | ../opencode-001/findings-W1.md | opencode-001 W1 provider routes (v2.4.1 audit) | | 2026 |
