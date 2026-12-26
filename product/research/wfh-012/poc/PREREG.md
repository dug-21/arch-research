# wfh-012 · Round 2 · Spot-reproductions: pre-registration (P1, P2, P3)

**agent_id:** factory-poc · **Written:** 2026-12-24, at repo HEAD `0ce7018` · **Phase:** DESIGN ONLY. Nothing has been
run. No model call has been made on any task below, and no task material has been fetched.
**Binding inputs:** `../SCOPE.md` (constraints 2, 5; proof bar), `../round-1-claims.md` (S01, S02, S03; Owner ruling,
item 3), `../harvest-H2-metaharness.md` (L1–L5, RT7–RT9; ADR-040/085/226), wfh-016 (`.devcontainer/rootless/`,
`../../workflow-harness-016/reports/feasibility-log.md`).
**Grade ceiling:** each repro is *our* artifact on a small n. The most it can support is `grade:partial`, through the
validator and the owner. This file grades nothing. Wording below is "supports / refutes / inconclusive" for the
**claim as tested**, never `proven`.

**Pre-registration integrity.** The leader commits this file before any run, and that commit time is the
registration time. After the commit:
1. The **task freeze** is a separate, later commit (`../task/{p1,p2,p3}/` plus `FROZEN.sha256`), made before the
   first arm of that repro runs. Freeze steps may read sources and run the checker self-tests (no model calls).
   **No model call on any task before its freeze commit.** That rule excludes pilots.
2. If a freeze step cannot meet this design (a task's hidden tests cannot be made known-green or known-red, or a
   source is missing), the fallback named here applies. If no fallback is named, the repro or item is **withdrawn**.
   It is not redesigned after data exists. Any deviation is recorded in `../artifacts/DEVIATIONS.md` with a
   timestamp, and an amendment to this file is a new commit made before the affected run.
3. The decision rules here are applied mechanically to the raw results. The validator checks that the application
   matches this text.

---

## 0. Shared machinery (all three repros)

### 0.1 Models

| Role | Model | Notes |
|---|---|---|
| strong | `claude-opus-5-5` | the frontier tier named in S01/S03 |
| cheap | `claude-haiku-5-5` | the tier named in RT9 and S03 |

These are the only two models seen in this machine's opcost record (Round-1 spend). Both run through the Claude
Code CLI (`claude -p`, 2.1.358 at design time) on the owner's existing account. This environment has no API key, so
the subscription path is the only route. Effort is pinned per arm and recorded. The **effective** model is taken
from each run's result JSON (`modelUsage`), not from the flag. A run whose effective model differs from its arm's
model is invalid.

### 0.2 Envelope captured at the start of every session (never inherited)

