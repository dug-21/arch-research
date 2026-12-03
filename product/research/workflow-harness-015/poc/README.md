# workflow-harness-015 POC — run it

Scope and done_when: `../SCOPE.md` (on `main`). Files: `runner.sh` (the runner), `make-commands.sh`
(signed test commands), `mcp.json` (Unimatrix only, loaded with `--strict-mcp-config`).

## 1. One-time setup (your terminal)

```bash
cd /workspaces/arch-research/product/research/workflow-harness-015/poc
export RUNNER_HOME=~/.wfh015-runner
mkdir -p $RUNNER_HOME
# Trust your public key for the "collective-command" namespace:
echo "doug namespaces=\"collective-command\" $(cut -d' ' -f1,2 ~/.ssh/id_ed25519.pub)" > $RUNNER_HOME/allowed_signers
```

No ssh key in the container? Either `ssh-keygen -t ed25519` one here (weaker: the key then sits in the agent's
container), or sign on your laptop with `ssh-keygen -Y sign -n collective-command` and copy the `.json` +
`.json.sig` in.

## 2. Start the runner (terminal A). You start it once and do nothing else.

```bash
RUNNER_HOME=~/.wfh015-runner ./runner.sh          # polls every 60s; POLL_SECS=15 to go faster
```

## 3. Make and drop commands (terminal B)

```bash
export RUNNER_HOME=~/.wfh015-runner
SIGNING_KEY=~/.ssh/id_ed25519 ./make-commands.sh   # prints batch=<b>
cd $RUNNER_HOME/staging
mv cmd-<b>-ok.json* cmd-<b>-unsigned.json cmd-<b>-altered.json* cmd-<b>-expired.json* cmd-<b>-stranger.json* ../inbox/
# wait for the ok run to finish (REPORT line in terminal A), then:
mv cmd-<b>-replay.json* ../inbox/
```

Expected: `ok` → `ACCEPTED` then `REPORT` (a `/factory-onboard` run takes several minutes). The others →
`REFUSED` with `signature_missing`, `signature_invalid` (×2), `expired`, `replay`. No agent starts for a refusal.

## 4. What to send back

`$RUNNER_HOME/runner.log`, `$RUNNER_HOME/events/`, and `$RUNNER_HOME/outbox/<ok-id>/` (`stream.jsonl`,
`result.md`, `stderr.log`). Copy them to `../artifacts/` and tell me. A validator then checks them clause by
clause against done_when.

Worth looking at yourself in the report event: `observations.session.init.mcp_servers` (did Unimatrix
connect?), `tool_calls`, `permission_denials`, `total_cost_usd`/`usage` (subscription or API billing), and
`worktree_dirty_after` (should match what was dirty before).
