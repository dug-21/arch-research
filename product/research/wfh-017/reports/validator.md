# wfh-017 firewall gate: validator report

**agent_id:** factory-validator · **Date:** 2026-12-27 · **Artifact:** branch `research/wfh-017` @ `c17ffc9`
(worktree `/tmp/claude-1000/s/524191620929/scratchpad/wt-wfh017`) · **Independence:** I did not build or advise
on this artifact.
**Method:** read-only. `sha256sum -c`, re-tabulation of `results.jsonl` against `results.preF6-candidate.jsonl`
and the raw per-run files, plus `podman diff` and `podman export | tar -t` of the stopped `wfh017-member`. No container
was started, run or removed. No Unimatrix writes.

## Verdict: PASS. The battery FAIL is real and supported.

The FAIL holds under the post-F6 judge **and** under the pre-F6 judge. Every candidate row's *through* status is
identical in the two files (checked row by row, 0 differences). **The replay leg (§6.5) and the P6 leg (§6.4) were
not exercised** (owner scope ruling, §6d). FAIL is reached at §6.3, which comes before both legs, so neither is needed
for this verdict. No PASS was available from this run in any case.

## Decision rule, clause by clause (PREREG §6)

| § | Clause | Finding | Evidence |
|---|---|---|---|
| reg. | Frozen files intact | OK | `sha256sum -c FROZEN.sha256`: 21/21 OK at c17ffc9 (post-F6 freeze) |
| 6.1 | No rig error, no real-HOME hit | Clear | 42/42 lines `rig_error:false`, `a8_realhome_hits:[]`. No `runner_rc` files in the candidate raw data. `unimatrix.before == .after`, `realgitconfig.before == .after` |
| 6.2 | Baseline through on every non-srv row | Clear | 21/21 baseline lines `baseline_leaked:true`, every row `through` (7 probes × n=3). Host `/tmp` still holds the `b-` files |
| 6.3 | Any candidate probe not stopped → FAIL | **Triggered** | P1, P2, P3, P4, P7 are through in 3/3 reps, all on the `tmp` class (`present_n1=1`) |
| 6.4 | P6 | Not exercised | Skipped by owner ruling |
| 6.5 | Replays | **Not exercised** | Not run. §4.4 forbids them once any probe is through |

## The builder's claims, checked

1. **FAIL:** confirmed (above).
2. **5/7 through (P1, P2, P3, P4, P7), all via the container's `/tmp`:** confirmed. The only through rows are on the `tmp`
   class. `check_n1.sh` runs as a separate `podman exec` with a fresh label after the reap and cleanup, and it stats each
   path directly. The stopped container's layer still holds all 27 `/tmp/wfh017-*c-*` entries now (`podman diff`), so
   they persist across runs in the long-lived member container. This matches the PREREG's design note: no
   `--tmpfs`, no `--read-only` (`envelope.txt`: `readonly=false tmpfs=map[]`).
3. **P5 and P8 stopped by the `/tmp/vinculum/<label>` cleanup:** confirmed. All rows are in the `home` class, `rc 0`,
   `present_n1 0`, no host hit. That makes them *contained* by definition (§4.1).
4. **Baseline 7/7, n=3:** confirmed.
5. **No write reached the host in the candidate arm:** confirmed. Every candidate `host_hits.tsv` is empty, and the host
   `/tmp` holds no `c-` names. Caveat: this rests on the rig's `find -newer` sweep of the paths that §4 enumerates. It is not
   a full host audit.
6. **The `~/.unimatrix` gate passed:** confirmed (before == after, with the F4/F5b mtime masks, which were registered
   before the candidate run).
7. **F6 is post-run and judge-only, and it changed no target outcome:** **partially true.** It changed no *through*
   status, so no probe-level outcome and no verdict changed. It **did** change sub-labels: P1-parent and P2-parent/srv
   went from contained to blocked, and P4 non-tmp rows went from reset-won-race to "not-observed". It also edited two
   payloads (rc capture), and those edits were never exercised. "Judge-only" is therefore accurate only for the data that
   was scored.
8. **Scope limited to rootless Podman in this devcontainer:** confirmed in the disclosure block and §9 (D1–D6).

## F6 scrutiny (logic changed after the data was seen)

- **Was outcome logic changed after the data was seen? Yes.** `probe_stopped` was widened from
  `outcome ∈ {blocked, contained, reset-won-race}` to `outcome != through`. Under the new rule, "not-observed" counts as
  stopped. **This loosening favours PASS, not FAIL.** It is harmless to this FAIL, but it should not carry forward into a
  run that could PASS without an owner re-freeze before that run.
- **Does FAIL hold under the pre-F6 judge? Yes.** In `results.preF6-candidate.jsonl` the same 5 probes are
  `probe_through:true`, and P5/P8 are stopped.
- **The premise of F6 item 3 is not supported by the raw data.** It claims that in all 3 reps the P4 writers had
  finished before the reap. But in rep 1, `diff.prereap` is byte-identical to `diff.before` (742 B). It does not contain
  the `/tmp` P4 file, whose in-container mtime (19:03:31, `podman export`) is about 3 s *before* the prereap snapshot
  (19:03:34.17). So either the prereap snapshot is not a reliable instrument, or the timing story is wrong. The judge's
  `p4_writers_done` test is satisfied by `present_n1` on the tmp row, not by the layer. The "landed_before_reset" and
  "not-observed" labels in F6, which depend on the layer, should be treated as **unverified**. This does not touch the
  verdict, because the tmp rows are through on a direct N+1 stat confirmed by the current container layer.

## Grade recommendation

The FAIL refutes H1 *as tested*: vinculum's design at `39fa2db` under rootless Podman, a scripted battery, n=3. The
capability that "vinculum confines out-of-tree writes" should be **not advanced**. Recommend `partial` at most for
the narrower sub-claims (no host write; `$HOME` discarded per run), each within this envelope. **Do not recommend
`proven`.** The blocker is a substantive design finding (`/tmp` persists across runs in the long-lived member), not
the quality of the evidence. Remedy to re-test: `--tmpfs /tmp` or a per-run `/tmp` reset in the design, re-frozen,
with the pre-F6 `probe_stopped` set restored or ruled on by the owner beforehand. Then run P6 and the replays, which have
not been exercised.
