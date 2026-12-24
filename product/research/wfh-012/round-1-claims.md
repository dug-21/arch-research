# wfh-012 · Round 1 · Triage: the claims worth looking at

**agent_id:** goal-owner · **Date:** 2026-12-24 · **Status:** advisory. This goes to the owner gate. No graph writes, no grades.
**Inputs:** SCOPE.md; harvests H1 (ruflo), H2 (metaharness), H3 (ruvector); wfh-009 W1–W4 (through H2 dedup). Goals read: #19 (primary), #242. Candidate targets: #245 C2 (partial), #244 C3 (missing), #66 reflexive loop (claimed, blocked).
**Test applied (SCOPE):** each claim was asked two questions only. (1) Does it bear on our goals, as T (tool) or M (method)? (2) If it were true, would it change what we do? A claim had to pass both to be kept.

**Pins**
- ruflo `497369c` (claude-flow 3.88.1)
- agentic-flow `5b23c74`. This is HEAD. ruflo pins `3.1.0`, and that tag was not read.
- metaharness `206c837` (0.4.28; prior pin `6f8c602`)
- ruvector `36563ff`
- retort: Cockcroft's `metaharness-blog.md` as updated 2026-12-23. It is a blog with no commit pin, so its source pin is the publication date.

**ID prefixes**
- H1-R / H1-A: ruflo and agentic-flow
- H2-L: lead-case provenance
- H2-RT: retort (renamed from the harvest's `R` so it does not clash with H1)
- H2-M / H2-T: metaharness
- H3-nn: ruvector

---

## (a) Full ledger

**Keep** means the claim is in the shortlist through the cluster named (S-id). **Cut** means the reason is given.

### H1: ruflo / agentic-flow
| id | verdict | reason |
|---|---|---|
| H1-R01 | cut | This is a framing claim. #89 already holds it, and a slogan changes nothing. |
| H1-R02 | cut | Agent count is marketing, and the figures contradict each other (60 vs 100). It has no bearing on our work. |
| H1-R03 | keep → S14 | Swarm and consensus topologies are the counter-claim to single-writer. Testing them as the opposing arm is the useful part. |
| H1-R04 | cut | The "89%" figure has no source and no testable definition. Treat it as unverifiable as stated. |
| H1-R05 | keep → S03 | The 3-tier routing saving of 75% is a figure claim on #89's mechanism. |
| H1-R06 | cut | "250% subscription extension" restates R05 in marketing terms. |
| H1-R07 | keep → S06 | A cost-adjusted Thompson bandit is a concrete C3 (#244) routing mechanism. |
| H1-R08 | keep → S06 | Per-task priors are the refinement of R07. |
| H1-R09 | keep → S03 | ADR-149 shows a cheap model matching Haiku (N=45). It is cheap-tier evidence. |
| H1-R10 | keep → S21 | Skipping the LLM for trivial edits bears on #242 (local, cheap). |
| H1-R11 | cut | The "stacks multiplicatively" token stack rests on multipliers their own audit discredits (R13). Nothing in it can be acted on alone. |
| H1-R12 | keep → S11 | Self-learning loop claim. |
| H1-R13 | keep → S18 | Their self-audit is the anchor evidence for the inert/undeclared cluster. |
| H1-R14 | cut | HNSW speed is irrelevant to our bottleneck. The honest figure (1.9×) is a fact for the stability profile, not a claim to pursue. |
| H1-R15 | keep → S18 | The docs contradict the repo's own audit. That is a constraint-4 datum. |
| H1-R16 | keep → S18 | A remediation they claim but that was observed only statically. Its value is as a re-check target. |
| H1-R17 | cut | Quantization memory figures do not bear on T/M. |
| H1-R18 | cut | The parallel-speedup figures are generic and contradict each other. S14 covers the parallelism question better. |
| H1-R19 | cut | SPARC's stages duplicate our existing design and delivery protocol. Even if it worked, it would not change what we do. Re-enter if S01 shows structure helps. |
| H1-R20 | cut | We already do ADR-driven work. A count of 320 ADRs is not evidence. |
| H1-R21 | keep → S10 | A receipt-gated self-optimizing harness bears directly on #66, and its own "honest gaps" admit the fitness can be gamed. |
| H1-R22 | keep → S10 | RHO's self-preference result (59→78%) is a third-party claim. It is the warning case for #66. |
| H1-R23 | keep → S07 | Context delegation with SHA-256-verified quotes. Strong M candidate, and cheap. |
| H1-R24 | keep → S18 | Off-by-default modes. Reuses #200. Belongs to the inert-control cluster. |
| H1-R25 | cut | The security subtree is already ASSEMBLE-graded in #200, and there is nothing new at this pin. |
| H1-R26 | keep → S18 | A gate that used to fail open. Inert-control instance. |
| H1-R27 | keep → S18 | An `eject` that reported success while writing nothing. Inert-control instance. |
| H1-R28 | cut | Federation trust score and PII detection. Not our problem space. |
| H1-R29 | cut | The Mission Control UI has no T/M bearing. |
| H1-R30 | cut | Cold-start benchmarks against LangGraph and others. Startup latency is not our bottleneck, and the gist was not read. |
| H1-R31 | cut | npx cold start. Irrelevant. |
| H1-R32 | cut | Vitest vs Jest. Irrelevant. |
| H1-R33 | cut | The metaharness dependency is known (#316, #317, #319). Kept only as a stability-profile fact in S19. |
| H1-R34 | keep → S19 | 17 minor versions without a changelog entry. Feeds the "moved too fast" containment question. |
| H1-A01 | keep → S03 | A 60% router saving. Same mechanism as R05, different figure. Merged. |
| H1-A02 | keep → S11 | ReasoningBank's "+10% per 10 iterations". Merged into memory/learning. |
| H1-A03 | keep → S21 | Booster "352×". Merged with R10. |
| H1-A04 | keep → S18 | Already contradicted by R13. Inert/fabricated cluster. |
| H1-A05 | cut | LoRA +55% and GNN +12.4% have no design and no bearing. Re-enter only if someone else reproduces them. |
| H1-A06 | cut | A test-count badge. Folded into the S19 stability profile as a datum, not a claim. |

### H2: metaharness and retort
| id | verdict | reason |
|---|---|---|
| H2-L1 | keep → S01 | First-hand source for the lead case: a harness did not beat a strong direct call. |
| H2-L2 | keep → S01 | First-hand source that a harness can choose the model (Haiku ≈ Opus at ~10× lower cost), and it carries its own self-correction. |
| H2-L3 | keep → S08 | A read-only strong advisor added zero marginal resolves at 5.4× cost. |
| H2-L4 | keep → S03 | The rule is per-language routing, not "use the cheapest". Small-N. |
| H2-L5 | keep → S04 | The router has not been integrated into SWE-bench. It bounds what S04 can claim. |
| H2-RT1 | keep → S04 | Routed stack passed 26/26 at about 1/6–1/9 of the cost. The only independent multi-task coding data. |
| H2-RT2 | keep → S04 | $0.08 using local models, paid for in wall-clock time. Bears on #242. |
| H2-RT3 | keep → S05 | On the hard benchmark, routing did not pay. The counter-case. |
| H2-RT4 | keep → S05 | A cost-minimiser trusts 1-run results. A design requirement for #244. |
| H2-RT5 | keep → S05 | The realised bill exceeds the predicted one. A calibration requirement. |
| H2-RT6 | keep → S05 | "A missing result is an explicit zero." A contract rule for #244. |
| H2-RT7 | keep → S02 | Escalation that carries feedback forward cut cost ~22×. The strongest M candidate. |
| H2-RT8 | keep → S02 | All-Haiku with repair: $2.74 vs $19.78. Confounded (three variables changed at once). |
| H2-RT9 | keep → S03 | Haiku matched Opus (34/35) at 1/5 cost. Ladder order is not capability order. |
| H2-RT10 | cut | The KB MCP did not change pass/fail. Already recorded in SCOPE as prior art. Re-enter if a KB tool is ever proposed for adoption. |
| H2-RT11 | keep → S04 | Local models fail at stage size. A #242 limit on S04. |
| H2-RT12 | keep → S01 | Second-hand lead case, traced to L1–L4. Merged. |
| H2-RT13 | keep → S06 | ruflo's router seeds are hand-coded, not measured. Directly undercuts R07's "self-corrects". |
| H2-M1 | cut | Slogan. #316 holds it. |
| H2-M2 | keep → S17 | An autonomous nightly improvement cycle. An existence case for #66. |
| H2-M3 | keep → S17 | The cycle's ledger reports its own integrity failures. Shows how a reflexive loop fails. |
| H2-M4 | keep → S13 | Reviewer context isolation, declared but not enforced. Bears on validator independence. |
| H2-M5 | keep → S10 | Multi-generation improvement with matched controls. #66 method. |
| H2-M6 | cut | Bounded contrastive development. wfh-009 W4 C-4 covers it. Abstract, and would not change our next step. |
| H2-M7 | cut | A hash-chained SIM journal. Unimatrix already covers that role, and it is an opt-in prototype. |
| H2-M8 | keep → S09 | An e-process gate that was built and never called. Both an inert instance and the remedy for S09. |
| H2-M9 | keep → S20 | Release claims gated on signed evidence. Disclosure discipline. |
| H2-M10 | cut | Horizon item, already in wfh-009 W2. |
| H2-M11 | keep → S20 | Declared non-claim (ARC). Example of the discipline. |
| H2-M12 | cut | A `(1+λ)` local optimum. Honest, but irrelevant to us. |
| H2-M13 | cut | argmax-utility control plane. Partial reuse of #319, nothing new to act on. |
| H2-M14 | cut | Our own reading, already held in #316 and #319. |
| H2-M15 | cut (flag) | wfh-009 concept registers. Not re-triaged here, but **they are still undistilled**. See caveat C5. |
| H2-T1 | keep → S04 | `@metaharness/router`: kNN picks the cheapest model expected to clear a quality bar. `src` unchanged since the prior pin. C3 candidate. |
| H2-T2 | keep → S04 | Beat the best fixed model on DRACO. Merged. |
| H2-T3 | cut | ADR-043's kernel ridge regression vs the shipped kNN. A doc/code drift check that belongs in the round-2 S04 mechanism audit, not a separate claim. |
| H2-T4 | keep → S02 | The escalation ladder (PR #588). **Unmerged.** It is the code behind RT7. |
| H2-T5 | cut | "Mint a harness from any repo in 60 s." No goal bearing, and #316 already found the unsigned-witness problem. |
| H2-T6 | keep → S19 | A static test badge that does not link to CI. Stability datum. |
| H2-T7 | cut | Multi-host drop-in. wfh-009 W3 covers it, and it would not change what we do. |
| H2-T8 | cut | Witness provenance. #316 covers it, including the mutation defect. |
| H2-T9 | keep → S19 | Darwin now has OS-level network isolation, while `projects/sandbox.ts` still fails open. Containment input. |
| H2-T10 | keep → S18 | The sandbox never called its gate. Inert instance, self-found. |
| H2-T11 | cut | AST allowlist hardening. A fact for the S19 profile only. |
| H2-T12 | keep → S19 | Exact-pinning of the package's own dependencies (0.4.23). Answers "broke between releases". |
| H2-T13 | keep → S19 | A release published from an unmerged branch. Stability datum. |
| H2-T14 | cut | SIM handoff to ruflo. Integration plumbing we will not install. |
| H2-T15 | cut | The rvf backend only started working in 0.1.5. #316 covers it. A datum for S19. |
| H2-T16 | keep → S18 | Adapter injection/RCE and 9 of 10 adapters silently dropping `autonomous`. Undeclared behaviour. |
| H2-T17 | keep → S18 | Scorers credited manifests rather than tests. Undeclared behaviour, and the same failure our firewall guards against. |
| H2-T18 | keep → S18 | `sandbox.ts` still fails open at HEAD. Reuses #316. |

### H3: ruvector
| id | verdict | reason |
|---|---|---|
| H3-01 | keep → S16 | Order harness work by measured reliability impact. A sequencing rule for our protocols. |
| H3-02 | keep → S01 | "Harness value scales inversely with model strength." This is the sharpest modifier of the lead case, and it matters directly for #242. |
| H3-03 | keep → S01 | The effect sizes come from single-source preprints (self-flagged). Bounds S01. |
| H3-04 | keep → S16 | Consecutive loop/stuck detection. Cheap to adopt. |
| H3-05 | keep → S16 | Hold the tool surface to 8–15 tools, beyond which routing accuracy drops 16–23 points. Bears on our agent tool sets. |
| H3-06 | keep → S08 | Rejects ungrounded self-reflection loops. Merged with the advisor null result. |
| H3-07 | keep → S15 | Observation masking beats summarization. |
| H3-08 | keep → S14 | One writer, and 80% of the multi-agent gain is explained by token usage. |
| H3-09 | keep → S03 | A cheap model for the edit sub-role. Merged. |
| H3-10 | keep → S11 | Memory ships OFF, with a permanent memory-off control arm. |
| H3-11 | keep → S11 | Memory gains are about the size of the confounds. Challenges #19's compounding premise. |
| H3-12 | keep → S09 | Greedy acceptance commits 30–42% false promotions. |
| H3-13 | keep → S12 | Memory trust tiers set by the kind of verifier. |
| H3-14 | keep → S20 | No claim without harness disclosure. Nondeterministic even at T=0. |
| H3-15 | keep → S10 | Shift from accumulating memory to evolving policy (GEPA), using flywheel's holdout and frozen suite. |
| H3-16 | cut | `noopRate` as a score axis. A sound idea, but small. Fold it into the S10 trial design if one is drawn up. |
| H3-17 | keep → S10 | Darwin+SONA "out-tunes hand-tuning" (measured). |
| H3-18 | keep → S10 | A 3-layer reward-hacking defence. Reuses #239. |
| H3-19 | keep → S05 | The per-class router gain reverses when data is scarce. Reuses #84. |
| H3-20 | cut | Darwin against ANN leaderboards. Off-domain. |
| H3-21 | cut | A pattern-mill of Proposed items, several with no code. Re-enter if any reaches Accepted with data. |
| H3-22 | keep → S06 | The Tiny Dancer learned router. Merged with the router-mechanism cluster. |
| H3-23 | keep → S18 | Training had no real gradient, and save/load were TODO stubs. Undeclared stub. |
| H3-24 | keep → S21 | 3-tier routing with a WASM booster. Merged with R10. |
| H3-25 | cut | Env profiles built from decompiled Claude Code. Depends on undocumented internals, which is the exact fragility the owner distrusts. |
| H3-26 | keep → S22 | ruvector as a local memory substrate. |
| H3-27 | keep → S22 | `hooks remember/recall` with support reporting. Overlaps Unimatrix. |
| H3-28 | cut | Frozen baseline before keeping a change. #239 already holds this. |
| H3-29 | cut | A hybrid search negative result. Interesting, but no bearing. |
| H3-30 | keep → S22 | Retrieval receipts and witness chains. Bears on the D6 attestation gap. |
| H3-31 | cut | A compaction policy trait. No goal bearing. |
| H3-32 | cut | An ONNX ticket classifier. Irrelevant. |
| H3-33 | keep → S18 | A store that silently overrode the requested dimension. Undeclared behaviour, now declared. |
| H3-34 | cut | ruvector is developed under ruflo's template. A datum for S19, not a claim. |
| H3-35 | keep → S19 | ADR number collisions. Curation and stability signal. |
| H3-36 | keep → S19 | Git tag and npm version diverge. Stability datum. |

**Ledger counts:** 127 rows. 83 keep, 44 cut. Kept rows merge into 22 shortlist clusters.

---

## (b) Shortlist: 22 merged claims

| S | T/M | Claim (one line) | Project @ pin (source ids) | Why interesting / what it would change | Prior art |
|---|---|---|---|---|---|
| S01 | M | Structure around a strong model does not buy quality. Harness value scales *inversely* with model strength. | metaharness `206c837` ADR-040 (H2-L1, L2, RT12); ruvector `36563ff` ADR-273 (H3-02, 03) | The lead case. If true, our heavy delivery protocol is mostly cost for frontier models, but load-bearing for local and weak models (#242). This decides the structure-ablation trial arms in round 3. | none; retort exp-107 |
| S02 | M | Escalation that carries diagnoses and the best failed attempt forward cuts repair cost about 20×. Escalation without feedback repeats the same failure. | retort exp-109/110/114 (H2-RT7, RT8); metaharness PR #588, unmerged (H2-T4) | Would change our gate-reject and rework loops: every retry carries the prior verdict and the artifact. Cheap and independent of ruvnet code. | none |
| S03 | M | A cheap tier matches the strong tier at 1/5–1/150 of the cost on routine work. The rule is per-task routing, not "use the cheapest". | retort exp-107 (RT9); metaharness ADR-085 (L4); ruflo `497369c` ADR-149, USERGUIDE (R05, R09); agentic-flow `5b23c74` (A01); ruvector ADR-275 (H3-09) | Would move most of our specialist roles to Haiku by default. Directly evidence for C2 #245. | #89, #234, #245 |
| S04 | T | `@metaharness/router`: kNN picks the cheapest model predicted to clear a quality bar. Passed 26/26 at 1/6–1/9 of the cost. | metaharness `206c837` packages/router (T1, T2, L5); retort exp-99–104 (RT1, RT2, RT11) | The strongest code candidate for C3 #244, with dependency-free code that has not changed since the prior pin. ADOPT/REBUILD question for round 3. | #316 |
| S05 | M | Routers fail on thin evidence: they treat a 1-run result as certain, a missing result must count as an explicit zero, bills exceed predictions, and per-class gains reverse when data is scarce. Routing did not pay on the hard benchmark. | retort exp-99/101/105 (RT3–RT6); ruvector ADR-271 (H3-19) | These become the C3 #244 contract requirements: minimum n, missing = 0, time in the objective. Also the counter-case to S03/S04. | #84 |
| S06 | T | ruflo's tier selector is a cost-adjusted Thompson bandit with per-task priors that self-corrects after about 50 outcomes. The seed priors are hand-coded. | ruflo `497369c` USERGUIDE, ADR-142 (R07, R08); retort (RT13); ruvector ADR-256/252 (H3-22) | An alternative C3 mechanism to S04, online rather than kNN. If the seeds are unmeasured, "self-correcting" starts from a fiction. | #89, #84 |
| S07 | M | Delegate large reads to a cheap worker that returns quotes verified by SHA-256. 6/6 correct, −22.5% cost. | ruflo `497369c` CHANGELOG 3.70/3.71, ADR-521/522 (R23) | Could be rebuilt from the idea for our researcher and scout reads. The hash makes cheap-tier output checkable, which fits the firewall. | none |
| S08 | M | A read-only strong advisor over a cheap executor buys zero at 5.4× cost. Ungrounded self-reflection degrades correct answers. | metaharness ADR-226 (L3); ruvector ADR-273 (H3-06) | Challenges our advisory reviewer layers on quality grounds. Constraint 6 applies: integrity reviewers (validator, firewall) are scored on integrity, not on this. | wfh-009 W1 C-W1-7 |
| S09 | M | Greedy "keep the change if the score improved" commits 30–42% false promotions. Use anytime-valid sequential (e-process) gates. | ruvector ADR-276 (H3-12); metaharness ADR-279 (M8) | Would change how #66 accepts a workflow change: a sequential test instead of a single before/after comparison. | #239, #266; wfh-009 W2 K6 |
| S10 | M | Self-optimizing harness loops (receipt-gated, policy evolution / GEPA, Darwin) beat hand-tuning, but their fitness can be gamed, and RHO's gain rests on self-preference. | ruflo ADR-176/340 (R21, R22); metaharness ADR-318 (M5); ruvector ADR-271/278 (H3-15, 17, 18) | The design space for #66. It names both the mechanism (policy evolution with holdout and frozen suite) and the failure mode (self-graded fitness). | #239, #316 |
| S11 | M | Memory and self-learning gains are about the size of the confounds and local to one benchmark. Ship them off by default, with a permanent memory-off control arm. | ruvector ADR-276 (H3-10, 11); ruflo (R12); agentic-flow (A02) | This challenges #19's premise that the KB compounds. If true, Unimatrix's value has to be shown against a no-KB arm. That is a step-function question for the garage itself. | none |
| S12 | M | Memory trust tiers set by the verifier: programmatic, LLM-judge (quarantined), tainted. Memories are injected as "references, not rules". | ruvector ADR-276 (H3-13) | Maps almost one-to-one onto our grades. Injecting KB content as references rather than rules is a cheap change to how agents consume it. | firewall D7 |
| S13 | M | Reviewer context isolation: the review packet excludes the worker's reasoning, prior verdicts, and identity. Declared, not enforced. | metaharness ADR-317 (M4) | Would tighten what the validator is allowed to see. Their non-enforcement is the warning. | wfh-009 W1 C-W1-6 |
| S14 | M | One writer with auxiliary intelligence; parallel writers rejected. 80% of the multi-agent gain is token usage. This contradicts swarm/consensus claims. | ruvector ADR-275 (H3-08); ruflo README, ADR-330/334 (R03) | If true, it validates our single-writer design and makes "more tokens" the control arm for any multi-agent claim. | single-writer rule |
| S15 | M | Observation masking with dereferenceable IDs beats summarization as the default context strategy. | ruvector ADR-274 (H3-07) | Would change how long runs handle context. Cheap to try. | none |
| S16 | M | Reliability floor: rank harness work by measured reliability impact, add consecutive loop/stuck detection, cap the tool surface at 8–15. | ruvector ADR-273 (H3-01, 04, 05) | A concrete, cheap checklist for our agent definitions and harness. | none |
| S17 | M | A nightly autonomous self-repair cycle runs and logs its own integrity failures (gaps, a step silently failing since 08-15). | metaharness ADR-273, LEDGER (M2, M3) | The nearest existence case for #66, failure modes included. Worth studying before we design ours. | none |
| S18 | T | The ecosystem repeatedly ships inert or undeclared controls: fabricated multipliers, a fail-open gate, a no-op `eject`, stubbed training, the silent-null agentic-flow bridge, scorers crediting manifests, a fail-open sandbox. | ruflo (R13, 15, 16, 24, 26, 27; bundling §1); agentic-flow (A04); metaharness (T10, T16, T17, T18); ruvector (H3-23, H3-33) | The constraint-4 finding, and the containment premise for any T adoption: adopt only code we can audit and re-check at a pin. | #196, #254, #200, #316 |
| S19 | T | Stability profile signals: 17 untracked minors, release from an unmerged branch, exact-pinning added in 0.4.23, a static test badge, ADR collisions, tag/npm divergence, network isolation in one sandbox but not another. | ruflo (R34); metaharness (T6, T9, T12, T13); ruvector (H3-35, 36) | Turns "it moved too fast" into a pin/containment strategy for the T track. Required for any T outcome. | #317 |
| S20 | M | Disclosure discipline: no claim without harness disclosure, explicitly declared non-claims, release claims gated on signed evidence, SWE-bench Verified retired as a claim target. | ruvector ADR-277 (H3-14); metaharness ADR-276, README (M9, M11) | Cheap to ADOPT for our REPORTs: disclose the harness and model behind every result, including nondeterminism at T=0. | firewall D7, D14 |
| S21 | T | Skip the LLM for trivial edits (WASM/AST booster, <1 ms, $0). The figures vary: 352× vs "<1 ms". | ruflo (R10); agentic-flow (A03); ruvector ADR-139 (H3-24) | A tier zero for #242's local-first loop. The figures conflict and need the round-2 mechanism audit. | #245 |
| S22 | T | ruvector as a local memory substrate (`remember/recall`, support reporting) with retrieval receipts and witness chains. | ruvector `36563ff` README, ADR-304/340/312 (H3-26, 27, 30) | Compare with Unimatrix, do not adopt. Receipts might answer D6's attestation gap (self-asserted `agent_id`). | D6 caveat |

**By track:** M = 16 (S01–S03, S05, S07–S17, S20). T = 6 (S04, S06, S18, S19, S21, S22). S18 and S19 are containment inputs that cut across both tracks, not adoption candidates.

**Step-function flag (advisory):** S11 is the largest lever here. It asks whether Unimatrix itself beats a no-KB arm, which tests #19's core premise. That is above this run's stated objective. Recommendation: **defer and record.** Carry it as a third arm in the round-3 structure-ablation design rather than opening a scope now.

---

## (c) Spot-repro candidates (≤3, advisory, owner-gated, sandboxed)

All three can be rebuilt from the idea, so **no ruvnet package needs installing**. That fully satisfies constraint 2.

1. **S02, escalation that carries feedback.** Replay about 5 gate-rejected tasks from our own history on Haiku, once with the prior diagnosis and failed artifact carried forward and once without. Measure cost to pass and attempts. This is the cheapest test with the largest claimed effect, and it changes our rework loop directly.
2. **S03/S01 pilot, Haiku vs Opus on our own frozen tasks.** About 6–10 specialist tasks with hidden acceptance checks, on a bare harness vs our protocol. This is a down-payment on the round-3 ablation. Without it, S01 stays second-hand and comes from other domains.
3. **S07, cheap-worker reads with SHA-256-verified quotes.** Run a researcher-style read of 6–10 files, Haiku delegate vs direct, and check quote fidelity by hash. It is small, deterministic to check, and fits the firewall.

S04 (the router) was not chosen, because a fair test needs a measured corpus, and RT4/RT6 show thin data misleads it. That makes it a round-3 trial, not a spot-repro.

---

## (d) Coverage caveats (risks to the gate, not reasons to stop)

- **C1. agentic-flow was read at HEAD `5b23c74`, not the pinned `3.1.0`.** A01–A06 may not describe what ruflo actually ships. Re-pin before round 2. The affected shortlist rows are S03, S11, S18 and S21; none depends on agentic-flow alone.
- **C2. Each harvest is a sample.**
  - H1 left about 310 of 320 ADRs unread, including the methodology ADRs 074, 151, 172, 174, 323, 327, 328, 341, 344 and 345. It also skipped `docs/research`, `docs/benchmarks` and the benchmark gist.
  - H3 read about 20 of 374 ADRs, and only `.md` files.
  - H2 did not read PR #588's diff, the comment on issue #558, or retort's raw data.
  - No harvest read external posts or gists. The cold leg is therefore thin: almost every claim is first-party documentation.
- **C3. Lead-case domain mismatch.**
  - S01's sources are DRACO research prose, SWE-bench, and one codegen task.
  - Retort is the only independent multi-task coding evidence, and it is one run per cell.
  - None of it covers delivery-workflow tasks like ours.
- **C4. Load-bearing code is unmerged.** S02's mechanism lives in metaharness PR #588, which is not at the pin. Round 2 has to audit the branch head and pin it separately.
- **C5. wfh-009's W1–W4 concept registers (about 35 concepts) were reused but never re-triaged or distilled.** wfh-009 was closed into this run, so its concepts will be lost unless the end-of-run distillation explicitly covers them.
- **C6. All figures are claims from the documents.** The only non-ruvnet data is retort. Arxiv ids (RHO 2606.05922, PACE 2606.08106, and others) have not been checked to exist.
- **C7. The same author contradicts himself.** ruvector's rvAgent ADRs (273/276/277) are sceptical of structure and memory, while ruflo's and ruvector's READMEs sell both. Round 2 should treat the sceptical ADRs as the stronger evidence, but not as independent.

---

## Owner ruling at the Round-1 gate (2026-12-24, relayed by the theme coordinator)

**Shortlist APPROVED: all 22 claims.** Framing corrections, binding on Round 2:

1. **S11 (memory):** do not conflate the two planes. Our premise (#19, the KB compounds) is about Unimatrix entries, a curated store graded by evidence. In the owner's reading, ruvnet's "ship memory off by default" is about agent-harness memory, for example Claude Code's own or automatic session memory. Round 2 first establishes which plane each piece of S11 evidence is on (harness-native memory, or an external retrieval store injected into context), and grades S11 only against the plane its evidence covers. Any evidence about injection from a retrieval store (Unimatrix's plane) is reported separately and explicitly.
2. **S22 and every other ruvector memory/retrieval claim:** compare directly against Unimatrix's own capabilities (`context_*` surface, injection, graph, cycle review, provenance, agent_id/D6), with one column per idea: *Unimatrix has it / partial / gap, a candidate Unimatrix enhancement*. These are findings only. Opening Issues in dug-21/unimatrix is an owner decision.
3. **Spot-reproductions (at most 3, sandboxed, no ruvnet package in the main environment):** S02 (repair that carries the judge's diagnosis forward); S01/S03 (structure vs cheap model, from their own setup); and, **replacing S07**, a small S01 test on one of OUR delivery tasks: full protocol vs a thin harness with external gates, with the decision rule written before the run. These are our artifacts: at most `grade:partial`, never `proven`.
4. **Precondition:** re-pin agentic-flow to the version ruflo pins (3.1.0) before the Round-2 mechanism audits.
5. Record spend from opcost each round. Stop at the Round-2 owner gate.

**Round-1 spend (opcost, this machine, 2026-12-24 day total, an upper bound that includes the coordinator's session):** claude-opus-5-5 17,126,816 tokens (234 msgs); claude-haiku-5-5 111,266 (4 msgs). The specialists themselves reported about 356k tokens.
