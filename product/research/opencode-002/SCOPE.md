# opencode-002 — OpenCode as the primary platform: parity, multi-model access, and the Unimatrix work it requires

**Status:** done — closed 2026-12-26 at the owner gate (Issue #105): dual-home accepted; #245 split (hosting partial, routing missing); UMX-1 sequenced first; executables merged to main\
**Goal(s):** Sovereign local-first dev/research loop (Unimatrix #242) (primary) · Continuously-improving research factory (#19)\
**Capability target(s):** Routing-capable agentic harness — C2 (#245, `grade:partial`). The routing contract C3 (#244) and native adapter candidate #393 are interface dependencies. Reflexive loop #66 is a guarded dependency (telemetry must survive the move).\
**Confidence-required:** validated\
**Phase / area:** workflow harness and memory integration\
**Cycle topic / Issue:** `opencode-002` / https://github.com/dug-21/arch-research/issues/105

---

## The question

The owner's primary platform is Claude Code. The goal is to test many models, frontier and non-frontier, from one harness, while keeping Claude models available so the switch stays consistent. OpenCode is the leading candidate because it can share Unimatrix as its memory layer. Moving to it means every Claude Code feature the garage relies on must either work, be ported, or be supplied by an OpenCode or Unimatrix enhancement.

> Can OpenCode host the garage's real day-to-day and factory work across Claude, non-Claude frontier, and open/local models without losing Unimatrix context delivery, telemetry, or agent orchestration? What exactly must be built, in OpenCode configuration or in Unimatrix, to get there, and does the benefit justify the cost?

## Why it matters

- Multi-model testing is the main way to separate "Claude is good at this" from "the method is good at this." Today the garage cannot run that comparison.
- Unimatrix is the asset that compounds. A harness switch that silently drops context injection or telemetry would degrade the KB and blind the reflexive loop (#66) without raising any error.
- The output doubles as a **ranked Unimatrix enhancement backlog**, needed whether or not the migration happens.

## Known constraints & prior art *(build on these — do not re-derive)*

- **opencode-001** ([REPORT](../opencode-001/REPORT.md), directional, done): verdict ASSEMBLE a bounded pilot. Its *staged validated follow-on* is the backbone of this scope; stages 1–2 are adopted here, and stage 3–4 (two-container isolation, enrollment) are adopted in W6. Re-verify its version pins (OpenCode v2.4.1 `6f05140`, Unimatrix `e2194af8`) against current releases before reuse.
- **#396:** the shipped Unimatrix OpenCode shim uses the V1 plugin export, which does not satisfy the v2 load contract. It observes asynchronously and never auto-injects into prompt, child context, or compaction. Its injection log records *selection*, not delivery.
- **#395:** the Claude Agent provider disables ordinary Claude Code hooks, and its converter skips generic system messages. System-append injection is predicted to be lost silently on that path. The candidate portable placement is bounded user content at admission, with provenance.
- **#405 (lesson):** verify integration at the consumer, after the final translation.
- **#86:** no harness does content/sensitivity-aware routing or egress enforcement; a gateway one layer down owns that. Claude Code's `ANTHROPIC_BASE_URL` is a native egress choke-point. This scope evaluates the *harness*, not the routing brain.
- **#252 / #253 / #255:** OpenCode registry and do-not-fork position, provider transport (`@opencode-ai/llm`), harness–provider–model tool-call contract.
- **mnstd-002:** the shakedown that proved #386/#387 in Claude Code, reused here as the regression acceptance test.
- The Unimatrix #173 issue (leader subagent sessions lacking a spawn tool) bears directly on nested orchestration.

## Bounded investigation (workstreams)

Ordered. **W2 and W3 are stop-or-continue gates**: if either fails on both Claude and non-Claude paths, stop, write the synthesis, and do not port the remaining features.

- **W1 — Claude Code feature inventory and baseline.** Enumerate what the garage actually uses in Claude Code: 10 factory agent types, ~22 skills, 7 workflow protocols, hooks (UserPromptSubmit context injection, tool hooks, SubagentStart), MCP (`context_*`), nested subagent spawning, permission modes, `gh`/git use, the statusline, and transcript-reading tools (`opcost`). Run the chosen baseline protocol (mnstd-002 shakedown) once on standalone Claude Code with pinned versions and record the lifecycle and learning signals it produces. **Setup (owner, 2026-12-23):** OpenCode is installed by hand in the current devcontainer; the container is not rebuilt during the run, so the installed version is the pin. Record `opencode --version` and the configured providers (Claude, OpenAI/Codex models). If the installed version is past v2.4.1, diff its plugin, hook, and provider contracts against opencode-001's findings and re-verify only what changed. Moving the install into the devcontainer definition is deferred. **Recorded:** `opencode v2.6.7` at `~/.opencode/bin/opencode` (not on the default `PATH` at scoping time; the owner restarts the research session with `PATH` corrected; the directory is mode `0777`, so it is agent-writable, an accepted risk, see *Infrastructure boundary & accepted risks*). Providers stored: **Claude Agent** (subscription delegation, `claude-agent/*`) and **OpenAI** (`openai/*`). No Claude API-key provider is configured; that path is the dormant W2b. v2.6.7 is past opencode-001's v2.4.1 pin, so the W1 diff is required, starting with the Claude Agent provider spec and the plugin and hook contracts behind #395 and #396. *Output:* `findings-W1.md` — the parity denominator, the version pin and diff, and the baseline trace.
- **W2 — GATE A: Unimatrix context delivery on OpenCode.** Port or replace the shim with a native v2 plugin or server adapter (candidate #393) that auto-injects on prompt admission, child start, resume, and post-compaction. Prove delivery with a **synthetic canary the model must echo**; a log line is not evidence. Test all four cases × two model paths: Claude via the Claude Agent provider, and one non-Claude frontier model (OpenAI provider). *Output:* `findings-W2.md` — a 4×2 delivery matrix (pass/partial/fail) with request/response evidence, and the placement that works.
- **W2b — DORMANT: Claude via API key.** *Not active at launch.* Activated only by the owner after they add a Claude API-key provider to the OpenCode configuration (infrastructure is owner-modified; see below). Question: if Claude Agent fails or is partial in W2, does the API-key route deliver the canary in all four cases, so the failure belongs to the Agent route and not to Claude? Same canary method and evidence as W2; adds a third column to the W2 matrix. The run proceeds on W2 alone if W2b is never activated. The owner chooses at activation whether it runs inside this run (stepped: the leader pauses at a W2b gate) or as a follow-up scope. *Output:* `findings-W2b.md`.
- **W3 — GATE B: nested orchestration.** Can an OpenCode primary agent spawn a leader that spawns specialists, each with an explicitly assigned model, with child model overrides governed and lineage preserved for cycle attribution? *Output:* `findings-W3.md` — a spawn-depth and model-assignment trace across the three model paths.
- **W4 — Claude access route.** Compare the Claude Agent provider (subscription delegation) against the API-key route and any other supported route, using documentation and terms; runtime evidence for the API-key route comes only from W2b if activated. Criteria: vendor terms, cost per run, features that survive (hooks, injection, tool execution owner), and usage attribution corroborated by vendor-side evidence. *Output:* `findings-W4.md` — a route matrix and a recommended route for "Claude for consistency."
- **W5 — Feature parity port and multi-model run.** Port agents, skills, and protocols to OpenCode equivalents (agents/commands/skills/plugins), keeping **one source that serves both harnesses** where possible so they do not drift. Then run the mnstd-002 shakedown inside OpenCode on (a) Claude, (b) a non-Claude frontier model, and (c) an open/local model, with identical prompts and tasks. *Output:* `findings-W5.md` — the parity table (native / port / needs-enhancement / no-equivalent, per model path) and per-model shakedown results: gates cleared, graph writes correct, cost, wall time.
- **W6 — Isolation and enrollment (from opencode-001 stages 3–4).** Two repositories, two Unimatrix slugs (the second repository and any second OpenCode server are provisioned by the owner under the infrastructure boundary). Run positive and negative canary isolation, a reconnect/resume without duplicate credit, and the manual-step count to enroll a third repo. *Output:* `findings-W6.md`.
- **W7 — Unimatrix enhancement backlog (cross-cutting).** Every gap from W2–W6 that Unimatrix, not OpenCode, should close becomes a ranked enhancement with a `done_when`. Seed candidates: (1) native v2 adapter; (2) automatic inject at admission/child/resume/compaction; (3) delivery accounting that correlates retrieval → delivery → model call; (4) provider/model attribution preserved on every telemetry route; (5) harness-agnostic cycle telemetry so `context_cycle_review` sees OpenCode sessions; (6) replay deduplication after event-stream loss. *Output:* `findings-W7.md`. These are **findings only**. Opening Issues in `dug-21/unimatrix` is an owner decision taken after synthesis.

## Expected output (FINDINGS / REPORT)

1. Seven findings files and a `REPORT.md` with a migrate / dual-home / park recommendation, per model path.
2. The parity table: every inventoried Claude Code feature against OpenCode, per model path.
3. The Unimatrix enhancement backlog, ranked by whether it blocks migration, with each item's `done_when`.
4. A cost/benefit statement: per-run cost and quality across models from W5, against the engineering cost of W2/W3/W5 ports.
5. If the recommendation is migrate or dual-home: a staged migration plan (what moves first, what stays on Claude Code, the rollback point).

## Proof bar *(D7)*

- **#245 (C2) may move to `proven`** only on a validator-verified evidence bundle showing the mnstd-002 shakedown completing inside OpenCode with: canary-verified Unimatrix delivery in all four W2 cases; correct graph writes; cycle telemetry visible to `context_cycle_review` with provider/model attribution; and at least two model paths, one of them non-Claude. One path passing alone grades `partial`.
- If W2b stays dormant, the Claude side is graded on the Claude Agent route only, and the REPORT says so.
- **#393 (adapter candidate)** stays `grade:claimed` until the W2 matrix is verified and attached.
- The **validator runs in Claude Code**, outside the system under test, and is never the agent that built the adapter or ports.
- Adapter code, screenshots, documentation, a selection row, or a successful MCP call alone do not clear the bar.

## Execution placement

The run is **coordinated from Claude Code**: the research-leader, curator, and validator run there. OpenCode is the system under test, driven headless (CLI or server API) by `factory-poc`. Claude Code is the known-good baseline; running the run from inside an unproven harness would make failures uninterpretable. The W5 shakedown *inside* OpenCode is the capstone that shows OpenCode can host the garage.

## Infrastructure boundary & accepted risks *(owner ruling, 2026-12-23)*

- **Within this scope, the owner alone modifies infrastructure.** That covers the OpenCode install and binary, its provider and credential configuration (including adding the W2b API key), `PATH` and shell setup, and `.devcontainer/`. No run agent (leader, POC, researcher, validator, curator) edits these. Agents may install the run's *own* artifacts (the Unimatrix adapter or plugin under test, ported agent and skill files) in the repo or OpenCode project configuration. If a run needs an infrastructure change, it stops and asks the owner through the Issue.
- **This boundary is a policy, not a control.** The OpenCode install directory is mode `0777`, and `.devcontainer/` is agent-writable (the open EB-7.9 finding in workflow-harness-016). Nothing technically prevents an agent from editing either. **The owner has accepted this risk for the duration of the run.** The validator records any observed infrastructure change in the gate report; an unrecorded change invalidates the affected evidence.
- OpenCode runs in the owner's daily devcontainer, not a disposable one. Claude Agent delegation reuses the owner's Claude Code login, so OpenCode sessions share telemetry with real work. Mitigation: every run session uses the `opencode-002` cycle topic so it can be separated. Accepted.

## Decision log *(from scoping conversation, 2026-12-23)*

- **Purpose:** move beyond Claude Code toward a harness that can test many models (frontier and non-frontier) while keeping Claude available for consistency. Not primarily about the routing brain (#86 places that in a gateway).
- **Harness choice:** OpenCode is the candidate because it can share Unimatrix. A brief alternative-harness check (Codex CLI, Goose) was discussed but not included in this scope; a failure at W2 or W3 reopens the harness question.
- **"Codex under OpenCode"** means OpenAI models through OpenCode's OpenAI provider, not the Codex CLI harness.
- **Context injection** is the first stop-or-continue gate, ahead of nested spawning.
- **Execution placement:** coordinated from Claude Code; OpenCode is the system under test.
- **Unimatrix enhancements:** findings first; the owner decides on `dug-21/unimatrix` Issues after synthesis.
- **Install:** manual install today, no devcontainer rebuild; the installed version is the pin. Moving it into the devcontainer definition is deferred.
- **Prior work:** opencode-001 audited v2.4.1 from source (directional); this scope supplies the runtime evidence and a v2.4.1 → v2.6.7 diff, not a full re-audit.
- **Still open at G0:** the W2 kill-gate budget, the specific OpenAI model, the open/local model for W5, and confirmation that Claude Code stays primary until the REPORT ruling.

## Explicitly out of scope

- Forking OpenCode. Changes go into configuration, plugins, or Unimatrix.
- The routing brain or egress gateway (C3 / #86). The harness only needs to accept an explicit per-agent or per-session model assignment.
- Switching the owner's primary platform during the run. Claude Code stays primary until the owner rules on the REPORT.
- Opening Issues or merging changes in `dug-21/unimatrix` (W7 produces findings only).
- Model-quality benchmarking beyond the shakedown tasks; Collective cross-store sharing (deferred per opencode-001).
- Changing live credentials or billing beyond the disposable trial setup W4 needs.

## Coverage / done call

Stop W2/W3 at the first gate failure that holds on both a Claude and a non-Claude path. That failure is a valid outcome and goes into the REPORT. Otherwise, the parity table is complete when every W1 feature has a verdict cell for every model path, with empty cells recorded explicitly. The agent proposes "sufficient"; the **owner confirms** at the synthesis gate.

## Budget *(to confirm with owner at G0)*

Proposed cap: one W2 kill-gate pass of ≤3 working sessions before any W5 port work begins. Model spend for W5's three-path shakedown to be estimated in W4 and approved before W5.
