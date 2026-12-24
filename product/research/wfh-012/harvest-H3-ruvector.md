# wfh-012 Round 1 — Harvest H3: ruvector

**Project:** ruvector (`github.com/ruvnet/ruvector`) · **Pin:** `36563ffdc72bccdfcc7560093b5bf740e5bcc9fe` (commit date 2026-11-24; latest tag `v2.2.0` dated 2026-04-20) · **Method:** static read of `.md` only (sparse clone; nothing installed/executed) · **agentdb:** out of scope, not read · **agent_id:** factory-researcher
**Coverage:** README, CLAUDE.md, CHANGELOG head, METAHARNESS-README, ~20 of 374 ADRs selected by title keyword (harness/router/memory/learning/agent/evolution/receipt). Not read: the remaining ~350 ADRs, `docs/research/nightly/*`, crate READMEs, gists/posts. Harvest only — no grading, no shortlist.

Format: `ID | claim | source | date | surface | dedup`. Dedup: **NEW** = no Unimatrix node found; **REUSE #n** = related node exists (relation noted). All claims are **doc-claim** (ruvnet's own text); none demonstrated by us.

## A. Self-disclosed harness methodology (rvAgent ADR series, 2026-08-01) — highest relevance
| ID | Claim | Source | Date | Surf | Dedup |
|---|---|---|---|---|---|
| H3-01 | Sequence harness work by measured reliability impact, not architectural elegance; reliable patch application reported +54.3 pp | ADR-273 | 2026-08-01 | method | NEW |
| H3-02 | "Harness value scales inversely with model strength" (12.5-pt spread on GLM-5.1 vs 27.4 on Qwen-3.6-flash) — bears directly on SCOPE M-track lead case | ADR-273 | 2026-08-01 | method | NEW (relates retort exp-107..114) |
| H3-03 | Effect sizes behind ADR-273 are "mostly single-source preprints" (self-flagged) | ADR-273 | 2026-08-01 | method | NEW |
| H3-04 | Loop/stuck detection (consecutive, not windowed) removes the most common catastrophic failure; status "Done" | ADR-273 | 2026-08-01 | tool | NEW |
| H3-05 | Hold built-in tool surface at 8–15 tools; beyond it routing accuracy drops 16–23 pt | ADR-273 | 2026-08-01 | method | NEW |
| H3-06 | Rejected as low-value: elaborate system-prompt frameworks, ungrounded self-reflection loops (can degrade correct answers), semantic code index, >128k context, learned/RL components | ADR-273 | 2026-08-01 | method | NEW (contrarian to ruflo's own pitch) |
| H3-07 | Observation masking (with dereferenceable IDs) beats summarization as default context strategy; reverses a prior roadmap bet | ADR-274 | 2026-08-01 | method | NEW |
| H3-08 | "One writer, auxiliary intelligence around it, never parallel writes"; parallel-writer topology rejected; cites Anthropic multi-agent +90.2% with 80% explained by token usage | ADR-275 | 2026-08-01 | method | REUSE (parallels our single-writer curator rule; no node found on the token-usage confound) |
| H3-09 | Use a cheap model for the edit sub-role (specialized Qwen3-8B matched GPT-5-nano) | ADR-275 | 2026-08-01 | method | REUSE #234/#245 (routing to cheap tier) |
| H3-10 | Trajectory-learning memory ships feature-gated OFF; measurement apparatus is a precondition; permanent memory-off control arm | ADR-276 | 2026-08-01 | method | NEW (is a self-declared inert-by-default control — #196/#254 lens) |
| H3-11 | Memory gains are confound-sized, inverted-U, benchmark-local; "no automatic self-evolution method sustains positive gain across settings" (cites MemDelta, MemoryArena) | ADR-276 | 2026-08-01 | method | NEW |
| H3-12 | Greedy "keep if score improved" acceptance commits 30–42% false promotions (cites PACE arXiv 2606.08106); use anytime-valid sequential testing | ADR-276 | 2026-08-01 | method | REUSE #239/#266 (frozen-task / measurement discipline) — new specific mechanism |
| H3-13 | Memory trust tiers by verifier: A programmatic verifier, B LLM-judge quarantine, C tainted (never influences permissions); immutable episodic store, delta-only consolidation; inject memories as "references, not rules" | ADR-276 | 2026-08-01 | method | NEW (maps to our firewall grades) |
| H3-14 | No claim ships without harness disclosure; retire SWE-bench Verified as a claim target; hosted models nondeterministic even at T=0 (binding honesty constraint) | ADR-277 | 2026-08-01 | method | NEW |
| H3-15 | Shift self-learning from memory accumulation to policy evolution (GEPA-style); adopt `@metaharness/flywheel` as promotion engine (holdout AND frozen suite) | ADR-278 | 2026-08-01 | method+tool | REUSE #316 (metaharness portfolio) |
| H3-16 | `noopRate` (doing nothing) as a first-class score axis | ADR-278 | 2026-08-01 | method | NEW |

## B. Self-improvement / evolution (Darwin, SONA)
| ID | Claim | Source | Date | Surf | Dedup |
|---|---|---|---|---|---|
| H3-17 | Darwin+SONA external evolutionary harness optimization "out-tunes hand-tuning on held-out continual learning (measured)", training-free, any frozen model | ADR-271 | undated in header (post-ADR-266) | tool | REUSE #316 |
| H3-18 | 3-layer reward-hacking defense (immutable verifier boundary, deterministic monitor, judge) + train/eval disjointness guard in `crates/sona/src/darwin_guard.rs` (6 tests) | ADR-271 | — | tool | REUSE #239 (reward-hack check mechanically) |
| H3-19 | Per-task-category router beats best global config ~2% on held-out, but gain *reverses* when per-class data is scarce (self-disclosed) | ADR-271 / `examples/darwin_router.rs` | — | method | REUSE #84 (learned routers collapse OOD) |
| H3-20 | Darwin Mode evolves 32 mutation surfaces against public ANN leaderboards, graceful degradation if MetaHarness absent | METAHARNESS-README, ADR-265/266 | — | tool | REUSE #316 |
| H3-21 | Evolution patterns harvested from preprints (Shaper, SkillForge synthetic-issue self-training, D²ACCI stage-level memory gate, Zetta timescale-separated harness, HarnessRisk gate) — all Proposed; several state "no code found / first-party build from paper" | ADR-313, 317, 321, 325, 327 | 2026-08-19..21 | method | NEW (pattern-mill; status Proposed) |

## C. Routing
| ID | Claim | Source | Date | Surf | Dedup |
|---|---|---|---|---|---|
| H3-22 | Tiny Dancer FastGRNN learned cost router: "high → cheap model good enough"; surfaced as the harness router | ADR-256 (metaharness eval) | 2026-06-16 | tool | REUSE #89, #84 |
| H3-23 | **Undeclared-stub disclosure:** before 2026-06-15 Tiny Dancer training had "no real gradient" (forward passes only) and save/load were `TODO` stubs | ADR-252-fastgrnn-training-pipeline | 2026-06-15 | tool | NEW — candidate finding under constraint 4 (#196 inert lens) |
| H3-24 | 3-tier routing: WASM booster <1ms for simple transforms / 210 cached patterns, Haiku ~500ms, Sonnet/Opus for complex | ADR-139-rvagent-claude-code-optimization | undated | method+tool | REUSE #245/#234 |
| H3-25 | Task-type → Claude Code env-var profiles (effort, subagent model haiku, plan-agent count) based on decompiled Claude Code source | ADR-139, ADR-133 | ~2026-04 | method | NEW (relies on undocumented internals — stability risk) |

## D. Memory substrate (tooling)
| ID | Claim | Source | Date | Surf | Dedup |
|---|---|---|---|---|---|
| H3-26 | ruvector = Rust-native substrate for local decisions + cross-session agent memory: embeddings, vector retrieval, graph, explicit feedback learning (System 0/1/2) | README | 2026-11-24 (pin) | tool | NEW |
| H3-27 | `npx ruvector hooks remember/recall --semantic` gives Claude Code project memory; MCP server exposes it; README tells agents to report which records support an answer and say so if empty | README | 2026-11-24 | tool | NEW (overlaps Unimatrix's role — compare, not adopt) |
| H3-28 | README's learning path: "compare a frozen baseline with the candidate on a separate evaluation set" before retaining a learning change | README §Feedback-driven memory | 2026-11-24 | method | REUSE #239 |
| H3-29 | Hybrid BM25+dense RRF: recall 50.5% vs BM25 alone 77.3% on keyword tasks (self-reported negative result) | ADR-256-hybrid-sparse-dense-search | 2026-06-17 | tool | NEW |
| H3-30 | Retrieval receipts / signed witness chains give provenance for retrieved memory | ADR-304, ADR-340, ADR-312 | 2026-08..11 | tool | NEW (bears on attestation gap in unimatrix-access D6) |
| H3-31 | Coherence-weighted agent memory compaction policy (`CompactionPolicy` trait) — authored by "claude-flow nightly" | ADR-252-agent-memory-compaction | 2026-06-14 | tool | NEW |
| H3-32 | Typesafe ONNX decision engine 4–10 ms p95, 77.3–84.0% accuracy on a documented 150-ticket split | README | 2026-11-24 | tool | NEW (low relevance) |

## E. Stability / process signals (for round-2 profile)
| ID | Claim | Source | Date | Surf | Dedup |
|---|---|---|---|---|---|
| H3-33 | `@ruvector/core 0.2.0` breaking: default in-memory store replaces silently shared `./ruvector.db` whose stored dimension "silently overrode the requested one" (issue #1063) — past hidden behaviour, now declared | CHANGELOG | unreleased @ pin | tool | NEW — constraint-4 evidence |
| H3-34 | Repo CLAUDE.md is a generic "RuFlo V3" template (hierarchical-mesh, 15 agents, TDD London School, files <500 lines) — ruvector is developed under ruflo methodology | CLAUDE.md | pin | method | REUSE #89/#200 (ruflo) |
| H3-35 | ADR numbering collides (two ADR-134, ADR-139, ADR-252 ×3, ADR-256 ×2, ADR-266 ×2); 374 ADRs; many authored by nightly agents | `docs/adr/` listing | pin | method | NEW (stability/curation signal) |
| H3-36 | Tag/npm divergence and pre-1.0 maturity of metaharness noted by ruvector itself (tag v0.1.3 vs npm 0.1.14) | ADR-256-metaharness-sdk-evaluation | 2026-06-16 | tool | REUSE #316/#317 |

## Flags
- Tension worth round-1 triage attention: rvAgent ADRs 273/276/277 are *more skeptical* of structure and memory than ruvector's README pitch — the same author argues both. This is internal contradiction, not external evidence.
- Every numeric effect above is a doc-claim citing third-party preprints or in-repo examples; none was checked. Arxiv ids (2606.29914, 2606.08106, 2608.17597) not verified to exist.
- ADR dates are from file headers; several ADRs are undated.

## Citations
- type: repo · ref: github.com/ruvnet/ruvector@36563ffdc72bccdfcc7560093b5bf740e5bcc9fe · title: ruvector · org: ruvnet · year: 2026
- type: docs · ref: ruvector/docs/adr/ADR-273-rvagent-harness-reliability-floor.md · title: rvAgent harness reliability floor · author: Cohen · year: 2026
- type: docs · ref: ruvector/docs/adr/ADR-274…ADR-278 · title: rvAgent context, subagent topology, learning-loop gating, positioning & claims, flywheel adoption · author: Cohen · year: 2026
- type: docs · ref: ruvector/docs/adr/ADR-271-metaharness-darwin-sona-self-improvement.md · title: Metaharness Darwin + SONA self-improvement
- type: docs · ref: ruvector/docs/adr/ADR-252-fastgrnn-training-pipeline.md · title: FastGRNN training pipeline · year: 2026
- type: docs · ref: ruvector/docs/adr/ADR-256-metaharness-sdk-evaluation.md · title: Metaharness SDK evaluation · year: 2026
- type: docs · ref: ruvector/docs/adr/ADR-139-rvagent-claude-code-optimization.md · title: rvAgent Claude Code optimization
- type: docs · ref: ruvector/README.md, CHANGELOG.md, CLAUDE.md, METAHARNESS-README.md @ pin · title: ruvector top-level docs · org: ruvnet
