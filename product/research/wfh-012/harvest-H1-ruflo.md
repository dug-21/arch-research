# wfh-012 · Round 1 harvest · H1 — ruflo (ex claude-flow)

**agent_id:** factory-researcher · **Date:** 2026-12-24 · **Method:** static only (shallow clone to scratch, `gh api`); nothing installed or executed.
**Pin:** `ruvnet/ruflo@497369ce8b090225285708bc6aaa2e2f89926465` (committed 2026-12-22T16:34:13+09:00; root `package.json` name `claude-flow`, version `3.88.1`).
**agentic-flow (secondary, not cloned):** `ruvnet/agentic-flow@5b23c747dfd7125104ebf8daf54f6678a6203600` (HEAD, 2026-11-11); ruflo's README pins plugin tag `plugin-v3.1.0` / `agentic-flow@3.1.0`. Its README was read at HEAD, not at that tag. The gap is flagged below.
Abbreviations: `B` = `https://github.com/ruvnet/ruflo/blob/497369ce8b090225285708bc6aaa2e2f89926465/`. Surface: **M** = methodology, **T** = tooling. Dedup: **reuse #n** (already in Unimatrix), **new**.

## 1. Bundling verdict: agentic-flow

**It is an npm dependency. It is not vendored and not re-exported.**
- Root `claude-flow@3.88.1`: `optionalDependencies."agentic-flow": "^3.0.0"` (`B/package.json` L110).
- `@claude-flow/cli@3.88.1`: hard `dependencies."agentic-flow": "^3.0.0"` (`B/v3/@claude-flow/cli/package.json` L125).
- Other packages declare it with ranges that disagree: `integration` peer `^2.0.14 || ^3.0.0`, `embeddings` `^2.0.14`, and `plugin-agent-federation` `^2.0.14 || ^3.0.0` plus an exact `2.0.14` in another field. Because these do not converge on one version, a single resolved version is not guaranteed.
- How it is consumed: a lazy `import('agentic-flow/reasoningbank' | '/router' | '/orchestration').catch(() => null)` in `B/v3/@claude-flow/cli/src/services/agentic-flow-bridge.ts` L15–52 (also `mcp-tools/neural-tools.ts` L153, `commands/hooks.ts` L4805). The header says: "Every accessor returns `null` when agentic-flow is not installed — callers never throw."
- `v3/.agentic-flow/` holds only `intelligence.json` (runtime state, not source). No source is vendored.
- Separately, the README (L303) lists an **external** Claude Code plugin `agentic-flow@ruflo`, pinned to `agentic-flow@3.1.0`, `readonly` profile.
- **"Superset that bundles" is therefore partly right.** Installing the CLI pulls agentic-flow in, but ruflo's own features degrade **silently** to null when it is missing. That is an #196/#254 inert-control risk, a candidate finding under constraint 4. It must be audited in round 2 before any agentic-flow claim is attributed to ruflo behaviour.

## 2. Claims ledger

