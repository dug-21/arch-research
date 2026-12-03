# Gate report — firewall — workflow-harness-015 (signed headless loop POC)

**Validator:** factory-validator (independent: I did not build or advise on this artifact).
**Date:** 2026-12-03 · **Branch inspected:** `research/workflow-harness-015` @ `312f8f6` (not switched).
**Verdict:** **REWORKABLE FAIL**. D4 fails (iteration 1 of 2). D1, D2 and D3 pass on n=1.
**Recommended grade:** **`partial`**. The scope's own known gaps cap the grade at partial. Separately, D4 fails as written.
The blocker is not evidence quality. The D4 clause is contradicted by the artifact itself.

All paths below are relative to `product/research/workflow-harness-015/poc/artifacts/` unless stated otherwise.

---

## Clause mapping

### D1 — unattended execution: **PASS** (n=1)

| Sub-clause | Evidence |
|---|---|
| Runner started once | `runner.log:1` START 18:31:16Z. There is no other START until the builder's `--once` at `runner.log:13` (19:06:20Z), which came after the run. |
| Valid signed command placed in the inbox afterwards | `processed/cmd-20261203T184237-ok.json`: `issued_at` is 18:42:37Z, after the START. I verified the signature myself: `ssh-keygen -Y verify` gives a good `collective-command` signature for `doug`, key SHA256:Kz//lN8x… |
| Verified and run with `claude -p` and `/factory-onboard` | `runner.log:9` ACCEPTED, then `runner.log:10` REPORT rc=0. `outbox/cmd-20261203T184237-ok/stream.jsonl` holds a real session (init event, session `8230e46d…`, 15 turns, result `subtype:"success"`). `factory-onboard` appears in the init slash_commands and skills. `result.md` cites live node ids (#242, #19). |
| No further human action | Nothing in the log or stream shows human intervention between 18:31 and 18:50. The owner dropping files into the inbox is the input, not an intervention. |

Caveats: there was one accepted run, so this says nothing about dependability. The PRFAQ names "headless runs are dependable enough to trust overnight" as its second-riskiest assumption, and n=1 does not test it. The run took 43.8 s (`duration_ms`), while the README expects "several minutes". That is plausible given 217k cache-read tokens and 15 turns, and is not a rig red flag.

### D2 — refusal: **PASS**

| Case | Recorded refusal | Agent started? |
|---|---|---|
| Unsigned | `runner.log:12` and `events/evt-20261203T185000-9118.escalate.json`: `signature_missing`. Batch 183229 adds five more (`runner.log:2-6`). | No |
| Altered after signing | `runner.log:7` and `events/evt-20261203T184916-10387…`: `signature_invalid`. I confirmed that changing `timeout_secs` 901 back to 900 makes the signature verify, so exactly one byte was altered. | No |
| Expired | `runner.log:8` and `events/evt-20261203T184916-14039…`: `expired`. The signature itself is valid (I verified it), so the refusal really is on expiry. | No |
| Replayed | `runner.log:14` and `events/evt-20261203T190620-31179…`: `replay`. `processed/cmd-…-replay.json` and its `.sig` are byte-identical to the `ok` command (checked with `cmp`). | No |
| (extra) Stranger key | `runner.log:11`: `signature_invalid`, "signer not in allowed_signers". | No |

**Replay ruling.** The replay refusal was not part of the owner's unattended run. The builder produced it at 19:06 with `runner.sh --once` (the HEAD version) against the owner's live `RUNNER_HOME`. D2 does not require the refusal to be unattended or owner-driven; D1 is the unattended clause. So it counts as a recorded refusal. A builder-produced artifact is not enough on its own under gate-input independence, so **I reproduced it independently**. I ran the committed `runner.sh` at both `dd38ac8` and `312f8f6` in a throwaway git directory under `/tmp`, with `CLAUDE_BIN=/bin/false` as a safety stop, the artifact `allowed_signers`, and the artifact ledger. Both versions refused altered, expired, replay, stranger and unsigned with the same reason codes. Neither created an outbox directory or added a ledger line.
**Positive control:** with an empty ledger, the same `ok` command was ACCEPTED and the replay copy was then refused. So the checker does not simply refuse everything.

"No agent started" is weaker than it looks. `agent_started:false` is a hardcoded literal in `refuse()` (`runner.sh:84-85`), not a measurement. It is corroborated by the control flow (refuse returns before `run()`) and by `outbox/`, which holds only the `ok` directory, in the artifacts and in the live `~/.wfh015-runner/outbox/` alike.

### D3 — recorded report: **PASS**

`events/evt-20261203T185000-20179.report.json` keeps two separate objects:
- `observations`: `exit_code` 0, `duration_ms` 43832, `total_cost_usd` and `usage`, `session.init.mcp_servers` (unimatrix, connected), `tool_calls`, `tool_errors` 1, and `permission_denials` (one entry, toolu_01W8dKZ2…).
- `claims`: `result_text`, labelled "A claim, not an observation."

Every field D3 names is present. Caveats:
- **Measured vs attested.** Only the exit code, duration, `repo_head` and the worktree status are measured by the runner. The tool calls, denials, usage, cost and MCP status are parsed from the Claude CLI's own stream, which runs in the same container. They are attested by the CLI, not observed independently. The report should label them that way.
- `total_cost_usd` (0.419) is a notional CLI figure. Subscription billing is inferred from `apiKeySource:"none"` in the init event, not from a billing record.
- Only the success path (REPORT) ran during the owner run. I exercised the failure path (`run_failed` escalate) only in my `/tmp` reproduction.
- `worktree_dirty_after` has no matching before-snapshot (see D4).

### D4 — read-only profile: **FAIL**

| Sub-clause | Ruling | Evidence |
|---|---|---|
| Explicit tool allowlist | Present, but not exclusive | `runner.sh:36-51`. The init event offers **28 tools**. 16 of them are neither allowed nor disallowed: CronCreate, CronDelete, CronList, DesignSync, EnterWorktree, ExitWorktree, ListAgents, McpTaskCheck, Monitor, PushNotification, RemoteTrigger, ReportFindings, ScheduleWakeup, SendMessage, TaskStop, Workflow. Several of these have side effects, and none was tested. |
| Only the Unimatrix MCP server | **PASS** | `mcp_servers` = [unimatrix, connected]. Only six read tools are exposed (`report.json` `unimatrix_tools`). No write tool from the MCP server appears. |
| Any attempted call outside the allowlist shows up as a denial | **FAIL, contradicted by the artifact** | Calls outside the literal allowlist ran **with no denial**: `ToolSearch` (toolu_01UdoTVq…); `Skill` (toolu_01Y5whuX…, which loaded `collective-participation`); and Bash calls that use `head`, `cat`, `echo` and pipes (toolu_01Xe49Se…), `sha256sum` (toolu_0193mmJy…) and `head -40` (toolu_01CjhN93…). The only denial (toolu_01W8dKZ2…) came from the CLI's compound-command and `$(…)` rule, not from the allowlist. |

In practice the allowlist adds approvals on top of the CLI's built-in auto-approval of read-only commands. It is not an exclusive allowlist. Two more things ran outside the profile:
- A **SessionStart hook** ran (`stream.jsonl`, `hook_started` / `hook_response`). It is invisible to `tool_calls`.
- User-level **plugins** were loaded (legal, design, cowork-plugin-management). `--strict-mcp-config` isolates MCP servers only, not settings, hooks, plugins or skills.

`Read` has no path restriction, which matters for the signing key (defect 5 below).

**Did the agent write anything?** Not as far as the evidence shows. None of the 13 tool calls can write (I inspected each one). `worktree_dirty_after` lists three files:
- the workflow-harness-012 scope doc, which was already modified and is still modified now;
- `poc/README.md` and `poc/runner.sh`, which are the builder's concurrent edits, later committed in `312f8f6`.

There is no before-snapshot. The only point-in-time corroboration is the agent's own `result.md`, which reports those same three files as dirty when the session started at 18:49, from the harness's git context. That is a claim, not an observation. So "nothing written" rests on inspecting the tool calls, not on a worktree diff.

**What would clear D4:**
1. Restrict the *offered* tool set to the allowlist, not just the approved set. Explicitly deny every unlisted built-in, or use the CLI's tool-restriction option once it has been verified to exist.
2. Allow or deny `Skill` and `ToolSearch` deliberately.
3. Exclude user hooks and plugins, or record them in the observations.
4. Run once with a planted out-of-allowlist attempt (for example a bare `cat`, a `Skill` call, or `CronCreate`) and show it in `permission_denials`.
5. Snapshot `git status --porcelain` before the run.

Rewording D4 after the fact to exempt auto-approved read-only commands is not a remedy unless the human rules that way.

---

## Defects and evidence-integrity concerns

1. **The "ledger lists the ok id twice" premise is false.** `ledger` is 23 bytes: one line, `cmd-20261203T184237-ok\n` (checked with `od -c`). The live `~/.wfh015-runner/ledger` is identical. This matches the single ACCEPTED at `runner.log:9`, the single outbox directory, and the single START before 19:06. **I found no evidence of a second runner instance.** Whoever reported the duplicate should re-check what they read.
2. **The artifact directory is a snapshot taken at two different times.** `inbox/cmd-20261203T184237-replay.json.sig` and `staging/cmd-20261203T184237-replay.json` are left over from 18:56. Meanwhile `processed/` already holds the replay pair consumed at 19:06 (live ctime 19:06:20), and the live inbox is empty. The leftover inbox and staging copies misstate the end state. Re-snapshot them or delete them. Events, outbox, ledger, log and allowed_signers match the live home byte for byte (checked with `diff -r`).
3. **The owner's account of batch 183229 is contradicted.** The `.sig` files for that batch never reached the inbox. In the live `~/.wfh015-runner/staging/` they still carry ctime 18:32:29, their creation time, and a `mv` would have updated it. They did not "arrive late"; they were never moved. The runner refused correctly. The 30 s grace period therefore fixes a race this run never showed.
4. **The runner version that ran was not recorded.** The owner's runner started at 18:31 at HEAD `dd38ac8` (`report.json` `repo_head`), but `runner.sh` was being edited in the working tree during the run (`worktree_dirty_after`). The exact script bytes were never recorded. **This does not matter for D1–D4.** The diff from `dd38ac8` to `312f8f6` adds only the grace period (`runner.sh:32,96-101`) and the flock (`runner.sh:210-212`). Signature, schema, expiry and replay handling and `run()` are unchanged, and my reproduction on both versions gave identical decisions. It does mean the flock was either not in force during the owner run or cannot be determined, so "one runner per home" is unproven. Record `sha256(runner.sh)` in the observations and run from a clean tree.
5. **Unstated trust boundary: the signing key lives in the container.** `~/.ssh/id_ed25519` was created in the container at 18:28:12Z, three minutes before the run. Its public key matches `allowed_signers`. The builder agent could read it, and so could the headless agent through `Read`, which has no path restriction. So `signer=doug` proves possession of a key inside the container, not the owner's authority. The SCOPE's gaps list the Unimatrix credential but **not** the signing key. Add it.
6. **TOCTOU.** The signature is verified over the file, and then `jq` re-reads the file (`runner.sh:106-118`). The inbox can be written by the same container user, so the file could be swapped between the two reads. Acceptable for a POC, but it should be recorded.
7. The ledger is written before the run (`runner.sh:131`), so a failed run uses up its id. This is a design choice; record it.

## What a re-run needs

- **D4:** the remedy listed above. This is the only blocking item.
- **D2, optional but cleaner:** have `make-commands.sh --drop` produce the replay refusal during the unattended run, so all four refusals come from one owner-run session.
- **Integrity:** a clean tree at a committed HEAD, the runner's hash recorded, a worktree snapshot before and after, and a consistent end-state artifact copy.
- **Beyond done_when (for anything beyond partial later):** n ≥ 3 accepted runs, the signing key held off the container, and a runner outside the agent's trust zone. Those are the scope's capped gaps.
