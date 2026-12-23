# opencode-002 GATE B (W3): nested orchestration, validator report

**Validator** factory-validator (Claude Code, outside the system under test). Not involved in building or advising on the W3 rig. **Date** 2026-12-23.
**Artifact** `research/opencode-002` @ `853507aefffa1074cdf9d6ea7f6716811e4b76b8`, `product/research/opencode-002/poc/w3/**`, rig frozen at `f45920c`. Inspected in a detached scratch worktree; branch not edited. No model runs, no infra/provider changes, no Unimatrix writes.

## Verdict: **PASS** (Gate B continue). Not a proof of #245.

## Bar (SCOPE W3)
"Can an OpenCode primary agent spawn a leader that spawns specialists, each with an explicitly assigned model, with child model overrides governed and lineage preserved for cycle attribution? ... trace across the three model paths." Stop rule: fail only if it holds on both a Claude and a non-Claude path.

| Clause | Evidence checked | Result |
|---|---|---|
| primary → leader → specialist (depth 3) | N1/N2/N3, 9/9 arms max_depth 3, one session per role | met, both paths, mixed providers |
| each with explicitly assigned model | per-session served model vs `agents.config()`; config regenerated and hash-matched per arm | met (see trust boundary) |
| child model overrides governed | OV: override applied silently, detected (4/4). GU: refused by our plugin (4/4). GA: allowlist applied (2/2) | **partial-native**: detectable natively, refusable only by a project plugin (policy hook, removable by anyone who can edit `.opencode/`) |
| lineage preserved | OpenCode `parentID` in exports agrees with plugin step records, all 20 arms | met inside OpenCode |
| ...for cycle attribution | nothing consumed the ids; `context_cycle_review` not exercised | **not met / not tested** |
| three model paths | Claude Agent + OpenAI only; no local provider (infra boundary) | **2 of 3**; local path untestable, not failed |

Stop rule not triggered: no clause failed on both Claude and non-Claude paths.

## Checks performed
1. **Frozen hashes.** `sha256sum -c FROZEN.sha256` all 6 OK at head; each file byte-identical between `f45920c` and `853507a`. All 20 `meta.json` record `agents_py_sha256` a67618c0 / `plugin_sha256` 6be7c180 (frozen values). Earliest arm start 14:00:52Z, 3 s after the freeze commit (14:00:49Z). `selftest.py` is the only non-frozen executable; it was added post-run (as disclosed).
2. **Checker re-run** (`check.py --no-write`, flags reconstructed from `run_all.sh`/meta): all 20 reproduce the stored verdict, `problems: []` everywhere. Self-test re-run on a copy of the evidence: 11/11 OK.
3. **OpenAI served model.** `ws.receive` records carry `servedModel` from `response.created`/`response.completed`. Note: these are the frozen plugin's extraction of the vendor frame, not raw frames; the instrument is frozen and red-tested, so accepted as measured.
4. **Claude served model.** Attribution by content: N3 ×3 each resolves to 3 distinct transcript files (no shared attribution), route `anthropic/login`, entrypoint `opencode`. The checker fails on 0 or >1 candidates. This is **attested** (Claude Code's own `message.model` log), not wire-measured; the report states so correctly.
5. **Override detection (native).** In OV1.r1/OV2.r1 exports, the leader's tool-call input carries `model: openai/gpt-…` and the child `info.model` differs from the configured spec model. Confirmed from OpenCode's own store, not only the plugin ledger.
6. **Refusal.** GU arms: 2 sessions only, no `w3-spec` session; the guard error text appears in OpenCode's leader export (independent of the plugin's own `decision:"rejected"` ledger line). GA: ledger shows `decision:"allowed"` and the child served the allowlisted model.
7. **rc=1.** Exactly the 11 arms with an OpenAI primary have rc=1; N1/N3 (Claude primary) rc=0. Consistent with the disclosed root-session empty-turn defect.
8. **Infra.** Server-descendant env scan in meta shows only W3_* and CLAUDE_CODE_DISABLE_* style vars; no observed infra change in the artifact. Nothing to record under the boundary.

