# P1 RESULTS: S02, judge-diagnosis-forward repair (F) vs plain retry (P)

Produced by factory-poc on 2026-12-25. PREREG.md (A3.3 rule) applies, with amendments 1–9 (last commit 553e655).
These are evidence only, with no grade. The highest grade obtainable is partial; the validator checks and the owner rules.

## Rework 1 (validator, VALIDATION.md)
M2 now uses each session's **final** result event (A4.2). Two sessions had two cumulative result events, so P was
overstated by $0.040. Tables and totals are regenerated, and the verdict is unchanged. The discarded set was re-checked
and has no multi-event sessions. p1-a-F-r2 is listed as a pristine-kind judge false-pass.

## Verdict (A3.3 applied mechanically by `runner/analyze.py`)

**INCONCLUSIVE.** The rule that fired: M1 differs by 1 (P 10/15, F 9/15) and the cost ratio M2(F)/M2(P) = 0.759
lies inside [0.67, 1.5].

- **The pre-condition is met:** 2 of 3 tasks needed retries (p1-a and p1-d); p1-b passed first time in both arms.
- **Invalid runs:** 0 of 30. **Cap hits:** 0. The A8 `~/.unimatrix` snapshot was clean on all 30 runs.
- **Not refuted:** M1(F) = 9 is not below M1(P) − 1 = 9, and M2(F) < M2(P).
- **Not supported:** M1(F) < M1(P), M2(F) = 0.76 × M2(P), which is above the 0.5× bar, and F was cheaper on 2 of 3 tasks, short of the 3/3 required.

| task | pass P | pass F | mean cost P | mean cost F | F/P |
|---|---:|---:|---:|---:|---:|
| p1-a | 4/5 | 4/5 | $0.0226 | $0.0189 | 0.83 |
| p1-b | 5/5 | 5/5 | $0.0089 | $0.0110 | 1.24 |
| p1-d | 1/5 | 0/5 | $0.0882 | $0.0609 | 0.69 |
| all | 10/15 | 9/15 | $0.0399 | $0.0303 | 0.76 |

## Observations (not part of the rule; recorded for the curator)
- **Judge false-passes** (the judge accepted the work but the hidden tests failed) occurred in 8 of 30 runs.
  - Hidden kind (7): p1-a-P-r1, p1-d-F-r2, F-r3, F-r4, p1-d-P-r2, P-r4, P-r5.
  - Pristine kind (1): p1-a-F-r2. The judge passed it and its hidden tests passed, but it modified existing tests
    (graph_queries_ranked_tests.rs, and two test fns in cycle_review_index.rs). drive.py recorded `judge_false_pass: false`
    because it compared against the hidden-only result. It is corrected in summary.json `corrections`, and analyze.py
    now derives it from the scored pass.
  - On p1-d the judge is the weak link: 6 of 10 runs ended on "gates+judge pass" while failing hidden.
  - S02's mechanism needs a correct diagnosis to forward; on this task it often lacked one.
- **The loop is decided by the judge, not by the hidden tests.** On p1-d, forwarding the diagnosis cut cost (0.69) but did
  not buy passes. That is consistent with the judge stopping both arms early on wrong work.
- **The sample is small.** n = 5 per cell, 3 tasks, one model (claude-haiku-5-5, effort low).

## Per-run (result-event `modelUsage`; cost is list price per costBasis, attested)

