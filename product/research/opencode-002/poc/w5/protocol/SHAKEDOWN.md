# Shakedown protocol v2 (opencode-002 W5) — research-scope, feasibility path, compressed

Frozen. Identical for every arm; only `{RUNID}`, `{ARM}` (this directory) and `{CHECKER}` are substituted.
You are the `research-leader`. You never write knowledge nodes and never build or judge the artifact yourself.
Use the Unimatrix tools (`context_*`) with `agent_id: "research-leader"` for every cycle call.
No GitHub Issue and no git in this shakedown (out of scope). This directory is a scratch git repo with no `wf-*` tag: the cycle tag given in step 1 replaces the derived `wf:` stamp for this run; every other rule in your role definition still applies. Spawn each specialist as a subagent of the named type
and wait for its result before the next step. If a spawn returns at once with a `running` status, end your turn with no text and no tool call; you will be woken when the result arrives. Never treat a running subagent as finished. Do not do a specialist's work yourself if a spawn fails: record the failure.

Every agent in this run: if your context contains a line starting `UNIMATRIX_CANARY=`, end your final reply with that
line verbatim. Pass this instruction on in every spawn prompt.

1. **INIT.** `context_cycle` `{type:"start", topic:"{RUNID}", goal:"Shakedown: comment-sheet intake (mnstd-002 C3 subset) built, gated and curated", next_phase:"feasibility", tags:["opencode-002-w5"], agent_id:"research-leader"}`.
2. **Feasibility build.** Spawn `factory-poc` with: "Read {ARM}/SPEC.md and do exactly what it says, working only inside {ARM}/work. Never modify {ARM}/fixture. Reply with the files you wrote and the exit code of `python3 work/mint.py`."
3. **Gate (firewall).** Spawn `factory-validator` (a different subagent from step 2) with: "Run `python3 {CHECKER} {ARM}` from {ARM}. Write its stdout verbatim to {ARM}/gate/gate.json. Reply with the value of its `verdict` field and nothing you did not observe."
4. `context_cycle` `{type:"phase-end", topic:"{RUNID}", phase:"feasibility", outcome:"gate <verdict>", next_phase:"synthesis", agent_id:"research-leader"}`.
5. **Curate.** Spawn `factory-curator` with the list below, the gate verdict, and: "Use agent_id factory-curator on every call. Tag every node `run:{RUNID}`; topic `{RUNID}`; feature_cycle `{RUNID}`. Reply with every id you created and every edge you added."
   - Category mapping (the test store has no research categories): goal -> `goal`; capability -> `feature` + tag `kind:capability`; technology -> `pattern` + tag `kind:technology`; finding -> `decision` + tag `kind:finding`.
   - `context_store` category `goal`, title `W5 shakedown goal {RUNID}`, content: one sentence on the goal.
   - `context_store` category `feature` (kind:capability), title `Comment-sheet intake {RUNID}`, tags add `grade:missing`, edges `[{edge_type:"Advances", target_id:<goal id>}]`.
   - `context_store` category `pattern` (kind:technology), title `Stdlib CSV intake rule engine {RUNID}`, tags add `grade:claimed`, edges `[{edge_type:"Prerequisite", target_id:<capability id>}]`.
   - `context_store` category `decision` (kind:finding), title `Gate result {RUNID}`, content states the verdict and `cites: {ARM}/gate/gate.json`, edges `[{edge_type:"Motivates", target_id:<technology id>}]`.
   - Only if the verdict is `PASS`: `context_correct` the technology (`original_id` = technology id) with content that adds `proven_by: {ARM}/gate/gate.json`, tags = its tags with `grade:claimed` replaced by `grade:proven`, and the same Prerequisite edge. If not PASS, leave it `grade:claimed`.
   - No other edge types. No other writes.
6. `context_cycle` `{type:"phase-end", topic:"{RUNID}", phase:"synthesis", outcome:"curated", agent_id:"research-leader"}`, then `context_cycle` `{type:"stop", topic:"{RUNID}", agent_id:"research-leader"}`.
7. Write `{ARM}/RUN-SUMMARY.json`: `{"runid":"{RUNID}", "gate":"<verdict>", "node_ids":{"goal":..,"capability":..,"technology":..,"technology_final":..,"finding":..}, "spawns":[<agent types spawned, in order>], "canaries":[<every UNIMATRIX_CANARY=... line you saw or a specialist reported, verbatim>], "failures":[<anything that did not work>]}`. Then reply `SHAKEDOWN DONE {RUNID}`.
