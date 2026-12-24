# wfh-012 · Round 1 · Harvest H2 — ruvnet/metaharness

**Author:** `factory-researcher` · **Date:** 2026-12-24 · **Mode:** static only (git clone + read; nothing installed, built or run)
**Pin (HEAD):** `ruvnet/metaharness` @ `206c837c1470a5b3d46a430e4a99e6bb0a5510c3` (2026-12-22, "release(metaharness): 0.4.28 — eject writes the harness (#601)")
**Prior pin:** `6f8c60216f47eac391a076fe27fd804470a07e10` (2026-08-26; wfh-008/009). Unless a row says `@6f8c602`, a claim is read at HEAD.
**Scope:** harvest + dedup only. **No shortlist, no grades** (that is round 1 triage and round 2).

Key: **Surface** M = methodology, T = tooling · **Dedup** `REUSE #n` = already in Unimatrix; `REUSE wfh-009 Wx/Cy` = in wfh-009 findings, not yet distilled; `NEW` = not held anywhere I found; `NEW (Δ)` = appeared since 6f8c602. Evidence label on the claim itself: [SC] source claim only · [SCE] I saw the code/config at the pin · [3P] third party.

---

## 0. Diff vs 6f8c602 (what changed since wfh-008/009)

- **179 commits, 1,069 files, +96.7k / −6.2k lines** in ~4 months. Releases: metaharness 0.4.7 → **0.4.28** (21 versions); darwin → 0.16.1; flywheel → 0.1.15; kernel → 0.1.8; new packages `energy`, `artex-defense`, `autogenous`, `field-memory`, `arc-agi-3-bench`. [SCE]
- **Largest churn:** `packages/darwin-mode` (+245 files added, 63 modified), `create-agent-harness`, `energy`, `arc-agi-3-bench`, `artex-defense`, `flywheel`. [SCE]
- **ADRs:** 23 ADR files added/modified; new ADR-254, 272–279, 317–325. INDEX rows 234 → 245, but 255 ADR files on disk (≈10 not indexed). **Two different files both numbered ADR-273** (`darwin-llm-agent-sandbox`, `nightly-dream-machine`). [SCE]
- **Unchanged since pin:** `packages/projects/src/sandbox.ts` (the fail-open `unshare -rn` wrapper of #316) — **zero diff**; `packages/router/src` — **zero diff** (only README + package.json changed). [SCE]
- **~45 `dream(...)` commits**: an autonomous nightly routine fixing defects in its own repo (injection, gate bypasses, unwired seams). [SCE]
- **Contributors since pin:** effectively one human (rUv, 159 commits across 3 identities) + 13 `Claude` co-authored + 3 others with 1–5. [SCE]
- **Router escalation layer (ADR-326/327/328) is NOT at HEAD:** it lives in open PR **#588** (unmerged, verified with `gh`). Cockcroft's exp-109/110/114 used that PR branch. Issue **#558** (retort's routing corpus offer) open, 1 comment. [SCE]

## 1. M-track lead case — provenance traced

The SCOPE's lead claim (*"wrapping a strong model in more structure didn't buy quality, but routing each query to the right, cheapest model was a measurable win"*) is second-hand in the retort post. **First-hand sources at HEAD:**

| # | Claim (one line) | Source | Date | Surface | Dedup |
|---|---|---|---|---|---|
| L1 | "Can a harness beat the model? → **No**": no harness arm exceeded a strong direct call within variance, because grounding is bounded by resolvable URLs. | `docs/adrs/ADR-040` §Context, citing ADR-038 (DRACO) | 2026-06-15 | M | NEW |
| L2 | "Can a harness choose the right model? → Potentially yes" — Haiku ≈ Opus on DRACO at ~10× lower cost; the stronger "Haiku > Opus" claim **did not survive a second run** (self-corrected). | ADR-040 §Context + "honest corrections" | 2026-06-15 | M | NEW |
| L3 | A read-only strong advisor over a cheap executor buys **zero marginal resolves at 5.4× cost**; track killed. Only lever that moved the cheap tier: evolving the executor's own policy (GEPA). | ADR-226 (Accepted — NULL, KILLED) | n/d | M | REUSE wfh-009 W1 C-W1-7 note (economic premise only) |
| L4 | Code: 8 of 15 models score 100% on all six languages; reliability not monotone with price; "**the operational rule is per-language routing, not use-the-cheapest**". One task, one algorithm problem (self-disclosed). | ADR-085 (Accepted, measured) | n/d | M | NEW |
| L5 | Router integration into the SWE-bench solver: **proposed, not implemented**, "no routed number claimed until a real run exists". | ADR-145 | n/d | M | NEW |

**Domain caveat (for triage, not a grade):** L1/L2 are DRACO **deep-research prose**, L3 is SWE-bench, L4 is one small codegen task. The lead claim, as quoted, generalises across these. Our case is delivery/research workflow. Retort's data (§2) is the only coding-specific, multi-task, independent evidence.

## 2. Third-party retort (Cockcroft) — recorded claims

Source: `adrianco/retort` `metaharness-blog.md`, published 2026-12-04, updated 2026-12-23. All [3P]. Not reproduced by us.

| # | Claim | Exp | Surface | Dedup |
|---|---|---|---|---|
| R1 | Routed stack (`@metaharness/router`, kNN, cheapest-above-bar) passed 26/26 (13 langs × 2 benchmarks) for $0.72 / $4.83 vs Opus 5.5 low $6.26 / $29.66 (~1/9, ~1/6). One run per routed cell. | exp-99 | T | NEW |
| R2 | Routine benchmark fell to $0.08 (13/13, 207 min) as free local models entered the feed; ~1/78 of Opus. Cost was paid in wall-clock (5.4×). | exp-101–104 | T | NEW |
| R3 | **Hard benchmark: routing did not pay** — 12/13, $4.23, 356 min vs fixed Haiku 5.5 low 12/13, $4.30, 104 min. Two runs of evidence too weak to trust $0 routes. | exp-105 | T | NEW |
| R4 | Router's documented weakness: a cost-minimiser treats a 1-run 1.00 at $0 as certain; the fix belongs in the data (min-n, time in objective). | exp-101/105 | M | NEW |
| R5 | Prediction error: realised bill > predicted ($0.72 vs $0.49; $4.83 vs $4.15); one price per model per router. | exp-99 | T | NEW |
| R6 | "Missing result = explicit zero" is required, else kNN borrows a neighbour's label and routes an untested model. | design | M | NEW |
| R7 | Escalation **without feedback** wasted $5.83 repeating one failure; passing prior diagnoses + best failed attempt to the next rung cut the Go stage **$10.34 → $0.47 (~22×)**. | exp-109/110 (PR #588) | M | NEW — matches SCOPE "judge-feedback repair ~20×" |
| R8 | With feedback/repair, a 3-stage build cost $2.74 in 6 attempts, all Haiku (vs $19.78/15). Three variables changed at once; one run. | exp-114 | M | NEW |
| R9 | Ladder order ≠ capability order: Haiku 5.5 matched Opus 5.5 (34/35) at 1/5 cost on a design-docs rebuild; a "full pass" bar pushes a ramp to the ceiling; a 0.97 coverage bar would stop earlier. | exp-107 | M | NEW — matches SCOPE "Haiku matched Opus at 1/5" |
| R10 | ruvnet-brain knowledge-base MCP cleared one shared requirement but nothing passed anyway; Haiku fell 34→30. Earlier KB smoke test was a **false pass** (Hermes Python too old to start MCP). | exp-108 | T | NEW — matches SCOPE "KB helped one req" |
| R11 | Free local model failed 3 ways at stage size (invalid tool calls, memory-guard kill on context growth), none about code; parked for large stages. | exp-109/114 | T | NEW |
| R12 | Second-hand ruvnet claim: "structure didn't buy quality, routing did" — no link given. **Traced to L1–L4 above.** | blog §router | M | NEW (traced) |
| R13 | Second-hand: ruflo's own router seed data is **hand-coded rather than measured**. | blog §router | T | ruflo — hand to H1; cf. #89 |

## 3. metaharness claims harvested (HEAD unless marked)

### 3a. Methodology

| # | Claim | Source | Date | Dedup |
|---|---|---|---|---|
| M1 | "The model is replaceable. The harness is the product." / "a factory for agent frameworks". | README | HEAD | REUSE #316 (characterisation) |
| M2 | Nightly autonomous "Dream Cycle": scheduled cloud routine, ledger → parallel research (A/B/C claim grading) → frozen falsifiable gate → independent critic → PR; "evaluated" verdicts per night. | ADR-273-nightly-dream-machine; `docs/dream-cycle/LEDGER.md` | 2026-08-13→ | NEW (Δ) |
| M3 | Ledger self-reports its own integrity failures (4-day gap, 8 missing rows, STEP 25 silently failing since 08-15). | LEDGER.md | 2026-08-24/27 | NEW (Δ) — relevant to #196 lens |
| M4 | Independent reviewer context isolation: reviewer packets exclude worker reasoning/prior verdicts/identity; **digest unkeyed; no runner enforces it yet** (self-declared). | ADR-317 (Proposed) | 2026-09-26 | NEW (Δ); cf. wfh-009 W1 C-W1-6 |
| M5 | Multi-generation improvement proven "without conflating it with RSI"; three descendant generations, matched controls, negative results kept. | ADR-318 (Proposed) | 2026-09-26 | NEW (Δ) |
| M6 | Bounded contrastive development: scoped proposals, actual probes, selective composition; "a digest echo is trusted adapter attestation, not cryptographic proof"; never authorises production promotion. | ADR-319/320/321 | 2026-10-16 | NEW (Δ); cf. wfh-009 W4 C-4 |
| M7 | Continual self-improvement memory (SIM): hash-chained append-only journal, checkpoints, 100k cap; "opt-in prototype, subject to empirical validation". | ADR-325 | 2026-11-20 | NEW (Δ) |
| M8 | Anytime-valid e-process promotion gate (`withSequentialEvidence`) was built and unit-tested with **zero production call site**; now wired. | ADR-279 | n/d | REUSE wfh-009 W2 K6 (disconnected control) — new instance, self-found |
| M9 | Release claims gated on exact signed evidence; "no performance or frontier evidence accepted yet". | ADR-276 | 2026-08-21 | REUSE wfh-009 W1 C-W1-3 / W2 K4 |
| M10 | Evidence-carrying termination at final boundary. | ADR-275 (horizon) | n/d | REUSE wfh-009 W2 (horizon) |
| M11 | ARC AVO smoke "favored AVO 3.2676 to 0.3968 … not claim-eligible"; no ARC performance claim until official run. | README "New" | HEAD | NEW (Δ) — example of declared non-claim |
| M12 | Full-genome `(1+λ)` evolution gets trapped at a local optimum (honest negative). | ADR-136 | n/d | NEW |
| M13 | Algorithms as control plane: `decision = argmax utility`; no action unless confidence ≥ threshold ∧ risk ≤ budget. | ADR-047 (Proposed) | n/d | REUSE #319 concept list (partial) |
| M14 | Take concepts not code; probe the real operation; fail-closed; deny precedence; external custody. | (our reading @6f8c602) | 2026-08-28 | REUSE #316/#319 |
| M15 | Promotion-gate concepts (retry pricing, attestation ≠ decision surface, info-set separation, veto-only channel, absence = denial, …). | (our reading @6f8c602) | 2026-08 | REUSE wfh-009 W1 C-W1-1..8, W2 K1..K10, W3 C1..C10, W4 C-1..C-8 — **not yet distilled to Unimatrix** |

### 3b. Tooling

| # | Claim | Source | Date | Dedup |
|---|---|---|---|---|
| T1 | `@metaharness/router`: cheapest candidate predicted (kNN) to clear a quality bar; "no dependencies, no model files, no network"; returns best candidate + whether bar met. `src` unchanged since pin. | `packages/router/README.md`; `docs/visual-walkthrough.md` §07 | HEAD | REUSE #316 ("router core strongest CODE candidate") + R1–R6 new external evidence |
| T2 | Router "beat the best fixed model" on DRACO; oracle gap shrinks monotonically with training data. | ADR-145 §1 citing ADR-040 | n/d | NEW |
| T3 | Router trained by kernel ridge regression over routing dataset. | ADR-043 (Proposed) | n/d | NEW — check vs shipped kNN (inconsistency candidate) |
| T4 | Router escalation ladder + role-staged `develop()` + escalation memory in Darwin SIM. | PR #588, ADR-326–328 | **unmerged** | NEW — not at pin |
| T5 | "Mint a custom harness from any repo in under 60 s, in browser, nothing leaving your machine"; npm-publishable zip. | README | HEAD | REUSE #316 (G9–G10 browser path, unsigned witness stub @6f8c602) |
| T6 | "Tests — 2,254 passing" badge (static image, links to ARCHITECTURE.md, not CI). | README | HEAD | NEW |
| T7 | Drops into Claude Code, Codex, pi.dev, Hermes, OpenClaw, RVM, Prime Agent. | README | HEAD | REUSE wfh-009 W3 (projection C1–C10) |
| T8 | Witness-signed provenance + release gates. | README | HEAD | REUSE #316 (`--with-wasm` post-fingerprint mutation; `template_version` 0.0.0 @6f8c602) |
| T9 | OS-enforced network isolation for Darwin Tier-2 sandbox. | commit 8e194012 / darwin 0.16.1 | 2026-12-11 | NEW (Δ) — contrast with unchanged fail-open `projects/sandbox.ts` |
| T10 | Tier-2 agent sandbox previously **never called the ADR-071 gate** before running variant code; closed. | ADR-278; LEDGER 2026-09-02 | 2026-09 | NEW (Δ) — #196 instance, self-found |
| T11 | Variant evaluation hardened: AST allowlist + process isolation. | commit 4a8c3778 (#465) | 2026-11-05 | NEW (Δ) |
| T12 | metaharness 0.4.23 exact-pins its six `@metaharness/*` deps. | commit 91b6c3ee | 2026-11-10 | NEW (Δ) — bears on "broke between releases" |
| T13 | Release 0.4.8 was "already published from an unmerged branch". | commit e86ea667 | 2026-09-01 | NEW (Δ) — stability-profile datum |
| T14 | Signed tenant-scoped SIM handoff envelope (v2) "for Ruflo ingestion". | commit 8ddf4115 | 2026-11-20 | NEW (Δ) — first explicit ruflo integration path; #316 said convention-only |
| T15 | Kernel 0.1.5 "working @ruvector/rvf memory backend" (implies earlier versions were not). | commit 574ce3b8 | 2026-11-06 | REUSE #316 (RuVector coupling) |
| T16 | Self-found host-adapter injection/RCE family (hermes, github-actions, host-rvm, openclaw, host-claude-code MCP env drop, 9/10 adapters silently dropping `HarnessSpec.autonomous`). | dream commits / LEDGER | 2026-08→11 | NEW (Δ); cf. wfh-009 W3 C3/C7 |
| T17 | Scorers credited manifests not real tests (`scoreTestConfidence`, `scorePublishReadiness`, `toolSafety` a repo-independent constant). | dream commits #229/#451/#304 | 2026-09 | NEW (Δ) — undeclared-behaviour instances (constraint 4) |
| T18 | `@metaharness/projects` `sandbox.ts` fails open (returns bare command on failed probe) — **still at HEAD**. | our reading; zero diff | 2026-12-24 | REUSE #316 |

## 4. Dedup summary

- Unimatrix: **#316** (tech, claimed), **#317** (portfolio finding), **#319** (position: concepts not code), **#323** (alphabet lesson) cover characterisation, router-as-best-code-seam, sandbox fail-open, and the core concept list. `context_search` "metaharness router routing" returned **no metaharness router node** — router evidence (T1–T4, R1–R13, L1–L5) is entirely NEW to the graph.
- wfh-009 W1–W4 concept registers (≈35 concepts) are **reused, not re-harvested**; they are file-only (wfh-009 never distilled). M8/M9/M10/T16/T17 add post-pin instances to existing concepts.
- Roughly: **REUSE 14 · NEW 26 (of which Δ-since-pin 17)** across 49 rows.

## 5. Flags / not verified

1. Lead claim generalisation is mine to flag, not to grade: L1/L2 are research-prose, L3 SWE-bench, L4 one codegen task.
2. ADR-043 (kernel ridge regression) vs shipped kNN: possible doc/code drift; not checked in source.
3. Dates "n/d" = ADR carries no date I read; not inferred.
4. I did not read PR #588's diff, issue #558's comment, retort's repo/data, ruflo, or any external literature. Retort numbers are copied from the post only.
5. Dream-cycle "evaluated / independent critic" claims are self-reported by the same routine; the independence is [SC].
6. Stability numbers above are raw counts, not the round-2 stability profile (no CI-state or breaking-change rate computed).

## Citations (D14)

- `{type: repo, ref: https://github.com/ruvnet/metaharness/tree/206c837c1470a5b3d46a430e4a99e6bb0a5510c3, title: "ruvnet/metaharness at wfh-012 H2 pin", org: ruvnet, year: 2026, surface: active-dev}`
- `{type: repo, ref: https://github.com/ruvnet/metaharness/blob/206c837c1470a5b3d46a430e4a99e6bb0a5510c3/docs/adrs/ADR-040-adaptive-cost-optimal-routing.md, title: "ADR-040 Adaptive Cost-Optimal Routing", org: ruvnet, year: 2026, surface: active-dev}`
- `{type: repo, ref: https://github.com/ruvnet/metaharness/blob/206c837c1470a5b3d46a430e4a99e6bb0a5510c3/docs/adrs/ADR-226-advisor-loop-readonly-strong-advisor.md, title: "ADR-226 Advisor-loop — read-only strong advisor (NULL, KILLED)", org: ruvnet, surface: active-dev}`
- `{type: repo, ref: https://github.com/ruvnet/metaharness/blob/206c837c1470a5b3d46a430e4a99e6bb0a5510c3/docs/adrs/ADR-085-polyglot-code-benchmark-model-routing.md, title: "ADR-085 Polyglot code benchmark — model routing", org: ruvnet, surface: active-dev}`
- `{type: repo, ref: https://github.com/ruvnet/metaharness/blob/206c837c1470a5b3d46a430e4a99e6bb0a5510c3/docs/dream-cycle/LEDGER.md, title: "MetaHarness Dream Cycle ledger", org: ruvnet, year: 2026, surface: active-dev}`
- `{type: repo, ref: https://github.com/ruvnet/metaharness/pull/588, title: "feat(router): effort-aware escalation ladder, role-staged develop(), escalation memory (ADR-326/327/328) — open", org: ruvnet, year: 2026, surface: active-dev}`
- `{type: repo, ref: https://github.com/ruvnet/metaharness/issues/558, title: "A measured routing corpus for @metaharness/router", org: ruvnet, year: 2026, surface: active-dev}`
- `{type: blog, ref: https://raw.githubusercontent.com/adrianco/retort/main/metaharness-blog.md, title: "Stop Choosing a Model: a Router Picked One per Language and Passed 26 of 26 for a Ninth of the Price", author: Cockcroft, year: 2026, surface: adjacent}`
- `{type: docs, ref: product/research/wfh-009/findings-W1.md … findings-W4.md, title: "wfh-009 tech-discovery findings (metaharness @6f8c602)", org: "arch-research garage", year: 2026}`
- `{type: docs, ref: product/research/wfh-008/REPORT.md, title: "wfh-008 REPORT", org: "arch-research garage", year: 2026}`
