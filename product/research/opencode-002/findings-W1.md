# W1 — Claude Code feature inventory, version pin and diff, baseline

**Evidence date** 2026-12-23. **Directional.** Inventory counted from repo files. The diff comes from reading the source at the immutable tags `v2.4.1` and `v2.6.7` of `anomalyco/opencode`; the `v2.6.7` tag commit is dated 2026-12-22. Nothing was executed against OpenCode. **The baseline shakedown was not run** (see §c).

## Pins (recorded, mechanical)

| Component | Version | Source |
|---|---|---|
| OpenCode CLI | `opencode v2.6.7`, `~/.opencode/bin/opencode` (a second binary, `opencode2`, is also present; it was not examined) | `--version` |
| Claude Code | `2.1.357` | `claude --version` |
| Unimatrix | `0.12.1` (MCP over stdio, connected) | `unimatrix version`, `claude mcp list` |
| Default model | `claude-opus-5-5` (project `settings.json`), effort `low` (user settings) | files |
| OpenCode providers | `claude-agent/*`, `openai/*`; no Claude API-key provider | owner-recorded, not re-checked |

## (a) Parity denominator: the Claude Code features the garage uses

| # | Feature | Count / instance | Where |
|---|---|---|---|
| F1 | Custom subagent types | **10** factory types (architect, curator, poc, researcher, validator, goal-owner, hypothesizer, research-leader, scout, theme-coordinator), plus 1 `sample-sm` | `.claude/agents/factory/*.md` |
| F2 | Per-agent model override in frontmatter | 1 (`hypothesizer: model: fable`) | agent frontmatter |
| F3 | Skills | **23** (scope said ~22): 3 factory-*, `opcost`, 19 uni-* | `.claude/skills/` |
| F4 | Workflow protocols (read by leaders, not a native feature) | **7**, 3 of them `sample-*` | `.claude/workflow/` |
| F5 | Project rules file | 1 (`unimatrix-access.md`) | `.claude/rules/` |
| F6 | CLAUDE.md project instructions | 1 | repo root |
| F7 | Command hooks to `unimatrix hook <Event>` | **8 events**: SessionStart, Stop, UserPromptSubmit (context injection), PreToolUse (matcher `context_cycle` only), PostToolUse `*`, PostToolUseFailure `*`, PreCompact, SubagentStart `*` | `.claude/settings.local.json` (local, not checked in; project `settings.json` has `hooks: {}`) |
| F8 | MCP server | 1 garage server (`unimatrix`, stdio) exposing `context_*` | `claude mcp list` |
| F9 | Nested subagent spawning (leader spawns specialists) | used by every run protocol | `.claude/workflow/*`, agents |
| F10 | Permission mode | bypass/skip-dangerous prompt (`skipDangerousModePermissionPrompt: true`) | `~/.claude/settings.json` |
| F11 | `gh` and git from Bash | `gh issue`/`gh pr` referenced in 12 files under `.claude` | grep |
| F12 | Transcript reading | `opcost` reads `~/.claude/projects` transcripts | `.claude/skills/opcost/opcost.py` |
| F13 | Model and effort settings | project model pin, user effort | settings |

**Correction to the scope:** no **statusline** is configured in project, local or user settings. Remove it from the denominator, or the owner names where it lives. Claude.ai connectors (Docs, PubMed and others) are account-level and not garage features, so they are excluded.

**Denominator:** 13 feature rows (F1–F13), with 10 + 23 + 7 + 8 instance cells under F1/F3/F4/F7. W5 needs a verdict cell per row per model path.

## (b) Diff v2.4.1 to v2.6.7 (source reading: these are doc-claims, not demonstrated)

