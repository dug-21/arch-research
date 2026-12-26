# wfh-012 · Round 3 · Triage (the neck)

**agent_id:** goal-owner · **Date:** 2026-12-26 · **Status:** advisory to the Round-3 owner gate. No graph writes, no status moves, nothing `proven`. All trial designs below are *proposals for separate validated scopes*; none is registered.
**Inputs read:** SCOPE.md; round-1-claims.md (+ owner ruling); round-2-verdicts.md (+ §5a); r2-E1, r2-E2, r2-A1, r2-A2, r2-A3; poc/PREREG.md (A1, A3–A12); poc/P1/RESULTS.md, VALIDATION.md; poc/DISK.md; Issue #106 rulings. Unimatrix: #19, #242, #245 (C2, `grade:partial`), #244 (C3, `grade:missing`), #66 (`grade:claimed`, blocked).

---

## 0. The bottom line

1. **Nothing from the ruvnet code base is worth adopting as code.** Every T-track surface audited at the pins carries hidden defaults or inert controls (S18), and the version that installs is not the version documented (A1: six agentic-flow versions at one ruflo commit). The router (S04) is the one clean surface, and it is useless to us without a measured feed we do not have.
2. **The valuable output of this run is ours, not ruvnet's**: the P1 judge false-pass observation, the agent-write-escape finding, the task-eligibility lessons from P3, and the external-signal reframe of S01. Those become the candidates.
3. **Five candidates** (3 M, 2 T), ordered cheapest-and-most-decision-relevant first. M-1 is a near-free replay on committed P1 evidence and should precede everything else, because its answer changes the design of M-2.

| # | Track | Candidate | Verdict | Cost (total, incl. orchestration) |
|---|---|---|---|---|
| **M-1** | M | Stop-condition audit: LLM judge vs executable gate as the loop terminator (P1 false-pass 8/30) | **ASSEMBLE** (P1 rig + committed evidence) | ≈ 15–45M tokens |
| **M-2** | M | Structure-ablation on another repo: BARE / EXT / DELIB × Opus / Haiku (S01 reframed; S03, S08, S02 folded in) | **REBUILD-FROM-IDEA** on P1/P3 rigs | ≈ 350–700M tokens (gated in two stages) |
| **M-3** | M | Disclosure + C3 contract rules (S20, S05) as conventions | **ADOPT** (no build) | ≈ 1–3M (a validator check) |
| **T-1** | T | Agent write-confinement for trial rigs (DISK.md escape finding) | **ADOPT** an existing sandbox, verify by battery | ≈ 5–15M |
| **T-2** | T | Containment standard for any third-party agent code (S18/S19 stability profiles) | **ADOPT** as policy; no tool | ≈ 0 (document) |

Findings only (no trial): D5 drift (§5), S22/S12 Unimatrix has/partial/gap list (§6). Deferred-and-recorded: S11 plane-(b) no-KB arm (§7).

---

## 1. Coverage call

**COVERED** for this run's question. All 22 shortlisted claims have an evidence grade and a mechanism column (round-2 §1); all four pins were audited with stability profiles (§4); the three spot-repros resolved (P1 INCONCLUSIVE, P2 not reproducible within budget, P3 paused). The declared holes do not block a Round-3 verdict:
- **Cold leg:** E1's challenge papers (Agentless, Huang et al., AlphaCodium, SWE-agent, DGM, GEPA, safe anytime-valid inference) were outside every watchlist and changed S01, S08, S10, S15. That is a real cold leg on the *evidence* surface. The *claims* surface stayed first-party (no external posts or gists read, round-1 C2); it remains thin and is recorded, not reopened.
- **Holes left, by decision:** agentic-flow 3.4.0/3.0.0 unaudited; retort `attempt()` unread; no runtime observation of any ruvnet code. None changes a verdict below, because nothing below adopts ruvnet code.

---

## 2. Buy-before-build, per surviving claim

"Exists" means in our garage, in Unimatrix, or as an established external product, checked before any build verdict.

### M track

