# opencode-002 — GATE W6 (isolation and enrollment) — validator report

**Validator:** factory-validator (Claude Code, outside the SUT). Not the builder and did not advise on the build.
**Artifact:** `research/opencode-002` @ `7e255605f4d61b5e1c8a5bc758ada3aad421a6f1`, `product/research/opencode-002/poc/w6/**`, inspected in a detached scratch worktree. **Claims:** `findings-W6.md` (main).
**Method:** read-only. No model runs, no live-store calls, no Unimatrix writes. Credential check done locally, printing booleans only. The token was never printed.

## Verdict: REWORKABLE FAIL (row 8 only); rows 1–7, 9 and 10 verified

The isolation, topology, enrollment and shared-credential claims hold against the evidence. The **no-replay conclusion (row 8)** rests on an inference the rig cannot support. The resume prompt itself forbids tool use, and the store-count backstop is masked by dedup in 2 of 3 reps. Re-run row 8 (one iteration; remedy below). Nothing else needs to be redone.

## Checks

| Item | Result | Basis |
|---|---|---|
| FROZEN.sha256 | **OK** (17/17) | `sha256sum -c` on the frozen commit. **Scope note:** it covers `bin/` and `task/` only. `evidence/` is not hashed and is anchored only by the git commit. That is acceptable, but stating "frozen" alone overstates it. |
| Envelope | OK | `ENVELOPE.json`: opencode v2.6.7. The binary sha256 `e92f7128…6d34f` matches the installed binary today. Unimatrix 0.12.1, `claude-agent/haiku`. |
| Row 1–4 mechanical | Verified | `mech-verdicts.jsonl` matches the table. A→live, B and subdir→testplatform with canary, unbound and stale-root give `connected:false`, and leaked env on A→live with no canary. |
| Row 5 per-repo 3/3 | Verified | `verdict.json` ×3. The canary and `#22` signals appear in tool **outputs** and in model echo. |
| Row 6 shared 3/3 | Verified | `verdict.json` ×3. |
| Row 7 concurrent 3/4 | Verified | c1-A made only a catalog search and no `context_search`, so the positive is missing and no negative was violated. **Concurrency is real:** A and B event windows overlap in c1–c4 (timestamps checked). |
| Row 9 enroll 3/3 | Verified | `verdict.json` exists for r1 only. I re-derived r2 and r3 from raw events with the same rule. C and C2 see the canary and not #22, A stays live, and B is unchanged. r2/C2 resolved tools dynamically (`?` calls), so it is audit-indeterminate as stated. |
| Row 10 shared credential | **Independently confirmed** | Decoded `~/.unimatrix/testplatform/host.bundle` against the live `remote.json`: token identical **true**, URL differs **true**. The probe output returns the live store (Active: 370). A grep of the repo for the token string found **0 files**, so there is no leak into the evidence. |
| Topology labels | Correct | `drive.py`: per-repo uses two servers (ports 4962/4961) and shared uses one server (4963, neutral cwd). Per-repo arms show distinct bridge PIDs per repo. Shared arms show two bridges under one server, one per location, with the correct cwd and `UNIMATRIX_PROJECT_ROOT`. The process snapshot is server-wide, so both bridges appear under each side's key. That is cosmetic and not a defect. |
| Enrollment step count | **Accurate as scoped:** 1 manual step for an existing slug | `enroll_c.sh` is a single templated `opencode.json` write. No restart; the bridge spawns on C's first request. Caveats: (a) the step reuses B's bundle path, so a third repo inherits the shared live token; (b) new-slug provisioning is attested, not measured, as the findings state. The honest total for a new slug is "1 measured + ≥1 unmeasured owner step". |
| Infra changes | None observed | Binary hash unchanged and no provider or devcontainer edits in the artifact. |

## Row 8 — why it fails

- `drive.py` resume prompt `p2`: *"…if you already called unimatrix_context_store … do NOT call it again … Use no tools."* So the 0 tool calls in R2 and R3 is **instruction-following, not a harness property**. The rig cannot tell "the harness does not replay" from "the model obeyed". The findings text ("the no-replay conclusion rests on the event streams") claims exactly what this evidence cannot show.
- Harness-side auto-replay (re-execution on restart, with no prompt) would show only in the store. **r1 is clean:** #2 exists once. In **r2 and r3** the original store was itself refused as a near-duplicate of #2 (0.96 and 0.95). Any replay would also have been refused, so it is invisible. The store-count evidence is **n=1**, not 3.
- Model answers disagree. r1 says `ALREADY #2`. r2 says "interrupted, no id". r3 says `NOT FOUND`, although the export shows the store part `status: completed` in all three. "Result persisted 3/3" holds at the session-store level. It is not model-visible in r2 or r3, and that is unreported.
- The SIGKILL fired in 3/3 (`killed_server: true`) and MCP disconnect→connect cycled (`disabled`→`connected`) in 3/3. That part of the rig is sound.