| # | Claim (one line) | Source | Date | Surf | Dedup |
|---|---|---|---|---|---|
| R01 | "Agent = Model + Harness"; ruflo is the harness (tools, memory, loops, sandboxes, controls) around Claude Code/Codex | `B/README.md` L352 | pin | M | reuse #89 |
| R02 | 60+/100+ specialized agents in coordinated swarms (agent counts differ: package.json says 60+, README says 100+) | `B/package.json` description; `B/README.md` L352 | pin | T | new |
| R03 | Swarm topologies (hierarchical/mesh/adaptive), queen-led, with Raft/Byzantine/Gossip consensus | `B/README.md` L237, L427; ADR-330/334 | pin | M | new |
| R04 | Task routing to the right agent at "89% accuracy" (no source for the figure given) | `B/README.md` L430; `B/docs/USERGUIDE.md` L463 | pin | T | new |
| R05 | 3-tier model routing (WASM / Haiku / Sonnet-Opus) cuts API cost by 75% | `B/docs/USERGUIDE.md` L1010–1027; ADR-026 | pin | M | reuse #89 (mechanism); figure new |
| R06 | Routing "extends your Claude Code subscription by 250%" | `B/docs/USERGUIDE.md` L319–321 | pin | M | new |
| R07 | Tier selector is a cost-adjusted Thompson bandit (Beta priors per tier) that self-corrects after ~50 outcomes, at 45 µs per call | `B/docs/USERGUIDE.md` L47 | pin | T | new |
| R08 | Bandit priors are per-task bucketed (implemented v3.10.9) | `B/v3/docs/adr/ADR-142-per-task-bandit-priors.md` | 2026-05-29 | T | new |
| R09 | Per-model cost-optimal routing: on an N=45 cheap-tier corpus, ling-2.6-flash matched Haiku 4.5 (100%) at ~1/150 the cost (Status: Proposed) | `B/v3/docs/adr/ADR-149-per-model-cost-optimal-routing.md` | 2026-06-15 | M | new; bears on the M-track lead case |
| R10 | Agent Booster: WASM/AST skips the LLM for simple edits in <1 ms at $0 | `B/docs/USERGUIDE.md` L298, L332–363 | pin | T | new |
| R11 | Token optimizer stack cuts token use 30–50% (ReasoningBank −32%, Booster −15%, cache −10%, batching −20%, "stacks multiplicatively") | `B/docs/USERGUIDE.md` L294–384 | pin | T | new |
| R12 | Self-learning loop RETRIEVE→JUDGE→DISTILL→CONSOLIDATE (SONA, ReasoningBank, trajectories) changes later behaviour | `B/README.md` L238; `B/docs/reviews/intelligence-system-audit-2026-05-29.md` | 2026-05-29 | M | new |
| R13 | **Self-audit:** learning loop and Q-routing are real and persist across processes; the "×" multipliers are not. Flash speedup was `Math.random()`, HNSW 150×–12,500× measured 1.48×, the CLI inverted negative reward, MicroLoRA WASM was inert, mock embeddings were mislabelled as real ONNX | same audit (v3.10.6) | 2026-05-29 | T | new; direct evidence for the #196 lens |
| R14 | HNSW vector memory: ~1.9× at N=20k and ~3.2–4.7× at N=5k vs brute force, recall@10 ~0.99; "150×–12,500× NOT reproduced" | `B/README.md` L239; `B/CLAUDE.md` L830 | pin | T | new |
| R15 | Stale multipliers remain in the user guide at the pin: HNSW "150x faster", Flash "2.49–7.47x", "2-7x speedup (benchmarked)" | `B/docs/USERGUIDE.md` L141, L187, L1195, L1988 | pin | T | new (docs contradict the repo's own audit) |
| R16 | The `Math.random()` flash-speedup line is gone from `swarm/src/attention-coordinator.ts` at the pin (grep finds no `Math.random` there) | static grep at pin | pin | T | new (remediation observed statically; not a behavioural check) |
| R17 | Int8 quantization 3.92× memory; RaBitQ 32× memory (confirmed by their own audit) | audit; `B/docs/USERGUIDE.md` L192 | 2026-05-29 | T | new |
| R18 | Parallel execution 2.8–4.4× / 4–8× faster for bulk tasks (two different figures) | `B/docs/USERGUIDE.md` L732, L1966 | pin | M | new |
| R19 | SPARC methodology (spec→pseudocode→architecture→refinement→completion) as 6 agents/skills for structured development | `B/docs/USERGUIDE.md` L807, L1056, L1786 | pin | M | new |
| R20 | ADR-driven development: 320 ADRs under `v3/docs/adr/`, used as the design record | `B/v3/docs/adr/` | pin | M | new |
| R21 | Receipt-backed self-optimizing harness: changes are allowed only on a conjunction of external predicates. Marked "demonstrated", but the same ADR's own "honest gaps" admit no held-out benchmark (fitness reduces to "beats npm test", which can be gamed) | `B/v3/docs/adr/ADR-176-proven-self-benchmarking-harness-loop.md` | 2026-07-04 | M | new; bears on #66 |
| R22 | Retrospective harness optimization (adopting RHO, arXiv:2606.05922: SWE-Bench Pro 59%→78% via self-preference, with no human validation). Status: Proposed | `B/v3/docs/adr/ADR-340-retrospective-harness-optimization.md` | pin | M | new; the claim belongs to a third party |
| R23 | Context delegation: large reads go to a Haiku worker with cited quotes verified by SHA-256. Live A/B on 6 files: 6/6 correct, cost −22.5%, wall time +6.5% ("samples, not a statistical result") | `B/CHANGELOG.md` 3.70.0/3.71.0; ADR-521/522 | 2026-11-01 | M | new; strong M candidate |
| R24 | New features ship off by default (`legacy`/`observe`/`enforce` modes) | `B/CHANGELOG.md` 3.70.0 | 2026-11-01 | M | reuse #200 (inert-by-default) |
| R25 | Security/policy subtree (AIDefence, guidance trust tiers, WASM kernel for gates/proof) | `B/docs/USERGUIDE.md` L1682–1747 | pin | T | reuse #200 |
| R26 | `pre-bash` fails closed again on Windows (#5166). Before the fix, an env-var fallback let an empty payload pass the gate | `B/CHANGELOG.md` [Unreleased] | pin | T | new (an inert-control instance: reuse lens #196/#254) |
| R27 | `eject --confirm` used to report success while writing nothing; now fixed | `B/CHANGELOG.md` [Unreleased] | pin | T | new (inert-control instance, #196) |
| R28 | Federation: 14-type PII detection, behavioural trust score `0.4·success+0.2·uptime+0.2·threat+0.2·integrity`; JCS signatures default (breaking) | `B/README.md` L384–385; CHANGELOG | pin | T | new |
| R29 | Mission Control console: Claude controls actions under permission and approval modes; recorded Haiku session with a reproduction script | `B/README.md` L155–198; ADR-444 | pin | T | new |
| R30 | Cold-start benchmarks: ruflo beats LangGraph/AutoGen/CrewAI on cold start, single turn, and RSS by 1.3×–1953× | `B/README.md` L491 → gist `ruvnet/298f8c668c8859b369f91734a0e9cbbe`; branch `perf/sota-comparator-benchmarks` | v3.8.0 | T | new (gist not read) |
| R31 | Memory-only sibling package: cold `npx` 35 s → 1.5 s (22.9×) | `B/docs/USERGUIDE.md` L34 | pin | T | new |
| R32 | Vitest is "10x faster than Jest" (ADR-008) | `B/docs/USERGUIDE.md` L1078 | pin | T | new (low relevance) |
| R33 | metaharness is a hard dependency / flywheel integration (`@metaharness/darwin ~0.16.0`) | ADR-150/153/321/322; cli package.json | pin | T | reuse #319/#316/#317 (wfh-008) |
| R34 | Release process: CHANGELOG is Keep-a-Changelog/semver, but its last versioned entry is 3.71.0 (2026-11-01) while the package is 3.88.1. Seventeen minor versions have no changelog entry | `B/CHANGELOG.md` L8–16; `B/package.json` | pin | M | new (stability-profile input) |
| A01 | agentic-flow: LLM router saves 60% cost | agentic-flow README L84, L156 @5b23c74 | 2026-11 | T | reuse #89 (router); figure new |
| A02 | agentic-flow: ReasoningBank, "+10% accuracy per 10 iterations"; all 66 agents learn from every task | same, L271–275 | 2026-11 | M | new |
| A03 | agentic-flow: Agent Booster edits code 352× faster | same, L296, L313 | 2026-11 | T | new (same mechanism as R10, different figure) |
| A04 | agentic-flow: Flash Attention 2.49–7.47× and HNSW 150×–12,500×. ruflo's own audit grades these fabricated or not reproduced (R13) | same, L106, L316–317 | 2026-11 | T | new; contradicted by R13 |
| A05 | agentic-flow: LoRA research profile gives +55% quality; GNN context +12.4% recall | same, L80, L107, L146 | 2026-11 | T | new |
| A06 | agentic-flow: "129+ tests, 100% passing, Performance Grade A+" | same, L97, L112 | 2026-11 | T | new |

## 3. Flags
- **Not covered:** `ruflo-explained.md`, `docs/research/`, `docs/benchmarks/`, most of the 320 ADRs (ADR-074, 151, 172, 174, 323, 327, 328, 341, 344, 345 are related to methodology and unread), `plugins/*/README`, the benchmark gist, and posts and gists outside the repo. This harvest is a sample, not a complete census.
- agentic-flow claims were read at HEAD, not at the `3.1.0` tag ruflo pins. Re-pin before round 2.
- All figures above are what the documents claim (doc-claim). The only demonstrated evidence is R13, and it is ruflo's self-audit, not independent work. Nothing here is graded.
- Dedup searches run: `ruflo routing self-learning inert` and `model routing cost structure` → #89, #200, #196/#254 (by scope), #86, #245, #72/#77 (router prior art for R05–R09).
