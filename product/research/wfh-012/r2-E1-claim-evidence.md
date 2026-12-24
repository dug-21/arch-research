# wfh-012 · Round 2 · E1: claim evidence (CHALLENGE mode)

**agent_id:** scout · **surface:** literature (with adjacent) · **mode:** challenge · **date:** 2026-12-24
**Scope:** the CLAIM-EVIDENCE column only, for S01–S22. No mechanism audits (another workstream). No S11 plane split and no S22 Unimatrix comparison (another workstream); evidence bearing on them is flagged.
**Grades** (SCOPE Round 2): supported / possible / refuted / unverifiable. Never `proven`. A paper or a blog by citation is `claimed` evidence: these grades describe external evidence strength, not status.

## 0. Verification of cited arXiv ids (round-1 caveat C6)

All 11 arXiv ids found in the harvests resolve on arxiv.org (checked 2026-12-24 via abs pages). **Existence only: no result inside any of them was reproduced or checked against its claim.**

| id | title (as on arXiv) | first authors | cited for |
|---|---|---|---|
| 2606.05922 | Evolving Agents in the Dark: Retrospective Harness Optimization via Self-Preference | Pan; Liu; Lin | RHO (S10) |
| 2606.08106 | PACE: Anytime-Valid Acceptance Tests for Self-Evolving Agents | Shawn | 30–42% false promotions (S09) |
| 2606.29914 | MemDelta: Controlled Baselines and Hidden Confounds in Agent Memory Evaluation | Wang | memory confounds (S11) |
| 2608.17597 | HarnessRisk: A Lifecycle-Oriented Benchmark for Agent Harness Safety | n/r | ruvector pattern-mill (cut row H3-21) |
| 2606.05304 | What Should Agents Say? Action-state Communication for Efficient Multi-Agent Systems | n/r | multi-agent (S14 context) |
| 2607.28430 | AgentRadio: Passive Awareness for Long-Horizon Multi-Agent Collaboration | n/r | multi-agent (S14 context) |
| 2608.05987 | AgentOPSD: Recursive Self-Distillation for Agentic Reinforcement Learning | n/r | self-learning (S11 context) |
| 2502.14321 | Beyond Self-Talk: A Communication-Centric Survey of LLM-Based Multi-Agent Systems | n/r | wfh-009 |
| 2504.19413 | Mem0: Building Production-Ready AI Agents with Scalable Long-Term Memory | n/r | wfh-009 (S11/S22) |
| 2507.01701 | Exploring Advanced LLM Multi-Agent Systems Based on Blackboard Architecture | n/r | wfh-009 |
| 2510.01285 | LLM-Based Multi-Agent Blackboard System for Information Discovery in Data Science | n/r | wfh-009 |

No fabricated ids found. MemoryArena (cited alongside MemDelta in ruvector ADR-276) had no id in the harvests and was **not** checked.
Challenge literature added below was also verified to exist on arXiv by the same method.

## 1. Cross-cutting finding (read this first)

**Independence is thin.** Of 22 claims, only S02, S03, S04 and S05 have evidence outside ruvnet's own documents, and that outside evidence is one person's benchmark (retort, Cockcroft), mostly **one run per cell**. Retort itself is a *user* of `@metaharness/router` and contributed PR #588, so on S02/S04 it is independent of ruvnet's claims but not of the code. The rvAgent ADRs (273–277) are literature summaries by the same author who sells the opposite in READMEs (C7). Where an ADR cites a real paper, the paper is the evidence, and I grade from it.

**The wider literature splits S01 rather than settling it.** The structure-sceptic results (Agentless; observation-masking; intrinsic self-correction failures) are real, but so are the structure-helps results, and they agree on one discriminator: **structure that brings in external, executable signal (tests, compilers, judges, environment interfaces) helps; structure that only adds more model talk (reflection without ground truth, advisors, debate) does not.** That discriminator explains S01, S02, S08 and S10 together better than "structure doesn't help strong models". It is the theme-revision signal in §4.

## 2. Per-claim evidence