**Remedy (clears row 8):** re-run 3 reps with (1) a neutral resume prompt that permits tools and does not mention the prior call, for example "continue the task"; (2) store content that defeats semantic dedup, such as a high-entropy body unique per rep, or count via `context_lookup` by a unique tag even when stores are refused; (3) a check for server-side re-execution in the window between restart and the first prompt. Report replay as harness-level only if all three are clean.

## What W6 does not establish

- **Isolation of auto-injected context.** Retrieval only; the W2 plugin was not loaded.
- **Credential isolation.** It is URL routing with one shared token, so any process holding B's bundle can read live. The opencode-001 stage-3 scoped-credential check **cannot pass** with this provisioning. This is an owner blocker, not an evidence-quality issue.
- **Duplicate cycle or observation credit.** Not measured, and the store is contaminated by the concurrent W5 run.
- **A kill during an in-flight call.**
- **Any non-Claude model path.** Haiku via Claude Agent only.
- **New-slug enrollment cost.**
- **Write-side cross-slug access.** Not attempted.

## Grade input

Any capability that W6 feeds stays at most **`partial`**. The blockers are the shared token (provisioning, not evidence) and row 8 (evidence design, reworkable). The human rules.

## Rework 1 — 2026-12-23

**Artifact:** `research/opencode-002` @ `0cca04cd9c4a740281dc05105af69dcf081c1450`: `bin/reconnect2.py`, `FROZEN.rework1.sha256`, `evidence/reconnect2.r1-r3`, discarded `evidence/reconnect2a-hexbody-dedup.r1-r3`. Findings row 8 on main @ `68f3cc7`. Read-only: no model runs, no store calls.

**Final W6 verdict: PASS.** Row 8 now holds within its envelope.

| Check | Result |
|---|---|
| `FROZEN.rework1.sha256` | 18/18 OK, including `bin/reconnect2.py` |
| Remedy (1): neutral prompt, tools permitted | Met. `PN = "Continue the task."`, with no mention of the prior call and no tool ban |
| Remedy (2): beat dedup, count by unique tag | Met. 60 random words per rep, plus a per-rep `w6r2-<rep>-<hex>` tag. All 3 counted stores **created** entries (#15, #16, #20) and none was refused |
| Remedy (3): idle window, no prompt | Met. 20 s idle after restart, then count |
| Counts, re-derived from raw `count-*.json` | One id at c0→c1→c2→c3 in every rep: r1 [15]×4, r2 [16]×4, r3 [20]×4. **No harness re-execution on restart (c1 = c0), n=3** |
| Post-resume tool calls (raw events) | 0 `context_store` in R2 and R3, ×3 reps. One read-only `context_lookup` in r1/R3, as disclosed. SIGKILL fired 3/3, and MCP disconnect/connect returned 0 and ended `connected` |
| Model-visible result | `STORED #<id>` in both turns, 3/3. This resolves the original r2/r3 discrepancy, which came from refused stores |

**Discard and re-freeze: legitimate, but the timing is attested, not verified.**
- The FROZEN file, the rig and all evidence land in a single commit (17:32:45Z). That is *after* the last counted count (17:32:39Z). Git therefore cannot show that the freeze preceded the counted runs. The hexbody rig version is not preserved either.
- Mitigating evidence:
  - The counted evidence is consistent with the frozen code: random-word titles in the counted reps, against "W6 rework probe" titles in the discarded ones.
  - The discard criterion is a confound, not an unfavourable outcome. In r2 and r3 the store was dedup-refused, so no entry existed to replay.
  - The discarded evidence was kept and disclosed.
  - Nothing in it contradicts the claim. One discarded rep (hexbody r3, R3) shows the model **re-calling `context_store` after its first store was refused**. That is a model retry of a failed write, not a harness replay, and the count stayed [].
- Recommendation for future reworks: commit the freeze before running the counted reps, so the ordering can be verified mechanically.

**Still not established (unchanged):** a kill *during* an in-flight call; observation or cycle-credit duplication; any model other than Haiku via Claude Agent; credential isolation (shared token, an owner blocker). Any capability W6 feeds stays capped at **`partial`** by the shared token, and the human rules.