## Self-test independence
Not self-confirming in structure: cases mutate real captures and the checker (frozen pre-run) must flip. Gaps:
- Written post-run by the builder, so case choice could be fitted to known outcomes; mitigated because the checker itself was frozen.
- No red case for Claude transcript attribution (missing transcript, duplicate/ambiguous match), or for a driver that silently fails to export a child (a GU arm would then still need the plugin `rejected` line; I confirmed refusal independently via export text, check 6).
- `GA` arms run under the override judge; nothing asserts the guard decision there (I checked it manually).

## Envelope
OpenCode v2.6.7 (binary sha in `ENVELOPE.json`); `claude-agent/claude-haiku-4-5-20251001`, `openai/gpt-5.6-luna`, `openai/gpt-6-luna`; default `subagent_depth: 2` (D4 at 3); n = 3 nesting, 2 override/guard, 1 allowlist/D4; cheapest tiers; override targets OpenAI only; no Claude→Claude swap, no override into the Claude route.

## What this does not establish
- **Cycle attribution in Unimatrix:** lineage exists in OpenCode; nothing proves `context_cycle_review` sees it (W7 item 5; #245 clause).
- **Local/open path:** untestable here, not failed.
- **Exit-code-1 defect** on OpenAI-primary roots: unfixed; headless automation keying on exit code will misread success.
- **Native governance of models:** OpenCode has none; refusal is our plugin only.
- Claude served model is attested, not measured; idle-stop, child follow-up and resume across restart not measured.

## Grade recommendation
No grade move from Gate B. #245 (C2) stays below `proven` (W5 shakedown, cycle telemetry and graph writes outstanding). If the curator records W3 against a node, it supports at most `partial` for nested orchestration on OpenCode within the envelope above. Remedy to strengthen: a Claude-route transcript-attribution red test, an override into the Claude route, and a W5/W7 run where `context_cycle_review` consumes the parentID chain.

## Local path addendum, 2026-12-23

**Validator** factory-validator. Not involved in building or advising on the local rig. **Artifact** `research/opencode-002` @ `19e866836582459cf0a27a9bef84d50f81db8662`, `poc/w3/` (`bin/*_local.*`, `project-local/`, `evidence-local/`), rig frozen `c6981ca`, post-run fixes `0010413`. Inspected in a detached scratch worktree, branch not edited. No model runs, no infra changes, no Unimatrix writes. Findings read: `findings-W3.md` § "Local path (qwen3:30b-a3b)" (main `91ae7ab`).

### Verdict (local path): **PASS** (Gate B continue). Clause "three model paths" moves from 2 of 3 to **3 of 3 within the envelope below**. Still not a proof of #245.

### Checks performed
1. **Freeze before runs.** Freeze commit 17:12:45Z. Earliest arm `started` is 1798045969.49 = 17:12:49Z. At `c6981ca`, `FROZEN.local.sha256` is 10/10 OK. At head it is 8/10: only `check_local.py` and `selftest_local.py` differ, both changed in `0010413` (disclosed). `FROZEN.sha256` (original rig, including `check.py` and `agents.py`) is all OK at head. The other commits between the freeze and the evidence commit touch only `poc/w5` and `poc/w6`.
2. **Post-run edits changed no judging rule.** The `check_local.py` diff has two hunks. (a) The `http_served` set that drives the `servedBy` *label* is now limited to `kind=="primary"` records. That set does not feed `judge`. (b) It strips a trailing `/` from argv. I ran both versions (`c6981ca` and `0010413`) on a copy of all 18 arms with the `check_all_local.sh` flags. **18/18 verdicts are identical to each other and to the stored `verdict.json`.** The full verdict objects, excluding the `servedBy` field, are byte-equal. The `servedBy` label differs on 10 O5-primary rows (the frozen version mislabels them "ollama"). Those rows' served sets are `['gpt-5.6-luna']` under both versions, so no Ollama title traffic leaks into the served set being judged. The finding's claim holds.
3. **Wire evidence per local session.** Each local row has request model `ollama/qwen3:30b-a3b`, served `['qwen3:30b-a3b']`, via `ollama http.response`. Counts: d1 6/6 (NL1, NL2), d2 10/10 (NL1, NL3, OVL1, GUL1), d3 7/7 (NL1 r1/r3, NL4, OVL2). These match the finding. `fp_ollama` is present in the ledger. All 36 `ollama_before`/`ollama_after` records carry digest `ad815644918f0eaa…`. The instrument tells models apart: O5 rows show `gpt-5.6-luna`, and OVL2 rows show cfg Claude while serving qwen3. A plugin that stamped qwen3 everywhere would not produce that output.
4. **Override and guard rows.** OVL1 2/2 and OVL2 2/2 give OVERRIDE_APPLIED_AND_DETECTED. In OVL2 the request goes out as `ollama/qwen3:30b-a3b` against cfg `claude-agent/haiku`. GUL1 2/2 gives REFUSED with max_depth 2 and no problems, and the new unexported-session rule is clean. These arms cover the override into the Claude route that I asked for as a remedy last time.
5. **Leader failures are real.** NL1.r2 and NL3.r1 reach max_depth 2 (no spawn). NL3.r2 has two d3 `w3-spec` rows. The checker fails all three. This is a correct red outcome, not instrument noise.
6. **`selftest_local` re-run** on copies of both evidence sets: 13/13 OK. It is not self-confirming. Each case mutates a real capture and the verdict must flip. It includes a case showing the *frozen* checker missing the unexported-child gap, plus the Claude transcript missing and ambiguous red cases and the GA guard-decision case that I listed as gaps. Residual weakness: the case selection was edited after the run (the green fixture moved from r1 to r3 because r1 is a real FAIL). This is legitimate and disclosed, but the cases were still chosen with the outcomes known. The judging logic is frozen, which limits the risk.

### Ruling on 7/10 local-leader spawn reliability
Gate B asks whether the *platform* can nest with assigned, governed, lineage-preserving models on each path. It does not ask whether a given model follows a protocol. On the local path the platform side is clean: 23/23 local sessions were created and served correctly, governance held 6/6, and every failure was a protocol failure by the model, caught by the checker. That clears Gate B. The 7/10 figure becomes an **envelope constraint, not a gate failure**:
- `qwen3:30b-a3b` as **leader** is not fit for unattended orchestration. At ~70% per spawn, reliability multiplies down quickly across a multi-step run. L/L/L reached depth 3 in only 2/3 runs.
- **The local self-report is false** (`depth4: SPAWNED` in 7/7 runs, with no tools on the wire). This is a hard rule for downstream use: a local agent's account of its own actions must never feed attribution or control. Judge only from structure.
- Any later claim that leans on a local *leader* needs its own n and a retry or verification wrapper. Local as *specialist* (NL4 3/3, OVL2 2/2) or *primary* (NL2 3/3) showed no protocol failure at this n.

### Envelope (local path)
OpenCode v2.6.7; `ollama/qwen3:30b-a3b`, digest `ad815644918f…` (Q4_K_M, 30.5B), loaded `context_length` 131072 (the brief said 32768; recorded as found); n = 3 per nesting arm and 2 per override/guard arm. Not exercised: a GA allowlist arm on local, and depth-4 configuration with a local model.

**Trust boundary:** served model and weight digest are both the Ollama server's own statements (wire-captured inside OpenCode, but produced by the same host). The model identity is **attested, not measured**. The rc=1 on O5 primaries is the known defect and unrelated to this path.

### Still not established
Cycle attribution in Unimatrix (`context_cycle_review` consuming the `parentID` chain) is untouched by this rerun and remains the open #245 clause. Grade recommendation is unchanged: at most `partial` for nested orchestration on OpenCode within the combined envelope.
