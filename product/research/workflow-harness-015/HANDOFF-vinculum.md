# workflow-harness-015 → collective/vinculum: hand-off from the signed-loop POC

**From:** the Research Garage (`arch-research`). **To:** the `collective`/`vinculum` repository, as input to
its own runner POC. **Date:** 2026-12-03.
**Boundary (owner decision):** this was the garage's only Collective POC. Everything below is the vinculum's to
build. The garage stays a registered project and the owner of model routing.

**What exists:** `runner.sh` + `make-commands.sh` on branch `research/workflow-harness-015` (`poc/`), with the
owner's run evidence in `poc/artifacts/`. Grade: see `reports/gate-firewall.md` (independent validator). The
ceiling is partial: the runner ran in the same container as the agent.

## Settled by the run (observed, not assumed)

- **The loop works.** A signed `direct(refresh)` dropped after the runner started was verified and executed
  headless (`claude -p "/factory-onboard"`, 44 s, 15 turns, exit 0) and recorded as a `report`.
- **The refusals work.** Unsigned, altered, signed by an unknown key, expired, and replayed commands were each
  refused with a reason code and no agent start.
- **`ssh-keygen -Y sign/verify` is enough for v1 signing.** Namespace `collective-command`, an
  `allowed_signers` file, no new dependency.
- **MCP works headless.** `--mcp-config <file> --strict-mcp-config` loaded only Unimatrix, which connected;
  the agent read the live board.
- **Subscription auth works headless.** `apiKeySource: "none"`. `total_cost_usd` is still reported, as a
  notional figure.
- **The observation/claim split is cheap.** `--output-format stream-json --verbose` gives the runner the init
  event (model, MCP status, offered tools), every tool call, and `permission_denials`, without asking the
  agent to report anything.

## Design inputs for the vinculum runner

1. **Run the agent with `docker exec`, not on the host.** Claude stays in the devcontainer. The host runner
   holds the public key and the auth token and runs
   `docker exec -e CLAUDE_CODE_OAUTH_TOKEN=… <container> claude -p …` (or `devcontainer exec`). That gives the
   trust-zone split this POC could not show. The token is still visible to the agent process during the run.
   The egress proxy is what closes that.
2. **Auth profile: `claude setup-token` now, an API key or brokered credentials later.** The token is
   long-lived but expires. The runner should know its expiry, `escalate` ahead of it, and refuse to start a
   run on an expired token. Auth is already a per-kind setting in the PRFAQ.
3. **Limit the tools that are offered, not only the tools that are approved.** The allowlist was not the only
   gate:
   - read-only shell commands (`cat`, `head`, `echo`, `sha256sum`) ran without being listed;
   - `Skill` and `ToolSearch` ran without being listed;
   - the session was *offered* `CronCreate`, `RemoteTrigger`, `Workflow`, `SendMessage`, `ScheduleWakeup` and
     `EnterWorktree`, none listed either way. Some of these can launch or schedule work.

   A credential profile should define the offered tool set and treat anything outside it as a defect. Force
   `--permission-mode default` so a user-level `auto`/bypass mode cannot widen it. User hooks and plugins also loaded into the
   headless session (a SessionStart hook fired); exclude them or record them as part of the profile.
4. **One runner per inbox, enforced.** Nothing in the POC run showed a double run (an earlier "ledger
   lists the id twice" report was the builder misreading its own output). Two runners on one inbox could still
   both run one command, so the POC now takes a `flock` per runner home. The Rust runner needs the equivalent
   plus an atomic accept (ledger write and claim of the command in one step).
5. **Commands arrive as two files, so arrival is not atomic.** The owner's first batch was refused because its
   `.json` files reached the inbox without their `.sig` files (hand-run copy commands). Options: one file (signature embedded or the pair bundled), a grace
   period keyed on ctime (what the POC does), or git as the transport, which makes the pair atomic per commit.
6. **Set the model per kind.** The run inherited `claude-opus-5-5` from user settings. The PRFAQ suggests a mid
   tier for `refresh`. Pass `--model` from the kind's settings.
7. **Take a worktree snapshot before the run as well as after.** The POC only recorded after, so "no write"
   was inferred from matching known-dirty files rather than measured. Likewise label the source of each
   observation: tool calls, denials, cost and MCP status came from the CLI's own stream (harness-reported),
   while exit code, duration, HEAD and worktree state were measured by the runner. Record the runner script's
   hash with every event.
8. **`context_cycle_review` is a mutation for profile purposes.** It can auto-close a cycle, so read-only kinds
   must not get it.
9. **The test harness is part of the deliverable.** The POC's hand-written copy-paste instructions failed for
   the owner. `make-commands.sh --drop` (signs a batch, drops signatures first, waits for the run, drops the
   replay, prints every decision) replaced them. Ship an equivalent with the vinculum runner and test it
   before handing it over.

10. **Keep the signing key out of the agent's zone.** The owner's key for this run was generated inside the
    devcontainer minutes before the run, readable by the headless agent. The vinculum runner must verify
    commands signed on the laptop and never have the private key in a container.

## Not tested here

Host placement and `docker exec`; devcontainer bring-up; queueing beyond one at a time; budgets beyond a
wall-clock `timeout`; spend limits; stall detection and resume; standing orders; `rule`/`escalate`
round trip; event attestation (events were unsigned files); egress control.