1. **The Claude Agent provider spec is gone.** `specs/v2/claude-agent-provider.md` was deleted in v2.6.7 (commit `9874ba3128`, "remove the internal Claude Agent spec", #71180). opencode-001 cited it as the contract. The code is now the only contract, and comments citing the spec's "Turned Off" section were removed.
2. **#395, hooks are still disabled (unchanged).** `query-options.ts` at v2.6.7 still sets `settingSources: []`, `settings: { disableAllHooks: true }`, `strictMcpConfig: true`, `skills: []`, `tools: []`. The isolation env still disables CLAUDE.md and auto-memory. New: `CLAUDE_CODE_DISABLE_ARTIFACT`, unsetting `CLAUDE_CODE_AUTO_COMPACT_WINDOW`, and `toolAliases` (bare tool names are mapped to the `opencode` MCP prefix, `d3d0931532`). On this path, F5, F6 and F7 still reach Claude only through OpenCode's own mechanisms.
3. **#395, generic system messages are still skipped in the conversation.** `convert-to-claude-message.ts` still runs `if (message.role === "system") continue`. Separately, `system-prompt.ts` `utility()` no longer substitutes a default, and `3a1a03ba9e` (#73127) "preserve system prompts in stateless Claude Agent requests" changes only stateless/utility requests. The prediction of silent loss for mid-conversation system-append injection still stands for normal sessions.
4. **New in the plugin contract: `experimental.step` session hook.** This change matters most for both nodes. `packages/plugin/src/promise/session.ts` adds `SessionStep { sessionID, first, messages[] }`. Per its doc comment it "runs before each model step … and again right after a compaction inside a step". Its messages are "recorded in history … sent to the model as **user messages**", they skip the inbox, and they are hidden from transcripts unless they carry a `description`. The core runner wires it (`session/runner/llm.ts` `recordStep` publishes `SessionEvent.Synthetic`). Core's own `goal.ts` and `persistent.ts` plugins use it. This is a native candidate placement for the user-content admission injection #395 recommends, and for #396's missing auto-inject at admission and post-compaction. **Unverified:** (i) whether child (subagent) sessions trigger it at their first step; (ii) whether it reaches Claude over the Claude Agent route (expected, because they are user-role messages and the converter keeps user role, but not demonstrated); (iii) "experimental" means unstable. These become the first W2 tests.
5. **Other plugin contract changes:** `SessionHttpRequest.response?` is added. A `Message` hook type exposes `providerMetadata` (alias `native`). An `experimental.push` domain (phone notifications) is added. Plugin event subscriptions exclude `experimental.space.*`. Session domain adds `form`. GUI plugin source was removed from `packages/plugin/src/gui` (moved to a `gui-experimental` build). Per the host.ts diff, the loader for the v2 export contract did not reintroduce V1 default-export support, so **#396's V1-export finding still stands** (not exhaustively verified).
6. **Claude Agent behavior changes relevant to W2–W4:** a subagent's Claude process stops once it goes idle (`c5cc9369c8`, relevant to W3 lineage and resume). Idle compaction was added and then removed (`fed8fefe13`, `8193043734`). Claude Code now chooses the compaction output budget (`2b2dec710d`). A 1M fallback context window is used for unknown models. Quota errors keep the usage window and give a typed limit error (`4fecc60d52`, `48967cd446`, relevant to W4 attribution). Claude Agent appears under Anthropic in the connect dialog. The `CLAUDE_CODE_ENTRYPOINT: "opencode"` label is retained.

**Net for the nodes:** #395's two mechanisms are unchanged, but a new native user-content placement exists. #396's adapter gaps are unchanged in the shim, but `experimental.step` gives the native adapter (#393) a concrete hook to target. Re-verify only items 2–4 at runtime in W2.

## (c) Baseline trace: NOT RUN

Re-running mnstd-002 on standalone Claude Code is a full multi-agent run. It spends compute, opens cycles and may write the graph through the curator. That is outside a read-only researcher's remit, so it was not run. Specified procedure for the leader or `factory-poc`:

1. **Pin:** record the pins table above, the git SHA of `main` and of `research/mnstd-002`, and `FROZEN.sha256` in `product/research/mnstd-002/task/`.
2. **Isolate:** run under a distinct cycle topic (for example `opencode-002-baseline-cc`) with a run-id tag. Point the curator at a scratch Unimatrix slug, or set it to dry-run, so mnstd-002's proven nodes (#386/#387) are not re-graded.
3. **Run:** the same leader prompt, protocol (`.claude/workflow/research-scope.md`) and task fixture as mnstd-002, unchanged. Use the same prompt text verbatim in W5.
4. **Signals to record** (per event, with timestamps):
   - **Hook firing:** count per event across all 8 F7 events, including SubagentStart per child. UserPromptSubmit injection payload IDs, and whether the model's output references the injected entry (a canary echo is preferred).
   - **Spawn tree:** depth, agent type, and model per node.
   - **Lifecycle:** `context_cycle` events (start, phase, stop) and the `context_cycle_review` output, including attribution fields.
   - **Gates:** each gate's outcome, rework count, and whether the validator is independent.
   - **Graph writes:** IDs, edge types, `grade:` tags, and `created_by` (`agent_id`).
   - **Cost and time:** `opcost` tokens by model, and wall time.
   - **Compaction:** whether PreCompact fired, and context retrieval after compaction.
5. **Acceptance:** the run reproduces mnstd-002's RESULT (`artifacts/RESULT.md`) with gates cleared and the same graph write shape. This trace is the Claude Code column against which W5 is scored.

## Flags

- `opencode2` binary is unexamined. Confirm which binary W2 drives.
- Hooks live in `settings.local.json` (untracked). Any port must source them from there, or the parity baseline is machine-specific.
- The provider list was not re-checked by command.

## Citations

| type | ref | title | org | year |
|---|---|---|---|---|
| repo | https://github.com/anomalyco/opencode/tree/v2.6.7 | OpenCode v2.6.7 source | Anomaly | 2026 |
| repo | https://github.com/anomalyco/opencode/tree/v2.4.1 | OpenCode v2.4.1 source | Anomaly | 2026 |
| repo | https://github.com/anomalyco/opencode/commit/9874ba3128 | docs(core): remove the internal Claude Agent spec (#71180) | Anomaly | 2026 |
| repo | https://github.com/anomalyco/opencode/blob/v2.6.7/packages/plugin/src/promise/session.ts | Plugin session hooks (`experimental.step`) | Anomaly | 2026 |
| repo | https://github.com/anomalyco/opencode/blob/v2.6.7/packages/core/src/plugin/provider/claude-agent/claude/query-options.ts | Claude Agent query options | Anomaly | 2026 |
| repo | https://github.com/anomalyco/opencode/blob/v2.6.7/packages/core/src/plugin/provider/claude-agent/language-model/convert-to-claude-message.ts | Claude Agent message converter | Anomaly | 2026 |
| repo | https://github.com/anomalyco/opencode/commit/3a1a03ba9e | fix(core): preserve system prompts in stateless Claude Agent requests (#73127) | Anomaly | 2026 |
