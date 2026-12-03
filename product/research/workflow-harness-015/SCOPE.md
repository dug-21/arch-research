# workflow-harness-015 — Validated POC: the signed headless loop (shell script)

**Status:** closed 2026-12-03. Owner accepted **partial**; premise demonstrated, D4 handed to vinculum.
**Theme:** `workflow-harness` · **Source:** `../workflow-harness-014/inbox/` (Collective PRFAQ v0.7, ship criterion 1; build-order step 1)
**Confidence-required:** validated. The evidence is the recorded run, not this document.
**Boundary (owner decision 2026-12-03):** this is the garage's only Collective POC. Anything further goes to
the `collective`/`vinculum` repository.
**Executables:** branch `research/workflow-harness-015`, path `poc/`.

## Claim under test

A signed `direct(refresh)` command is verified and executed headless by a runner, and the result is recorded,
with no human starting the run. An unsigned, altered, expired or replayed command is refused.

## done_when (each clause needs a recorded artifact)

1. **D1 — unattended execution.** The runner is started once. A valid signed command placed in its inbox
   afterwards is verified and run (`claude -p`, `/factory-onboard`) with no further human action.
2. **D2 — refusal.** Unsigned, altered-after-signing, expired and replayed commands are each refused, with a
   recorded reason, and no agent is started for any of them.
3. **D3 — recorded report.** Each run produces a `report` event whose fields are split into runner
   `observations` (exit code, duration, cost/usage, MCP server status, tool calls and denials) and agent
   `claims` (the result text).
4. **D4 — read-only profile.** The agent runs with an explicit tool allowlist and only the Unimatrix MCP
   server. Any attempted call outside the allowlist shows up as a denial in the observations.

## Known gaps, stated up front (cap the grade at partial)

- **No trust-zone separation.** The runner runs in the same devcontainer as the agent. The PRFAQ's runner sits
  on the host, outside the agents' reach. This POC proves the loop's mechanics, not where trust sits.
- **The Unimatrix credential lives in the container.** The allowlist withholds write tools, but the token is in
  the agent's reach. The PRFAQ's runner mints a scoped credential instead.
- **No runner attestation key.** Events are unsigned files.
- **Outbox = captured stdout.** The agent gets no Write tool. The runner writes the outbox from the agent's
  final result. This is a deliberate narrowing of the PRFAQ's "agent leaves an outbox file".
- **Headless subscription-token billing** is observed, not assumed.

## Out of scope

Host runner, devcontainer bring-up, Rust, queueing beyond one-at-a-time, standing orders, `rule`/`escalate`
round trip, stall recovery, Jurati.

## Outcome (owner decision, 2026-12-03)

- Validator gate (`reports/gate-firewall.md`): D1–D3 PASS (n=1), D4 FAIL. Recommended grade: partial.
- **Owner accepted partial and closed the POC.** The premise (a signed command runs headless and is recorded,
  and bad commands are refused) is demonstrated. The negative and security tests (D4: offered-tool control,
  hooks/plugins, key custody) are to be proven against the vinculum runner design, not reworked here.
- No second rework iteration. Executables stay on branch `research/workflow-harness-015` as reference for
  `HANDOFF-vinculum.md`.
- No graph write yet: the capability this grades is created by the pending workflow-harness-014 decompose.
