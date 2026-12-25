# P1 VALIDATION: S02 (judge-diagnosis-forward F vs plain retry P)

Validator: factory-validator, 2026-12-25. I did not build or advise on this artifact. I ran no models and wrote nothing to Unimatrix. My recompute script reads only the raw run evidence (result events in `runs/*/*.jsonl`, `hidden.json`, `envelope.json`, `task/order.json`). It does not use `analyze.py`, `results.json` or `analysis-final.json`.

## Verdict: REWORKABLE (analysis and reporting only, with no model re-run). The INCONCLUSIVE verdict is confirmed.

The runs are real, and INCONCLUSIVE follows mechanically from A3.3, both from the reported numbers and from the corrected ones. Two reporting defects need fixing before the curator distills this result. Neither needs a model call.

1. **M2 double-counts two sessions, which deviates from A4.2.** A4.2 says the source is "each session's **final** `result` event". `runner/analyze.py` (lines 11–18) sums **every** result event instead. Two agent sessions each emitted 2 result events: `p1-d-P-r5/a1-agent.jsonl` and `p1-d-P-r1/a1-agent.jsonl`. In each case a background-task notification triggered a second 1-turn result. The second event is cumulative (output 9572 → 9714 and 13643 → 13982, cost 0.01557 → 0.01625 and 0.02433 → 0.02523), so adding the two counts that session twice. Effect: the P arm is overstated by $0.0400, and the session count is 110, not 112.
2. **The judge false-pass record is internally inconsistent.** RESULTS says "8 of 30" but names only 7 runs. The 8th is **p1-a-F-r2**: the judge accepted it and the hidden tests passed, but it failed the pristine check. It modified existing tests (`graph_queries_ranked_tests.rs`, plus 2 test functions in `cycle_review_index.rs`). Its `summary.json` has `judge_false_pass: false` and `hidden_pass: false`, while `hidden.json` has `pass: false`. This is a real false pass on the scored outcome and should be listed, with its kind stated (pristine, not hidden).

**Remedy:** make `analyze.py` use the last result event per session file, then regenerate `results.json` and the RESULTS tables and totals. List p1-a-F-r2 as a judge false-pass of pristine kind. After that the gate clears to PASS. The verdict does not change (see §3).

## (1) Frozen files and amendment ordering: PASS
- `sha256sum -c FROZEN.sha256`: 51/51 OK. The working tree under P1 is clean.
- Commit order: A8 `0b30b5a` at 12:17:03Z, and the first valid run (p1-a-F-r1) started at 12:17:18Z. A9 `553e655` was committed at 12:46:02Z, and run 5 (p1-a-P-r3) started at 12:46:10Z. Runs 1–4 ran before A9 under the pre-A9 `drive.py`. A9 changes only the secrecy needle set, it was applied to them by rescan, and it is disclosed. I re-scanned them myself (§2): clean. A4 through A7 precede the runs they govern. All runs in the current set postdate them, because runs 1–15 were discarded under A8.
- Caveat: FROZEN.sha256 was re-hashed at A4, A6, A8 and A9, so what "frozen" means is the A9 state. The checker (`check.py`) was not changed after A6, as A8.7 states.

## (2) 30 runs, order, envelopes: PASS
- All 30 runs are present. When sorted by `start_utc`, they match `task/order.json` exactly, and none overlaps another (each start ≥ the previous end).
- Every envelope has model `claude-haiku-5-5`, effort low and `disableAllHooks: true`. Every init event (112 inits) shows `mcp_servers: []` and model `claude-haiku-5-5`. No `mcp__*` tool_use appears. `modelUsage` shows haiku only.
- The A8 `~/.unimatrix` snapshot is `clean: true` on all 30. `hidden_sha_before` equals `hidden_files_sha256` on all 30.
- Secrecy: I scanned every tool_use input myself with the A9 needles, plus `.unimatrix` and `mcp__`. Zero hits on all 30. Invalid runs: 0.

## (3) Recomputed metrics and the decision rule: verdict confirmed

