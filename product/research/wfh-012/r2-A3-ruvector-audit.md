# wfh-012 Round 2, A3: ruvector mechanism audit and stability profile

**Project:** ruvector (`github.com/ruvnet/ruvector`) · **Pin:** `36563ffdc72bccdfcc7560093b5bf740e5bcc9fe` (2026-11-24) · **Method:** static read of the full checkout at the pin (sparse checkout widened to the whole tree; nothing installed, built or executed; no CI runs or npm registry queried) · **agentdb:** out of scope · **agent_id:** factory-researcher
**Not done here:** the Unimatrix comparison (another workstream). Paths are relative to the repo root at the pin.

Legend (#196): **declared** = the mechanism exists in code and its behaviour/defaults are stated (ADR, doc comment or README) · **hidden** = it runs, but a default or behaviour is not stated where a user would look · **stubbed** = the API exists and returns success without doing the work · **inert** = present but never reached on any default path · **design-only** = ADR text with no code behind it at the pin.

All findings are **demonstrated statically by us** (file:line read) unless marked *doc-claim*. Nothing here bears on whether a mechanism *works*: that needs execution, which this round did not do.

---

## 1. Per-claim mechanism verdicts

| S | Mechanism | Verdict | ADR vs code |
|---|---|---|---|
| S09 | e-process promotion gate | **Declared, live in typesafe/kge; design-only in rvAgent** | ADR-276 §3.4 (rvAgent) = design; the code is elsewhere |
| S11 | Trajectory memory OFF by default; memory-off control arm | **OFF is real (doubly). Control arm = design-only. A hidden-inert path exists** | ADR-276 §1.1 is implemented; §1.3 and §4 are not |
| S12 | Trust tiers A/B/C; "references, not rules" | **Design-only** | ADR-276 §3.3/§3.5 have no code |
| S15 | Observation masking with recall ids | **Declared, wired, tested** | ADR-274 matches code; ADR-273's table is stale |
| S16 | Consecutive loop detection; 8–15 tool cap | **Loop detection declared and wired. Tool cap = convention, not enforced** | ADR-273 matches for loop; cap is held by hand |
| S18 | Tiny Dancer stubs; db-dimension override | **Training fixed. New stubs found: `quantize`/`prune`/`calibrate`. Dimension fix is unreleased at the pin** | ADR-252 fix is real; README still advertises the stubs |
| S21 | WASM/agent booster, "210 patterns, <1 ms" | **Design-only in ruvector. The only code is a 14-phrase substring matcher that sets a flag nobody reads** | ADR-139 is `Proposed` and has no implementation here |
| S22 | `hooks remember/recall`; retrieval receipts | **remember/recall declared and real (hash embedder by default). Support reporting is prompt text only. Receipts are declared but standalone and unwired** | ADR-304/340 honestly say "not wired"; ADR-312 is Proposed |

### S09: anytime-valid sequential (e-process) promotion
- **The code exists**: `crates/ruvector-typesafe-core/src/loop_gate/sequential.rs:1-30`. `PairedSequentialTest` is a testing-by-betting martingale over discordant pairs, with a Ville bound and a rejection that latches. `alpha` and `lambda` are clamped (`:30-33`).
- **It is wired** into the promotion gate: `loop_gate/gate.rs:57-69`. There it runs the accuracy test and an optional NLL calibration test, and a budget that runs out pauses the gate instead of lowering the bar (`:41-53`). It is also consumed by `crates/ruvector-kge/src/optimize/campaign.rs:349`. Tests: `loop_gate/tests.rs` (223 lines).
- **Caveat**: `gate.rs:58` calls `update_all` over one fixed batch. That is still valid under Ville, but it is a one-shot test, not a monitored stream. The "anytime" property is not being used at this call site.
- **rvAgent** (the place ADR-276 §3.4 targets): no e-process, promotion or sequential-test code anywhere under `crates/rvAgent` (grep, zero hits). ADR-276 §8 lists it as step 6 of 7. **Verdict: S09's mechanism is real code in ruvector, but only on the typed-decision/KGE optimizer plane, not on agent memory.**

### S11: memory off by default, and the plane question
- **Plane (owner ruling 1):** every S11 mechanism in ruvector is **harness-native agent memory**: rvAgent's SONA trajectory learning, `crates/rvAgent/rvagent-middleware/src/sona.rs`. Retrieval-store injection is a separate mechanism (`hnsw.rs`, `memory.rs`; see below). Report the two separately.
- **OFF is real, in two layers:**
  - Compile-time: `rvagent-middleware/Cargo.toml:10-12` has `default = []` and `sona = ["ruvector-sona"]`. No crate in the workspace turns the feature on: `rvagent-{a2a,acp,cli,mcp,subagents}/Cargo.toml` all depend on middleware without it.
  - Run-time: `PipelineConfig` derives `Default` (`rvagent-middleware/src/lib.rs:164`), so `enable_sona = false`. The CLI uses `PipelineConfig::default()` (`rvagent-cli/src/app.rs:427`), and so does ACP (`rvagent-acp/src/agent.rs:211`).
- **Hidden-inert path (constraint-4 finding):** a user can still name `"sona"` in middleware config (`lib.rs:395-397`). In every shipped binary that yields a middleware compiled without the feature:
  - `record_trajectory` is a no-op (`sona.rs:355-362`), and so is `find_similar_patterns` (`:520-523`).
  - `consolidate` **still increments the `consolidations` counter** (`:491-494`).
  - `stats()` reports `buffer_success_rate: 1.0` (`:538-539`).
  - `SonaMiddlewareConfig` defaults to `enabled: true` (`sona.rs:~95`).
  - Nothing warns (no `warn!` in `sona.rs`).
  - Net: it can be enabled, reports activity and a perfect success rate, and does nothing. This is the #196 pattern exactly: off is honest, but a "turned on" state is silently fake.
- **Control arm / paired lift / regression rate** (ADR-276 §1.3, §4): **design-only.** No such code under `crates/rvAgent` (grep `control.arm|paired.lift`, zero hits).
- **Retrieval-injection plane, reported separately:**
  - `HnswMiddleware` (`rvagent-middleware/src/hnsw.rs`) is a real HNSW (`search` at `:451`), but its own header admits "EXPERIMENTAL: uses a hash-based embedding placeholder (not semantic)" (`hnsw.rs:15-16`). It is off by default (`enable_hnsw` comes from the derived Default, false).
  - The same header still advertises "Sub-millisecond latency for 10k vectors" (`:18`), an unmeasured claim sitting next to the disclaimer.
  - `MemoryMiddleware` (AGENTS.md → system prompt) defaults to `SecurityPolicy::WarnUntrusted` (`memory.rs:29-32`): it loads unverified content and only warns.

### S12: memory trust tiers
- **Design-only.** No tier A/B/C, verifier-class, quarantine or "references, not rules" framing exists in rvAgent code. The only hits for `tier`/`verifier` in the memory crates are unrelated: `ruvector-agent-memory` `proof_tier: u8` ledger fields (`ops.rs:278`), a witness-signing chain.
- ADR-276 §5 calls Tier C "mandatory and must be enforced structurally". At the pin it is not enforced, because it does not exist.

### S15: observation masking
- **Declared, wired, tested.**
  - `crates/rvAgent/rvagent-core/src/masking.rs` (343 lines, 9 tests). Masking is a projection: the log stays append-only (`:14-16`).
  - Defaults are `keep_last_observations: 8` and `max_tool_result_bytes: 100_000` (`:35-42`). `usize::MAX` disables it (`:47`).
  - Wired into the loop: `graph.rs:294` (`mask_observations`). The `recall` tool is advertised only while masking is active (`graph.rs:254-256`, `:342-344`).
  - Summarization is opt-in (`rvagent-middleware/src/lib.rs:176-185`, `:225-231`).
- **ADR drift:** ADR-273's mechanism table lists observation-window management as "Planned (ADR-274)" (`ADR-273:60`). The masking code landed in the **same commit** (`0efdbebf`, 2026-08-02, PR #752). The ADR was stale at birth.

### S16: reliability floor
- **Loop/stuck detection: declared and wired.**
  - `LoopDetector` (`rvagent-core/src/graph.rs:102-122`) counts identical `(tool,args)` pairs consecutively and refuses the call. Its doc comment says the count is consecutive, not windowed (`:108`).
  - Threshold default is 3 (`:96`), tunable through `policy.rs:136`. It is instantiated per run (`:263`) and has a fingerprint test (`:932`).
  - ADR-273 says "Done" (`:61`). Consistent.
- **8–15 tool cap: convention, not mechanism.** `builtin_tools()` returns 9 (`rvagent-tools/src/lib.rs:404-415`), pinned by a test `assert_eq!(names.len(), 9)` (`:760`). Nothing bounds the total once MCP tools are added (`rvagent-cli/src/mcp.rs:480` only logs `tool_count`). ADR-273 itself says "Holding at 9" (`:63`). Declared honestly, but it is a budget a person keeps, not a guard.

### S18: inert or undeclared controls (ruvector instances)
- **Tiny Dancer training (H3-23) has been remediated.**
  - Real backprop: `crates/ruvector-tiny-dancer-core/src/model.rs:391`, with a finite-difference gradient check (`:662`). The training loop does mean-gradient plus an Adam step (`training.rs:554-601`).
  - `save`/`load` are real safetensors (`model.rs:119`, `:201`), with round-trip tests (`model.rs:727`, `tests/review_hardening.rs:92`).
  - Landed in `e709718b`, 2026-06-15 (ADR-252), and was hardened in `f7070557`, 2026-11-04.
- **New stubs found in the same crate, at the pin (undeclared to users):**
  - `FastGRNN::quantize()` sets `self.quantized = true` and returns `Ok(())`, with `// TODO: Implement INT8 quantization` (`model.rs:463-467`). Then `size_bytes()` reports 1 byte per parameter when `quantized` (`model.rs:493`). **The stub makes the size metric show a 4× reduction that never happened.** That is a fabricated number, not just a missing feature.
  - `prune(sparsity)` validates its argument and returns `Ok(())` with a TODO (`model.rs:470-481`).
  - `UncertaintyEstimator::calibrate()` has an empty body with a TODO (`uncertainty.rs:42-45`). The calibration quantile stays hard-coded at 0.9 (`:13`).
  - `RouterConfig.enable_quantization` defaults to `true` (`types.rs:158,175`) and is read nowhere in `src/` (inert flag).
  - The crate README advertises "Conformal prediction for reliable routing" and "INT8 quantization, magnitude pruning" (`README.md:33,36`). Its example prints the shrunken size after `quantize()`/`prune(0.9)` (`README.md:236-242`).
- **db-dimension override (H3-33): fixed in source, not shipped at the pin.**
  - The fix exists: no `storagePath` now means in-memory, there is a legacy-file warning, and a dimension mismatch throws (`crates/ruvector-node/src/lib.rs:127-176`), with regression tests (`:867-903`). The last touching commit is `62c7b05a`, 2026-11-12.
  - The CHANGELOG entry is headed **`@ruvector/core 0.2.0 - Unreleased`** (`CHANGELOG.md:10-26`). It notes the change "needs native `ruvector-core-*` platform packages built from this change".
  - At the pin, `npm/packages/core/package.json:3` is `0.1.39`, and its `optionalDependencies` pin the native binaries at `0.1.35` (`:41-45`).
  - **Inference, not verified against the registry:** anyone installing from npm at the pin still gets the old silent-override behaviour.

### S21: skip-the-LLM booster
- **ADR-139 is `Proposed` (2026-04-04).** Its "210 training patterns", "<1 ms" and "10–40× faster" figures (`ADR-139:81,85,197`) are *doc-claims* with no WASM booster implementation in this repo. There is no booster crate and no WASM transform engine (grep).
- **What does exist:**
  - `crates/ruvllm/src/claude_flow/hooks_integration.rs:879-905`, `check_agent_booster`. It is a lowercase substring match against **14 phrases** for 6 intents (for example "var to const", "add logging"). It returns `(bool, intent)`, copied into `agent_booster_available` (`:566`), which **no other code in the repo reads** (grep). It performs no transform.
  - `npm/packages/ruvector/src/optimizer/tool-schemas.js:155-171`, `CACHED_PATTERNS`, which holds **10** Glob/Grep arg templates. That is not 210, and it is not a code transform.
- **Verdict:** in ruvector, the booster is a design plus a detector stub. The real booster, if it exists, lives in agentic-flow (H1 territory). The "352×" vs "<1 ms" figure conflict cannot be resolved from ruvector code, because there is nothing here to measure.

### S22: local memory substrate and retrieval receipts
- **`hooks remember`/`recall` are real.**
  - Code: `npm/packages/ruvector/bin/cli.js:5338-5385` (remember/recall), plus CRUD (`:5395+`).
  - Writes that would mix embedders are **refused, not coerced** (ADR-210; `:5357-5372`), a declared integrity behaviour.
  - **Default embedder is hash, not semantic:** `hooksUseSemanticEmbedder` returns `false` unless `--semantic`, a stored ONNX provenance, or an env flag says otherwise (`:5320-5335`). The README's quick-start examples always pass `--semantic` (`README.md:56,58`), and the README calls the hash embedder "a test double" only in the typesafe section (`:243`). **Partially declared:** a user who drops the flag gets lexical-hash recall with no notice in the hooks docs.
- **"Report which records support your answer"** is a suggested *prompt* (`README.md:91`). `recall` output carries `id`, `type`, `score` and `timestamp` but no receipt (`cli.js:5385`). Support reporting depends on the model following an instruction; nothing enforces it.
- **Retrieval receipts: declared honestly, standalone, unwired.**
  - `crates/ruvector-retrieval-receipt` (1,798 lines, 37 tests) is a workspace member (`Cargo.toml:129`), but **no other crate imports it** (grep).
  - Its own threat model (`src/lib.rs:9-27`) says: receipts are *unsigned commitments by the engine itself*; they detect mutation after issue; they do **not** protect against a dishonest engine; and they do **not** prove write-chain membership.
  - Ed25519 signing is an optional layer (`signing.rs`).
  - ADR-304 and ADR-340 both say "Proposed. Experimental crate … not wired into the default query path of any production index" (`ADR-304:5-6`, `ADR-340:5-6`). ADR-312 is Proposed (2026-08-19).
  - Nothing in the `hooks recall` path emits a receipt.
  - **For the D6 attestation question (a fact for the other workstream; no comparison drawn here):** by their own threat model, these receipts give tamper-evidence after issue, not attestation of who issued them, unless signing is used.

---

## 2. Stability profile (numbers at the pin)

| Signal | Value | Source |
|---|---|---|
| History | 4,239 commits, 2025-11-19 → 2026-11-24 (not shallow) | `git log` |
| Monthly commits | 213 · 536 · 346 · 740 · 340 · 277 · 154 · 211 · 121 · 272 · 151 · 308 · **570** (Nov 2026) | `git log` by month |
| Activity at the pin | 631 commits in the 24 days of Nov 2026; 1,046 in the last ~3 months | `git log --since` |
| Authorship | owner identities (rUv / ruvnet / Reuven / ruv): **2,301 (54%)**; bots (github-actions binary rebuilds, dependabot): **1,120 (26%)**; author "Claude": **635 (15%)**; everyone else: **183 (4%)** | `git log` |
| Co-authored-by trailers | 1,818 commits; top values "claude-flow" 1,023 and "Claude Opus 4.5" 434 | trailers |
| Distinct author emails | 40 (44 name/email pairs); about 10 meaningful external humans, the largest with 65 commits | `git shortlog` |
| Surface size | 201 crates under `crates/`; about 62 npm packages under `npm/packages` | `ls` |
| npm `ruvector` releases | **107 version bumps in 12 months**, 24 of them in Nov 2026 (0.3.29 at the pin) | `package.json` history |
| CHANGELOG coverage | 27 section headers; about 11 distinct `ruvector` npm versions documented out of 107 bumps. Three sections are "Unreleased" | `CHANGELOG.md` |
| Tags | 70 tags, per package. The latest `ruvector-v*` tag is **0.2.40 (2026-07-29)**, so every 0.3.x npm release is **untagged**. The last tag of any kind is `ofer-v2`, 2026-10-28 | `git tag` |
| Breaking changes | Pre-1.0 semver on most packages (0.2→0.3 in 2026-09). Only 1 conventional `!`/BREAKING commit, and 2 "breaking" mentions in CHANGELOG. **Breaking changes are mostly unmarked.** The one marked case (@ruvector/core 0.2.0, the dimension override) is unreleased | `git log`, `CHANGELOG.md` |
| Tests | 20,656 `#[test]`/`#[tokio::test]` attributes in `crates/`. rvAgent 1,717; tiny-dancer-core 66; typesafe-core 76; retrieval-receipt 37 | grep |
| CI | 69 workflow files. `ci.yml` runs on push to main and on PRs: check, clippy, a sharded `test` (rvAgent has its own shard, `ci.yml:172-183`), an ADR-numbering guard, and frozen weights. **`fmt` and `clippy` are `continue-on-error: true`** (`ci.yml:78,117`), so they never block. Shard timeouts were raised 180→240 min because runs hit the cap (`ci.yml:150-159`). **Pass/fail state of CI runs was not observed** (static only; no API call) | `.github/workflows/` |
| ADRs | 374 files; highest number ADR-360. Status by grep: about 76 Accepted, 79 Proposed, the rest other or unparsed | `docs/adr/` |
| ADR number collisions | **27 numbers reused across 61 files** (ADR-272 ×5; 264, 252, 194, 144 ×3; 22 numbers ×2). ADR-040/040a/040b are suffixes, not collisions. A CI guard (`scripts/adr-index.mjs --check`, ADR-316, added 2026-08-20) **freezes the existing collisions as an allowance list** (`adr-index.mjs:55-61`). Its own comment says the script "has always exited 1 … but nothing invoked it" (`ci.yml:49-50`). No collisions above 272, so growth stopped after the guard went in | `docs/adr/`, `scripts/` |
| Methodology template | `CLAUDE.md` is the generic ruflo "RuFlo V3" template (H3-34) | `CLAUDE.md` |

**Correction to H3 (harvest):** H3 gave the latest tag as `v2.2.0` (2026-04-20). There are later per-package tags up to 2026-10-28. The finding that matters is narrower: npm `ruvector` 0.3.x ships without tags.

**Reading of the profile (directional):**
- Very high velocity: about 1 npm release every 3.4 days, rising to about 1 a day in Nov.
- Mostly one human, a large share of agent-authored commits, and thin external review.
- Releases run ahead of tags and the changelog.
- Breaking changes go unmarked under pre-1.0 semver.
- Good hygiene is real but recent and partial: ADR guard, rvAgent CI shard, honest threat models in new crates.
- The **determining constraint for any T-track adoption is the pin, not the release**. Pin to a commit and audit source, because tags, npm versions and CHANGELOG do not track each other. The dimension-override case shows that a fix in source can be absent from what npm serves.

---

## 3. Cross-cutting findings (for round-2 verdicts)

1. **ADR ≠ code, in both directions.**
   - ADR-276's seven decisions: 1 is implemented (OFF). 6 are design-only in rvAgent (immutable store, measurement harness, control arm, tiers, delta consolidation, e-process). The e-process exists only on another plane (typesafe/kge).
   - ADR-273 lags its own code (masking "Planned" but shipped in the same commit).
   - ADR-139's booster has no implementation.
   - Treat every ruvector ADR as *design* until a file:line is shown.
2. **The newest code is the most honest.** retrieval-receipt's threat model, the HNSW "EXPERIMENTAL placeholder" header, and rvAgent's OFF defaults are all self-declared limits. Older crates (tiny-dancer) still ship success-returning stubs, one of which inflates a metric.
3. **Constraint-4 instances added by this audit** (none were in H3):
   - (a) `quantize()` stub and fake `size_bytes` drop.
   - (b) SONA-by-name runs inert but reports consolidations and a 1.0 success rate.
   - (c) `enable_quantization` default-true flag, never read.
   - (d) `agent_booster_available` produced and never consumed.
   - (e) hooks recall defaults to the hash embedder without saying so.

## Flags / not verified
- No execution, so "wired" means a call path exists in source, not that it runs or works.
- CI pass/fail, npm registry contents (whether 0.1.39 or 0.2.0 is actually published) and crates.io versions were not checked.
- Grep-based negatives ("no code exists") cover `crates/`, `npm/`, `packages/`, `harnesses/`, `examples/` and `scripts/`. Code generated at build time or kept in submodules would be missed.
- The ADR status counts come from a loose grep and are approximate.
- Commit history begins 2025-11-19. Earlier history, if any, is not in this repo.

## Citations
- type: repo · ref: github.com/ruvnet/ruvector@36563ffdc72bccdfcc7560093b5bf740e5bcc9fe · title: ruvector · org: ruvnet · year: 2026
- type: docs · ref: ruvector/docs/adr/ADR-276-rvagent-learning-loop-gating.md · title: rvAgent Learning Loop: Gating, Trust Tiers and Measurement · author: Cohen · org: ruvnet · year: 2026
- type: docs · ref: ruvector/docs/adr/ADR-273-rvagent-harness-reliability-floor.md · title: rvAgent harness reliability floor · author: Cohen · org: ruvnet · year: 2026
- type: docs · ref: ruvector/docs/adr/ADR-274-rvagent-context-management.md · title: rvAgent context management · author: Cohen · org: ruvnet · year: 2026
- type: docs · ref: ruvector/docs/adr/ADR-139-rvagent-claude-code-optimization.md · title: rvAgent Claude Code optimization · org: ruvnet · year: 2026
- type: docs · ref: ruvector/docs/adr/ADR-304-retrieval-receipts.md · title: Retrieval receipts · org: ruvnet · year: 2026
- type: docs · ref: ruvector/docs/adr/ADR-340-signed-retrieval-receipt-anchoring.md · title: Signed retrieval receipt anchoring · org: ruvnet · year: 2026
- type: repo · ref: ruvector/crates/{rvAgent,ruvector-typesafe-core,ruvector-tiny-dancer-core,ruvector-retrieval-receipt,ruvector-node,ruvllm}@36563ff · title: ruvector crates audited · org: ruvnet · year: 2026
- type: repo · ref: ruvector/npm/packages/{ruvector,core}@36563ff · title: ruvector npm packages audited · org: ruvnet · year: 2026
- type: docs · ref: ruvector/CHANGELOG.md, .github/workflows/ci.yml, scripts/adr-index.mjs @ pin · title: ruvector changelog, CI and ADR guard · org: ruvnet · year: 2026
