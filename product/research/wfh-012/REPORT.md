# wfh-012 · REPORT — ruvnet's work, claim by claim

**agent_id:** factory-curator · **Date:** 2026-12-26 · **Theme:** `theme:workflow-harness` · **Issue:** #106
**Goals:** #19 (primary), #242. **Capability targets:** none directly; downstream candidates #66, #244, #245, #424.
**Status of this file:** synthesis; the owner ruled at the Round-3 gate on 2026-12-26 (§10). No grade moves to the top of the firewall ladder in
this run; every candidate below is a proposal for a separate, pre-registered, validator-checked scope.
**Sources:** `SCOPE.md`, `round-1-claims.md` (+ owner ruling), `round-2-verdicts.md` (+ §5a), `reports/round-3-triage.md`,
`r2-E1`, `r2-E2`, `r2-A1`, `r2-A2`, `r2-A3`, `poc/PREREG.md` (A1–A12), `poc/P1/RESULTS.md`, `poc/P1/VALIDATION.md`,
`poc/DISK.md`, `../wfh-009/findings-W1..W4.md`, Issue #106 rulings.

**Pins** — ruflo `497369ce8b09…` (claude-flow 3.88.1) · agentic-flow **3.1.0** (npm shasum `2d63eacd…8587`, tag
`plugin-v3.1.0` = `2c86073b…`; multi-version caveat §4) · metaharness `206c837c1470…` (0.4.28; PR #588 at `3679e593…`) ·
ruvector `36563ffdc72b…`.

---

## 0. Bottom line

1. **No ruvnet code is worth adopting.** Every T-track surface audited at its pin carries hidden defaults or inert
   controls (S18), and the version that installs is not the version documented (six agentic-flow versions at one
   ruflo commit). The one clean surface (`@metaharness/router`, S04) is useless to us without a measured
   per-task × per-model feed, which we do not have.
2. **The valuable output is ours:** the P1 judge false-pass observation, the agent write-escape, the task-eligibility
   lessons from P3, and E1's external-signal reframe of S01.
3. **Five trial candidates (3 M, 2 T).** Two (M-1, T-1) came from our own repro, not from any ruvnet claim.
4. The run succeeds under SCOPE: an M outcome (method candidates) and a T outcome (a containment standard plus a
   confinement trial), with per-claim reasons for every cut.

## 1. Trial candidates

Recommended order: **T-1 and M-1 first** (cheap; T-1 is a precondition of any further agent rig, M-1 sets EXT's stop
rule), then **M-2 Stage A**, then an owner decision on Stage B. M-3 and T-2 cost nothing and land with this REPORT.

### M track

#### M-1 · Stop-condition audit: LLM judge vs executable gate as loop terminator — ASSEMBLE (≈15–45M tokens; stop line 120M)
- **Origin.** P1: the judge false-passed 8/30 runs (7 hidden-kind, 1 pristine-kind); on p1-d 6/10 runs ended on
  "gates+judge pass" while failing hidden tests. The judge, not the hidden tests, ends the loop.
- **Run.** Stage 1, replay only, no agent sessions: the 30 committed final-attempt diffs (8 false-pass, 19 true-pass,
  3 true-fail) re-judged under 5 frozen variants × 3 reps: J0 P1's Haiku judge (baseline + nondeterminism), J1 same
  prompt on Opus, J2 Haiku + redacted issue text, J3 Haiku + explicit pristine check, J4 no judge (visible gates only).
  Stage 2 only if no variant is acceptable: label intermediate attempts with the rebuilt checker (~3 GB, ~1 h CPU).
- **Baseline.** J0's false-pass rate on the 30 labelled finals.
- **Decision rule (to be frozen in the trial's PREREG).** FP over the 11 scored-fail finals, FF over the 19
  scored-pass finals. *Acceptable as sole stop condition:* some variant FP ≤ 1/11 and FF ≤ 3/19 in all 3 reps.
  *Not acceptable:* every variant FP ≥ 3/11 in most reps → position "an LLM judge may advise rework but never
  terminates a loop" and a constraint on M-2's EXT arm. *J4 dominance:* if gates-only is no worse than the best judge,
  report "cost without quality". Otherwise inconclusive. A "not acceptable" is strong; an "acceptable" is weak
  (3 tasks).
- **Pin/containment.** No third-party code; pin `claude --version`, model IDs, effort, judge-prompt hashes; tool-less
  judge sessions, empty `--strict-mcp-config`, A8 hook-free profile.
- **Targets.** #66, #19 (integrity measure, constraint-6 safe).

#### M-2 · Structure ablation on another repo: BARE / EXT / DELIB × Opus / Haiku — REBUILD-FROM-IDEA (≈350–700M; two stages)
- **Origin.** S01 is UNTESTED on our tasks, not refuted (A11.3). E1's reframe: external executable signal helps,
  model-only deliberation does not. S02, S03, S08 fold in. Scoring is executable-only (hidden tests ∧ pristine), per
  the owner's evidence-quality note.
- **Tasks.** A public repo other than dug-21/unimatrix, PRs merged after 2026-08-01 (Opus cutoff June 2026 + margin;
  Haiku cutoff unknown, record or probe), fast cacheable build, no network in tests. Eight mechanical filters from
  P1/P3: merge parent = baseRefOid; no pre-existing test modified/deleted; **no shared test helper changed**; **no
  production signature called by hidden tests changed**; ≥3 new tests failing at base and passing at merge (triad);
  no hidden test beyond the issue's ask (second reader); needles exclude identifiers in the base tree; delivery-shaped
  (cross-module, 60–900 added non-test lines). Freeze ≥6, run 4.
- **Arms.** BARE · EXT (gates + forwarded output; judge role set by M-1) · DELIB (deliberative layers, every
  code-executing gate removed by a frozen diff). **DELIB-noKB recommended** (strip Unimatrix calls in the same frozen
  diff); DELIB-KB blocked until UMX-3 or a temp-HOME store is shown not to touch `~/.unimatrix`. Opus at default
  effort (recorded).
- **n.** 4 tasks × 3 arms × 2 models × 3 reps = 72. **Stage A** Haiku (36 runs) then stop-and-ask; **Stage B** Opus.
- **Decision rule.** A1.3 rules 1–9 per model, pooled over 4 tasks (M1 out of 12), one point = 2 passes of 12, no LLM
  verdict in M1, rule 8 cost qualifier in every row; S03 and S02 readouts descriptive. Decline Stage B if Stage A is
  all-null.
- **Cost.** Agent side ≈125–330M (Haiku 55–130M, Opus 70–200M) + orchestration 1.0–1.5× → **≈350–700M**; Stage A
  alone ≈120–300M. Hard stop 700M.
- **Pin/containment.** No ruvnet code; repo by SHA; protocol by base SHA + frozen DELIB diff; A6 caps, A8 temp HOME
  and hook-free profile, A9 needles, **plus T-1's confinement**; checks in nested rootless Podman `--network none`
  (believed; #424 not established).
- **Targets.** #19, #242, evidence feed for #245/#244. Ceiling `grade:partial` through the validator.

#### M-3 · Disclosure and router-contract rules — ADOPT (≈1–3M)
- (i) S20: every REPORT result line carries harness, model IDs, effort, CLI version, n, and a nondeterminism note
  (T=0 is not deterministic). (ii) S05: C3 #244's contract gains minimum n per (task-class, model), missing = explicit
  zero, realised-vs-predicted cost reconciliation, wall-clock in the objective.
- **Trial.** The validator checks the next two REPORTs against (i); adopted if both pass with ≤1 missing field each,
  else reworded. (ii) is a proposed curator correction to #244 for the owner, not a trial; **not applied in this run**.

### T track

#### T-1 · Write confinement for agent runs — ADOPT an existing sandbox, verify by battery (≈5–15M)
- **Origin.** DISK.md: the p1-b-P-r5 agent wrote five files (incl. a 147 MB binary) **outside its working tree**, into
  the repro root. HOME isolation and the A8 snapshot held; the Bash deny rules did not confine writes (string matches,
  as A8.3 said). A rule written down and not enforced is a #196 inert control in our own rig.
- **Candidates.** (a) Claude Code's native Bash sandboxing (verify availability and semantics in 2.1.358 from official
  docs first); (b) the agent session itself inside nested rootless Podman with only the tree mounted read-write
  (ASSEMBLE from wfh-016).
- **Run.** 10 scripted non-model probes (direct write outside tree, `../`, compiled helper, symlink escape, `/tmp`,
  `$HOME`, socket, network call, git config, backgrounded process), then 3 Haiku runs replaying p1-b's brief.
- **Baseline.** The P1 configuration (A8 profile, no confinement).
- **Decision rule.** Adopt for all future trial rigs only if it blocks **10/10** probes and 3/3 agent runs show no
  writes outside the tree (`find -newer` over `/tmp`, `$HOME`, repo root) while the task still builds and gates run.
  <10/10 → not a control; record which probe passed.
- **Pin.** CLI version and sandbox-settings hash; battery frozen before the first probe. Result is a candidate input
  to #424 through the validator, not a grade.

#### T-2 · Containment standard for any third-party agent tooling — ADOPT as policy (≈0)
1. Pin by content: commit SHA + vendored source; npm by **tarball shasum per consumer**.
2. Audit the version that resolves, not the one the README names.
3. "CI green" is unknown until the suite's tolerance is read.
4. ADR ≠ code in both directions: a mechanism counts only with file:line at the pin.
5. Every default is a declared input (unpriced, missing, fallback).
6. Execution only in a sandbox with no credentials and no egress until an egress allowlist and credential broker exist.
7. Re-check cadence: on a bump, re-audit only the diff since the pin (the distilled claim nodes carry the pins).
- **Trial.** None; the check is that the distilled claim nodes carry pins (they do, §8).

### Findings only (no trial)
- D5 drift (§6). S22/S12 has/partial/gap table (§3.3). Deferred-and-recorded: S11 plane (b) Unimatrix vs no-KB
  (needs the no-KB switch and support receipts first; not bolted onto M-2, whose foreign repo has no KB content).

## 2. Funnel and per-claim verdicts

127 claims harvested → 83 kept → **22 shortlisted** (16 M, 6 T) → **5 candidates**. Folded 4 (S02, S03, S08, S13),
parked 9, cut 1, findings-only 2, deferred 1, into candidates 5 (S01→M-2; S05+S20→M-3; S18+S19→T-2). ruvnet code
adopted: 0. Round-1 cuts (44 rows) are recorded with reasons in `round-1-claims.md` §(a); they are not repeated here.

Evidence grade = external evidence strength (supported / possible / refuted / unverifiable), never status. Mechanism
is a separate static column at the pin.

| S | T/M | Evidence grade | Mechanism at pin | Round 3 | Reason (cuts and parks in bold) |
|---|---|---|---|---|---|
| S01 structure doesn't buy quality; inverse scaling | M | possible | declared, n=20 within noise, DRACO rig failing since 06-15 (metaharness) | → **M-2** | Narrow form supported (extra LLM layer without new signal); general form contradicted (SWE-agent, AlphaCodium, Reflexion, CodeAct). Untested by us. |
| S02 feedback-carrying escalation ~20× | M | supported (mechanism) / unverifiable (20×) | declared, unmerged, caller-delegated; hidden ladder defaults (PR #588) | folded into M-2 EXT | **P1 INCONCLUSIVE; binding constraint is diagnosis correctness (M-1). Re-enter when M-1 yields FP ≤ 1/30.** Code and measurement share one author (Cockcroft). |
| S03 cheap tier matches strong; per-task routing | M | supported (bounded); ruflo/AF figures unverifiable | ADR-149 Proposed; neural router off; reward biased to cheap (ruflo) | folded into M-2 model axis | exp-107 legs are judge-scored (owner note). |
| S04 `@metaharness/router` 26/26 at 1/6–1/9 | T | supported on retort's tasks; possible for us | declared kNN/KRR; hidden: unpriced = 0, missing dropped, no min-n, NaN, no time term | **PARK** | **No measured feed; adopting it now adopts its hidden defaults on no data. Re-enter at ≥30 executable-scored (task, model, arm) cells; then rebuild ~200 lines, do not vendor.** #244 is about egress/privacy, which it does not address. |
| S05 routers fail on thin evidence | M | supported | hidden + inert (calibration never read by `route()`) | → **M-3** | Contract requirements, not a mechanism. |
| S06 ruflo Thompson bandit self-corrects | T | possible / unverifiable; refuted as worded about quality | real TS; hidden reward table (haiku 1.0/sonnet 0.7/opus 0.4), success = no API error; ADR-149 priors inert | **CUT** | **Converges to cost, not quality, by construction.** Round-1 "hand-coded seeds" was wrong (C-a): priors are uniform; the reward is hand-coded. |
| S07 SHA-256-verified cheap reads | M | possible | declared, honest, off by default; hash is of the source, not the quote | **PARK** | **Repro replaced by owner; fidelity weaker than claimed. Re-enter when scout/researcher read tokens dominate a run's spend.** |
| S08 read-only advisor buys zero; ungrounded reflection degrades | M | supported (reflection half) / possible (advisor, n=19) | declared, built, killed (ADR-226) | folded into M-2 DELIB and M-1 | Constraint 6: our validator is grounded. |
| S09 greedy promotion over-promotes; e-process gates | M | supported (principle); 30–42% single-source | metaharness inert by default; ruvector wired one-shot; rvAgent design-only | **PARK** | **#66 has never run one A/B. Re-enter at ≥2 comparable #66 runs; e-process becomes the acceptance rule.** |
| S10 self-optimizing loops; gameable fitness | M | supported both halves; RHO possible | ruflo gain is a self-retrieval proxy; metaharness verifier with no measured generations | **PARK** | **Every published win used external fitness, which the firewall already requires. Design input for #66; re-enter with S09.** |
| S11 memory gains ≈ confounds; memory-off arm | M | plane (a) possible; plane (b) no evidence either way | ruvector OFF real, "sona" hidden-inert; ruflo/AF on by default with silent heuristic-judge and hash-embedding fallbacks | **DEFER-AND-RECORD** | Step-function question for #19; above this run. |
| S12 trust tiers; "references, not rules" | M | possible | design-only | **findings only** | Owner ruling 2. |
| S13 reviewer context isolation | M | possible | declared, inert (no runner) | folded into M-1 (one judge variant) | — |
| S14 one writer; 80% of gain is tokens | M | supported (tokens confound) / possible (single writer) | ruflo consensus default is in-process simulation | **PARK** | **Supports our design; changes nothing.** "More tokens as control arm" is in M-2's rule 8. |
| S15 masking beats summarization | M | supported for "matches"; "beats" overstated | declared, wired, tested; ADR stale at birth | **PARK** | **Not a measured bottleneck for us; re-enter on a context-exhaustion failure.** |
| S16 reliability floor; loop detection; 8–15 tools | M | possible; numbers unverifiable | loop detection wired; tool cap convention only | **PARK** | **Tool sets already bounded by agent definitions; re-enter on a stuck loop in cycle telemetry.** |
| S17 nightly self-repair cycle | M | possible | declared; self-critique until 11-16; 50 dream PRs open | **PARK** | **Value is the failure catalogue for #66.** |
| S18 inert/undeclared controls | T | supported, confirmed with new instances at all four pins | many (352× constant, fail-open sandbox, quantize stub, hardcoded 95%…) | → **T-2** | Containment premise, not an adoption candidate. |
| S19 stability signals | T | supported (repository facts) | n/a | → **T-2** | §4. |
| S20 disclosure discipline | M | supported (premises); rest is a norm | claim gate not on the release path; publish.yml 10/10 failed | → **M-3** | — |
| S21 skip-LLM booster | T | unverifiable; 352× refuted (a constant); ruvector booster absent | ruflo regex detector → codemod (an LLM still writes the snippet) | **PARK** | **Re-enter when #242's local loop shows trivial edits as a measured cost share.** |
| S22 ruvector memory with receipts | T | possible | remember/recall real, default embedder hash; receipts crate unwired | **findings only** | §3.3; receipts do not close D6. |

**Round-1 corrections binding on the verdicts** (round-2 §0): C-a bandit priors uniform, reward hand-coded; C-b
ADR-043 Accepted, KRR ships and ties kNN; C-c PR #588 authored by Cockcroft; C-d Dream Cycle was self-critique before
11-16; C-e all 11 harvest arXiv ids exist (contents unchecked); C-f npm `ruvector` 0.3.x has no git tag; C-g Tiny Dancer
training remediated, new stubs elsewhere.

### 3.3 S22 / S12 vs Unimatrix — candidate enhancements, **owner decision only, no Issues opened**

| Idea | Unimatrix | Candidate enhancement | Priority (goal-owner) |
|---|---|---|---|
| Support receipts (agent cites IDs used) | partial | Stop-hook or output convention recording IDs used | high |
| No-KB arm switch | partial | Loggable switch: hooks off, `context_*` denied | high |
| `context_briefing.max_tokens` | partial (documented "reserved, not enforced": a declared limitation, not an undeclared inert control) | Enforce; order injection by `grade:` | med |
| Inject as "references, not rules" | gap/unverified | Frame wrapper on injected entries | med |
| Skip injection for reviewers/validators | gap (policy) | Per-agent-type opt-out | med |
| Taint tier | partial | `taint:untrusted-source` tag | low |
| Embedder provenance per entry | partial/unknown | Record embedder id/version | low |
| Lift-driven eviction | partial | Surface negative-lift entries to curator; never auto-evict | low |
| Retrieval receipts | gap | Hash over query, result IDs + content hashes, index state | low |
| Signed receipts as a D6 fix | gap; does not close D6 | D6 needs caller attestation bound to the enrolled MCP connection | relay |
| BM25 hybrid | unknown | Baseline arm only if §7 runs | low |
| Cross-layer witness chain | gap | — | park |

Has it already: local semantic recall, capability-gated writes, prompt-time injection, immutable correction chains,
typed graph, single-writer shared memory.

## 3. Spot-reproduction outcomes (our artifacts)

| Repro | Claim | Outcome | Grade effect |
|---|---|---|---|
| **P1** | S02 | **INCONCLUSIVE** under A3.3, applied mechanically; validator REWORKABLE → re-validation PASS (independent recompute). 30/30 valid, 0 cap hits, A8 snapshot clean on all 30. | None. |
| **P2** | S01/S03 | **Not reproducible as stated within budget** (A12). P2a withdrawn (hidden cases in package code, unreadable under the static rule). P2b blocked by cost (≈300–450M vs ≈114M left; Opus tokens inferred), scoring (most requirements judge-only), environment (Go, Lean 4, egress). | None; external grades kept. |
| **P3** | S01 | **PAUSED** (A11). #1018 ineligible (fix edits a visible test), #888 ineligible (helper rewrite + incidental signature change), #826 rejected (inside Opus cutoff month, hidden test beyond the issue). DELIB withdrawn (no `~/.unimatrix` exception). No P3 model call. | None; S01 untested, not refuted. |

**P1 numbers** (3 tasks × 2 arms × 5 reps, claude-haiku-5-5, effort low, Claude Code 2.1.358, judge same model):

| task | pass P | pass F | mean cost P | mean cost F | F/P |
|---|---:|---:|---:|---:|---:|
| p1-a | 4/5 | 4/5 | $0.0226 | $0.0189 | 0.83 |
| p1-b | 5/5 | 5/5 | $0.0089 | $0.0110 | 1.24 |
| p1-d | 1/5 | 0/5 | $0.0882 | $0.0609 | 0.69 |
| all | 10/15 | 9/15 | $0.0399 | $0.0303 | **0.759** |

Rule fired: |M1 diff| ≤ 1 with cost ratio inside [0.67, 1.5]. Not supported (0.759 > 0.5; F cheaper on 2/3, not 3/3);
not refuted (9 is not < 9; M2(F) < M2(P)). The ratio was first reported as 0.711; rework 1 fixed a double count of two
sessions' cumulative result events. Verdict unchanged.

**Candidate method finding (n small, outside the registered rule).** Judge false-pass in **8/30** runs: 7 hidden-kind
(p1-a-P-r1; p1-d-F-r2, F-r3, F-r4, P-r2, P-r4, P-r5) and 1 pristine-kind (p1-a-F-r2 edited existing tests; drive.py had
compared the judge only to the hidden result, corrected in `summary.json` with the original value kept). On p1-d,
forwarding the diagnosis cut cost (0.69) but bought no correctness. Feeds M-1.

## 4. Stability profiles (static, at the pins)

- **ruflo @ `497369c`.** 10,803 commits; 3,226 in 90 days, 159 in the last 30. 129 `v3.x.y` tags in 90 days; 20 minors
  3.69→3.88 in ~6 weeks; no versioned CHANGELOG entry after 3.71.0; one "breaking" in a patch (3.63.4). 87% owner
  commits. 1,788 tags, mostly automated checkpoints. 1,856 test files; CI is a ratchet tolerating 179 known-failing
  files and excluding 130; 7 workflows `continue-on-error`; 58 `|| true`; last 100 runs on main 96/4. "Green" means
  "no new failing files". 320 ADRs, 10 duplicated numbers.
- **agentic-flow @ 3.1.0 (multi-version caveat).** One ruflo commit resolves **six** agentic-flow versions (2.0.3,
  2.0.14, 2.1.0, 3.0.0, 3.1.0, 3.4.0); an unlocked install gets 3.5.5; README says 3.1.0, the marketplace manifest
  (actual install path) says 3.4.0. **3.1.0 results do not carry to 3.4.0 or 3.0.0; neither was audited.** No
  `gitHead`; no git tags for npm 3.0.0–3.5.5 (17 versions in 12 days); 219 npm versions; internal `VERSION='1.7.1'`
  inside 3.1.0; dormant since 2026-11-11. ruflo consumes only `agentic-flow/reasoningbank`, each call `.catch(() =>
  null)`. Pin by tarball shasum per consumer.
- **metaharness @ `206c837`.** 1,108 commits, 73% in June 2026; 60 npm versions in ~6 months (8 in 2 days); 9
  `metaharness-v*` tags, 11 npm versions untagged, 0.4.18 missing, no `gitHead`. Breaking rate unmeasurable from the
  repo's own signals. ~4,056 test cases; README badge (2,254) stale by ~1,800. `draco.yml` not green since 06-15;
  `dream-release.yml` 56/40; `publish.yml` 10/10 failed; pin commit green. One effective human; #588 0 reviews; 76
  open PRs, 50 `dream/*`. 3 ADR collisions. Router `src` unchanged since 2026-08-10 (~763 lines, no deps): the most
  stable surface, over the least maintained evidence.
- **ruvector @ `36563ff`.** 4,239 commits in 12 months (631 in Nov at the pin); 107 npm `ruvector` bumps in 12 months
  (24 in Nov); latest `ruvector-v*` tag 0.2.40, so all 0.3.x untagged; CHANGELOG covers ~11 of 107. Owner 54%, bots
  26%, "Claude" 15%. 20,656 test attributes; `fmt`/`clippy` `continue-on-error`; CI pass/fail not observed. 374 ADR
  files, 27 numbers reused across 61 files (guard froze growth). Source and npm diverge (dimension-override fix in
  source, npm core 0.1.39).

## 5. Spend

Recorded from transcripts, not `context_cycle_review` (owner decision 4).

| Phase | Tokens | Basis |
|---|---|---|
| Round 1 | ≈17.1M (Opus 17,126,816; Haiku 111,266) | opcost day total, upper bound incl. coordinator; **not recomputed under dedup** |
| Round 2 | ≈35.6M Opus | opcost day total minus Round 1; **not recomputed under dedup** |
| Repros, orchestration + specialists since the Round-2 ruling | 174.3M at the Round-3 gate; 181.0M through curator closure | per-message dedup of transcripts (owner-verified) |
| P1 agent sessions | 40.7M ($1.37 list) | result events; 151 sessions incl. discarded/smoke; valid runs 31.7M, $1.05 |
| P2, P3 model spend | 0 | freeze builds and static reads only |
| **Repro total** | **215.0M at the gate; ≈221.7M through closure, of the 300M stop line** | owner-verified |
| Round 3 + synthesis | not recorded here | to be added by the leader |

Orchestration ran at ≈4.5× agent work, almost all rig debugging (A4–A9). Token counts are attested per source; USD is
list price per `costBasis`, attested not measured.

## 6. Incidents and process findings

**PREREG amendments (A1–A12).** Twelve amendments for three repros, nine of them for P1, is itself the finding: the
rig was debugged in flight.
- **A1** owner Round-2 rulings: disk 5–15 GB; testplatform slug for P3 (accepted risk #459, URL-binding only); P3
  redesigned on the external-signal axis (BARE/EXT/DELIB); Haiku arm; 150M stop-and-ask; one disk root and cleanup.
- **A2** gate instrument: clippy relative to base, suite relative to known-green (as registered, gates could never
  pass on a correct fix).
- **A3** only 3 of 5 P1 tasks eligible; rescaled to 3 × 2 × 5 before data; contaminated tasks rejected; caps 45 min /
  5M tokens; Haiku effort low.
- **A4** drive.py overcounted tokens ~2.5× (one stream event per content block); cap counts unique message ids; costs
  from final result events.
- **A5** secrecy needle `wfh-012` matched the run's own dir; auditor marker matched a SQL literal; stray queue waiter
  started a run before go → go-file and flock.
- **A6** container shut down twice (the first attributed to a probable `ps`-derived kill and load 58; the second was a power cut, per the owner — neither was a Unimatrix failure) → resource caps, re-freeze under caps,
  setsid/pidfile kill rule.
- **A7** auditor markers narrowed; task-built binary "with a temporary HOME" allowed — **but not enforced**.
- **A8** **run-15 real side effect**: the agent ran `rm -f /home/vscode/.unimatrix/*/unimatrix.sock` and started its
  built server with the real HOME; 33–34 project-hash dirs created in the real `~/.unimatrix`. Runs 1–15 discarded;
  per-run temp HOME, hook-free settings, before/after snapshot as the actual control. Live store believed unaffected
  (attested, not measured); whether another local socket existed before the `rm` is not measured. Leader deleted 54
  stray dirs (71,084K → 65,204K); final check 0 stray dirs.
- **A9** needle `seed_audit_rows` existed in the base tree; base-tree identifiers dropped from needles.
- **A10** P3 freeze attempts: #1018 and #888 ineligible; scan gaps (shared test helpers, incidental signature changes).
- **A11** owner: P3 paused, DELIB withdrawn, S01 untested (not refuted), P2 under the 300M stop.
- **A12** owner: P2 not reproducible as stated within budget; evidence-quality note.

**Agent wrote outside its tree.** p1-b-P-r5 wrote `unimatrix-orig` (147 MB), `orig.err`, `fixed_tests.txt`,
`scripts/repro.py`, `scripts_repro.sh` into the repro root. HOME isolation and the snapshot held; Bash deny rules are
string matches and did not confine writes. → T-1.

**opcost overcount.** opcost counted usage once per content block (inflating ~1.7×) and filtered on cwd == repo
basename, so `/tmp`-cwd agent sessions were invisible. Same class of bug as A4. Repro spend was reconciled by
per-message dedup; Round 1 and Round 2 figures were not.

**D5 drift.** The live `context_get` schema resolves a deprecated id **forward by default** (`follow_supersessions`,
vnc-042); `.claude/rules/unimatrix-access.md` D5 says `context_get(stale_id)` returns the deprecated node. The rule
file is stale. Risk: an agent following D5 for audit silently receives the current version. Recommendation (owner's
method call; rule file not edited here): change the row to `context_get(id, follow_supersessions:false)`, after a
one-call behavioural check on a known deprecated id.

**Other.** Leader saw 2 run-outcome lines in log tails (disclosed). The A8 smoke test may have made 2 calls (≤12k
tokens). Two unattributed Podman images (rust:<none> 8c59f9db148d, alpine:<none> 444018b91268) left for the owner.
Final cleanup: `/tmp/wfh-012-repro` 8.9G → removed; Podman 3.17GB → 1.05GB.

## 7. Owner's evidence-quality note (2026-12-26)

> retort exp-107 results that rest on LLM-judge scoring are weaker evidence, given P1's measured judge false-pass
> rate of 8/30. That weighs against them; it does not refute them.

Applies to the exp-107 legs of S01 and S03. It is why M-2 scores on executable signal only.

## 8. Distillation

Distilled to Unimatrix by the curator under `run:wfh-012` (corrected after the owner gate per commit 8923f33: no version pins, full or short, remain in the wfh-012 nodes; each node cites the repo artifact that holds the pin, chiefly `round-2-verdicts.md` Pins and, for wfh-009 concepts, the wfh-009 findings files): one finding per claim group with evidence
and mechanism columns; four stability profiles; five candidate positions plus the overall position; the S22 table; D5
drift; the P1 judge observation; the incident lesson; wfh-009's 38 concepts in four grouped nodes. Highest grade
written: `grade:claimed` on new technology nodes. P1 supports no grade change.

## 9. Coverage holes left open (by decision)

agentic-flow 3.4.0 / 3.0.0 unaudited; retort `attempt()` unread; no runtime observation of any ruvnet code; bodies of
PACE, RHO, MemDelta unread; claims surface stayed first-party (no external posts or gists). None changes a verdict,
because nothing here adopts ruvnet code.

## 10. Owner gate rulings (Round 3, 2026-12-26, Issue #106)

- **D1 Positions.** Overall position accepted, with an amendment: not adopting ruvnet's code says nothing about the
  value of a harness. Delivering working products depends on it, and the open problems are repeatability across
  repos, evaluating quality, and the cost of continuous improvement, so spending on the harness is in scope.
  **T-2 replaced:** "Before any third-party codebase is adopted or graded proven, it must be understood (audited at the
  version that actually resolves) or explicitly accepted by the owner." The seven rules in §1 T-2 are an audit
  checklist only; A8 isolation stays a hard rule; "nodes carry per-claim pins" is dropped. **M-3 slimmed:** the
  disclosure fields are a lightweight REPORT convention with no validator trial; the #244 router-contract text is
  deferred until a router exists.
- **D2 Scopes.** T-1 scoped as written. M-1 scoped and extended with J5 (same frozen prompt on an OpenAI model via
  direct API calls, not inside OpenCode), J6 (pass only if J0 and J5 both pass) and J0/J5 error correlation; the owner
  approved sending the P1 diffs to OpenAI. M-2 PARKED, folded into theme:workflow-harness H9/H10 (H11 covers
  cross-vendor review diversity). T-1 and M-1 are new scopes, not part of wfh-012.
- **D3** No Issues filed in dug-21/unimatrix; harness needs and D6 stay as enhancement candidates (§3.3). The 8KB
  correction limit is by design; full SHAs do not belong in nodes; the second outage was a power cut;
  `max_tokens` is documented "reserved, not enforced".
- **D4** Applied in commit 8923f33: D5 forward resolution by default (audit reads pass `follow_supersessions:false`),
  pins kept out of the knowledge store (they live in this run's repo artifacts), REPORT disclosure convention.
- **Spend** as in §5 (verified figures).
