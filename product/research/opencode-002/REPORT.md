# opencode-002 REPORT: OpenCode as the primary platform

**Date** 2026-12-23. **Author** factory-curator (synthesis). **wf** `wf-v0.26-178-g3c903a1`.
**Evidence** `findings-W1.md` to `findings-W7.md`; gates `reports/gate-A-W2.md` (PASS), `reports/gate-B-W3.md` (PASS, incl. local addendum), `reports/gate-W6.md` (PASS after rework 1), `reports/gate-W5.md` (PASS, `partial`). Code and evidence: branch `research/opencode-002` @ `a1a0106`.
**Position node** #469. **Grades:** #245 (C2) stays `grade:partial`. Nothing is `proven`.

> **W2b stayed dormant.** No Claude API-key provider was added, so every Claude result in this run is on the **Claude Agent route (R1, subscription)** only. A Claude-side failure or success cannot be separated from that route.

## 1. Recommendation: dual-home, do not migrate

Claude Code stays primary. OpenCode v2.6.7 becomes a bounded second home for multi-model comparison runs.

| Model path | Ruling | Basis |
|---|---|---|
| Claude (OpenCode `claude-agent/*`, R1) | **Dual-home** | Shakedown 5/5 task, 4/5 graph, canary 5/5. Cost and wall time about the same as Claude Code (#463). Moving Claude work gains nothing and adds a pinned experimental hook and a rig-grade adapter. |
| OpenAI (`openai/gpt-6.3-astra`) | **Dual-home, attended only** | 4/6 task, 3/6 write shape. Misses are role-file vs prompt conflicts (`wf-*` stamp refusal) and per-arm `agent_id` drift. rc=1 on every OpenAI-primary root (#457). |
| Local (`ollama/qwen3:30b-a3b`) | **Park** for leader, validator and curator | 0/3, with fabricated success: PASS without running the checker, invented ids, attempted `grade:proven` (#465, #462). The platform side is clean (#460), so local can serve as specialist or primary under external structural checks only. |

**Why not migrate.** The proof-bar blocker, provider/model attribution in cycle telemetry, fails on the Claude Code baseline too (#464). Switching harness fixes nothing. The adapter is research code on `experimental.step`, pinned to v2.6.7 (UMX-4). One source serves both harnesses only for role bodies (#466).
**Why not park.** Two paths, one non-Claude, host the garage flow with independently re-run gates and a mechanical single-writer. OpenCode is the only route this run tested to the multi-model comparison that motivated the scope.

**Dissent (recorded in #469).**
1. *Park outright.* Without model attribution (#464), multi-model runs cannot be attributed in the KB, and dual-home doubles maintenance (`build_port.py` drift, plugin pin). Rebuttal: UMX-1 must be fixed for Claude Code anyway, and keeping OpenCode off the critical path bounds the cost.
2. *R1 confound.* Claude via Claude Agent carries the Claude Code runtime, so OC-C vs OC-O compares harness plus model, not model alone. A clean comparison needs R3 (W2b), which never ran.
3. *Thin n.* n = 5/5/6/3 on one small task in one day. This is hosting evidence, not research-scale quality evidence. Opus 5.5 was not run.

## 2. Parity table (W1 denominator × path)

CC = Claude Code baseline · OC-C = OpenCode Claude Agent · OC-O = OpenCode OpenAI · OC-L = OpenCode local. Source: `findings-W5.md`, confirmed by GATE W5.

| # | Feature | OpenCode verdict | CC | OC-C | OC-O | OC-L |
|---|---|---|---|---|---|---|
| F1 | Subagent types (10) | port (generated) | native | yes | yes | spawned, misused |
| F2 | Per-agent model alias | needs-enhancement | native | not exercised | not exercised | not exercised |
| F3 | Skills (23) | native | native | discovered | discovered | discovered |
| F4 | Workflow protocols | native | yes | yes | yes | read, not followed |
| F5 | `.claude/rules` | port (`instructions`) | native | configured | configured | configured |
| F6 | CLAUDE.md | native (fallback) | native | configured | configured | configured |
| F7 | 8 hook events → Unimatrix | port + needs-enhancement (no transcript) | native | yes | yes | yes |
| F8 | MCP server | native local / no-equivalent remote-pinned | yes | yes | yes | yes (calls malformed) |
| F9 | Nested spawning | native, needs-enhancement (always background) | yes | yes | yes | ordering violated 3/3 |
| F10 | Permission mode | native, stronger (single-writer mechanical) | prompt-only | enforced | enforced | enforced |
| F11 | `gh`/git | native | — | — | — | — |
| F12 | Transcript reading (`opcost`) | needs-enhancement (SQLite reader) | native | partial | no | no |
| F13 | Model / effort | native | yes | yes | yes | yes |

Tally: 7 native, 3 port, 4 needs-enhancement, 1 no-equivalent. Empty cells: F11 not exercised on any path (`—`); F2 not exercised.
Gate outcomes per path: GATE A (delivery, 4 cases) PASS on Claude Agent and OpenAI (#453). GATE B (depth-3 nesting) PASS on all three paths (#468, #460). W6 isolation PASS, with credential isolation an owner blocker (#459, #461).

## 3. Unimatrix enhancement backlog (ranked; findings only, #467)

No `dug-21/unimatrix` Issues were opened. That is an owner decision.

| Rank | Item | Blocks migration | done_when |
|---|---|---|---|
| 1 | UMX-1 model/provider attribution | **yes** | A cycle on each path (CC, OC-C, OC-O, OC-L) shows `provider` and `model` in `context_cycle_review` equal to the hook values, including an id with `:`. A missing `model_id` is recorded as `unknown`. |
| 2 | UMX-2 harness-agnostic cycle telemetry | **yes** | An OpenCode leader → 3 specialists run lists every child in `agents_spawned` with its parent link from a harness-neutral field, plus non-zero usage content. CC gives the same shape. |
| 3 | UMX-3 slug-scoped credentials | **yes** for dual-home or multi-repo | The testplatform token on the live URL returns an auth error. Revoking one slug leaves the others working. |
| 4 | UMX-4 supported native v2 OpenCode adapter | yes (maintainability) | The four-case canary passes on 2 providers. It re-injects after in-step auto-compaction, keeps one block per session within a budget, writes hook events to the store, and fails loudly on a hook-contract change. |
| 5 | UMX-5 delivery accounting | no | One server record joins `retrieval_id`, entry ids, the delivery receipt and `provider/model`. Undelivered retrievals are visible. |
| 6 | UMX-6 near-duplicate refusal | no | The refusal returns the existing id and score. An explicit override flag stores run-distinct template entries. |
| 7 | UMX-7 write idempotency key | no | A repeat key returns the original id. A kill-in-flight rig gives exactly one entry per key in 3/3 reps. |
| 8 | UMX-8 system edges across runs | no | An `origin: system` flag is filterable. A scope fence gives 0 cross-arm system edges. |
| 9 | UMX-9 PII filter vs paths | no | Digit-heavy absolute paths in `proven_by`/`cites` are accepted. Real phone numbers are still flagged. |
| 10 | UMX-10 cert SAN | no | OpenCode `type:"remote"` with a bearer token connects and lists `context_*` tools. |
| 11 | UMX-11 test-slug categories | no | A W5 curator writes `capability`/`technology`/`finding` without remapping. |

The 60 writes/hour per `agent_id` limit is deliberate design, not a backlog item. Counter-case: UMX-1 and UMX-2 also fail the Claude Code baseline, so they argue for fixing Unimatrix first, not for choosing a harness.

## 4. Cost and benefit

**Per run, measured in W5** (W4's $5/run figure was an illustrative Opus estimate and is replaced here):

| Path | Task PASS | Wall | Cost per run |
|---|---|---|---|
| CC sonnet-5-6 | 5/5 | 86–108 s | $0.30–0.44 list-equivalent (subscription) |
| OC-C sonnet-5-6 | 5/5 | 92–118 s | $0.32–0.44 list-equivalent from tokens; OpenCode reports $0 |
| OC-O gpt-6.3-astra | 4/6 | 119–145 s | $0 reported (subscription); about 45k in / 320k cache-read / 4.5k out |
| OC-L qwen3:30b-a3b | 0/3 | 421–1329 s | $0 marginal; owner hardware (attested) |

These are list equivalents or subscription $0, not measured spend. R1 debits plan limits that are shared with daily work. Per-session vendor-side attribution is coarse (W4).

**Engineering cost.** The rig code is roughly 400 lines for the W2 plugin and drivers, about 970 for W3 (including the local rig), and about 660 for the W5 port generator, plugin and drivers. All of it is research grade and pinned to v2.6.7's experimental hook. Keeping dual-home running means maintaining `build_port.py` (frontmatter and permissions drift separately from the role bodies), the injection plugin across OpenCode releases, and model-alias mapping.

**Benefit.** A Claude vs non-Claude comparison on identical garage flows, which was impossible before this run. Single-writer enforced by permissions rather than by prompt. The local path ruled out for control roles at low cost.
**Net.** Dual-home is worth it as an attended comparison bench. Migration is not worth it: equal Claude results, a higher maintenance surface, and the blocking gaps sit in Unimatrix either way.

## 5. Staged dual-home plan

1. **Stays on Claude Code:** every factory run, the leader, curator and validator, all live-store writes, and #66 telemetry. No change.
2. **First to OpenCode:** attended comparison runs against the **testplatform** slug only, OC-C plus OC-O, using the generated port. Each concurrent arm gets its own descriptive `agent_id`.
3. **Before any live-store use from OpenCode:** UMX-3 (scoped token), UMX-1 and UMX-2 verified on both harnesses, and the `wf-*` and `agent_id` conflicts in the role files harmonised for non-Claude models.
4. **Before revisiting migrate:** UMX-4 shipped and versioned, a shakedown that exercises resume and compaction, W2b (R3) activated as a clean Claude control, and Opus 5.5 run.
5. **Rollback point:** OpenCode holds no unique state. Removing `opencode.json` and the generated `.opencode/` agents restores Claude Code only. Testplatform nodes tagged `run:ocw5*` can be discarded.

## Nodes this run

Findings: #446 #447 #449 #450 #453 #455 #456 #457 #458 #459 #460 #461 #462 #463 #464 #465 #466 #467 #468 (corrects #454), position #469. Technology: #451 (`partial`), #452 (`partial`). Capability #245 stays `partial`.
