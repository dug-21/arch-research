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

## 3. Run the test (terminal B): one command, no copy-paste

```bash
cd /workspaces/arch-research/product/research/workflow-harness-015/poc
RUNNER_HOME=~/.wfh015-runner SIGNING_KEY=~/.ssh/id_ed25519 ./make-commands.sh --drop
```

It signs a batch, drops signatures before commands into the running runner's inbox, waits for the `ok` run to
finish, drops the replay, and prints the runner's decision for all six commands. Expected: `ok` → `ACCEPTED`
then `REPORT`; the others → `REFUSED` with `signature_invalid` (altered, stranger), `expired`, `replay`, and
`signature_missing` (unsigned, after the 30s grace period). No agent starts for a refusal. Only one runner can
hold a `RUNNER_HOME` at a time (lock file).

Tested end to end on 2026-12-03 with a throwaway key and a stand-in agent (all seven decisions as expected).

## 4. What to send back

`$RUNNER_HOME/runner.log`, `$RUNNER_HOME/events/`, and `$RUNNER_HOME/outbox/<ok-id>/` (`stream.jsonl`,
`result.md`, `stderr.log`). Copy them to `../artifacts/` and tell me. A validator then checks them clause by
clause against done_when.

Worth looking at yourself in the report event: `observations.session.init.mcp_servers` (did Unimatrix
connect?), `tool_calls`, `permission_denials`, `total_cost_usd`/`usage` (subscription or API billing), and
`worktree_dirty_after` (should match what was dirty before).