| S | Verdict | Does it already exist? | Required field / reason |
|---|---|---|---|
| **S01** | **REBUILD-FROM-IDEA → M-2** | No ablation of our protocol exists anywhere; P3 never ran. The *idea* (split by external signal) is E1's, and the rig is ours (P1 drive/check, P3 withdrawn rig). | **What assembly cannot deliver:** no published result measures *our* delivery protocol's deliberative layers against an external-gate harness on delivery tasks (C3 domain gap). Only our run can. |
| **S02** | **PARK as standalone; folded into M-2's EXT arm** | Our EXT design already forwards gates + diagnosis (A10.4). | P1 INCONCLUSIVE; the binding constraint is diagnosis *correctness* (M-1), not forwarding. **Re-enter when** M-1 yields a stop condition with ≤ 1/30 false-pass; then re-run P1's A3.3 rule on M-2's tasks. |
| **S03** | **ASSEMBLE into M-2's model axis** | #245/#234/#89 already hold routing positions. Retort exp-107 is judge-scored (owner note: weaker). | Uncovered part: S03 on *executable-scored* delivery tasks. M-2's Haiku × Opus cells deliver it for free. No separate trial. |
| **S05** | **ADOPT → M-3** (contract text for #244) | Our #84 already holds the thin-data lesson. | Gap vs need: these are *requirements* (min-n, missing = 0, time in the objective, no 1-run certainty), not a mechanism; C3 still has no implementation to carry them. |
| **S08** | **ASSEMBLE into M-2 (DELIB arm) and M-1** | metaharness ADR-226 rig exists (we will not run it). | DELIB *is* the advisor-without-ground-truth arm; M-1 tests the "critic only as grounded as the stop signal" half. |
| **S20** | **ADOPT → M-3** | PREREG §0.2 envelope already does most of it; D14 covers sources. | Gap: not a REPORT-level rule; harness/model/effort/T=0 nondeterminism disclosure is per-run only. |
| **S13** | **ASSEMBLE into M-1 as one judge variant** | Our validator is already context-isolated by role. | Uncovered: whether isolation changes judge false-pass. One extra arm in a replay; no new trial. |
| S07 | **PARK** | — | Owner replaced its repro; the hash is of the source, not the quote (A1), so the fidelity guarantee is weaker than claimed. **Re-enter when** scout/researcher read tokens are shown to dominate a run's spend (opcost per role). |
| S09 | **PARK** | #239 (frozen baseline), #266. | #66 has never run one A/B; a sequential gate has nothing to gate. **Re-enter when** #66 has ≥ 2 comparable runs under fixed telemetry. Then e-process is the acceptance rule (design input recorded). |
| S10 | **PARK** (design input for #66) | #239, #316. | Every published win used external fitness; we already require that (firewall). Changes nothing now. **Re-enter with** S09. |
| S11 | **DEFER-AND-RECORD** (§7) | — | Step-function; above this run. |
| S12 | **Findings only** (§6) | Partly: `grade:` + D7 + `context_quarantine`. | Owner ruling 2. |
| S14 | **PARK (no change)** | Single-writer rule is our design. | Supports what we do; "more tokens as control arm" is folded into M-2's cost qualifier (A1.3 rule 8). |
| S15 | **PARK** | Claude Code's native context management is what our agents run on. | Not a measured bottleneck for us. **Re-enter when** a run fails on context exhaustion. |
| S16 | **PARK** | Our agent tool sets are already bounded by agent definitions. | 8–15 cap unverifiable; loop detection is a harness feature we do not own. **Re-enter when** a stuck loop shows in cycle telemetry. |
| S17 | **PARK** (failure catalogue recorded) | — | Self-critique until 11-16; 50 unreviewed PRs. Value is as a warning list for #66, carried by the curator. |

### T track

| S | Verdict | Exists? | Required field / reason |
|---|---|---|---|
| **S04** `@metaharness/router` | **PARK** | Any router over a measured table does similarly (E1, RouteLLM baselines); the hard part is the table. | **Uncovered and differentiating part: the measured per-task × per-model outcome feed.** We have none (3 tasks, one model, from P1). Adopting the router now adopts its hidden defaults (unpriced = 0, missing dropped, no min-n) on no data. **Re-enter when** M-2 produces ≥ 30 executable-scored (task, model, arm) cells; then rebuild ~200 lines from the idea with S05 fixes, not vendor the package. Also note C3 #244 is about privacy/egress/local routing, which this router does not address at all. |
| S06 ruflo bandit | **CUT** | — | Refuted as worded at the pin: reward is a hardcoded cost ratio gated on "no API error" (C-a); converges to cost, not quality. |
| S21 skip-LLM booster | **PARK** | Codemod/AST tools exist generically. | 352× is a constant; ruvector's booster is absent. Idea possible for #242. **Re-enter when** #242's local loop shows trivial edits as a measured cost share. |
| **S18** inert controls | **→ T-2** (policy input) | #196, #254, #200, #316. | Not an adoption candidate; the premise for containment. |
| **S19** stability profiles | **→ T-2** | #317. | Same. |
| S22 ruvector memory | **Findings only** (§6) | Unimatrix has or exceeds most of it. | Receipts do not close D6. |

**Counts.** 22 shortlisted → 5 candidates (M-1, M-2, M-3, T-1, T-2), of which only two (M-1, T-1) are new evidence-producing trials of cheap size and one (M-2) is expensive. S01 → M-2; S05+S20 → M-3; S18+S19 → T-2; folded 4 (S02, S03, S08, S13 into M-1/M-2); parked 9 (S04, S07, S09, S10, S14, S15, S16, S17, S21); cut 1 (S06); findings-only 2 (S12, S22); deferred 1 (S11). Total 22. By novelty: the two strongest candidates (M-1, T-1) were not on the original shortlist at all; they came out of our own repro.

---

## 3. M-track candidates

### M-1 · Stop-condition audit: is an LLM judge a valid loop terminator? — ASSEMBLE

**Origin (mandatory input a).** P1: the judge false-passed 8/30 runs (7 hidden-kind, 1 pristine-kind); on p1-d, 6/10 runs ended on "gates+judge pass" while failing hidden tests. The judge, not the hidden tests, ends the loop. This bears on S02 (a forwarded diagnosis is only as good as the judge) and S08 (a critic is only as grounded as its stop signal), and **directly on every garage loop that stops on a model verdict** (EXT-style rework, any future #66 loop). It is outside P1's registered rule, so it is a candidate finding, not a result.

**Does it exist?** The rig and labelled data do: `poc/P1/evidence/runs/*/aN.diff`, `aN-gates.json`, `aN-judge.jsonl`, and `hidden.json` (final attempt) are committed (23 MB). No new agent run is needed for stage 1.

**What we run.**
- **Stage 1 (replay, no agent sessions).** For the 30 final-attempt diffs with hidden + pristine labels (8 false-pass, 19 true-pass, 3 true-fail, per RESULTS), re-judge each under 5 frozen judge variants, 3 reps each:
  - J0: P1's frozen Haiku judge prompt (reproduces the baseline; checks judge nondeterminism, S20).
  - J1: same prompt, Opus.
  - J2: Haiku judge given the redacted issue text as well as diff + gates (does it lack the spec?).
  - J3: Haiku judge with an explicit "pristine: did any pre-existing test change?" check (the pristine-kind miss).
  - J4: **no judge**: stop on visible gates green only (zero cost; the executable-only baseline).
- **Stage 2 (only if stage 1 leaves no acceptable judge).** Re-run the checker on intermediate attempts to label them, then compute the stop decision each variant would have made per attempt. Needs the check image rebuilt (≈ 3 GB, ~1 h CPU; DISK discipline applies).

**Baseline.** J0's measured false-pass rate on the 30 labelled finals (8/30 observed under the loop; replay re-measures it).

**Decision rule (written now; to be frozen in the trial's PREREG).**
- Primary metric: false-pass rate FP (judge pass ∧ scored fail) over the 11 scored-fail finals; secondary false-fail rate FF over 19 scored-pass finals.
- **Judge acceptable as a sole stop condition:** some variant has FP ≤ 1/11 **and** FF ≤ 3/19 across all 3 reps.
- **Judge not acceptable:** every variant has FP ≥ 3/11 in the majority of reps. Then the position is: *an LLM judge may advise rework but never terminates a loop; termination requires an executable signal.* That becomes a factory position (curator) and a constraint on M-2's EXT arm.
- **J4 dominance check:** if J4 (gates only) has FP no worse than the best judge variant, the judge buys no correctness at its cost and is reported as *cost without quality* (A1.3 rule 8 wording).
- Otherwise inconclusive, numbers stated. n = 30 items from 3 tasks is the stated scope; a "not acceptable" is strong (it only needs failure), an "acceptable" is weak (3 tasks).

**Cost, grounded in P1.** P1 valid runs: 110 sessions, 31.7M tokens, $1.05, i.e. ≈ 0.29M tokens/session (agent and judge mixed; judge sessions are the smaller share). Assume a judge replay ≈ 0.1–0.2M tokens (diff + gates, no tool loop). Stage 1: 30 items × 4 model-calling variants × 3 reps = 360 calls ≈ 36–72M raw tokens, mostly cache-read; Opus variant J1 is 90 of those. Price: ≈ $2–8 list. **Orchestration:** P1 ran at ≈ 3.5× agent spend because of rig debugging (A4–A9). A replay over a frozen, validated rig with no sandbox and no builds should run at ≤ 0.5×. **Total ≈ 15–45M if calls are batched with prompt caching; up to ≈ 110M if not.** Stage 2 adds ≈ 10–20M plus disk. A stop line of 120M is proposed.

**Pin / containment.** No third-party code. Pin `claude --version`, model IDs, effort, and the judge prompt hashes in `FROZEN.sha256`. No agent tool use (judge sessions are tool-less, `--strict-mcp-config` empty, A8 hook-free profile). No sandbox needed for stage 1.

**Targets.** #66 (any reflexive loop's acceptance step), #19; constraint-6-safe: it measures integrity (misgrades caught), not output quality.

---

### M-2 · Structure-ablation on another repo, DELIB included — REBUILD-FROM-IDEA

**Origin (mandatory inputs b, c).** S01 is UNTESTED on our tasks, not refuted (A11.3). E1's reframe: external executable signal helps; model-only deliberation does not. P3's A1.3 design is the right design and is reused as registered except where P1/P3 taught otherwise. The owner's evidence-quality note (retort's judge-scored legs are weaker) means **scoring here is executable-only**: hidden tests + pristine check. No LLM judge enters scoring.

**Does it exist?** Our rig does (P1 `drive.py`/`check.py`, P3 withdrawn rig with `replace_items`). Externally, continuously refreshed post-cutoff task sets in the SWE-bench family exist (SWE-bench-Live, SWE-rebench were known at E1's time; **verify existence, licence and freshness before relying on them**). Using one of those for task *selection* is ASSEMBLE; it is not a substitute for our eligibility scan, which must still be applied.

**Task source and eligibility (the P3 lessons, made gate conditions).**
- **Repo:** a public repo other than dug-21/unimatrix, chosen for (i) PRs merged **after 2026-08-01** (Opus cutoff June 2026 + margin; Haiku's cutoff is unknown, so record that as a limitation, or run a cheap recall probe: ask Haiku to describe the PR's fix from its title, score 0/1, exclude tasks it recalls); (ii) a fast, cacheable build (Python or TypeScript preferred over a Rust workspace: P1's per-task freeze builds were 7–11 GB and 1.6× slower under caps); (iii) no network in tests.
- **Mechanical filters (all from P1/P3):**
  1. merge parent = baseRefOid;
  2. no pre-existing test function modified or deleted (p1-c, #1018 rule);
  3. **no shared test helper (`cfg(test)`, fixtures, conftest) changed by the PR** (#888 gap 1);
  4. **no production signature called by the hidden tests changed by the PR** (#888 gap 2);
  5. ≥ 3 new test functions, all failing at base and passing at merge (self-test triad: green / red / tampered);
  6. no hidden test that requires behaviour the issue does not ask for (#826 over-requirement): reviewed by a second reader against the issue text, recorded;
  7. secrecy needles exclude any identifier already present in the base tree (A9);
  8. delivery-shaped: cross-module, 60–900 added non-test lines.
- **Count:** freeze ≥ 6 eligible tasks, run 4 (2 spares absorb freeze-time ineligibility, which hit 3 of 3 in P3).

**Arms (A1.3, unchanged in intent).** BARE · EXT (external gates + forwarded gate output; the judge's role is set by M-1's outcome: if M-1 says "not acceptable", EXT stops on gates only and the judge advises only) · DELIB (our delivery protocol's deliberative layers with every code-executing gate removed by a frozen, committed diff).
- **DELIB without the `~/.unimatrix` problem.** DELIB was withdrawn because the protocol needs Unimatrix and the only route was the testplatform bundle under `~/.unimatrix` (A8 deny rule). Two options, owner picks before freeze:
  - **DELIB-noKB (recommended):** strip Unimatrix calls from the protocol copy as part of the same frozen diff. Clean for S01; it confounds nothing that S01 asks, and the KB question belongs to §7.
  - DELIB-KB: blocked until UMX-3 (slug-scoped credentials) ships, or a fresh local store under the run's temp HOME is shown to work without touching `~/.unimatrix`.
- **Models:** `claude-opus-5-5` and `claude-haiku-5-5`, same effort per model. P3 pinned `--effort low` for parity and noted it may weaken Opus; **this trial should run Opus at its default effort** and record it, otherwise a null on Opus is uninterpretable.

**n.** 4 tasks × 3 arms × 2 models × 3 reps = **72 runs**. Two-stage gate: **Stage A** = Haiku block only (36 runs, cheap), which also exercises the rig; **Stage B** = Opus block, started only after a spend check.

**Baseline.** BARE per model.

**Decision rule.** A1.3 rules 1–9 verbatim, applied per model and pooled over the 4 tasks (M1 out of 12 per cell), with these frozen changes:
- one "point" in rules 3–7 = **2 passes of 12** (scaled from 1 of 3);
- scoring is hidden-tests ∧ pristine only; an LLM verdict never enters M1;
- rule 8 (cost qualifier) is mandatory in every row;
- S03 readout (folded): Haiku-EXT vs Opus-BARE and Opus-EXT on M1 and M2, reported descriptively, no separate rule;
- S02 readout (folded): within EXT, rework rounds with forwarded diagnosis that turned a gate-fail into a hidden pass, counted.

**Cost, grounded in P1 and P2's projections.**
- Haiku, measured: ≈ 1.06M tokens and ≈ $0.035 per P1 run (≈ 2 attempts with judge). BARE ≈ 0.4–0.8M; EXT ≈ 1–2M; DELIB ≈ 3–8M (A1.3 estimate, multi-role, unmeasured). Haiku block: 12 runs per arm ⇒ ≈ 5–10M + 12–24M + 36–96M = **≈ 55–130M**.
- Opus: token volume similar or higher at default effort; price ≈ 5× Haiku per token class (exp-107's $7.83 vs $1.57 per run, attested by retort). **≈ 70–200M tokens.**
- Agent-side total ≈ 125–330M. **Orchestration:** P1 ran 3.5× agent spend, almost all rig debugging. With the rig reused and a new repo's build system, assume 1.0–1.5×: **≈ 125–500M more.** **Total ≈ 350–700M tokens** (midpoint above the whole wfh-012 repro line of 300M). That is the honest number. Stage A alone is ≈ 120–300M including orchestration.
- Disk: per-task freeze builds; at Python/TS scale, single-digit GB per task rather than P1's 7–11 GB.
- **Proposed stop lines:** stop-and-ask after Stage A; hard stop at 700M.

**Pin / containment.** No ruvnet code. Pin the task repo by commit SHA and the protocol copy by its base SHA plus the frozen DELIB diff; pin `claude --version`, model IDs and effort; P1's A6 caps, A8 temp HOME and hook-free profile, A9 needles; **plus T-1's write confinement** (the P1 rig did not confine writes; see T-1). Hidden tests never mounted in the agent tree; checks in nested rootless Podman `--network none` (isolation believed, #424 still `grade:missing`; state it).

**Targets.** #19 (method), #242 (if inverse scaling holds, structure is load-bearing for weak/local models), evidence feed for #245/#244. Ceiling `grade:partial` through the validator.

**Step-function check (directional, active).** The run's real level-up is not "is our protocol worth it" but **"which protocol components carry executable signal and which are ceremony"**, a per-component cost/quality map. Worth it only if M-2 Stage A shows any separation; if Stage A is all-null, decline Stage B rather than spend Opus money on a null.

---

### M-3 · Disclosure and router-contract rules — ADOPT (no build)

**What:** (i) S20: every REPORT result line carries harness, model IDs, effort, CLI version, n, and a nondeterminism note (T=0 is not deterministic), the P1 envelope summary in prose. (ii) S05: C3 #244's contract text gains four requirements: minimum n per (task-class, model) before a route is trusted; a missing result is an explicit zero; realised cost is reconciled against predicted; wall-clock is in the objective.
**Exists?** (i) mostly, in PREREG §0.2; (ii) partly, in #84. **Gap vs need:** neither is enforced at REPORT time, and (ii) has no implementation to bind.
**Trial (minimal):** the validator checks the next two REPORTs against (i) as a clause list. Decision rule: adopted if both pass with ≤ 1 missing field each; otherwise the rule is reworded. Cost ≈ 1–3M. No pin needed. (ii) is a curator correction to #244 proposed to the owner, not a trial.

---

## 4. T-track candidates

### T-1 · Write-confinement for agent runs — ADOPT an existing sandbox, verify by battery

**Origin (mandatory input f).** DISK.md: the p1-b-P-r5 agent wrote five files (incl. a 147 MB binary) **outside its working tree**, into the repro root. HOME isolation and the A8 snapshot held, but the Bash deny rules did not confine writes, because they are string matches (A8.3 says so). Earlier, A8's run-15 incident showed the same class of failure against the real `~/.unimatrix`. **A rule written down and not enforced is a present, believed, inert control (#196), in our own rig.**

**Does it exist?** Yes, likely in two forms; verify, do not build: (a) Claude Code's native Bash sandboxing (filesystem write restriction to the working directory, network allowlist), which is in the CLI we already run (confirm its availability and semantics in 2.1.358 from official docs before relying on it); (b) running the agent session itself inside the same nested rootless Podman we already use for checks, with only the tree mounted read-write. (a) is ADOPT; (b) is ASSEMBLE from wfh-016. **Gap vs need:** neither has been shown, by us, to stop a write via an indirect path (a built binary writing to a hard-coded path, a subprocess, `cd ..`).

**What we run.** A fixed escape battery under each candidate confinement: 10 scripted, non-model probes (direct write outside the tree, `../` write, write by a compiled helper, symlink escape, `/tmp` write, `$HOME` write, socket creation, network call, `git` config write, write via a backgrounded process), then 3 Haiku agent runs replaying P1's p1-b task brief (the one that escaped).
**Baseline.** The P1 configuration (A8 profile, no confinement): expected to leak on several probes.
**Decision rule.** Adopt a confinement for all future trial rigs if it blocks **10/10** probes and leaves 3/3 agent runs with no writes outside the tree (by before/after `find -newer` over `/tmp`, `$HOME`, and the repo root) while the task still builds and its gates still run. If it blocks < 10/10, it is not a control; record which probe passes and do not claim confinement.
**Cost.** Probes: no model tokens. 3 Haiku runs ≈ 3M (P1: ≈ 1.06M per run). Orchestration ≈ 2–4× for a new battery: **≈ 5–15M total.** Disk: one check image (≈ 2–3 GB), logged and removed.
**Pin / containment.** Pin CLI version and sandbox settings file hash; the battery script is frozen before the first probe. This is also the wfh-016 escape battery's missing piece (#424 `grade:missing`): the result is a candidate input to #424 through the validator, not a grade.

### T-2 · Containment standard for any future third-party agent tooling — ADOPT as policy

**Origin.** S18/S19 and the four stability profiles. **There is no ruvnet component worth trialling now**, so this is not a trial of a tool; it is the standing answer to the owner's "it moved too fast and broke" history, so that any future T candidate (from ruvnet or anyone) is admissible only under it.
**The standard (each line grounded in a profile):**
1. **Pin by content, not by name.** Commit SHA plus vendored source for git sources; **tarball shasum per consumer** for npm (agentic-flow: one ruflo commit → six versions; marketplace 3.4.0 vs README 3.1.0; no `gitHead` anywhere in metaharness or ruvector npm).
2. **Audit at the version that resolves**, never the one the README names (A1).
3. **Treat "CI green" as unknown until the suite's tolerance is read** (ruflo: 179 known-failing files tolerated, 130 excluded; ruvector: `fmt`/`clippy` continue-on-error; metaharness badge stale by ~1,800 tests).
4. **ADR ≠ code in both directions**: a claimed mechanism counts only with a file:line at the pin (A3).
5. **Every default is a declared input**: list unpriced/missing/fallback defaults before use (S04 unpriced = 0; agentic-flow hash-embedding fallback with only `console.error`).
6. **Execution only in a sandbox with no credentials and no egress** until an egress allowlist and credential broker exist (§S.3; still not built).
7. **Re-check cadence:** on any bump, re-audit only the diff since the pin (owner decision 5 enables this via pinned claim nodes).
**Trial.** None. The check is that the curator's distilled claim nodes carry pins as in round-2 §6 flag 8. Cost ≈ 0.

---

## 5. Finding: D5 drift (mandatory input e)

The live `context_get` tool schema, as loaded in this session, states: *"By default a deprecated id is resolved to its current (active terminal) version … Pass follow_supersessions=false to return the entry exactly as stored"* (vnc-042, default-on). `.claude/rules/unimatrix-access.md` D5 says `context_get(stale_id)` returns the deprecated node. **The rule file is stale relative to the schema.** Not behaviourally tested here (no known deprecated id was exercised).
- **Risk:** any agent following D5 for audit/look-back silently receives the *current* version and may treat it as the historical one. That is the opposite failure from the one D5 was written to prevent.
- **Recommendation (method edit, owner's call):** correct D5's table row to "`context_get(id, follow_supersessions:false)` for a specific deprecated version"; one-call behavioural check by the curator on a known deprecated id before the edit. Cost ≈ negligible. Not a trial candidate.

## 6. Findings only: S22 / S12 against Unimatrix (mandatory input d)

Relayed from round-2 §3, with my priority call. **No Issues opened; owner decision.**

| Idea | Unimatrix | Candidate enhancement | Priority |
|---|---|---|---|
| Support receipts (agent cites IDs used) | partial | Stop-hook or output convention recording IDs used | **high**: it is the per-item attribution §7 needs |
| No-KB arm switch | partial | Loggable switch: hooks off, `context_*` denied | **high**: precondition for #19's test |
| `context_briefing.max_tokens` | partial (self-declared inert) | Enforce it; order injection by `grade:` | med: an inert control in our own stack |
| Inject as "references, not rules" | gap/unverified | Frame wrapper on injected entries | med |
| Skip injection for reviewers/validators | gap (policy) | Per-agent-type opt-out | med: bears on validator independence |
| Taint tier | partial | `taint:untrusted-source` tag | low |
| Embedder provenance per entry | partial/unknown | Record embedder id/version | low (high only if §7 runs) |
| Lift-driven eviction | partial | Surface negative-lift entries to curator; never auto-evict | low |
| Retrieval receipts | gap | Hash over (query, result IDs+content hashes, index state) | low |
| Signed receipts as a D6 fix | gap; **does not close D6** | D6 needs caller attestation bound to the enrolled MCP connection | relay: D6 remains open |
| BM25 hybrid | unknown | baseline arm only if §7 runs | low |
| Cross-layer witness chain | gap | — | park |

Has-it (no action): local semantic recall, gated writes, prompt-time injection, immutable correction chains, typed graph, single-writer shared memory.

## 7. Step-function: S11 plane (b), Unimatrix vs no-KB — DEFER-AND-RECORD

Nothing anywhere shows Unimatrix beating a no-KB arm, and #19's premise rests on it. **Buys:** a step-function answer to whether the garage's compounding asset compounds. **Cost:** it needs the two §6 "high" enhancements first (no-KB switch, support receipts), tasks where the KB has relevant entries (unlike M-2's foreign repo), and the A7 protocol (paired lift, embedder fixed, plain-retrieval baseline). That is a separate directional scope, not an arm of M-2. **Recommendation: defer-and-record**, re-enter when the no-KB switch exists. Do not bolt it onto M-2: a foreign repo has no KB content, so the arm would measure nothing.

## 8. Theme-revision proposals (relayed verbatim, with assessment)

- **E1 §4, verbatim:** "S01 is framed on the wrong axis. 'Structure vs no structure' is contradicted by a solid literature; 'structure that injects external executable signal vs structure that adds model-only deliberation' is consistent with every result gathered here … the structure-ablation trial should split our protocol's components by this axis (gates and tests vs advisory review layers), not compare 'full protocol vs thin harness' as a whole, or a null result will be uninterpretable."
  **Assessment:** agree; already absorbed into A1.3 by owner ruling, and M-2 inherits it. It is a candidate revision to `theme:workflow-harness`'s lens ("does the structure carry executable signal?") for the owner to accept or not; I have routed nothing on the assumption it is accepted beyond what A1.3 already ruled.

## 9. Funnel telemetry

Shortlist 22 → candidates 5 (ADOPT 3: M-3, T-1, T-2 · ASSEMBLE 1: M-1 · REBUILD-FROM-IDEA 1: M-2 · BUILD 0). Folded 4, parked 9, cut 1, findings-only 2, deferred 1. **ruvnet code adopted: 0.** Two of the five candidates originate in our own repro, not in any ruvnet claim.

**Recommended order:** T-1 and M-1 first (cheap; T-1 is a precondition of any further agent rig; M-1 sets EXT's stop rule), then M-2 Stage A, then an owner decision on Stage B. M-3 and T-2 cost nothing and can land with the REPORT.