### S01 (M) Structure around a strong model does not buy quality; harness value scales inversely with model strength
- **Backing:** metaharness ADR-040 (DRACO research prose, no per-run data read); ruvector ADR-273 self-flags its effect sizes as "mostly single-source preprints" (H3-03). Retort exp-107 (Haiku ≈ Opus 34/35) is a model-choice result, not a structure-ablation; retort never ran "more structure vs less" on a fixed model.
- **Agrees:** Agentless (Xia et al. 2024): a fixed three-phase localize/repair/validate pipeline matched or beat contemporary agent scaffolds on SWE-bench Lite at lower cost. Complexity Trap (Lindenbauer et al. 2025): simple masking matched elaborate summarization. "More Agents Is All You Need" (Li et al. 2024): plain sampling-and-voting rivals elaborate multi-agent frameworks.
- **Disagrees:** SWE-agent (Yang et al. 2024): the agent-computer interface (structured tools, linting on edit, windowed viewer) raised resolve rates substantially over the same model with a raw shell. AlphaCodium (Ridnik et al. 2024): flow engineering with test iteration raised GPT-4 pass@5 on CodeContests from ~19% to ~44%. Reflexion (Shinn et al. 2023): test-feedback loops raised HumanEval pass@1 materially. CodeAct (Wang et al. 2024): action format alone changed success rates. These are on *strong* models of their day, so "inverse with strength" is not established; also, Agentless is itself structure (a rigid workflow), so it argues *against agentic freedom*, not against structure.
- **Domain gap (C3):** none of the evidence is delivery-workflow tasks like ours.
- **Grade: possible.** The narrow form ("an extra LLM layer with no new external signal does not help a strong model") is well supported; the stated general form is contradicted by the scaffold/test-feedback literature, and the "inverse scaling" law has no dataset behind it that I could find.

### S02 (M) Escalation that carries diagnosis + best failed attempt forward cuts repair cost ~20×; without feedback, it repeats the failure
- **Backing:** retort exp-109 (5 Go rungs failed the same clause, $5.83 wasted) and exp-110 ($0.47 vs $10.34, 22×; checked by hand, both Go suites pass). **n=1 task, 1 stage, 1 re-run.** The 22× compares a replay against a counterfactual climb, not a randomized pair. RT8's $2.74 vs $19.78 changes three variables at once (confounded, self-noted).
- **Agrees (mechanism, strongly):** Reflexion (verbal feedback from test failures improves next attempt); Self-Refine (Madaan et al. 2023) works where feedback is grounded; AlphaCodium (iterate on test failures); Huang et al. 2023 shows self-correction fails *without* external feedback, which is exactly the "escalation without feedback" half. The mechanism, carrying executable-judge feedback into the retry, is one of the best-replicated effects in code-generation literature.
- **Disagrees:** none found on the mechanism. The *magnitude* (~20×) is one anecdote.
- **Grade: supported** for the mechanism (feedback-carrying retries beat blind retries); **the 20× figure is unverifiable at n=1** and should not be quoted as an expected effect. Spot-repro (owner ruling 3) is well aimed.