| run | attempts | stop | scored pass | cap | invalid | sessions | in | out | cache read | cache write | cost USD | wall s |
|---|---:|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| p1-a-F-r1 | 1 | gates+judge pass (final 0) | True | False | - | 2 | 36 | 8002 | 448677 | 39934 | 0.0165 | 251.4 |
| p1-a-F-r2 | 1 | gates+judge pass (final 0) | False | False | - | 2 | 26 | 8494 | 297708 | 37487 | 0.0147 | 223.2 |
| p1-a-F-r3 | 1 | gates+judge pass (final 0) | True | False | - | 2 | 36 | 10262 | 543394 | 45174 | 0.0196 | 421.4 |
| p1-a-F-r4 | 3 | gates+judge pass (final 2) | True | False | - | 6 | 66 | 16839 | 780211 | 85397 | 0.0333 | 718.9 |
| p1-a-F-r5 | 1 | gates+judge pass (final 0) | True | False | - | 2 | 24 | 6129 | 198316 | 26235 | 0.0103 | 55.8 |
| p1-a-P-r1 | 1 | gates+judge pass (final 0) | False | False | - | 2 | 40 | 11116 | 702982 | 57559 | 0.0241 | 73.8 |
| p1-a-P-r2 | 2 | gates+judge pass (final 1) | True | False | - | 4 | 66 | 19376 | 926056 | 84828 | 0.0359 | 291.5 |
| p1-a-P-r3 | 1 | gates+judge pass (final 0) | True | False | - | 2 | 42 | 11775 | 664108 | 52081 | 0.0229 | 202.8 |
| p1-a-P-r4 | 1 | gates+judge pass (final 0) | True | False | - | 2 | 36 | 8710 | 443024 | 34629 | 0.0157 | 203.2 |
| p1-a-P-r5 | 1 | gates+judge pass (final 0) | True | False | - | 2 | 34 | 7919 | 372946 | 33690 | 0.0144 | 181.0 |
| p1-b-F-r1 | 1 | gates+judge pass (final 0) | True | False | - | 2 | 36 | 10292 | 350729 | 25307 | 0.0137 | 200.2 |
| p1-b-F-r2 | 1 | gates+judge pass (final 0) | True | False | - | 2 | 20 | 5972 | 139373 | 18976 | 0.0082 | 80.9 |
| p1-b-F-r3 | 1 | gates+judge pass (final 0) | True | False | - | 2 | 32 | 9471 | 287307 | 24334 | 0.0125 | 175.5 |
| p1-b-F-r4 | 1 | gates+judge pass (final 0) | True | False | - | 2 | 26 | 7562 | 209325 | 21356 | 0.0101 | 105.4 |
| p1-b-F-r5 | 1 | gates+judge pass (final 0) | True | False | - | 2 | 28 | 6926 | 240906 | 23783 | 0.0106 | 76.3 |
| p1-b-P-r1 | 1 | gates+judge pass (final 0) | True | False | - | 2 | 26 | 6103 | 170007 | 16797 | 0.0081 | 167.9 |
| p1-b-P-r2 | 1 | gates+judge pass (final 0) | True | False | - | 2 | 18 | 5138 | 123095 | 20116 | 0.0078 | 63.8 |
| p1-b-P-r3 | 1 | gates+judge pass (final 0) | True | False | - | 2 | 22 | 6434 | 148230 | 17725 | 0.0082 | 78.1 |
| p1-b-P-r4 | 1 | gates+judge pass (final 0) | True | False | - | 2 | 26 | 6735 | 187045 | 18591 | 0.0090 | 192.9 |
| p1-b-P-r5 | 1 | gates+judge pass (final 0) | True | False | - | 2 | 28 | 8595 | 225249 | 23202 | 0.0112 | 143.2 |
| p1-d-F-r1 | 4 | max attempts (final 3) | False | False | - | 8 | 152 | 45589 | 2142100 | 167734 | 0.0778 | 1047.4 |
| p1-d-F-r2 | 2 | gates+judge pass (final 1) | False | False | - | 4 | 62 | 23936 | 766603 | 81859 | 0.0360 | 656.0 |
| p1-d-F-r3 | 2 | gates+judge pass (final 1) | False | False | - | 4 | 70 | 22268 | 908576 | 80916 | 0.0364 | 493.4 |
| p1-d-F-r4 | 3 | gates+judge pass (final 2) | False | False | - | 6 | 138 | 43223 | 2477237 | 159091 | 0.0782 | 4528.4 |
| p1-d-F-r5 | 4 | max attempts (final 3) | False | False | - | 8 | 136 | 44458 | 1996713 | 169520 | 0.0761 | 1222.5 |
| p1-d-P-r1 | 4 | gates+judge pass (final 3) | True | False | - | 8 | 196 | 64639 | 3131607 | 212155 | 0.1061 | 1639.6 |
| p1-d-P-r2 | 4 | gates+judge pass (final 3) | False | False | - | 8 | 238 | 81220 | 4284173 | 233446 | 0.1302 | 1663.9 |
| p1-d-P-r3 | 4 | max attempts (final 3) | False | False | - | 8 | 182 | 62711 | 2811228 | 196084 | 0.0987 | 1091.5 |
| p1-d-P-r4 | 4 | gates+judge pass (final 3) | False | False | - | 8 | 170 | 57200 | 2434066 | 177897 | 0.0885 | 1117.4 |
| p1-d-P-r5 | 1 | gates+judge pass (final 0) | False | False | - | 2 | 40 | 10768 | 474412 | 36619 | 0.0175 | 388.2 |

**Valid P1 runs (30): 110 sessions, 31,747,839 tokens (in 2,052, out 637,862, cache read 28,885,403, cache write 2,222,522), $1.0525 list.** Sessions with more than one result event (last one used, A4.2): evidence/runs/p1-d-P-r1/a1-agent.jsonl (2), evidence/runs/p1-d-P-r5/a1-agent.jsonl (2).

**Discarded + smoke (re-checked, last event per session): 41 sessions, 8,920,285 tokens, $0.3207. Multi-result sessions there: none. P1 grand total: 151 sessions, 40,668,124 tokens, $1.3732.**

The `attempts` column counts agent sessions including the first. The final attempt index is in `stop.final`.

## Incidents and deviations (full record in PREREG amendments)
- **Stray waiter** (A5): an early run 2 was discarded, and the GO-file and flock gates were added.
- **Uncapped run 1** discarded (A6). The container was lost twice (A6 resource caps and kill rule).
- **Auditor false positive** on "unimatrix serve" (A7).
- **Run-15 real side effect** (A8): the agent wrote into the real `~/.unimatrix` using the real HOME. Runs 1–15 were
  discarded and all 30 runs were re-run under a per-run temp HOME, a hook-free profile and a snapshot gate.
  The resulting 54 debris dirs were deleted by the leader.
- **Secrecy false positive** at run 4 (A9): the needle `seed_audit_rows` also existed in the base tree. It was dropped,
  runs 1–4 were re-scanned clean, and p1-a-P-r1 was kept. factory-poc had seen its attempt-1 code.
- **A8 smoke test** may have been 2 model calls rather than 1 (a setsid fork race). The cost was at most about 12k tokens.

## What is measured vs attested
- **Measured:** pass/fail by the frozen checker (hidden tests, pristine check, relative gates), token counts from the
  result events, the A8 snapshots and the secrecy scans.
- **Attested:** USD prices (costBasis list), and that the live remote store was unaffected by the pre-A8 runs.
- **Not measured:** whether any local socket existed before the run-15 `rm`.
