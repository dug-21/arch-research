# opencode-002 — GATE W5 (firewall capstone for C2 #245)

**Validator** factory-validator (Claude Code; did not build or advise on the W5 rig, ports or arms). **Date** 2026-12-23.
**Artifact** branch `research/opencode-002` @ `a1a01066`, `poc/w5/**`, inspected in a detached scratch worktree, no edits.
**Builder claims** `findings-W5.md` (main `ade7cf3`). **Bar** SCOPE.md "Proof bar" plus #245's own `done_when`, which I fetched live (`context_graph current`, #245 v3, `grade:partial`).

## Verdict: PASS (the evidence is real and the builder's `partial` reading holds). Recommended grade for #245: **`partial`, unchanged**. Not `proven`.

The blockers are **not evidence quality**. Three things block `proven`: (a) a Unimatrix telemetry gap that also fails on the Claude Code baseline; (b) two W2 cases that were not exercised in the shakedown; (c) #245's own sentence asks for declaration-driven routing, which this scope explicitly put out of scope.

## Clause mapping (SCOPE proof bar)

| Clause | Finding | Met? |
|---|---|---|
| mnstd-002 shakedown completes inside OpenCode | A **frozen, docker-free replay** of mnstd-002's proving-grounds flow on its C3 fixture. It is not a literal rerun; Metanorma/Docker are absent and installing them is infrastructure. The fixture hashes match `task/FROZEN.sha256` (all OK). The findings disclose this honestly. Recorded envelope: this hosts the garage machinery and is not mnstd research. | Met, within the stated envelope |
| Canary-verified delivery in **all four** W2 cases *during the shakedown* | Admission + child echo: OC-C 5/5, OC-O 4/6 (the 2 refusals echo admission only). SUMMARY.json matches. **Resume and post-compaction were not exercised** (no arm compacted). They rest on W2's own evidence, which is outside this bar's "during the shakedown" wording. | **Not met** (2 of 4) |
| Correct graph writes | SUMMARY.json gives OC-C 4/5 strict and OC-O 1/6 strict, 3/6 shape-correct (v3 r1/r2 fail only `all_created_by_curator` because the model ignored the per-arm id). I re-read testplatform independently with read-only `context_lookup` for 3 arms (v2 OC-C r1, v3 OC-O r1, v3 CC r1). Each has 4 active nodes, `grade:missing` on the capability, `grade:proven` + `proven_by` on the technology, and a deprecated `grade:claimed` predecessor, matching `graph.json`. No `Supports`/`CoAccess` appears in any event stream, so the system-edge exemption is supported. | Met on 2 paths (one non-Claude) |
| Cycle telemetry visible to `context_cycle_review` **with provider/model attribution** | Review present (22–36 records). No review.json from any of the 19 arms contains a `provider` or `model` field. Hook client 0.12.1 (`~/.unimatrix/pkg/0.12.1/lib/hook-client/`) only *defines* `isValidModelId` in `normalize.js`; no request builder sets `model_id`. The claim is confirmed, **CC baseline included**. | **Not met on any path** |
| ≥2 model paths, one non-Claude | OC-C (claude-agent sonnet-5-6) and OC-O (gpt-6.3-astra) both clear the task gate on an independent checker re-run: 5/5 and 4/6. | Met |

**#245 `done_when` (own sentence):** "...the harness interprets declarations, selects an eligible local model or a permitted public escalation, ... with every routing decision recorded." W5 assigns each model **explicitly per session**; no declaration-driven selection or routing log is demonstrated. The only local model (qwen3:30b-a3b) went 0/3. Even with every SCOPE clause met, #245 would fail its own sentence on the subject-match check. This scope cannot carry #245 to `proven`. It *can* attach envelope evidence that OpenCode hosts the garage on two paths.

## Specific checks requested

- **Freeze before run.** Confirmed for v1 and v2:
  - `cf5e915` was committed at 17:22:11Z and the first arm started at 17:22:16Z (meta `started`).
  - `ba9f1fb` was committed at 17:30:42Z and the first v2 arm started at 17:30:49Z.
  - **Defect (minor, recorded):** the v3 arms started from 18:40:41Z on a rig that was not committed until `a1a0106` (18:54:45Z). That rig had the `arm.py`/`drive.py` `{CURATOR_ID}` substitution, a SHAKEDOWN.md change and a check_arm attribution/edge-allowlist change. I inspected the diff: it is limited to the curator id string plus parse-only changes. It does not touch the task, fixture or task checker (`task/` is unchanged since `cf5e915`). This does not invalidate the evidence, but "frozen before the first gated arm" is true only per v1/v2.
- **Claude 5/5 and OpenAI 4/6.** Reproduced from SUMMARY.json per arm. The task PASS comes from the independent checker re-run, with the gate file and the leader's gate agreeing.
- **Local path's fabricated PASS.** Corroborated in the session exports:
  - The v1 exports contain `grade:proven`, the fabricated id 123 and "Created nodes".
  - The rate-limit messages are there.
  - The checker was invoked in neither v2 nor v3 (0 `check_task` hits in those streams).
  - testplatform holds **no nodes** for `run:ocw5-oc-qwen-r1`.
  - **Live store:** `context_lookup` on the live store for `run:ocw5-oc-qwen-r1` and `run:ocw5v3-oc-openai-r1` returns nothing, and the semantic search finds only the pre-existing mnstd nodes. The arms ran outside the repo with a testplatform bundle in the env (see meta env records). Nothing from the local path reached live.
- **Attribution absent incl. baseline.** Confirmed (above).
- **Secrets.** No bundle or token patterns were found in the committed evidence. I read the bundle only through the rig's `umx.py` env path and never printed it.
- **Infrastructure changes.** I observed none. The envelope's OpenCode sha and version match the W2/W3 pins, as claimed. It was captured at the end of the run (disclosed).

## Measured vs attested; n

- **n = 5/5/6/3.** All arms ran on one day against a store that grew across arms, so retrieval and dedup interact across arms (CC v3 r2 near-dup rejection; system edges across arms).
- Ollama host hardware is **attested**. Cost figures are list-equivalents or subscription $0, not measured spend.
- The OpenCode single-writer guarantee rests on generated, agent-writable permission config.

## What would clear `proven` (remedy)

1. **Unimatrix:** the hook client sends a valid `model_id` and `provider`, `context_cycle_review` surfaces them, and the model-id grammar accepts `:`. This is W7 seeds 4/5.
2. **Shakedown arms that exercise resume and compaction** with canary echo.
3. **A separate scope** demonstrating declaration-driven model selection with a recorded routing decision, as #245's `done_when` requires. This is outside opencode-002 (routing brain #86/C3).

No rework of W5 is requested: the evidence is adequate for `partial`.
