<!-- Draft Issue for opencode-002. Not opened. Open with:
gh issue create --repo dug-21/arch-research \
  --title "opencode-002 — Validated: OpenCode as primary platform — parity, multi-model access, Unimatrix enhancements" \
  --label factory --label scope:research --label confidence:validated \
  --body-file product/research/opencode-002/ISSUE.md
Then update the Issue link in SCOPE.md. Delete this comment block from the body if preferred. -->

**Scope:** [`product/research/opencode-002/SCOPE.md`](../blob/main/product/research/opencode-002/SCOPE.md) · **Target:** C2 #245 (`grade:partial`) · **Confidence:** validated · **Builds on:** opencode-001 (#77), its staged validated follow-on

## Question

Can OpenCode host the garage's real day-to-day and factory work across Claude, non-Claude frontier, and open/local models without losing Unimatrix context delivery, telemetry, or agent orchestration? What must be built, in OpenCode configuration or in Unimatrix, to get there, and is it worth it?

## Workstreams (W2 and W3 are stop-or-continue gates)

- [ ] **W1** Claude Code feature inventory + mnstd-002 baseline run on Claude Code
- [ ] **W2 — GATE A** Unimatrix auto-injection on OpenCode, canary-echo verified: {first prompt, first child, resume, post-compaction} × {Claude Agent provider, OpenAI (non-Claude frontier)}
- [ ] **W2b — DORMANT** Claude via API key: activated only after the owner adds the provider; run stepped (leader pauses at a W2b gate) or as a follow-up, owner's choice. Run proceeds without it.
- [ ] **W3 — GATE B** Nested orchestration with explicit per-agent model assignment and lineage
- [ ] **W4** Claude access route: terms, cost, surviving features, usage attribution
- [ ] **W5** Port agents/skills/protocols (single source for both harnesses); mnstd-002 shakedown inside OpenCode on Claude / non-Claude frontier / open-local
- [ ] **W6** Two-repo isolation + enrollment cost (opencode-001 stages 3–4)
- [ ] **W7** Ranked Unimatrix enhancement backlog, **as findings only**; owner decides on `dug-21/unimatrix` Issues after synthesis

## Execution placement

Coordinated from **Claude Code** (leader, curator, validator). OpenCode is the system under test, driven headless by `factory-poc`. The W5 in-OpenCode shakedown is the capstone.

## Proof bar

#245 → `proven` only on a validator-verified bundle: mnstd-002 completes inside OpenCode with canary-verified delivery in all four W2 cases, correct graph writes, OpenCode sessions visible to `context_cycle_review` with provider/model attribution, on ≥2 model paths including one non-Claude. One path alone → `partial`. #393 stays `claimed` until W2 is verified. If W2b stays dormant, the Claude side is graded on Claude Agent only.

## Setup (2026-12-23)

OpenCode `v2.6.7` (past opencode-001's v2.4.1 pin, so W1 includes a version diff). Providers: Claude Agent (subscription) + OpenAI. No Claude API-key provider (that is W2b). The owner restarts the research session with `~/.opencode/bin` on `PATH`.

## Infrastructure boundary (owner ruling)

Within this scope **only the owner modifies infrastructure**: the OpenCode install, provider/credential config (including the W2b key), `PATH`, `.devcontainer/`, and any second repo or server for W6. Run agents may install only the run's own artifacts (adapter or plugin under test, ported agent/skill files). A needed infrastructure change → stop and ask here. This is policy, not a control: `~/.opencode/bin` is `0777` and `.devcontainer/` is agent-writable. **The owner accepts this risk for the run.** The validator records any observed infrastructure change; an unrecorded change invalidates the affected evidence. Run sessions use cycle topic `opencode-002` to separate them from the owner's real Claude telemetry.

## Owner decisions needed at G0

1. Approve scope and the W2 kill-gate budget (≤3 sessions before any port work).
2. Which OpenAI model is the non-Claude frontier path, and which open/local model for W5.
3. Confirm Claude Code stays primary until the REPORT ruling.

## Out of scope

Forking OpenCode · routing brain/egress gateway (C3) · switching primary platform mid-run · Issues/merges in `dug-21/unimatrix` · Collective sharing.