| | reported | recomputed (A4.2: final result event per session) |
|---|---|---|
| M1 P / F | 10 / 9 | 10 / 9 (from hidden.json `pass`) |
| M2 P | $0.04255 | **$0.03989** |
| M2 F | $0.03027 | $0.03027 |
| M2(F)/M2(P) | 0.711 | **0.759** |
| p1-a F/P | 0.835 | 0.835 |
| p1-b F/P | 1.244 | 1.244 |
| p1-d F/P | 0.633 | **0.691** (P mean $0.0962 → $0.0882) |
| tasks needing a retry | 2 (a, d) | 2 (a, d) |
| tasks where F is cheaper | 2/3 | 2/3 |

A3.3 applied:
- The pre-condition (≥2 of 3 tasks need a retry) is met.
- Invalid runs: 0%.
- |M1 diff| = 1 ≤ 1 and the ratio 0.759 is in [0.67, 1.5], so **INCONCLUSIVE** fires.
- Independently: not Supports (9 < 10, 0.759 > 0.5 and 2/3 < 3/3), and not Refutes (9 is not < 9, and M2F < M2P).
- The verdict is the same under either cost figure.
- Label nit: `analysis-final.json` says "INCONCLUSIVE (pre-condition)", but the rule that fired is the M1/cost-band clause, not the pre-condition. RESULTS.md states it correctly.

## (4) Judge false-pass: confirmed, with the correction above
These runs stopped on "gates+judge pass" while the scored `pass` was false. There are 8:
- p1-a: P-r1 and F-r2. F-r2 failed on pristine.
- p1-d: F-r2, F-r3, F-r4, P-r2, P-r4 and P-r5. That is 6/10 on p1-d, as reported.

The qualitative reading is supported: the loop terminates on the judge, and on p1-d the judge stops both arms on wrong work. This is an observation, not a rule output.

## (5) Spend: reported totals reproduce, but the valid-run total includes double counting
- Summing every result event reproduces RESULTS exactly: 112 sessions, 33,185,370 tokens and $1.0924 for valid runs. Discarded + smoke: 41 sessions, 8,920,285 tokens and $0.3207 (40 discarded at $0.3205 plus 1 smoke at $0.0002).
- Corrected per A4.2, the valid runs come to **110 sessions, 31,747,839 tokens and $1.0525**. I did not audit the discarded set for the same double-event pattern, so its total is reproduced but not corrected.
- USD is list price per `costBasis`. It is attested, not measured, as RESULTS states.

## Grade implication
INCONCLUSIVE supports nothing. Recommended grade movement for S02: **none**. It stays at whatever grade it held before. This artifact cannot raise it, and under the ceiling no `proven` is possible. Envelope, if cited: 3 tasks, n = 5 per cell, claude-haiku-5-5 at effort low, Claude Code 2.1.358, judge = same model, under the A6 caps.

## Re-validation 1 (rework commit 071d83c): PASS

I checked the rework independently against the defects above. No model calls, no commits.
- **M2:** `analyze.py` `session_usage` now uses the last result event per session. The regenerated `analysis-final.json` shows M1 10/9, M2 P $0.039893 and F $0.030273, a ratio of 0.7588, and per-task ratios of 0.835, 1.244 and 0.691. These match my independent recompute to the last digit. RESULTS reports 110 sessions, 31,747,839 tokens and $1.0525, which also match. The multi-event sessions are named.
- **Discarded set:** my own scan found no session with more than one result event in `discarded/` or `smoke-a8/`, so $0.3207 over 41 sessions stands. The grand total is $1.3732 over 151 sessions.
- **Judge false-pass:** 8 runs, split into 7 of hidden kind and 1 of pristine kind (p1-a-F-r2), which matches §4. The root cause is stated: drive.py compared the judge against the hidden-only result.
- **Evidence edit, accepted:** p1-a-F-r2 `summary.json` was edited in place, but the edit is a disclosed `corrections` record with the `was` value kept. The raw sources (`hidden.json`, jsonl logs) are unchanged. FROZEN.sha256 still checks 51/51.
- **Verdict:** INCONCLUSIVE, confirmed. The rule that fired is |M1 diff| ≤ 1 with the ratio at 0.759, inside [0.67, 1.5].
- **Two non-blocking nits:**
  - The `verdict` label in `analysis-final.json` still reads "(pre-condition)", but the clause that fired is the M1/cost band.
  - The false-pass bullet heading in RESULTS still says "the hidden tests failed". With the pristine case added, it should say "the scored pass failed".

The grade implication is unchanged: no movement for S02.