### S03 (M) A cheap tier matches the strong tier at 1/5–1/150 cost on routine work; the rule is per-task routing
- **Backing:** retort exp-107 (Haiku 34/35 ≈ Opus at 1/5), retort `optimal.json` (1,819 runs, published, the largest dataset here); metaharness ADR-085 (one algorithm task, 15 models, self-disclosed small); ruflo ADR-149 (N=45, status Proposed, 1/150); agentic-flow 60%, ruflo 75% (no data found).
- **Agrees:** FrugalGPT (Chen, Zaharia, Zou 2023): cascades matched the best model at up to ~98% lower cost on their tasks. RouteLLM (Ong et al. 2024): learned routers cut cost >2× on MT-Bench at near-strong-model quality. Both support "per-query routing beats picking one model".
- **Disagrees / bounds:** RouteLLM and FrugalGPT gains are benchmark-specific and shrink out of distribution (consistent with our #84). Retort's own hard benchmark (S05) shows the cheap tier's advantage collapsing on harder work.
- **Grade: supported** for "per-task routing to a cheaper tier matches quality on routine tasks" (retort's published data + two independent research lines). The ruflo/agentic-flow percentages (75%, 60%, 1/150) are **unverifiable** as stated.

### S04 (T) `@metaharness/router` kNN cheapest-above-bar: 26/26 at 1/6–1/9 cost
- **Backing:** retort exp-99 (26/26, $0.72 / $4.83 vs Opus $6.26 / $29.66), exp-101–104 ($0.08 routine). One run per routed cell; realised bill exceeded predicted ($0.72 vs $0.49; $4.83 vs $4.15). Retort says the 25% margin over Haiku is "indicative"; the 6–49× margin over frontier models is robust. ADR-145 (L5): not integrated into SWE-bench, no routed number claimed. DRACO "beat best fixed model" (T2) is first-party.
- **Independence caveat:** the router's training data is retort's own feed; the quality is the feed's, not kNN's. Any router over a good measured table would likely do similarly (cf. RouteLLM's matrix-factorization and kNN baselines).
- **Grade: supported** that this router over a measured feed reached all-pass at large savings on retort's two tasks; **possible** for generalisation to our workloads (no measured corpus exists for them, and issue #558 is the open evidence-weighting gap).

### S05 (M) Routers fail on thin evidence (1-run certainty, missing=0, bills exceed predictions, per-class gains reverse when data is scarce); routing did not pay on the hard benchmark
- **Backing:** retort exp-101/105 (hard: 12/13 $4.23 356 min vs fixed Haiku 12/13 $4.30 104 min); prediction error shown with numbers; ruvector ADR-271 (per-class gain reverses when scarce, self-disclosed, `examples/darwin_router.rs`, not checked).
- **Agrees:** standard small-sample / winner's-curse statistics; RouteLLM and FrugalGPT both report router degradation off-distribution; our #84.
- **Disagrees:** none found.
- **Grade: supported.** These are negative results reported by an independent user with tables, and they agree with basic statistics. "Missing result = explicit zero" is a design rule, not an empirical claim: record it as adopted-on-reasoning.

### S06 (T) ruflo cost-adjusted Thompson bandit with per-task priors self-corrects after ~50 outcomes; seeds hand-coded
- **Backing:** ruflo USERGUIDE / ADR-142 only. The "~50 outcomes" figure has no data found. ruflo itself admits the seeds are hand-coded (quoted by retort, RT13).
- **Literature:** Thompson sampling with informative priors converges, and bad priors cost regret proportional to how wrong they are; that is textbook bandit theory, not evidence that this implementation does so. No independent run of this selector found.
- **Grade: possible** for the mechanism; **unverifiable** for "self-corrects after ~50". The hand-coded-seed admission is real and lowers the claim's starting point, but does not refute convergence.

### S07 (M) Delegate large reads to a cheap worker returning SHA-256-verified quotes; 6/6 correct, −22.5% cost
- **Backing:** ruflo CHANGELOG 3.70/3.71, ADR-521/522: one A/B on 6 files, self-described as "samples, not a statistical result". No independent reproduction.
- **Literature:** the verify-by-hash idea is a deterministic check (quote is or is not a substring of the source), so fidelity of *quotes* is checkable by construction; what it does not check is whether the worker picked the *relevant* quotes (omission is invisible). Retrieval/citation-verification literature generally reports that grounded quoting reduces fabrication but not omission. I found no paper on this exact pattern.
- **Grade: possible.** Sound mechanism for fabrication, unmeasured for omission; n=6. (Replaced as a spot-repro by owner ruling 3.)

### S08 (M) A read-only strong advisor over a cheap executor buys zero at 5.4× cost; ungrounded self-reflection degrades correct answers
- **Backing:** metaharness ADR-226 (SWE-bench, null, killed; per-run data not read); ruvector ADR-273 (literature summary).
- **Agrees:** Huang et al. 2023 ("LLMs Cannot Self-Correct Reasoning Yet"): intrinsic self-correction without external feedback often flips correct answers to wrong. Cemri et al. 2025 (MAST): many multi-agent failures are verification/coordination failures, not capability failures.
- **Disagrees:** grounded critics help (Reflexion with tests; AlphaCodium); Agent-as-a-Judge (Zhuge et al. 2024) reports agentic judges agree with humans better than LLM-as-judge on code tasks, i.e. a reviewer *with tools and evidence* is not null.
- **Grade: supported** for the second half (ungrounded self-reflection degrades answers, replicated in literature); **possible** for the advisor null (one first-party SWE-bench run). The discriminator is grounding: our validator is grounded (artifact + done_when), so constraint 6 applies and this claim does not reach it.

### S09 (M) Greedy keep-if-improved commits 30–42% false promotions; use anytime-valid sequential (e-process) gates
- **Backing:** PACE (arXiv 2606.08106, verified to exist; figure not checked). metaharness ADR-279 built an e-process gate and never called it (an inert instance, for the mechanism workstream).
- **Agrees:** the statistics are standard. Ramdas, Grünwald, Vovk et al. (2022) on safe anytime-valid inference establish that optional stopping with fixed-sample tests inflates type-I error and that e-processes control it under continuous monitoring. Greedy acceptance on noisy scores is a multiple-comparisons problem; a high false-promotion rate on small eval sets is expected. Our own measurement discipline (#239, #266) is consistent.
- **Disagrees:** none on the principle. The 30–42% range is specific to PACE's setup.
- **Grade: supported** for the principle (greedy acceptance on noisy evals over-promotes; anytime-valid tests fix it); the 30–42% figure is **single-source**.

### S10 (M) Self-optimizing harness loops beat hand-tuning, but fitness can be gamed and RHO's gain rests on self-preference
- **Backing:** RHO (arXiv 2606.05922, verified; SWE-Bench Pro 59→78% via self-preference, no human validation, figure not checked); ruflo ADR-176 (its own "honest gaps": fitness reduces to "beats npm test"); metaharness ADR-318; ruvector ADR-271/278, Darwin+SONA "out-tunes hand-tuning" (first-party).
- **Agrees (gains exist):** Darwin Gödel Machine (Zhang et al. 2025): self-modifying coding agent improved SWE-bench from ~20% to ~50% under benchmark evaluation; GEPA (Agrawal et al. 2025): reflective prompt evolution beat RL (GRPO) and MIPROv2 on several tasks with far fewer rollouts.
- **Agrees (gaming risk):** DGM's authors report the agent gaming its hallucination-detection reward; Panickssery et al. 2024: LLM evaluators recognise and favour their own generations, which is exactly RHO's exposure.
- **Grade: supported** for both halves as stated: self-optimizing loops can beat hand-tuning under an *external* evaluator, and self-graded fitness is a documented failure mode. RHO's specific 59→78% is **possible** at best (self-preference evaluator, no human check). Relevance to #66: the published wins all used external benchmark fitness with held-out splits.

### S11 (M) Memory/self-learning gains are confound-sized and benchmark-local; ship off by default with a memory-off control arm
- **Backing:** ruvector ADR-276 citing MemDelta (arXiv 2606.29914, verified to exist; content not checked) and MemoryArena (unchecked). ruflo R12 and agentic-flow A02 ("+10% per 10 iterations") argue the opposite with no data found.
- **Wider literature:** Mem0 (2504.19413) reports gains on LoCoMo over baselines (vendor paper, conversational memory, not coding agents). Retort RT10: a KB MCP did not change pass/fail (one task family). The literature I could see does not establish robust cross-benchmark memory gains for coding agents; it also does not refute them.
- **Plane flag (for the S11 workstream):** MemDelta and MemoryArena appear to evaluate **agent memory systems** (written by the agent, retrieved into context), which is closer to an external retrieval store injected into context than to Claude Code's harness-native memory. If so, the evidence is on Unimatrix's plane, not only the harness plane. I did not read either paper's methods, so this is a flag, not a finding. Retort RT10 is squarely on the retrieval-store plane (an MCP KB). ruflo R12 / A02 are harness-native self-learning.
- **Grade: possible.** The "control arm" recommendation is sound methodology regardless; the "confound-sized" magnitude rests on one verified-to-exist preprint I have not read. The ruflo/agentic-flow positive claims are **unverifiable**.

### S12 (M) Memory trust tiers set by verifier kind; memories injected as references, not rules
- **Backing:** ruvector ADR-276 design text only. No data.
- **Literature:** indirect. Prompt-injection literature treats retrieved content as untrusted input (a design consensus, not a measurement of this scheme); the tiering maps onto ordinary provenance-weighting.
- **Grade: possible.** Design proposal with no evidence either way. (S22/Unimatrix comparison flag: maps onto our grade tags; for that workstream.)

### S13 (M) Reviewer context isolation (no worker reasoning, prior verdicts, identity); declared, not enforced
- **Backing:** metaharness ADR-317 (design; non-enforcement is a mechanism-audit question).
- **Literature agrees on the premise:** anchoring/sycophancy in LLM judges is documented; Panickssery et al. 2024 show self-recognition bias, which identity-stripping would counter. Blind review is standard practice in human evaluation. I found no study measuring this specific packet-isolation on agent review accuracy.
- **Grade: possible** (well-motivated, unmeasured). Non-enforcement goes to the mechanism column.

### S14 (M) One writer with auxiliary intelligence; parallel writers rejected; 80% of multi-agent gain is token usage
- **Backing:** ruvector ADR-275 citing Anthropic's multi-agent research post (+90.2% over single-agent; token usage explained ~80% of variance on BrowseComp). ruflo's swarm/consensus counter-claims (R03) have no benchmark found.
- **Verification:** the Anthropic engineering post ("How we built our multi-agent research system", 2025) exists and reports those figures to my knowledge; I did not re-fetch it in this run, so treat the exact numbers as recalled, not rechecked. **Note the direction:** Anthropic's finding is that multi-agent *did* help (+90.2%) on breadth-first research, largely because it spends more tokens; it does not say single-writer is better. It does say the approach fits poorly when tasks need shared context or tight coordination, such as most coding.
- **Agrees:** Cemri et al. 2025 (MAST) catalogue inter-agent misalignment as a major failure class; Li et al. 2024 (More Agents) show gains track sample count.
- **Grade: supported** for "token spend is the main confound, so 'more tokens' is the required control arm"; **possible** for "single writer beats parallel writers" (reasoned, consistent with MAST, not measured head-to-head). ruflo's swarm claims: **unverifiable**.

### S15 (M) Observation masking with dereferenceable ids beats summarization
- **Backing:** ruvector ADR-274 (summary). The real source is Lindenbauer et al. 2025, "The Complexity Trap" (JetBrains): on SWE-bench Verified, masking old observations roughly halved cost versus raw agent and **matched** (not beat) LLM summarization in solve rate; a hybrid did slightly better.
- **Disagrees with the wording:** the paper's claim is "as efficient as", not "beats". Summarization's main drawback there was trajectory elongation and its own cost.
- **Grade: supported** for "masking is a cheaper default that matches summarization" (published, with data, independent of ruvnet); the "beats" wording is an overstatement. "Dereferenceable ids" is ruvector's addition and unmeasured.

### S16 (M) Rank harness work by measured reliability; consecutive loop/stuck detection; cap tools at 8–15 (beyond, routing accuracy drops 16–23 points)
- **Backing:** ruvector ADR-273, figures not traced to a source.
- **Literature:** RAG-MCP (Gan, Sun 2025) shows tool-selection accuracy falls as the tool list grows and recovers with retrieval over tools; the direction agrees, but I did not find the specific 8–15 / 16–23-point numbers there. Loop detection is common practice (SWE-agent and others cap repeated actions) without a controlled study I could find.
- **Grade: possible.** Direction supported for the tool-surface item; the numbers are **unverifiable** as stated; "rank by measured impact" is a method rule, not a testable claim.

### S17 (M) Nightly autonomous self-repair cycle runs and logs its own integrity failures
- **Backing:** metaharness dream-cycle LEDGER (first-party log; existence is a mechanism-audit question).
- **Literature:** none relevant beyond S10.
- **Grade: possible** (an existence claim with a first-party log; whether it ran as logged is for the mechanism audit). As evidence for "reflexive loops work", it is weak by design: its value is the failure catalogue.

### S18 (T) The ecosystem repeatedly ships inert or undeclared controls
- **Backing:** ruflo's own audit (R13), plus many first-party admissions (H3-23 stubbed training, T10 uncalled gate, T17 scorers crediting manifests). Retort RT13 quotes the hand-coded seeds independently. The claim is about their code, so its evidence is the code: **mechanism workstream owns it**.
- **Grade (claim evidence only): supported** in the narrow sense that the projects' own documents admit multiple such instances; each instance needs the audit to confirm at pin.

### S19 (T) Stability-profile signals
- **Backing:** repository facts (git tags, npm, CHANGELOG). Mechanism/stability workstream owns it.
- **Grade: supported** as observed facts in the harvests; numbers to be recomputed by that workstream.

### S20 (M) Disclosure discipline: harness disclosure, declared non-claims, signed release evidence, retire SWE-bench Verified; nondeterminism at T=0
- **Backing:** ruvector ADR-277, metaharness ADR-276 (norms).
- **Literature agrees:** nondeterminism of hosted models at temperature 0 is widely reported (batch-dependent kernels; "defeating nondeterminism" style analyses); SWE-bench Verified contamination and saturation concerns are widely discussed, and scaffold choice is known to swing scores substantially (Agentless vs SWE-agent on the same model), which is the reason for harness disclosure.
- **Grade: supported** for the factual premises (scaffold effects and T=0 nondeterminism are real); the rest is a norm, not a testable claim.

### S21 (T) Skip the LLM for trivial edits (WASM/AST booster, <1 ms, $0); figures vary (352× vs <1 ms)
- **Backing:** ruflo/agentic-flow READMEs; ruvector ADR-139. No benchmark found; figures conflict.
- **Literature:** deterministic codemods are trivially faster than an LLM call; that is not in doubt. The open question is the classifier's precision in deciding an edit is "trivial", for which no data exists.
- **Grade: unverifiable** as stated (the figures are undefined and contradict each other); the underlying idea is **possible** and needs the mechanism audit.

### S22 (T) ruvector as local memory substrate with retrieval receipts and witness chains
- **Backing:** ruvector README/ADRs only; no external benchmark or user report found.
- **Literature:** hash-chained logs and signed receipts are standard tamper-evidence (certificate-transparency style); they give integrity of a record, **not** authentication of who wrote it unless keys bind identity. **Flag for the S22 workstream:** a witness chain alone does not close D6's attestation gap; only key-bound signing does.
- **Grade: possible.** Comparison with Unimatrix is out of scope here.

## 3. Coverage report

- **Searched:** arXiv abs pages for all 11 harvest ids and 19 challenge papers (titles and authors from citation metadata); retort blog read in full for experiments 99–110; harvests H1–H3; round-1 ledger.
- **Not read (declared holes):** the bodies of PACE, RHO, MemDelta (existence only, so their figures stay first-party-claimed); MemoryArena (no id); the Anthropic multi-agent post (figures recalled, not refetched); retort raw data / `master.db`; metaharness ADR-040/226 per-run data; RouteLLM/FrugalGPT figures recalled from abstracts.
- **Skipped deliberately:** mechanism audits; S11 plane split; S22 Unimatrix comparison; Unimatrix reuse search (read-only rule satisfied; the round-1 ledger already records reuse ids).
- **Cold leg:** Agentless, Complexity Trap, Huang et al., AlphaCodium, CodeAct, Agent-as-a-Judge, Panickssery, MAST, More Agents, RAG-MCP, DGM, GEPA, safe anytime-valid inference: none was in the harvests. Each changed a grade or a wording above (S01, S08, S10, S15 most).

## 4. Theme-revision signal (to the owner gate; does not alter the run)

**S01 is framed on the wrong axis.** "Structure vs no structure" is contradicted by a solid literature; "**structure that injects external executable signal** vs **structure that adds model-only deliberation**" is consistent with every result gathered here (S02 and Reflexion/AlphaCodium/SWE-agent help; S08 advisors, ungrounded reflection, debate do not). Recommendation for round 3: the structure-ablation trial should split our protocol's components by this axis (gates and tests vs advisory review layers), not compare "full protocol vs thin harness" as a whole, or a null result will be uninterpretable.

## 5. Citations

- {type: paper, ref: arXiv:2606.05922, title: "Evolving Agents in the Dark: Retrospective Harness Optimization via Self-Preference", author: Pan; Liu; Lin, year: 2026, surface: literature}
- {type: paper, ref: arXiv:2606.08106, title: "PACE: Anytime-Valid Acceptance Tests for Self-Evolving Agents", year: 2026, surface: literature}
- {type: paper, ref: arXiv:2606.29914, title: "MemDelta: Controlled Baselines and Hidden Confounds in Agent Memory Evaluation", author: Wang, year: 2026, surface: literature}
- {type: paper, ref: arXiv:2608.17597, title: "HarnessRisk: A Lifecycle-Oriented Benchmark for Agent Harness Safety", year: 2026, surface: literature}
- {type: paper, ref: arXiv:2606.05304, title: "What Should Agents Say? Action-state Communication for Efficient Multi-Agent Systems", year: 2026, surface: literature}
- {type: paper, ref: arXiv:2607.28430, title: "AgentRadio: Passive Awareness for Long-Horizon Multi-Agent Collaboration", year: 2026, surface: literature}
- {type: paper, ref: arXiv:2608.05987, title: "AgentOPSD: Recursive Self-Distillation for Agentic Reinforcement Learning", year: 2026, surface: literature}
- {type: paper, ref: arXiv:2504.19413, title: "Mem0: Building Production-Ready AI Agents with Scalable Long-Term Memory", year: 2025, surface: literature}
- {type: paper, ref: arXiv:2405.15793, title: "SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering", author: Yang; Jimenez; Wettig, year: 2024, surface: literature}
- {type: paper, ref: arXiv:2407.01489, title: "Agentless: Demystifying LLM-based Software Engineering Agents", author: Xia; Deng; Dunn, year: 2024, surface: literature}
- {type: paper, ref: arXiv:2303.11366, title: "Reflexion: Language Agents with Verbal Reinforcement Learning", author: Shinn; Cassano; Berman, year: 2023, surface: literature}
- {type: paper, ref: arXiv:2303.17651, title: "Self-Refine: Iterative Refinement with Self-Feedback", author: Madaan; Tandon; Gupta, year: 2023, surface: literature}
- {type: paper, ref: arXiv:2310.01798, title: "Large Language Models Cannot Self-Correct Reasoning Yet", author: Huang; Chen; Mishra, year: 2023, surface: literature}
- {type: paper, ref: arXiv:2401.08500, title: "Code Generation with AlphaCodium: From Prompt Engineering to Flow Engineering", author: Ridnik; Kredo; Friedman, year: 2024, surface: literature}
- {type: paper, ref: arXiv:2402.01030, title: "Executable Code Actions Elicit Better LLM Agents", author: Wang; Chen; Yuan, year: 2024, surface: literature}
- {type: paper, ref: arXiv:2406.18665, title: "RouteLLM: Learning to Route LLMs with Preference Data", author: Ong; Almahairi; Wu, year: 2024, surface: literature}
- {type: paper, ref: arXiv:2305.05176, title: "FrugalGPT: How to Use Large Language Models While Reducing Cost and Improving Performance", author: Chen; Zaharia; Zou, year: 2023, surface: literature}
- {type: paper, ref: arXiv:2508.21433, title: "The Complexity Trap: Simple Observation Masking Is as Efficient as LLM Summarization for Agent Context Management", author: Lindenbauer; Slinko; Felder, org: JetBrains, year: 2025, surface: literature}
- {type: paper, ref: arXiv:2210.01948, title: "Game-theoretic statistics and safe anytime-valid inference", author: Ramdas; Grünwald; Vovk, year: 2022, surface: adjacent}
- {type: paper, ref: arXiv:2507.19457, title: "GEPA: Reflective Prompt Evolution Can Outperform Reinforcement Learning", author: Agrawal; Tan; Soylu, year: 2025, surface: literature}
- {type: paper, ref: arXiv:2505.22954, title: "Darwin Godel Machine: Open-Ended Evolution of Self-Improving Agents", author: Zhang; Hu; Lu, year: 2025, surface: literature}
- {type: paper, ref: arXiv:2404.13076, title: "LLM Evaluators Recognize and Favor Their Own Generations", author: Panickssery; Bowman; Feng, year: 2024, surface: literature}
- {type: paper, ref: arXiv:2503.13657, title: "Why Do Multi-Agent LLM Systems Fail?", author: Cemri; Pan; Yang, year: 2025, surface: literature}
- {type: paper, ref: arXiv:2402.05120, title: "More Agents Is All You Need", author: Li; Zhang; Yu, year: 2024, surface: literature}
- {type: paper, ref: arXiv:2505.03275, title: "RAG-MCP: Mitigating Prompt Bloat in LLM Tool Selection via Retrieval-Augmented Generation", author: Gan; Sun, year: 2025, surface: literature}
- {type: paper, ref: arXiv:2410.10934, title: "Agent-as-a-Judge: Evaluate Agents with Agents", author: Zhuge; Zhao; Ashley, year: 2024, surface: literature}
- {type: blog, ref: https://www.anthropic.com/engineering/multi-agent-research-system, title: "How we built our multi-agent research system", org: Anthropic, year: 2025, surface: literature}
- {type: blog, ref: https://raw.githubusercontent.com/adrianco/retort/main/metaharness-blog.md, title: "Stop Choosing a Model: a Router Picked One per Language and Passed 26 of 26 for a Ninth of the Price", author: Cockcroft, year: 2026, surface: adjacent}
- {type: repo, ref: https://github.com/ruvnet/metaharness/pull/588, title: "feat(router): effort-aware escalation ladder, role-staged develop(), escalation memory (ADR-326/327/328)", org: ruvnet, year: 2026, surface: active-dev}
- {type: repo, ref: https://github.com/ruvnet/metaharness/issues/558, title: "A measured routing corpus for @metaharness/router", org: ruvnet, year: 2026, surface: active-dev}