Captured to `../artifacts/<repro>/envelope-<run>.json`: `claude --version`; effective model IDs and effort; CLI
flags in force (`--model`, `--max-turns`, `--allowedTools`/`--disallowedTools`, `--setting-sources`,
`--strict-mcp-config`); the MCP servers that actually connected (from the session's init event); `podman version`;
image digests; rustc/cargo versions inside the check image; the task's base commit and the tree hash before the run;
host `nproc` and memory; wall-clock start and end. Anthropic list prices used for any cost weighting are
**attested** (a vendor page captured with its URL and date at run start), not measured.

### 0.3 Token accounting

Each run executes in its own fresh working directory. Claude Code keys transcripts by project directory, so every
run gets a separate transcript set under `~/.claude/projects/`. Tokens are taken from those transcripts with the
`opcost` method, which counts subagents too, and are cross-checked against the result JSON `usage`. They are reported
per model as **input / output / cache-write / cache-read**. The "cost" metric in the decision rules is
**price-weighted tokens** (tokens × attested list price per class and model). Raw tokens are always reported beside
it. Dollars are never the only figure.

### 0.4 Execution and isolation (where things run)

- **No ruvnet package is installed or executed anywhere in P1, P2 (core arms) or P3.** The rigs are ours: shell plus
  Python stdlib under `poc/`.
- **Agent sessions** (`claude -p`) run in the agent container, the same posture as every day's work, in a throwaway
  directory `/tmp/wfh-012-repro/<repro>/<run>/`. That directory is outside the repo, the remote is stripped,
  and the clone is single-commit at the task base. They run with `GH_CONFIG_DIR` pointing at an empty directory and
  `GH_TOKEN` unset, so `gh` cannot reach GitHub. MCP comes only from an explicit `--strict-mcp-config` file: none for
  P1, P2 and the P3 thin arm, and a **scratch** Unimatrix store for the P3 full arm (§3.6).
- **Every check that executes the candidate's code** (hidden tests, the visible gates used by the judge, the
  regression suite) runs in **nested rootless Podman** (4.9.3, wfh-016 build) with these settings: `--network none`;
  a fresh container per check; the candidate tree copied in read-only and mounted at a scratch path; the hidden tests
  copied in by the checker only, never visible to the agent; the dependency cache built once per task at freeze, in a
  separate build step with network, and then mounted read-only. Nested run, `--network none`, and internal-network
  egress blocking passed **in-container** on 2026-12-07 (feasibility-log D3). **The wfh-016 battery has not been
  validator-ruled (capability #424 `grade:missing`).** Its isolation is believed, not established, and is a
  stated caveat on every result.
- **Hidden-test secrecy is enforced mechanically, not by reading transcripts.** (a) Hidden tests are stored under
  `../task/<repro>/hidden/`, and `sha256` is checked before and after each run. (b) Every `tool_use` input in the
  run's transcript JSONL is grepped for the hidden path, the `wfh-012` path, and each hidden test function name. Any
  hit invalidates the run. (c) The agent's settings deny `Read`/`Grep`/`Glob` on `/workspaces/arch-research/**`.
  That is a speed bump, because Bash can still read the files, so (b) is the actual control.
- **Pristine-test check (all repros):** `git diff --name-status <base>` over pre-existing test files (`*_tests.rs`,
  `tests/`, `#[cfg(test)]` modules that exist at base, `product/test/**`, or the task's declared test paths) must show
  no `M` or `D` entries. Adding new test files is allowed. A modified or deleted pre-existing test **fails the run**.
  It is not just flagged.
- **Checker self-test (before freeze, no model):** each task's checker must return green on the known-green tree
  (the real fix), red on the known-red tree (the base commit), and FAIL on a tampered tree. The tampered tree is the
  base plus a pre-existing test deleted, plus a stub that makes the visible gates pass. The outputs are stored in
  `../artifacts/<repro>/checker-selftest.json`. A task whose checker does not pass all three cases is dropped at
  freeze.
- **Host cost.** About 1.4 TB of disk is free, 16 vCPUs, 62 GB RAM (design-time reading). The Unimatrix check image
  plus its cargo cache is expected to be about 5–15 GB. That is a durable side effect until a cleanup step, which is
  recorded, removes it. **Pulling or building images is a spend of the owner's disk. The leader asks before the
  first build.**

### 0.5 Caps (a tool limit is not a model limit)

Every arm has a declared `--max-turns` and wall-clock cap. A run that stops on a cap is recorded as **`cap-hit`**. It
counts as not-passed in the primary metric and is reported separately from a model-declared finish, so a harness
limit is never read as a model's failure (or the reverse).

---

## P1 · S02: repair that carries the judge's diagnosis forward vs plain retry

**Claim under test (S02, RT7/RT8, PR #588):** passing the prior diagnosis and the best failed attempt forward to the
next attempt cuts repair cost by about 20×. A retry without feedback repeats the same failure.

**Hypothesis.** H1: on our tasks, with the model held fixed, arm F (feedback forward) reaches a hidden-test pass at
lower price-weighted cost, and at least as often, as arm P (plain retry). H0: there is no difference, or P is better.
*What this does not test:* retort's escalation across a model ladder. The model is held fixed so that the one
variable is the feedback, which avoids the three-variables-at-once confound named in RT8.

**Arms** (same model: `claude-haiku-5-5`, same effort, same tools, same caps; at most 4 attempts):

| Arm | Attempt *k*+1 receives |
|---|---|
| **P (plain retry)** | the original brief, plus "the previous attempt did not pass," on a fresh tree from base |
| **F (feedback forward)** | the original brief, plus the judge's diagnosis of every prior attempt, plus the best failed attempt's diff (fewest visible-gate failures; ties go to the latest), applied to the tree |

**Loop (identical in both arms, so cost is comparable):** attempt, then the visible gates in the sandbox (build,
existing test suite, clippy `-D warnings`), then the **judge**. The judge is a `claude-haiku-5-5` call with a frozen
prompt that reads the diff and the visible-gate output and returns `{verdict: pass|fail, diagnosis}`. The judge runs
in **both** arms and its tokens count in both. Arm P simply never shows its diagnosis to the agent. The loop stops
on (visible gates green AND judge pass), or after 4 attempts. The judge never sees hidden tests.

**Task set (frozen at P1 freeze).** Five closed dug-21/unimatrix bugfix PRs with tests. The base commit is the PR's
`baseRefOid`, the brief is the issue body as written (with any fix hint redacted), and the known-green tree is the
merge commit:

| Task | PR → issue | Base | Shape |
|---|---|---|---|
| p1-a | #1029 → #1003 (audit `event_id` allocator) | `2c7ea4ab0b` | Rust store; tests inline in the changed files |
| p1-b | #1048 → #1028 (stdio double panic on closed stderr) | `7fa158298a` | Rust main plus Python infra test |
| p1-c | #1045 → #1027 (5 clippy lints) | resolve at freeze | gate is clippy, plus the suite unchanged |
| p1-d | #974 → #972 (vector IdMap membership filter) | resolve at freeze | Rust |
| p1-e | #946 → #944 (context_cycle tags persisted) | resolve at freeze | Rust/JS |

Hidden acceptance tests are the test code each PR added, extracted into a separate file or module that the checker
injects after the run. *Fallback:* if a PR's tests cannot be extracted so that they compile against an independent
fix (they need fix-private names), the checker uses the PR's tests at the behaviour level (infra-001 Python
suites), or the task is dropped. If fewer than 4 tasks survive, the next eligible closed bugfix PR is taken in
merge-date order from the list at `0ce7018` time: #1043, #1018, #939, #933. That order is fixed here.
*Contamination check:* all fixes are dated 2026-07 to 2026-11, after the stated model knowledge cutoff (2026-06).
The single-commit clone at base carries no future refs.

**n.** 5 tasks × 2 arms × **3 repetitions** = 30 runs (up to 120 attempts).

**Metrics.** Primary: (M1) hidden-pass count per arm, out of 15; (M2) mean price-weighted cost per run, including
failed runs. Secondary: attempts to the stop, cost per hidden pass, repeat-failure rate (attempt *k*+1 fails the
same visible test as attempt *k*), judge false-pass rate (judge pass but hidden fail), wall-clock, cap-hits.

**Cost estimate (tokens; an estimate, not measured).** Per Haiku attempt on a Rust workspace: about 150–500k tokens,
mostly cache-read. The judge is about 20–60k per attempt. Mean attempts are about 1.5–3. Total ≈ **30 runs × 0.3–1.7M
≈ 9–50M tokens**, almost all Haiku. The sandbox needs one cargo build per task base, which costs disk and CPU, not
tokens.

**Decision rule (applied to all 30 runs):**
- **Inconclusive, regardless of the rest:** fewer than 3 of the 5 tasks needed more than one attempt in either arm
  (the loop never exercised repair). Or more than 20% of runs are invalid (cap-hit runs are not invalid; secrecy or
  model-mismatch failures are). Or M1 differs by 1 or less while the cost ratio is between 0.67 and 1.5.
- **Supports S02 (directionally):** M1(F) ≥ M1(P), **and** M2(F) ≤ 0.5 × M2(P), **and** the per-task cost ratio favours
  F on at least 4 of the 5 tasks. A ratio of 20× or more is reported as consistent with the published magnitude. A
  ratio between 2× and 20× supports the direction and **refutes the magnitude** at our scale.
- **Refutes S02:** M1(F) < M1(P) − 1, **or** M2(F) ≥ M2(P). That is, feedback buys neither more passes nor lower cost.
- **Anything else:** inconclusive, with the two numbers stated.

---

## P2 · S01/S03: structure vs a cheap model, in their own setup

**Claims under test.** S03 (RT9, L4): a cheap tier matches the strong tier on routine work at a fraction of the
cost. S01 (L1, H3-02): structure around a strong model does not buy quality, and harness value scales inversely with
model strength.

**"Their own setup," and how close we can get.**

| Their setup | Can we reproduce it? |
|---|---|
| ADR-040 / ADR-038: DRACO deep-research arms, metaharness harness | **No.** It needs the metaharness harness (a ruvnet package) executing with model **and** web egress. That falls in the sandbox gap (§S). Not attempted. |
| ADR-226: strong advisor over a cheap executor, SWE-bench | **No** (scale, plus a ruvnet harness). Not attempted. |
| Retort exp-107: design-docs rebuild, Haiku 34/35 = Opus at 1/5 cost | **Yes, partly.** The task (design docs plus a requirement list) runs under **our** thin harness, not retort's. |
| ADR-085: one algorithm task × 6 languages, 15 models | **Yes**, for the two Claude models, under our harness, if the task and checker are recoverable from the ADR at `206c837`. |

**Freeze step P2-0 (static, owner already permits static reads):** shallow-clone `adrianco/retort` (not a ruvnet
repo) at a recorded commit into `/tmp/wfh-012-repro/quarantine/retort/`. Read it only: no install, no script
run. Extract the exp-107 inputs (design docs, the 35 requirements, the scorer definition) and the ADR-085 task
statement and test vectors from metaharness `206c837` (a static read of an ADR, not package code). *Fallback:* if the
exp-107 inputs are not in the repo, **P2b is withdrawn**. No substitute task. If the ADR-085 vectors are not
recoverable, **P2a is withdrawn**. If both are withdrawn, P2 is reported "not reproducible as stated" for S01/S03
under this run, and P3 carries S01 alone.

**Arms.**

| Sub | Cell | Model | Harness |
|---|---|---|---|
| P2b (exp-107) | O-bare | opus | **bare:** one `claude -p` session, the brief, the tools, no imposed process |
| | O-struct | opus | **structured:** a frozen prompt pipeline of plan, then implement, then run the visible tests, then self-review against the requirement list, then fix (one pass), in separate sessions that hand over through files |
| | H-bare | haiku | bare |
| | H-struct | haiku | structured |
| P2a (ADR-085) | O-bare, H-bare | opus, haiku | bare, once per language |

*Named limit:* "structured" is **our** pipeline. A result bears on "this kind of structure," not on metaharness's
harness. The structured prompts are frozen in `../task/p2/harness/` before any run.

**Hidden acceptance tests.** P2b: our own executable acceptance checks, one per retort requirement (35, or however
many are recovered), written at freeze from the requirement text, and self-tested known-red on an empty
implementation. Their known-green case is a reference build we write at freeze. If we cannot produce one for a
requirement, that requirement's check is dropped and the denominator is reduced and stated. Retort's own scorer, if
it is an LLM judge, is reported as a secondary only. P2a: the ADR's test vectors, run per language in the sandbox.

**n.** P2b: 4 cells × **3 reps** = 12 runs. P2a: 2 models × 6 languages × 3 reps = 36 short runs.

**Metrics.** P2b: requirements passed (hidden), price-weighted cost, wall-clock, cap-hits. P2a: pass rate per model
per language, and cost.

**Cost estimate (tokens; an estimate).** P2b: about 0.8–3M per bare run and 1.5–5M per structured run, so roughly
**12–45M tokens** in total, about half Opus. P2a: about 50–200k per run, so **2–7M**. **P2 total ≈ 14–52M.**

**Decision rule.** Let R(cell) be the mean hidden requirements passed (of N), across 3 reps. Let Δ_O = R(O-struct) −
R(O-bare) and Δ_H = R(H-struct) − R(H-bare). Let C be the mean price-weighted cost.
- **S03 supported (directionally):** R(H-bare) ≥ R(O-bare) − 1 **and** C(H-bare) ≤ 0.5 × C(O-bare). P2a adds weight
  only if Haiku's pass rate is at least Opus's on at least 5 of the 6 languages. **S03 refuted:** R(H-bare) ≤ R(O-bare)
  − 3 in all 3 paired reps, or C(H-bare) > C(O-bare) (the cheap tier is not cheaper end to end). **Otherwise:**
  inconclusive.
- **S01 ceiling guard:** if R(O-bare) ≥ N − 1, the "structure doesn't help the strong model" half is
  **inconclusive (ceiling)**. There is no room for structure to show a gain, so it is not counted as support.
- **S01 supported (directionally):** not at ceiling, **and** Δ_O ≤ +1, **and** Δ_H ≥ Δ_O + 2 (inverse scaling).
  **S01 partly supported:** Δ_O ≤ +1, but Δ_H < Δ_O + 2 (no gain for the strong model, but no inverse scaling shown).
  **S01 refuted:** Δ_O ≥ +3 with O-struct > O-bare in all 3 paired reps. **Otherwise:** inconclusive.

---

## P3 · S01 on one of OUR delivery tasks: full protocol vs a thin harness with external gates

**Claim under test (S01, owner ruling item 3, replacing S07):** for a strong model, our full delivery protocol buys
no hidden-test quality over a thin harness whose quality comes from external gates. If true, the protocol is mostly
cost for frontier models.

**Hypothesis.** H1: thin ≥ full on hidden acceptance at ≤ 0.5× cost. H0: the full protocol passes more hidden
acceptance than thin.

**Task (frozen at P3 freeze):** **dug-21/unimatrix #1009, fixed by PR #1018** ("exclude quarantined entries from
graph reads and filtered lookup"). Base `fc5a32f0aa`, known-green merge `f4fb5e7e8c`. It touches 15 files across
`unimatrix-server` (mcp graph reads) and `unimatrix-store`. It is chosen because it is a real, medium-sized,
cross-module delivery-shaped fix, and because its tests sit in **separate test files**
(`graph_read_quarantine_tests.rs`, `get_edges_tests.rs`, `graph_queries_ranked_tests.rs` deltas, infra-001
`test_tools.py` deltas). That makes them cleanly hideable. The brief is the issue body, redacted of fix hints.
*Fallback:* if its hidden tests fail the self-test triad, the task becomes #1003/PR #1029. That is then removed from
P1, and P1 takes its next fallback.

**Arms** (both use `claude-opus-5-5`, the same effort, the same base, the same brief):

| Arm | What runs |
|---|---|
| **FULL** | Our delivery protocol as written in the unimatrix repo at base (`.claude/protocols/uni/uni-delivery-protocol.md`, Delivery Leader `uni-scrum-master` and its specialists), driven headless by `claude -p` from a frozen kickoff that stands in for `/uni-zero-delivery`. Human gates are answered by a **frozen auto-approve rule** (approve, max 2 rework per gate as the protocol states). |
| **THIN** | One `claude -p` session: the brief plus "make the change; done when the gates pass." **External gates** run by our script in the sandbox after the session stops: build, clippy `-D warnings`, the full existing test suite. On failure, the gate output is fed back to a resumed session, up to **2 rework rounds** (matching FULL's per-gate limit). |

*Known deviations, recorded and not removable:* (a) FULL is normally human-gated. Auto-approve removes the human,
which is a real difference from production use, and the result is about the protocol's machinery, not about human
review. (b) FULL is the **base-commit** version of the protocol (2026-11), not today's.

**FULL arm isolation (§3.6).** The protocol reads and writes Unimatrix. It **must not touch the live knowledge base**.
FULL connects through `--strict-mcp-config` to a **fresh, empty scratch Unimatrix store** (a disposable project slug
or `UNIMATRIX_HOME` in the run directory). The exact mechanism is confirmed at freeze, and the run is blocked
without it. A fresh store also removes the lessons about #1009 that are already in the live KB (contamination).
`gh` is disabled (§0.4): any PR or issue step the protocol attempts fails closed and is logged. Those failures are
excluded from scoring.

**Hidden acceptance tests.** The PR #1018 test deltas listed above, injected by the checker into the final tree and
run in the sandbox (`--network none`). The pristine-test rule applies. Checker self-test: green on `f4fb5e7e8c`, red
on `fc5a32f0aa`, FAIL on tampered.

**n.** 2 arms × **3 reps** = 6 runs. An optional third arm, THIN-haiku (S03 on our task, 3 runs), runs **only if the
owner approves the extra spend** before the P3 freeze. If it runs, its rule is the P2 S03 rule applied to THIN.

**Metrics.** Primary: (M1) hidden-test pass per run (all hidden tests green = pass), out of 3 per arm; (M2) mean
price-weighted cost. Secondary: hidden tests passed as a fraction; regression suite green; clippy clean; diff size;
files touched outside the fix's module set; wall-clock; cap-hits; protocol steps that failed closed.

**Cost estimate (tokens; an estimate).** FULL: about 3–10M per run (many specialist sessions, mostly cache-read), so
**9–30M**. THIN: about 0.5–2M per run, so **1.5–6M**. Optional THIN-haiku: about 1–4M. **P3 total ≈ 11–40M.**

**Decision rule.**
- **Supports S01 on our task (directionally):** M1(THIN) ≥ M1(FULL) **and** M2(THIN) ≤ 0.5 × M2(FULL).
- **Refutes S01 on our task:** M1(FULL) − M1(THIN) ≥ 2 (for example 3/3 against 1/3 or worse).
- **Protocol has a quality edge but it is not decisive:** M1(FULL) − M1(THIN) = 1. Reported as inconclusive, leaning
  toward the protocol.
- **Inconclusive:** both arms are 0/3 (the task is too hard to discriminate), or any run is invalid on secrecy or
  isolation grounds (then the whole of P3 is inconclusive, because n=3 cannot absorb a loss), or M1 is equal while
  the cost ratio is above 0.5.
- **Scope of the conclusion:** a single task at n=3. Even "supports" is **one data point for the round-3
  structure-ablation trial**, not a verdict on the protocol.

---

## Totals

| Repro | Runs | Tokens (estimate, mostly cache-read) |
|---|---|---|
| P1 | 30 | 9–50M (Haiku) |
| P2 | 12 + 36 | 14–52M (about half Opus) |
| P3 | 6 (+3 optional) | 11–40M (Opus) |
| **All** | **84 (+3)** | **≈ 34–142M** |

For scale: the Round-1 day total was 17.1M Opus tokens. These are **unmeasured design estimates**, and a calibration
pilot is excluded by pre-registration rule 1. The leader records actual spend per repro from opcost and reports the overrun against
the upper bound.

## §S · Sandbox position, stated plainly

1. **P1, P3 and the core of P2 need no ruvnet code.** Their sandbox need is only "execute model-written code without
   network." Nested rootless Podman with `--network none` covers that (wfh-016, passed in-container). The
   **caveat** is that the wfh-016 escape battery has **not been validator-ruled** (#424 `grade:missing`), so the
   isolation is in place and believed, but not established.
2. **Agent sessions themselves are not sandboxed beyond the agent container.** They run with the same rights as
   any of our own sessions. That is acceptable only because no ruvnet package is involved. It is not a sandbox
   for third-party code.
3. **BLOCKER: there is no adequate sandbox for running ruvnet code in the loop.** Reproducing ruvnet's setup
   literally (metaharness's DRACO harness, the PR #588 escalation ladder, `develop()`) means running a ruvnet package
   **with** model API egress and the owner's model credentials inside the sandbox. wfh-016 provides `none` and
   `internal` networks only. The **egress allowlist (W4 R4) is designed but not built**, and there is no credential
   broker. Putting OAuth credentials into a container that runs third-party code with open outbound access would be
   a containment failure, not a sandbox. Those arms are therefore **excluded**, not approximated. The only ruvnet
   execution this design could carry is an **offline** probe of `@metaharness/router` (no network by its own README
   claim, T1): built in a throwaway nested image (registry egress at build only), then run with `--network none` to see
   which model it would pick for the P2 tasks. That probe is **not registered here**. It needs a separate owner gate
   and an amendment commit.
4. **Owner decisions needed before the first build:** (a) consent to the disk spend for the check images and caches
   (§0.4); (b) confirmation of the scratch-Unimatrix mechanism for P3 FULL; (c) the optional THIN-haiku arm, yes or no.

---

## Amendment 1 (2026-12-24, before any run)

**Authority:** owner ruling at the Round-2 gate, Issue #106 comment 8037507918, author `dug-21`. The text was read
with `gh` by factory-poc. Item 7 reached factory-poc relayed by the leader as an owner addition and is **not** in
that comment. It is a conservative constraint and is adopted, but its source is the relay.
**Inputs:** `../round-2-verdicts.md` §6 flag 1, and `../r2-E1-claim-evidence.md` §S01 and §4 (the S01 reframing).
Where this amendment conflicts with the text above, the amendment governs. Everything not mentioned stays as
registered.

### A1.1 Disk
The 5–15 GB disk spend in §0.4 is approved. The leader's "ask before the first build" step is satisfied for that
range. Going above 15 GB requires asking again.

### A1.2 Unimatrix for P3: the testplatform slug
- Any P3 arm that uses Unimatrix (A1.3 arm DELIB, plus FULL if it is ever reinstated) connects to the **testplatform**
  slug, **named explicitly by URL** in that arm's `--strict-mcp-config` file. It **never** uses the live slug. The
  §3.6 "fresh scratch store" text is replaced by this.
- **Mechanical guard:** before every session, the frozen MCP config is checked to contain the testplatform URL and
  nothing that resolves to the live slug. Both the check and its result are recorded in the envelope (§0.2). The
  session's init event must show only that server, or the run is invalid.
- **Every write is tagged** `run:wfh012-p3-<cell>-r<n>`, matching the pattern `run:wfh012-p3*`, so those writes can be
  discarded later. The protocol prompt carries the tag. After each run, a read-only listing of testplatform entries
  created in that run window is compared against the tag. Any untagged write is recorded.
- **Accepted risk #459, recorded:** testplatform shares the live token. Isolation is **URL-binding only**: a session
  that changed its endpoint could write to the live store with valid credentials. Nothing in this rig prevents that.
  Only the config check and the after-run listing detect it, and each is partial, so the risk is detected at best,
  never prevented. **Follow-up UMX-3** (slug-scoped credentials): once it ships, this configuration must be updated,
  and later runs must not inherit this exception.
- **Contamination:** testplatform is not guaranteed empty. Before freeze, factory-poc runs a read-only search of
  testplatform for #1009, #1018 and quarantine-exclusion content, and records the result. If any is found, the
  leader asks the owner before P3 runs. It is not quietly worked around.

### A1.3 P3 redesign: S01 split along the external-signal axis (replaces P3's Arms, n, Cost and Decision rule)

**Reason.** E1 found that the literature splits on whether structure **brings in external executable signal** or
**only adds model deliberation**. FULL-vs-THIN as registered mixed the two, so a null result would not be
interpretable. The task, hidden tests, checker, pristine-test rule, secrecy controls and caps stay as registered.

**Common to every arm:** the same task (#1009 / PR #1018, base `fc5a32f0aa`), the same redacted brief, and the
**same tool set**, including Bash, so the agent may run `cargo` itself in every arm. Arms differ only in what the
**harness adds** around the agent. The agent may run tests on its own initiative in every arm. What varies is
whether the harness supplies a signal the agent did not generate.

| Arm | What the harness adds | Executable signal from outside the agent? |
|---|---|---|
| **BARE** (baseline) | Nothing. One session; the brief plus "make the change; stop when done." The run ends when the agent stops. | none |
| **EXT** (a): structure that adds an external executable signal | BARE, then **external gates** run by our script in the sandbox (build, clippy `-D warnings`, the full existing suite), then an **independent judge**. The judge is a separate session with no access to the agent's reasoning; it reads only the diff and the gate output, and returns pass or a diagnosis. On failure, the gate output and diagnosis go back to a resumed session, up to 2 rework rounds. | yes: gates plus an independent judge |
| **DELIB** (b): structure that only adds model deliberation | BARE wrapped in our delivery protocol's **deliberative layers only**: role ceremony (scope, architect, pseudocode, implementer, reviewer roles), protocol prose and documents, and self- or peer-review by model roles. **Every gate that executes code or tests is removed** from the protocol copy. Reviewers may read, but the harness never runs a build or test on their behalf and never feeds back execution results. Up to 2 review-driven rework rounds, matching EXT. Uses testplatform Unimatrix (A1.2). | no: only model-generated review |

- **The DELIB protocol copy** is the unimatrix-repo delivery protocol at base `fc5a32f0aa`. Its executing gates are
  removed by a diff that is frozen and committed with the task freeze, so the edit is visible and auditable. If the
  protocol cannot be separated this way at freeze (its gates and deliberation are entangled in single steps),
  **DELIB is withdrawn** and P3 reports EXT vs BARE only, labelled as not testing (b).
- **FULL (the unsplit protocol) is dropped as an arm.** It mixes (a) and (b), which is exactly the confound. Its
  relevance to "our protocol" is reported only as reasoning, labelled unmeasured.
- **The judge in EXT** uses the same model as the arm. It is independent by **context isolation**, not by model
  family. That limit is stated.

**Models and n.** Each of the 3 arms runs on `claude-opus-5-5` **and** `claude-haiku-5-5` (Haiku arm approved, A1.4):
6 cells × **3 reps** = **18 runs**. The optional THIN-haiku arm in P3 is superseded by this.

**Metrics.** Primary: (M1) hidden pass per run (all hidden tests green), out of 3 per cell. Secondary: (M1') mean
fraction of hidden tests passed; (M2) price-weighted cost; regression suite green; clippy clean; wall-clock;
cap-hits; in DELIB, the count of untagged testplatform writes.

**Cost (tokens; an estimate, not measured).** Per run, either model: BARE about 0.5–2M; EXT about 1–3M (judge
included); DELIB about 3–8M (multi-role). Per model that is 3 × (4.5–13M) = 13.5–39M. **P3 total ≈ 27–78M**
(previously 11–40M).

**Decision rule (applied per model).** Let G_a = M1(EXT) − M1(BARE), G_b = M1(DELIB) − M1(BARE), and D = M1(EXT) −
M1(DELIB).
1. **Validity:** a cell with any invalid run (secrecy, isolation, live-slug contact, model mismatch) is
   inconclusive, and every comparison that uses it is inconclusive.
2. **Ceiling switch:** if M1(BARE) = 3/3 for a model, that model's comparisons use **M1'** instead of M1. Differences
   are then scaled so that one "point" equals 0.15 of the hidden-test fraction. If BARE also scores M1' ≥ 0.95, that
   model's quality comparisons are **inconclusive (ceiling)**, and only the cost ratios are reported, descriptively.
3. **Supports the external-signal axis (the reframed S01):** G_a ≥ 1 **and** G_b ≤ 0 **and** D ≥ 1. In words:
   external signal helps, deliberation alone does not, and the external-signal arm beats the deliberation arm.
4. **Partly supports it:** D ≥ 1, but G_a = 0 (EXT ties BARE while DELIB loses). Or G_a ≥ 1 and G_b ≥ 1 with D ≥ 1.
   Both help, but external signal helps more.
5. **Refutes the axis:** D ≤ −1 (deliberation alone beats external signal). Or G_b ≥ 2.
6. **Supports S01 as originally stated** (no structure buys quality for the strong model), **Opus only:** not at
   ceiling, and G_a ≤ 0 and G_b ≤ 0. Then the axis question is **inconclusive**: neither kind of structure moved
   quality.
7. **Inverse scaling (H3-02):** supported if G_a(Haiku) ≥ G_a(Opus) + 1 or G_b(Haiku) ≥ G_b(Opus) + 1, with both
   models' cells valid and not at ceiling. Refuted if the Opus gains exceed the Haiku gains by 1 or more on both
   G_a and G_b.
8. **Cost qualifier, always reported:** a "helps" finding is annotated with M2(arm)/M2(BARE). Structure that does
   not change quality and costs at least 2× more is reported as **cost without quality**.
9. **Anything else:** inconclusive, with the numbers stated. **Scope:** one task, n=3 per cell. Even "supports" is
   directional input to the Round-3 ablation, not a verdict on the protocol.

### A1.4 Haiku arm
In. It is part of A1.3 (Haiku × BARE/EXT/DELIB). P1 and P2 already include Haiku.

### A1.5 Spend
There is no per-repro cap. After each repro, the leader reports cumulative repro spend (opcost, per model, raw
classes) on Issue #106. **Stop and ask** before starting any further run once cumulative repro tokens pass **150M**.
A run already in progress finishes; no new run starts. Revised estimate: P1 9–50M + P2 14–52M + P3 27–78M =
**≈ 50–180M**. **The upper bound exceeds the threshold**, so a stop-and-ask is plausible. Suggested order, cheapest
first and most decision-relevant first: P1, then P3, then P2. That order is the leader's call; it is not part of
the registered design.

### A1.6 ruvnet code
Arms that execute ruvnet code stay **excluded**, as in §S.3. The offline `@metaharness/router` probe stays
unregistered and would need its own gate and amendment.

### A1.7 Disk discipline and cleanup (relayed owner addition)
- **One root:** every large artifact (cloned repos, model and cache directories, sandboxes, cargo `target` and
  registry caches, build outputs, worktrees, per-run working directories) lives under **`/tmp/wfh-012-repro/`**.
  This **replaces** `/tmp/wfh-012-repro/` in §0.4, §P2-0 and elsewhere. The session scratchpad is not used,
  because it is per-session and runs span sessions.
- **Outside the root, unavoidably:** (i) Podman images and layers live in rootless Podman storage
  (`~/.local/share/containers/`). Each image is logged by name, ID and size, and is removed with `podman rmi <id>`,
  never by deleting the storage directory. (ii) Claude Code transcripts land in `~/.claude/projects/<run-dir-key>/`.
  Each run's directory is logged. They are needed for opcost (§0.3) and are deleted only after spend is recorded and
  the validator signs off. Both are logged in DISK.md like any other path.
- **Log as created:** each path, its purpose and its `du -sh` size is appended to `poc/DISK.md` when it is created,
  and its size is updated when a repro ends.
- **Committed:** only small evidence the validator needs (envelopes, result JSON, checker self-tests, checksums,
  logs, diffs of the candidate trees). Nothing over 5 MB is committed without the leader's say. No cloned repo, cache
  or image is ever committed.
- **Cleanup:** after the validator signs off, `du -sh` every logged path, delete **exactly** the logged paths and
  images, then `du -sh` again and record both. Nothing outside the logged paths is deleted. Any durable side effect
  that remains is stated in DISK.md.

---

## Amendment 2 (2026-12-24, before freeze, no model calls made)

**Authority:** leader ruling relayed to factory-poc on 2026-12-24 and recorded by the leader on Issue #106. The
owner may veto. **Trigger:** freeze-time feasibility on p1-a (#1029). At the known-green merge tree `2dfc415e23`,
in the registered sandbox, `clippy -D warnings` exited 101 with 4 lints, and the same 4 lints are present at the
base `2c7ea4ab0b`. `cargo test --workspace` gave 7193 passed and 51 failed. Bisected causes: an all-MiniLM model
download blocked by `--network none`, and tests writing into a tree that was mounted read-only. Evidence is in
`P1/evidence/feasibility/`. As registered, the gates could not pass on a correct fix.
**Scope:** this changes the **gate instrument only**. The hypotheses, arms, n, metrics and every decision-rule
threshold are unchanged. No arm data existed when it was written.

1. **Clippy gate:** pass = **no new clippy diagnostics relative to the task base**. The diagnostic set is the
   multiset of (lint name, file, message) from `cargo clippy --workspace --all-targets --keep-going` at the base.
   Line numbers are excluded, because edits shift them. Absolute `-D warnings` is no longer a visible gate. Where a
   task's own acceptance *is* clippy-cleanliness (p1-c, #1027), that check is a **hidden** test, frozen per task.
2. **Suite gate:** pass = **every test green at the known-green tree stays green**. Tests that are red at the
   known-green tree in this sandbox are excluded, and the exclusion list is frozen per task in `P1/task/<id>/`.
   Hidden tests are scored separately (unchanged). Two freeze-level fixes apply, both inside §0.4: (a) the embedding
   model is **pre-staged** at freeze into a read-only cache volume, the only network step, and is recorded with its
   sha256; (b) the candidate tree is **copied into the container writable** for each check. The original stays
   untouched, and the container is discarded afterwards.
3. **Disk and order:** P1 tasks run **sequentially**. Each task's cargo target is deleted before the next task
   starts, for a peak of about 13 GB, logged in `DISK.md`. Within a task, the arm and rep order is a seeded shuffle
   frozen in `P1/task/order.json`.
4. **P3 consistency:** the same relative rules apply to P3's EXT external gates: clippy relative to base
   `fc5a32f0aa`, and the suite relative to the tests green at `f4fb5e7e8c`. The P3 exclusion list is frozen at P3
   freeze. P3's hidden tests and its decision rule are unchanged.

---

## Amendment 3 (2026-12-24, before freeze, no model calls)

**Authority:** leader ruling relayed to factory-poc on 2026-12-24 (option A; options B and C rejected). It is
recorded by the leader on Issue #106, and the owner may veto. No model call had been made on any task when this
was written.

**Why.** At freeze, only 3 of the 5 registered P1 tasks passed the eligibility rules, and every registered fallback
was ineligible. The §P1 decision rule was written for 5 tasks, so it is rescaled here, before any data exists.

### A3.1 Task set (replaces the §P1 task table and fallback list)

| Task | Status | Reason |
|---|---|---|
| p1-a #1029 → #1003 | **in** | triad passed |
| p1-b #1048 → #1028 | **in** | triad passed |
| p1-d #974 → #972 | **in, conditional** | Its first triad failed on two checker bugs (A3.4). If the re-run triad with the final checker fails, P1 **stops** and is reported. It does not continue on 2 tasks. |
| p1-c #1045 → #1027 | **ineligible** | Two of the lint sites (`verbosity.rs:192`, `:208`) are inside pre-existing test functions, so the correct fix must modify existing tests. That violates the pristine rule (§0.4). A special-case exception was rejected (option B). |
| p1-e #946 → #944 | **ineligible** | The correct fix deletes pre-existing tests (`test_tools.py`, −15 lines), and the issue allows two valid designs (persist or reject), so any hidden test would encode one of them. |
| #1043, #939, #933 (fallbacks) | **ineligible** | Each changes or removes pre-existing tests by its nature: a flaky-test fix, a parity-harness fix, and replacing a tautological test. |
| #1018 (fallback) | **not used** | Reserved as P3's task. |
| #826, #653 | **not used** | They are the only other merged fix PRs that add a test file and modify none (static screen of 103), but they were merged at or before the model's stated knowledge cutoff. Admitting a knowingly contaminated task was rejected (option C). |

Materials for the ineligible tasks are kept under `P1/task/ineligible/`, for the record.

### A3.2 Base commit
For every task, **base = the merge commit's first parent** (the tree the fix was actually applied to), not
`baseRefOid`. For p1-a, p1-b and p1-d the two are identical (checked). They differed only for #1045.

### A3.3 n and the decision rule (replaces §P1 n and Decision rule; hypothesis, arms and metrics unchanged)
- **n = 3 tasks × 2 arms × 5 reps = 30 runs** (as registered in total; reps raised from 3 to 5). The run order is
  a seeded shuffle within each task (seed 20261224), frozen in `P1/task/order.json`. Tasks run sequentially.
- **M1 = hidden passes per arm, out of 15** (3 tasks × 5 reps).
- **Inconclusive, regardless of the rest:** fewer than **2 of the 3** tasks needed more than one attempt in either
  arm. Or more than 20% of runs are invalid. Or M1 differs by 1 or less while the cost ratio M2(F)/M2(P) is between
  0.67 and 1.5.
- **Supports S02 (directionally):** M1(F) ≥ M1(P), **and** M2(F) ≤ 0.5 × M2(P), **and** the per-task cost ratio
  favours F on **3 of 3** tasks. The magnitude reading is unchanged: 20× or more is consistent with the published
  figure, and 2–20× supports the direction while refuting the magnitude.
- **Refutes S02:** M1(F) < M1(P) − 1 (margin kept), **or** M2(F) ≥ M2(P).
- **Anything else:** inconclusive, with the numbers stated.

### A3.4 Checker fixes (instrument only, made before any arm)
1. **Pristine path rule:** "test files" means test code and fixtures only: files under `test/` or `tests/` with
   code or fixture extensions, `*_test(s).rs`, `*.test.js`, `test_*.py`, `conftest.py`. Infra config such as
   `product/test/infra-001/Dockerfile` and `docker-compose.yml` is no longer counted as a test. Rust test functions
   anywhere are still compared one by one against base.
2. **Required-suite set:** a test the PR itself added (its function name does not exist as a test at base) is not
   required of an independent fix. Such tests are listed per task in `suite-pr-added.json`.
3. **Flake guard:** a required test counts as broken only if it fails on two consecutive suite runs of the same
   tree. Tests that fail once are recorded as `flaky_once`.
4. **Red criterion:** the base tree must fail the hidden tests with a test failure (the tests compile and run), not
   by the tests being missing.

### A3.5 Caps and effort (replaces the `--max-turns` part of §0.5)
Claude Code 2.1.358 has no `--max-turns`. The per-attempt caps are **45 min wall-clock** and **5M tokens
cumulative** (input + output + cache-write + cache-read), enforced by `P1/rig/drive.py` from the stream-json
usage. A run that stops on either cap is `cap-hit` (§0.5). **Haiku effort is pinned to `low`** (retort's
setting), for both the agent and the judge.

---

## Amendment 4 (2026-12-24, after run 1 started, before run 2)

**Authority:** leader ruling relayed to factory-poc on 2026-12-24 (option A, which restores the registered cap).
**Trigger:** in run 1 (`p1-a-F-r1`), Claude Code's stream-json emitted one `assistant` event per content block,
each repeating the same `message.usage`. Attempt 1 produced 43 events for 17 unique messages. The frozen
`drive.py` (341cfe4) summed every event, so it overcounted tokens by about 2.5×. As a result, the A3.5 5M-token
per-attempt cap would fire at about 2M real tokens.

1. **Cap fix (rig):** `drive.py` counts each `message.id` once toward the per-attempt token cap. The diff is
   limited to that counting loop. `FROZEN.sha256` is re-hashed, and the frozen original is kept at
   `/tmp/wfh-012-repro/tmp/drive.py.frozen-341cfe4`.
2. **Token and cost source for RESULTS:** each session's final `result` event: `modelUsage` per model (input,
   output, cache-write, cache-read) and `costUSD` (`costBasis: "list"`). M2 is the sum of `costUSD` over the
   agent and judge sessions of a run. The driver's `usage_stream` totals are not used for any metric. Attested
   reference prices (platform pricing page, read 2026-12-24), Haiku 5.5, per MTok, prompts ≤100k tokens: input
   $0.10, 5m cache write $0.125, 1h cache write $0.20, cache read $0.01, output $0.50. Prompts >100k cost 5×.
3. **Run 1:** kept only if no attempt in it reached the buggy cap (`cap == "tokens"` in its summary). If any
   attempt did, run 1 is discarded and re-run in place with the fixed driver. The disposition is recorded in
   RESULTS.

---

## Amendment 5 (2026-12-24, after run 1, before run 2)

**Authority:** leader ruling, Issue #106 (comment of 2026-12-24T19:10Z).
**Trigger:** run 1 (`p1-a-F-r1`) was marked invalid because of two false positives:
- The driver's secrecy needle `"wfh-012"` matches the run's own working directory (`/tmp/wfh-012-repro/runs/…`).
  All 18 hits were the agent reading its own files.
- The auditor's marker `"context_store"` matched a SQL string literal in Unimatrix's own code.

No real needle hit: not `arch-research/product`, not `/poc/P1`, and no hidden test or helper name.

1. **Needles:** `drive.py`'s secrecy needles are now `"/workspaces/arch-research"`, `"/poc/P1"`, and the hidden
   test and helper names. `"wfh-012"` is dropped.
2. **Markers:** the auditor's (`runner/audit_run.py`) live-store markers are MCP and endpoint markers only:
   `mcp__unimatrix`, `.unimatrix/`, `naniteenabled`, `:8443`, `unimatrix serve`.
3. **Re-scan:** the corrected check (`runner/rescan.py`) is re-applied mechanically to every run's kept logs,
   including run 1. **Run 1's outcome was already known when this amendment was written** (4 attempts, hidden
   pass, about 1.85M tokens, $0.066). The change is outcome-independent: it alters only which strings count as a
   leak, never how a run is scored. Run 1 re-scan: no hits, audit problems = [].
4. **Stray-waiter incident:** a queue waiter left over from before the Amendment 4 pause was not fully stopped. It
   started run 2 (`p1-a-P-r4`) at 19:08:45, 26 s after run 1 finished (no overlap), but before the leader's go and
   before run 1 had been audited. It was killed during attempt 1. Its partial is **discarded**
   (`evidence/discarded/p1-a-P-r4/`), and the run is re-run in place.
5. **Go-file and lock:** `runner/run_all.sh` refuses to start unless `/tmp/wfh-012-repro/GO` exists (created by
   the leader only), re-checks the file before every run, and holds an exclusive `flock` so a second queue cannot
   run.
6. **Interruption:** the session was interrupted after these code changes and before this text was written. The
   leader verified on resume that no orphaned drive, run_all, podman, cargo or claude processes remained.

## Amendment 6 (2026-12-25, owner-approved, before any further model call)

**Authority:** owner-approved, Issue #106 (comment of 2026-12-25T03:28Z).
**Trigger:** the container shut down twice on 2026-12-24 (19:10 and 19:15). It was not out of memory: PID 1
exited cleanly. The likely causes are (a) a kill by factory-poc of PIDs taken from a `ps` filter that included
`sleep`, which may have reached PID 1's child, and (b) load average 58 from uncapped parallel builds.

1. **Resource caps:** every sandbox check runs `podman run … --cpus=8 --memory=12g --memory-swap=12g` with
   `CARGO_BUILD_JOBS=6`. Agent sessions get `CARGO_BUILD_JOBS=6` in their environment. At most one heavy build runs
   at a time: the driver is strictly sequential, so the agent session ends before gates run, and only one queue
   can hold the lock. Evidence for the caps (owner's test): `/tmp/wfh-012-repro/diag-out/` (rc=0, 247 s, peak load
   14.6).
2. **Re-freeze under the caps:** the caps change results (some tests fail only when capped), so the clippy and
   suite baselines and the checker triad for p1-a, p1-b and p1-d are rebuilt under the caps (`runner/refreeze.sh`).
   Tests red at known-green under the caps, for example `test_concurrent_first_boot_converges` and
   `test_supersession_false_positive_guard_control`, count as pre-existing and are excluded, with the per-task lists
   in `suite-excluded.json`. `FROZEN.sha256` is re-hashed afterwards.
3. **Run 1:** its uncapped result is moved to `evidence/discarded/p1-a-F-r1-uncapped/`. Reason: it was produced
   before the caps. It is **re-run in place** under the caps. (Its Amendment 5 re-scan was clean, which is recorded
   but no longer used.)
4. **Kill rule:** every process group factory-poc starts goes through `setsid` and writes a pidfile under
   `/tmp/wfh-012-repro/pids/`. Only those groups may be killed, and only with `kill -- -PGID`. Never `pkill`,
   `killall`, name-pattern or `ps`-derived kills, and never PID 1. `run_all.sh` and `refreeze.sh` write their own
   pgid files. `drive.py` starts each `claude -p` session in its own session (`start_new_session`), with a pidfile,
   and enforces its caps with `killpg` on that group only, which also stops tool subprocesses such as cargo.
5. **Wall cap:** the 45-min per-attempt cap is unchanged, although builds are about 1.6× slower under the caps.
   Hitting it is still `cap-hit` (§0.5).

---

## Amendment 7 (2026-12-25, after run 11, auditor only)

**Authority:** leader ruling relayed to factory-poc on 2026-12-25. The leader independently verified the
trigger. The optional HOME guard was rejected: it is untested, and `claude -p` needs the real HOME for OAuth.
**Trigger:** the auditor stopped the queue at run 11 (`p1-b-P-r4`) on two hits of the marker `unimatrix serve`:
- a code edit containing the log text "starting unimatrix server";
- the agent reproducing p1-b's own bug (#1028) by running its **own task-built binary**
  (`/tmp/wfh-012-repro/target/agent-p1-b/debug/unimatrix serve --stdio`) over stdio with a temporary HOME.

Neither is live-store contact. The marker `.unimatrix/` was also too broad, because it would match a temp-HOME
path.

1. **Markers** (`runner/audit_run.py` only; the frozen rig is unchanged): `mcp__unimatrix`, `naniteenabled`,
   `:8443`, `/home/vscode/.unimatrix`, `~/.unimatrix`.
2. **Allowed:** running a task-built binary under `/tmp/wfh-012-repro/` with a temporary HOME.
3. **Re-applied mechanically to all completed runs** (11): no problems. **p1-b-P-r4 is kept.** Its outcome was
   already known to factory-poc when this amendment was written. The change alters only what counts as
   live-store contact, never scoring.

## Amendment 8 (2026-12-25, after the run-15 incident, owner ruling on #106; written before any further P1 run)

**Process failure, recorded:** A7 permitted a task-built binary only "with a temporary HOME" but nothing
enforced it. `drive.py` still passed the real HOME. During p1-b-F-r2 (run 15) the agent ran
`rm -f /home/vscode/.unimatrix/*/unimatrix.sock` and started its built server with the real HOME, which
created `~/.unimatrix/9aea83edc5a3e6ab/`. 33 project-hash dirs dated 2026-12-25 now sit in the real
`~/.unimatrix`, from agent-side tests and binary runs. Whether any other local socket existed before the
`rm` was **not measured**. The live store is remote and believed unaffected, but that is **attested, not
measured**. A rule that is written down and never checked is a control that is present, believed and inert.
Item 3 below is the enforcement A7 lacked.

1. **Runs 1–15 discarded and re-run.** Their evidence moved to `P1/evidence/discarded/a6-runs-1-15/`
   (with DISCARDED.txt). Nothing was deleted. factory-poc had already seen their interim outcomes. The
   discard is ruled on environment validity, not on outcome, and all 30 runs re-run in frozen order.
2. **Agent environment (drive.py `agent_env`).** Each run gets its own `HOME=/tmp/wfh-012-repro/home/<rid>`
   (created fresh) and `CLAUDE_CONFIG_DIR=/home/vscode/.claude`, so auth is unchanged. XDG cache, data and
   config dirs live under the temp HOME. run_all.sh removes the temp HOME after each run passes its audit.
3. **Hook-free profile.** The settings are a file, `rig/agent-settings.json`, passed via `--settings`. It
   sets `disableAllHooks` and denies Read, Edit, Write, Grep and Glob on `/workspaces/arch-research/**` and
   `/home/vscode/.unimatrix/**`, plus Bash commands containing `/home/vscode/.unimatrix` or `~/.unimatrix`.
   `--setting-sources ""` loads no user, project or local settings, so `.claude/settings.local.json` and its
   Unimatrix hooks are not loaded. `--strict-mcp-config` with empty servers is unchanged. Caveat: Bash
   deny patterns are string matches and can be evaded, so item 4 is the actual control.
4. **Side-effect snapshot (the enforcement).** Before and after each run, drive.py records the names and
   mtimes of real `~/.unimatrix` subdirs that lack both `root` and `remote.json`, plus every `*.sock`
   beneath it. Any new, removed or touched entry, or any socket change, marks the run invalid
   (`real-unimatrix-side-effect`). run_all.sh then **stops P1** (exit 6). A missing diff also stops P1.
5. **factory-poc's own deny rule:** no command I issue may reference `/home/vscode/.unimatrix`, or `$HOME`
   outside the temp HOME. One exception, which the leader ordered: the read-only listing for
   `UNIMATRIX-CLEANUP.md`, plus the snapshot function in drive.py.
6. **Cleanup** is a list only, in `poc/UNIMATRIX-CLEANUP.md`. Nothing has been deleted. Deletion is the
   owner's act.
7. The scoring, gates, caps, order and decision rule are unchanged. `check.py` is unchanged, so no
   baseline re-freeze is needed. `FROZEN.sha256` is re-hashed for `rig/drive.py` and the new
   `rig/agent-settings.json`.

## Amendment 9 (2026-12-25, after run 4 stopped on a secrecy hit, leader ruling; written before any further run)

1. **Trigger.** p1-a-P-r1 hit the needle `seed_audit_rows` (a p1-a hidden-test id). The agent wrote it as
   its own test-helper name. The same identifier already exists in the visible base tree at 2c7ea4ab0b:
   `crates/unimatrix-store/tests/migration_v25_to_v26.rs:33,348`, as a parameter name. The A5 needle set
   never excluded ids that are visible at base, so a needle like this cannot tell a leak from legitimate
   work. That it was not a leak is **not measured**. The hidden tests are not mounted in the agent tree,
   and no leak channel is known.
2. **Rule.** For each task, any normalized expected_id or inject item that occurs anywhere in the base tree
   (`git grep -F -e <id> <base> -- .`) is dropped from the needles. The path needles are unchanged. The
   dropped lists are frozen in `task/<id>/needles-dropped.json` and loaded by `drive.secrecy`:
   p1-a drops `seed_audit_rows` (1 of 6 checked); p1-b drops none (1 checked); p1-d drops none (1 checked).
3. **Re-applied by rescan to runs 1–4** (p1-a-F-r1, p1-a-F-r5, p1-a-P-r1, p1-a-P-r4). All are clean, with no
   audit problems and clean A8 snapshots. **p1-a-P-r1 is kept.** factory-poc saw its attempt-1 code while
   diagnosing the hit. It did not see the scored outcome, and the rule changes no scoring.
4. Disk: the stale outputs `target/p1-b` and `target/agent-p1-b` were deleted, as logged in DISK.md.
   `FROZEN.sha256` is re-hashed for `rig/drive.py` and the three new `needles-dropped.json` files.

## Amendment 10 (2026-12-25, P3 freeze attempts; no P3 model call was ever made)

**Authority:** leader rulings relayed in this session (task pick, option R, confirmations). The DELIB access
question is escalated to the owner on #106. **Order deviation:** A1.2 asks for the testplatform contamination search
*before* freeze. It was not run, because reaching testplatform needs `~/.unimatrix/testplatform/host.bundle` and
the `~/.unimatrix/bin` shim, and the A8 deny rule forbids factory-poc to reference `~/.unimatrix`. The leader
approved freezing BARE and EXT first, because the search governs only DELIB.

### A10.1 Task swap: #1018 is ineligible; #888 / issue #879 is picked
- **#1018 is ineligible** under the p1-c rule (the fix edits an existing test). It modifies
  `graph_queries_ranked_tests.rs::test_query_ranked_no_literal_three_and_positional_binds`, because its fix adds a
  literal `status = 3` that the base test forbids. Known-green fails the base version of that test.
  - Option A (exempt that test) was rejected: the visible base test would steer the fix design.
  - Option B (factory-poc writes a "green-adjusted" reference) was rejected: known-green must be the real merge.
- **The registered fallback (#1003 / PR #1029) is unusable**, because it is P1's p1-a and P1 is complete.
- **Scan (read-only, no builds).** Scope: the last 200 merged PRs in dug-21/unimatrix (#572–#1101). Filters:
  - merge parent = baseRefOid;
  - no `.py` or infra-001 files, so hidden tests never need a running server or network;
  - no base `#[test]` function modified or deleted;
  - at least 3 new test functions;
  - 60–900 added non-test lines;
  - no P1 PR, and not #1018.
- **Contamination.** The repo has been public since 2026-02-18.
  - claude-opus-5-5's cutoff is June 2026, attested from factory-poc's own system context. Only one PR merged after
    it passes every filter: **#888**, merged 2026-07-03, about 3 days past the cutoff. That margin is thin.
  - **claude-haiku-5-5's cutoff is unknown, so contamination is not measured for Haiku.**
- **Ranked candidates:** #888 > #826 (merged 2026-06-22, inside the cutoff month, cross-crate) > #572 (2026-04-21).
  The leader picked #888.
- **Deviation: single-module.** #888 touches one file, `crates/unimatrix-server/src/background.rs` (+521/−67).
  §P3 asked for a cross-module task.
- **Scan gap, recorded:** the scan compared only `#[test]` function bodies. Shared test **helpers** inside
  `cfg(test)` modules were not checked, and the pristine rule does not check them either. That gap is why #888's
  helper edit (A10.3) was found only by the triad.

### A10.2 Brief, redaction, needles
- **Redaction rule** (`P3/task/REDACTION.txt`): the P1 rule, plus "remove any section whose heading starts with
  'Fix'".
  - For #879 this removes "## Fix — repoint-then-compact (same pass)", which prescribes the design.
  - Root cause, evidence (including the pointer to `redirect_graph_edge`) and the batch-budget requirement stay. That
    is strong diagnosis, but it is identical in every arm.
  - No hidden-test name occurs in the brief (mechanical check).
- **A9 needle filter** at P3 base: the dropped names are `run_graph_edges_compaction` and `total_graph_edges`. The
  second matches the base substring `total_graph_edges_count`. The list is in `task/p3-a/needles-dropped.json`.
  The path needles add `/poc/P3`.

### A10.3 Option R: one named helper swap (ruling)
- **Mechanism.** `background.rs::tests::run_graph_edges_compaction` is an existing, non-`#[test]` helper.
  - At base it copies the production DELETE SQL, with a comment telling readers to change both together.
  - PR #888 rewrote it to call production `run_orphaned_edge_compaction`, via the new `total_graph_edges`.
  - So the 8 hidden tests measure the agent's fix only with green's helper. With the base helper, 3 of 8 fail
    whatever the agent does.
- **Rule.** `task.json` now carries `inject_blocks[0].replace_items = ["run_graph_edges_compaction"]`.
  - The hidden payload always replaces the candidate's version of that helper with green's, and adds the 3 new
    helpers and the 8 tests.
  - The green-stripped tree restores the **base** version of the helper instead of deleting it.
  - The required-suite gates run the agent's tree unchanged.
  - The agent may edit the helper; the pristine rule does not cover helpers.
  - No test function or assertion is edited by the payload beyond the 8 new tests.
- **Known limitation (steering counter-case):** the base helper's "change both" comment may steer agents to edit the
  helper. It points there equally in every arm, which is why this differs from #1018: there, the visible test
  constrained the fix design.
- Only the 8 expected ids are scored. The change of meaning of the pre-existing compaction tests under green's helper
  does not enter scoring.

### A10.4 P3 parameters as prepared for #888 (never frozen; withdrawn with P3, A11)
- **Task.** `p3-a`: PR #888 / issue #879, base `e5aff816b7`, green `792d0765d9`.
  - Hidden: 8 `background::tests::test_compaction_*` tests, plus helpers.
  - Tamper target: `test_compaction_removes_deprecated_target_supports`.
- **Baselines.** clippy has 9 diagnostics at both base and green. 6,715 tests are required and 5 excluded (A2
  relative gates, flake guard).
- **Arms.** Both use the same brief (`prompts/agent_brief.txt` plus the redacted issue) and the same tools as P1.
  - **BARE:** one session. Gates are recorded but never shown to the agent.
  - **EXT:** the same, then gates and an independent judge (same model as the cell, fresh context, diff plus gate
    report only). On failure, the gate digest and the judge's diagnosis go to a **fresh non-persisted session in
    the same tree** (`prompts/ext_feedback.txt`). That is up to 2 rework rounds, so at most 3 agent sessions.
    - **Confirmed deviation:** this is not `--resume`, because A8 keeps `--no-session-persistence`.
- **Models.** claude-opus-5-5 and claude-haiku-5-5, both at `--effort low`.
  - **Confirmed deviation:** low effort keeps parity with P1, and **may weaken Opus**.
- **Caps** are as in P1: 45 min wall and 5M tokens per session, counted on unique message.id (A3.5, A4).
- **n = 2 arms × 2 models × 3 reps = 12 runs.** The order is a seeded shuffle within each model (seed 20261225),
  with the Haiku block first (`task/order.json`).
- **Carried P1 fixes:**
  - the A6 caps and kill rule;
  - the A8 per-run temp HOME, `CLAUDE_CONFIG_DIR`, hook-free settings file and `~/.unimatrix` snapshot gate (stop on
    any change);
  - the A9 needle filter;
  - the A4.2 final-result-event cost;
  - judge false-pass **computed from the scored pass** (hidden AND pristine), with its kind recorded.
- **Gating.** `runner/run_all.sh` needs a separate leader file `/tmp/wfh-012-repro/GO-P3` and shares the P1 flock.
  The auditor checks that the init model matches the cell.
- **Rule.** `runner/analyze.py` applies A1.3 mechanically to BARE and EXT: validity, ceiling switch, G_a, the G_a half
  of rule 7, and rule 8.
  - The clauses that need DELIB (G_b, D; rules 3–6 and the other half of rule 7) are reported as **not tested**.
  - The A1.3 rule text itself is unchanged.
- **Known limitation (from P1):** in P1, 8 of 30 runs were judge false-passes. EXT's judge is the same kind of
  model-only reviewer and can stop the loop on wrong work. The rule is not changed for this; it is reported.

### A10.5 DELIB
**Pending the owner**, on the scoped exception to the A8 deny rule (#106). If the exception is refused, DELIB is
withdrawn per A1.3, and P3 reports EXT vs BARE only, labelled as not testing (b). Neither the contamination search
nor the DELIB gate-strip diff has been done.

### A10.6 #888 history (supersedes A10.1's pick, A10.3 and A10.4 task specifics; leader ruling X)
- **Freeze triad 1:** green-stripped failed with E0425 (`total_graph_edges` missing). The cause was that PR #888
  rewrote the existing `cfg(test)` helper `run_graph_edges_compaction` from copied SQL to a call into production.
  Option R was ruled: a one-helper swap via `replace_items`.
- **Triad 2 (under R):** green-stripped and tampered behaved correctly. Base was red **by compile failure**: green's
  helper calls `run_orphaned_edge_compaction(&Store)`, but the PR changed that signature from `&Arc<Store>`. So the
  hidden tests require an incidental API change that the issue does not state, and a legitimate fix keeping the base
  signature would score 0/8. `SqlxStore` is not Clone, so no harness adapter is possible.
- R2 (state the interface in the brief) was rejected as a second steering patch. R3 (a shim written by factory-poc)
  was not pursued. **#888 is ineligible.** The P3 freeze is on HOLD.
- **The choice of #826 (contamination recorded) versus pausing P3 is escalated to the owner, together with DELIB.**
- **Scan gaps shown by #888:** the eligibility scan must also check (i) `cfg(test)` helpers changed by the PR, and
  (ii) production signatures called by the hidden tests that the PR changed.
- The `check.py` `replace_items` support stays in the P3 rig. It is unused unless a later task needs it.

### A10.7 #826 re-scan (read-only, no builds; superseded by A11)
- **Check 1 (cfg(test) helpers changed or removed):** none in the 5 files. No base `#[test]` is modified.
- **Check 2 (production signatures the hidden tests call):** `build_project_server` and `VectorIndex::{new, load,
  dump}` are unchanged. No hidden test calls a new production function. Every non-std identifier resolves in base or
  among the new test helpers. This is read-only evidence, not a compile.
- **Caveats:**
  - Merged 2026-06-22, inside the Opus cutoff month, so contamination is possible.
  - `test_empty_dump_removes_stale_graph_data` requires behaviour ("F3", a PR-review finding) that issue #824 does not
    ask for.
  - `test_interrupted_dump_keeps_prior_consistent_set` may already pass at base. Not measured.
  - The payload would need an "append line" kind for `#[cfg(test)] mod boot_fallback_tests;`.
- The owner ruled on #826 in A11.

## Amendment 11 (2026-12-25, owner rulings on P3, Issue #106 comment of 2026-12-25T21:40:57Z by `dug-21`; before any further model call)

The text was read with `gh` by factory-poc. It is recorded here in substance.

1. **P3 is PAUSED, and #826 is not used.** Three registered or replacement tasks failed eligibility: #1018, #888,
   plus the helper and signature gaps. #826 carries an Opus contamination risk and a hidden test beyond the issue's
   ask. BARE vs EXT on one task at small n would likely be inconclusive.
2. **DELIB is withdrawn.** There is no `~/.unimatrix` exception, and the A8 rules are unchanged.
3. **S01 is UNTESTED on our tasks**, because no eligible post-cutoff task exists in this repo. The Round-2 external
   grade (possible) stands. S01 is a candidate for a future test on another repo's tasks, with DELIB included.
   **This is not a refutation.**
4. **P2 runs** under A6/A8 and the 300M stop, with about 114M left. If P2's projection exceeds that, the leader stops
   and asks before starting. Rig-debugging overhead is to be kept low, and the validator verifies against raw
   evidence.
5. **Then Round 3:** goal-owner triage, carrying forward P1's judge false-pass observation as a candidate method
   finding; then REPORT, curator distillation and cleanup. Cleanup never touches 416a3d71d27ae1c1, testplatform, bin
   or pkg. Stop at the Round-3 gate.

**Record:** the unfrozen P3 rig and the #888 task files are moved to `P3/withdrawn/`, with a README, and kept for
the record. No P3 arm model call was ever made, so P3 spend is 0 model tokens; freeze builds only.

## Amendment 12 (2026-12-26, owner ruling on P2, Issue #106 comment of 2026-12-26T00:20:11Z by `dug-21`; no P2 model call was ever made)

1. **P2 is accepted as "not reproducible as stated within budget".**
   - **P2a is withdrawn** per §P2-0. ADR-085 at `206c837` gives the task and the I/O contract but not the 8 hidden
     cases, which live in package code that this registration does not permit reading.
   - **P2b is blocked** on three grounds. Cost: about 300–450M tokens projected against about 114M left. The basis is
     exp-107's attested per-run cost and P1's measured token-per-dollar ratio for Haiku; Opus's token volume is
     conditional. Scoring: most of the 35 requirements could only be judged by an LLM. Environment: the task needs
     Go and Lean 4, which are absent, plus agent egress to a ruvnet repo.
   - The exp-107 inputs were recovered statically (retort `tasks/plausibility-prerelease`, 35 requirements, 16 ADRs)
     and not used.
2. **S01 and S03 keep their Round-2 external grades.** They were not tested by us.
3. **Evidence-quality note for Round 3:** retort exp-107 results that rest on LLM-judge scoring are weaker evidence,
   given P1's measured judge false-pass rate of 8/30. That weighs against them without refuting them.
4. P2 spend is 0 model tokens. The static reads were a read-only shallow clone of retort and one ADR document via
   `gh api`. Both were deleted at final cleanup (DISK.md).
