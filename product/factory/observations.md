# Factory Observations Log

Running notes from **manual runs** that inform Tier-1 automation — agent contracts, role gaps,
reviewer needs, operational hazards. Distinct from `decisions.md` (settled choices); these are
**needs/observations surfaced in practice**, candidates to graduate into the factory roster or the
`factory` plane once a pattern is confirmed.

---

## OBS-1 — A "goal-owner" relevance review is a distinct, currently-missing gate
*2026-06-23 · from shd-002*

**Observed need.** Beyond "is the evidence real?" (validator/firewall) and "did we research
enough?" (coverage), there is a third, separate question: **did the findings answer the question
that is RELEVANT to the broader goal?** — i.e. target/relevance review. A run can be evidence-clean
and well-covered yet drift off the goal's actual need.

**Reviewer needs surfaced this run** (→ future `goal-owner` agent contract):
- **Relevance / target fidelity:** did shd-002's harness landscape actually answer C2's `done_when`
  in service of the `shd` goal — or optimize a sub-metric? (Here: yes; recommendation defers the
  real proof to shd-003, which is appropriate.)
- **Constraint alignment:** were the governing NFRs weighted correctly? (N1/N2 local — yes; N4
  distribution correctly down-weighted as a tie-breaker, not a gate; N3 N/A to C2.)
- **Gap check:** did decomposition miss a capability the findings imply? (None surfaced this run.)

**Automation implication.** `goal-owner` is an **advisory gate at synthesis** (analogous to
`uni-zero-review` / vision-guardian in the reference workflows), distinct from the validator
(firewall) and the coverage gate. Add to the Tier-1 roster; its checklist = the bullets above.

## OBS-2 — Subagent file-writes are blocked; the researcher contract must account for it
*2026-06-23 · from shd-002*

Researchers W1/W2/W4 wrote their findings files via Bash; **W3 was fully blocked** from file writes
and returned its markdown inline for the parent (curator) to persist. The runbook's
"researcher → FINDINGS file" step is not reliably executable by a subagent.

**Automation implication.** Either grant researcher agents a write path to
`product/research/{id}/`, **or** make the curator/leader responsible for persisting
researcher-returned findings. Pick one and bake it into the Tier-1 researcher + curator contracts.

## OBS-3 — Unimatrix connection goes stale mid-run (issue #830)
*2026-06-23*

`context_cycle` / `context_store` calls were interrupted ~4× by the stale-connection symptom; each
cleared on a manual `/mcp` reconnect. Filed `dug-21/unimatrix#830`.

**Automation implication.** An automated leader needs **retry/reconnect resilience** around
`context_*` calls, or unattended runs will stall. Not a blocker in manual mode (human reconnects).

## OBS-4 — Goal-owner needs a step-function / ambition review (directional only)
*2026-06-24 · from shd-004*

The goal-owner checklist (OBS-1) guards relevance / constraint / gap — all of which **assume the
stated objective is the right altitude.** shd-004 optimized the stated (single-box, N1-bounded)
objective efficiently and correctly, but nothing in the process pressure-tested whether the
**objective itself under-reached**. The human did it manually: *"if we leveled up, what does that
buy us — and is it worth it?"*

**Need.** A 4th goal-owner dimension — **step-function check**: given the landscape, name any
higher-value level-up beyond the stated objective (what it buys, its cost) → pursue /
defer-and-record / decline. Guards against tunnel vision from a tightly-scoped objective. The
"worth it" cost/benefit + advisory-to-human keeps it from becoming scope-creep; deferred level-ups
are **recorded** (D10/D11) so they aren't lost.

**Confidence-conditioned.** Active on **directional/empirical** (mapping terrain is when you can
assess a level-up); **suppressed on validated/proof** unless the scope explicitly stated it (a proof
is a bounded commitment; re-opening ambition mid-proof derails it).

Baked into `goal-owner.md` (wf:v0.8); enhancement #20 updated. The reflexive loop (§8) operating
manually — a real run surfaced a process gap → a workflow edit.

## OBS-5 — Non-gate interactive prompts break the autonomous run; gates are the ONLY stops
*2026-06-26 · from shd-004 (first AUTONOMOUS run)*

shd-004 was the first run executed autonomously (research-leader spawning real specialist agents,
not inline roles). The leader twice used `AskUserQuestion` at a **non-gate** point — to refine an
in-envelope steer ("add a $5K hardware tier") — and it **blocked the autonomous flow**; the human
flagged it directly ("STEP WITH THE QUESTION CONTEXT. This blocks autonomous … it stopped our
autonomous workflow earlier").

**Rule surfaced.** The research-leader must confine **blocking/interactive** prompts to the **3
human gates ONLY** (scope approval · coverage confirm · synthesis review). An in-envelope steer is
executed with sensible **defaults** + surfaced in **Issue comments / the work product** — never a
blocking question. A non-gate question is a defect, not diligence. (→ factory enhancement, claimed;
`Prerequisite→` #25 Orchestrate a phase-gated run.)

## OBS-6 — Observation telemetry now flows: the attribution fix is confirmed (#24 partially unblocked)
*2026-06-26 · from shd-004*

The prior symptom (enhancement #24 "process-axis telemetry wiring"; capability #32 tagged `blocked`)
was `context_cycle_review` returning **"No observation data."** On shd-004 it now returns rich data:
`total_records: 186`, `attributed_session_count: 1/1`, `knowledge_stored: 22`, per-phase stats with
gate outcomes, `cold_restart_events: 3` (the real session gaps). **Confirmed: the attribution fix
landed.**

**Still partial (not complete):** `total_tool_calls: 0`, `knowledge_curated: 0`,
`feature_knowledge_reuse.total_served: 0` remain unpopulated — the cycle/phase/attribution stream is
wired, but the per-tool-call and curation sub-streams are not yet. Enhancement #24 → `partial`, not
`proven`; the reflexive capability #32 stays `blocked` until telemetry can power an A/B improvement.

## OBS-7 — Subagent file-writes are blocked for EVERY specialist; the contract must flip to leader-persists
*2026-06-27 · from shd-005 (first multi-specialist autonomous run)*

shd-005 spawned **8 read-only researchers** (W1–W6 + W7a/W7b). **Every one had its file-write
blocked** and returned its FINDINGS markdown inline for the leader to persist (the leader wrote all
8 `findings-*.md` + the two REPORT/synthesis files). This is no longer an intermittent symptom
(OBS-2, n=1 partial on shd-002) — it is **deterministic in this harness**: a spawned specialist
cannot write to the repo.

**Rule surfaced (supersedes the OBS-2 "pick one" ambiguity).** The researcher contract is
**read-only, returns-markdown**; the **leader/curator is responsible for persisting** every
researcher artifact (and must budget context for it — inline returns of 8 large findings files are
heavy). The runbook's "researcher → FINDINGS file" step is **not executable**; rewrite it to
"researcher → returns markdown → leader persists." (→ factory enhancement #21, now strongly
evidenced; should move toward `partial`/contract-locked.)

## OBS-8 — Two method wins confirmed: run-id-tag yield query works, and the goal-owner step-function fired
*2026-06-27 · from shd-005*

1. **Telemetry-tag fix works (#65).** shd-004's per-run yield query returned empty (curator hadn't
   tagged). shd-005's curator tagged every node `shd-005`; `context_lookup(tags:["shd-005"])` returns
   all 20 nodes — **per-run knowledge-yield is now queryable by tag** (note: by *tag*, not the `topic`
   field, which the curator set to `shd-routing`). The runbook's run-id-tag convention is validated.
2. **Goal-owner step-function dimension (OBS-4) fired productively, manually.** A human "what if we
   level up?" steer mid-run surfaced the platform-coverage reframe and then the platform-vision goal
   (#92) — captured build-deferred (D10) without derailing the directional run. The reflexive loop
   (§8) operating by hand: a run produced a methodology lesson (#90/#91, platform-blindness) **and** a
   new product-vision goal, both firewall-clean. Evidence the goal-owner role earns its place.

## OBS-9 — Grade becomes a tag-canonical field via `context_tag`; and its ~60/hr write rate limit
*2026-07-07 · platform update*

Two Unimatrix updates reshaped how the board is stored and read:
1. **`context_graph(mode:"subgraph")` now honors an `edge_types`+`direction` filter** → the §6 board
   query is a **single hydrated call** (was `neighbors` edges-only + a bulk `context_lookup` + a
   client-side join). `neighbors` still returns edges only, even at `detail:"full"`.
2. **`context_tag(id, action, tag)`** — an **in-place single-tag mutation** that preserves the id,
   content hash, edges, and embedding (**unlike `context_correct`, which reissues the id**). `replace`
   is namespace-scoped (`grade:*`) and sets-or-swaps in one idempotent call. This made the firewall
   grade a **tag-canonical field** (`grade:<missing|claimed|partial|proven>`) — moved cheaply without id
   churn, read straight from the lean `subgraph … detail:"summary"` projection. **Distinct from the DB
   `status` field** (lifecycle `active`/`deprecated`) — the grade tag must never be named `status`.
   Adopted across methodology §3/§4/§6, `unimatrix-access`, `factory-curator`, runbook.

**Hazard — write rate limit.** `context_tag` is rate-limited to **~60 writes / 3600s**. Backfilling the
existing board (~60 capabilities+technologies) hit it: 57 tagged, **3 deferred** (`retry after ~56m`).
**Automation implication:** a curator that flips many grades in one burst — a large decompose, a mass
reopen (process-defect blast-radius, §8), or a backfill — must **throttle/batch under 60/hr** or stall.
The firewall is unchanged: `grade:proven` is still set only alongside a `context_correct` that attaches
`proven_by`; `context_tag` carries the missing/claimed/partial moves.

## OBS-10 — The whole smart-edge line ran with NO GitHub Issue (D1 third-surface gap) — and NO `context_cycle` stamping
*2026-07-08 · from smart-edge-001/002/003 (first theme-scan + first promoted proof-goal)*

Two surfaces the protocol assumes were **silently skipped** for the entire run until caught late:
1. **No GitHub Issue.** The scan (`smart-edge-001`), the proof-goal (`smart-edge-002`), and the rerun
   (`smart-edge-003`) ran to a `partial` artifact + a product handoff with **no Issue** — D1's third
   surface (the live human↔garage interface) was absent. Created retroactively (`#37` scan, `#38` proof).
2. **No `context_cycle` stamping** (until `smart-edge-002` onward). The scan phases were bare agent
   spawns → no telemetry, and (pre-fix) **no retained transcript at all** — transcript↔cycle linkage
   *requires* stamping.

**Rule surfaced.** The `theme-scan` and `research-scope` protocols must **create the Issue AND
`context_cycle start` at INIT — not optionally, not retroactively.** An un-stamped, un-Issue'd run is
invisible on two of the three surfaces. (→ wire both into protocol INIT; the cycle-stamping half is the
standing wire-stamping enhancement.) The retention/transcript-linkage itself is now **fixed on the
platform** (verified: stamped `smart-edge-003` returns `Transcript bytes: 112091` where pre-fix
`smart-edge-002` returned "no data").

## OBS-11 — The capability-surface inventory must carry the IMPLEMENTATION SUBSTRATE, not just the interface
*2026-07-08 · from smart-edge-001*

The hypothesizer's first pass reasoned against Unimatrix's MCP **interface** (`context_*` tools) and
missed that the server is a **Rust binary** — so nearly the whole candidate family is Rust-native and can
live **in-server** (a first-order fit/effort discriminator). The owner supplied the correction; a second
pass on the corrected surface **doubled** non-obvious/adjacent survival. **Rule:** the surface inventory
handed to the generator must include the use-case's **tech stack / language / existing components** (e.g.
"a PII scanner already exists"), because in-server-native-vs-external-bolt-on changes the verdict.

## OBS-12 — Real linked-transcript testing beat the synthetic test; the firewall's "on real data" bar earned its keep
*2026-07-08 · from smart-edge-002 rerun*

The H11 bank scored 100%/0-FP on a **synthetic** labeled set, then **over-fired on a real linked
transcript** — flagging an agent's stored text ("…never a bare context_tag") as a firewall *violation*.
Naive lexical matching cannot tell *discussing* a hotspot from a hotspot *event*. The synthetic test hid
it; only real data exposed it. The **structural fix** (match the event outcome field, not raw prose) was
then demonstrated (FP 3/3 → 0/3, recall preserved). **Lesson:** for transcript/agent-output tools, a
`partial`/`proven` claim must be demonstrated on **real captured data**, not a hand-built proxy — the
proxy flatters. This is the reflexive loop working: running the tool on real data surfaced its next
design constraint (the two-tier requirement).

## OBS-13 — factory-onboard had no "plan, don't execute" boundary; an orienting session slid into running a full scan
*2026-07-22 · from wfh-001 (theme:workflow-harness first scan)*

A `/factory-onboard` session (planning/ownership) slid straight from "recommended next action" into
**executing** a theme-scan — opening Issue #41, stamping `context_cycle` wfh-001, and spawning two scouts —
because nothing in the skill said to stop at the recommendation. The SDLC repos already solve this: a
**product-owner pair** whose agent def *cannot* build/bugfix (cf. `uni-zero`: "does not run delivery
protocols"). The factory had the executor roles defined (research-leader, scout, curator…) but **no
guardrail keeping the planning/onboarding session out of the executor's chair.**

**Rule surfaced.** `factory-onboard` is plan-only: orient → plan → scope → triage → **recommend, and stop**.
Executing a run (spawn specialists · `context_cycle start` · open the run Issue · graph writes) is a
**separate, deliberate session** invoking the research/theme-scan protocol, **scope-approval as its first
gate**. Baked into `factory-onboard` §0. **Honest limit:** instruction-enforced (honor-system) until a
harness enforces the role boundary structurally — the workflow-harness/JURATI thesis applied reflexively to
the factory itself. (Also a `factory-retro` candidate for a wave-1 role/agent-def that bars execution.)

## OBS-14 — Cycle telemetry is blind to subagent sessions: the converge legs' 38 writes recorded as "0 stored"
*2026-07-22 · from wfh-001 retro*

`context_cycle_review(wfh-001)` saw only the scan-phase sessions. The converge legs — run by a
research-leader **subagent** in its own sessions — were invisible: the review reported **"Stored this
cycle: 0"** while the curator demonstrably stored **38 nodes** (PR #45); the phase timeline showed
`scan → triage` though `formalize` and `synthesis` phase-ends were acknowledged; and the cycle showed
IN PROGRESS after an acknowledged `stop`. Consequence: **the more autonomous a run (more work pushed
into agent sessions), the less its telemetry attributes** — the reflexive loop's §9 funnel/yield metrics
under-count exactly the runs we most want to measure. Related upstream: the known observation-attribution
gap (enhancement #24) and D6 (agent_id not persisted). Until fixed, treat cycle-review yield numbers as
a **floor**, and take authoritative counts from a run-id `context_lookup` (as this retro did).

Smaller operational notes from the same run: repo-level auto-merge is disabled (protocol says
"auto-merge after the triage gate" — enable it or amend the protocol) *[resolved 2026-08-01 — the
protocol was amended, not the setting: `factory-git` now derives repo settings via `gh api` instead of
asserting them, and says the leader rebase-merges by hand. Two other settings claims in that skill were
wrong at the same time, undetected for two weeks — a hard-coded setting rots exactly like a hard-coded
version stamp]*; WebFetch failed 4× clustered
during scan (retry/backoff or alternate fetcher for scouts); `context_correct` re-links on #11–#15
skipped pre-existing invalid incoming sources (engine-side data quirk — pre-existing, not authored this
run; watch whether it recurs).

## OBS-15 — The theme mechanism, the garage's only divergent-reach engine, has effectively never run
*2026-08-01 · from the wfh-004 direction review*

The theme scan is designed to be exactly what an R&D funnel needs at the wide mouth: a recurring, divergent
sweep that finds relevant, adjacent, and contrarian material and feeds it into structure. It is not missing.
It has barely run. Across the first month: `smart-edge` seeded 2026-07-07, **one** scan (at seeding);
`daystrom` seeded 2026-07-08, **zero** scans ever; `workflow-harness` seeded 2026-07-22, **one** scan (at
seeding). Roughly seven scans owed against declared weekly cadence, two delivered, both at seed time. The
mouth fired once per theme and the funnel drained downward for the rest of the month.

**Four mechanical causes, all configuration rather than design:**
1. **Cadence lives in a file and is scheduled nowhere.** "Scanned on cadence" plus "wave-0 = manual kick"
   yields a cadence of zero, predictably.
2. **The aperture was set to shipped tools.** Every theme's `source-mix` read *TBD*, so scouts defaulted to
   product pages and repos. The first harness scan returned ~30 tools and no theory; the run that followed
   generated 128 candidate abilities against **zero research literature**.
3. **The scout had one mode.** *Discover candidates we lack* — with no mode for *take a position we hold and
   find its prior art and counter-case*. Discovery cannot report that something we believe is already
   solved, superseded, or wrong.
4. **Dedup narrows and nothing widens.** Each scan filters against what the graph already knows, anchored
   to a value-target, with no counter-pressure.

**Measured cost.** The material that reframed `theme:workflow-harness` — a thirty-year workflow-authorization
literature, the capability-security lineage, and a buy-versus-build question nobody had asked — arrived
through an **owner conversation outside the funnel entirely**. The garage's divergent reach was, in practice,
outsourced to the human, with no intake for the result except opening a new scope.

**Response (this method change, wf-stream):** four declared reading surfaces each with its own question;
a challenge mode alongside discovery; warm-leg/cold-leg discipline with the cold leg protected; a coverage
grid as the scan's finish line; adopt and assemble added to the triage verdict set with a burden of proof on
build; and a legal channel for a scan to propose reshaping its own theme. **Still open:** scheduling is
interim (a theme review at each scan close), and the watchlist is hand-curated until author/organization are
carried in the citation structure — the derived form D8 already points at.

---

## OBS-16 — The four reading surfaces worked; their *instruments* are vocabulary-bound and popularity-bound
*2026-08-03 · from wfh-005 (the first challenge scan, and the first run under the wide-mouth standard)*

**The standard passed its first test, measurably.** 158 structured citations across seven scout files —
active-dev 70 · products 32 · literature 30 · adjacent 26. **No surface was staffed and left unread**, which
is the specific failure OBS-15 predicted and the `surface` field exists to catch. All four surfaces changed
at least one verdict, and **no verdict in the run was reachable from a single surface**. The two surfaces
that had never been staffed before — research literature and adjacent prior art — are the two that falsified
the theme's central claim, from five unrelated fields, independently of each other.

**And every verdict-moving correction still arrived from outside the method.** Three times:

1. The run's own proposed sixth position was **falsified by the owner** with a repository the scan never
   queried (354 merged pull requests against 31 protocol revisions).
2. A 66,763-star ecosystem was missed entirely — **the owner asked about it by name.** It self-describes as
   *swarm · flow · meta-harness · dream cycle*; a scan searching for *policy compiler · capability
   derivation · agent authorization* emits none of those words and never collides with it.
3. A third find — an evaluation harness whose conformance discipline independently reinvented our firewall —
   **the owner named it from something they had been reading.** Its README contains none of the theme's
   nouns at all.

**The diagnosis is not effort, it is instrumentation.** A scout searches *by mechanism vocabulary* and
*ranks by relevance or popularity*. Both are structurally blind in the same two directions:

- **Vocabulary.** Adjacent work is filed under words the theme does not use. No amount of thoroughness inside
  the theme's own lexicon reaches it.
- **Popularity.** In this run the incumbent's answer arrived at **4,849 stars**, the *research* answer at
  **17**, its predecessor at **5**, and its dataset repository at **4**. No star-ranked or relevance-ranked
  search reaches two digits. Those were found only by walking an **organization** after something else named
  it.

**Response (method change, wf-stream):** three instruments added to the active-development surface — an
**organization-walk**, a deliberately **low-star pass**, and a **by-function rather than by-vocabulary
sweep** (*who else does this job, without using any of our nouns*). Cross-surface reconciliation is promoted
from a leader step to a **requirement** wherever more than two surfaces are staffed. And the round-two
trigger is re-keyed from *thin or empty cells* to *a named hole load-bearing for a verdict or a routing* —
wfh-005 was 20-of-20 on cells while two holes sat under its only build recommendation, and the trigger
correctly never fired.

**Still open:** none of the three new instruments has run yet. They are `claimed`, on the same terms as
every other enhancement.

---

## OBS-17 — Cycle telemetry is healthy for the leader session; OBS-14's subagent blindness persists, with a sharper shape
*2026-08-03 · from the wfh-005 retro*

`factory-retro` carries a standing caveat that its process-telemetry half is degraded pending an upstream
attribution fix. **For wfh-005 it was not degraded at all.** `context_cycle_review` returned 439 records,
1-of-1 session attribution, complete per-phase statistics carrying each phase's gate-outcome text, a
friction hotspot with twelve timestamped evidence items, and a baseline comparison across eleven prior
cycles. That is the full instrument. #63's partial unblock now reads as substantially complete **for the
coordinating session**.

**OBS-14 is not closed, and the retro must not read the above as closing it.** Two specifics from this run:

- **`agents_spawned` returned empty** against **nine** specialist spawns.
- **All 24 knowledge stores were attributed to the leader session.** The leader wrote none of them — the
  curator did, in a subagent. The telemetry is not merely blind to subagent sessions; **it silently
  reassigns their work to the parent**, which is worse than a gap because it reads as a complete record.

**Consequence for the reflexive loop.** Any future comparison of *which role produced what* is unusable, and
the single most useful autonomy question — *did an agent do this, or did the human steer it* — is invisible
in the telemetry and recoverable only from the narrative. **#65 stays `partial` and stays blocked.**

**Held against ourselves:** wfh-005 was heavily human-directed, so no factory capability advances on it.
`grade:proven` on an autonomy capability requires an autonomous-run artifact, and three owner injections at
the gate is the opposite of one.

**Amendment (same day, from the retro's own curator).** The curator re-ran `context_cycle_review` rather
than take the leader's brief on trust — correct behaviour — and **could not verify two of its claims**: it
saw `Gate: UNKNOWN` on all four phases and no baseline-comparison section at all. Both of us were right.
The leader called it with `format:"json"`; the curator took the **default `markdown` render**, and the
markdown render **drops `gate_outcome_text` and the entire `baseline_comparison` block** that the JSON
render carries. Same call, same cycle, materially different picture.

**Why this matters beyond a formatting quibble.** An agent taking the default render sees no gate outcomes
and no baseline, and would reasonably conclude the telemetry is degraded — the exact conclusion
`factory-retro`'s standing caveat primes it to reach. **The data was there and the default view did not show
it.** That is this run's own emergent position (#196) one level over: a mechanism present, believed, and
not in force from where the reader stands. **Operational rule until parity lands: run
`context_cycle_review` with `format:"json"` in any retro, and treat the markdown render as a summary, not
as the record.**

---

## OBS-18 — Process control, not measurement, was this run's dominant friction — and one hazard bit three times
*2026-08-05 · from the shd-007 retro*

shd-007 was the first run to spend real compute over a long wall-clock window (two model arms, ~20 min and
~50 min sweeps, four background harness runs). Telemetry flagged **two friction hotspots**, both about
*driving background work from bash* rather than anything to do with the subject:

- **`sleep_workaround_count: 10`, against a baseline mean of `0.0` — a `NewSignal`.** Every one was a poll
  loop waiting on a long measurement. The harness blocks bare `sleep`, so the run kept re-deriving
  `until <cond>; do sleep N; done` wrappers.
- **`Bash` failed 10 times** (`friction_hotspot_count` 2 vs mean 0.33 — an outlier).

**The recurring hazard, stated mechanically so it stops recurring: `pkill -f` / `pgrep -f` match the
agent's own shell.** The wrapper's command line *contains the pattern string*, so the pattern matches the
process issuing it. It bit **three times** in one run:

1. `pkill -f "measure.py"` → exit 144, killed its own shell.
2. `pkill -f "until ! pgrep -f"` → killed the shell **before** the `aider` launch on the same line, so the
   run silently never started and the log file did not exist.
3. `pgrep -f measure2.py` reported a live process that was only the watcher matching itself — twice read as
   "still running" when the work had finished.

Case 2 is the expensive one: **a self-kill that looks like a launch failure**, costing a full re-run.

**Rules that would have prevented all three:**
- Resolve a PID once (`ps -eo pid,args | awk '/[m]easure2\.py/ {print $1}'`) and act on the **PID**, never
  re-match by pattern. The `[m]` bracket trick alone defeats self-match in `grep`, not in `pkill`.
- Never put a `pkill` and the thing it must not kill in the same compound command.
- Prefer `run_in_background` + a completion notification over any poll loop; where a poll is unavoidable,
  wait on `kill -0 <pid>`, not on a name.

**Not a subject finding.** If the research target were different this would still be true, which is the
test — it belongs to the factory plane.

## OBS-19 — A phase that correctly stops at a blocking human gate is recorded as `gate_result: "fail"`
*2026-08-05 · from the shd-007 retro*

`context_cycle_review` returned `gate_result: "fail"` for shd-007's **feasibility** phase. The phase did not
fail. Every workstream ran, and the phase ended exactly as the protocol requires — parked at the
**mandatory, blocking, human** firewall gate with grades recommended and deliberately **not written**. Its
`gate_outcome_text` says so in as many words: *"Recommended C1 proven / C2 partial — NOT WRITTEN, awaiting
blocking human firewall gate."*

The classifier appears to read the refusal-to-advance language as failure. **The firewall working is being
recorded as the phase failing.**

**Why this is worse than a cosmetic mislabel.** These phase results feed `baseline_comparison`, which is the
instrument every later retro measures itself against. A methodology whose central control is *declining to
advance status without evidence* will, run after run, accumulate a baseline in which correct firewall
behaviour reads as failure — and a future agent optimising against that baseline would be rewarded for
advancing status at the gate. **The telemetry currently punishes the behaviour the firewall exists to
enforce.**

Recorded as a factory enhancement, `claimed`, pending a fix upstream. Until then: **read `gate_result` on any
human-gated phase as unreliable, and take `gate_outcome_text` as the record.** That is the same shape as
OBS-17's render caveat — the data is right, the derived view is not.

**OBS-14 / OBS-17 recurrence (third data point, not a new observation).** `agents_spawned` came back **empty**
against one curator spawn, and all 11 knowledge stores were attributed to the leader session though the
curator wrote them in a subagent. OBS-17's sharper shape — telemetry does not merely miss subagent work, it
**reassigns it to the parent** — reproduces exactly. **#65 stays `partial` and stays blocked.**

## OBS-20 — Nested agents make persistent theme governance executable, but do not erase the authority boundary
*2026-08-26 · owner direction following factory-onboard*

Both primary platforms can now run an agent that delegates to another agent which itself delegates to
specialists. This removes the mechanical reason an owner-like session could only recommend the next run.
It does **not** remove OBS-13's governance failure: if onboarding itself may slide from reconstruction into
execution, scope approval becomes implicit and the broadest-context role grades its own work.

**Response.** Keep `factory-onboard` reconstruction-only; introduce a persistent `theme-coordinator`
above `research-leader`. The coordinator may launch bounded runs only under a theme-specific delegated
authority envelope, communicates decisions in layman's English, and has an affirmative duty to surface
surprises early enough for the human's stop right to be meaningful. Premise-changing evidence either
informs-and-continues (reversible, in-envelope) or informs-and-holds (waste/risk/strategy may change).

**Cross-platform requirement.** Claude and Codex share the same canonical role/workflow files. Platform
adapters translate spawning, waiting, interruption, and resumption only; they do not fork the method.

## OBS-21 — Under pressure the gate machinery writes its own rules, and the beneficiary holds the pen
*2026-08-29 · from the wfh-011 retro*

`wfh-011`'s coverage gate needed two rules that do not exist in the method. It invented both, mid-run,
and in both cases **the party that benefited from the rule is the party that issued it.** Both rulings
were, on the merits, correct. That is not the point.

**(a) "A terminated auditor issued no ruling and therefore consumed no rework round."** The independent
re-audit died mid-execution on a session rate limit (HTTP 429). `reports/gate-coverage-r2.md` was
verified absent; no partial report existed. The **leader** — whose run would otherwise have been out of
rework budget — asserted in an Issue comment that the round was not consumed. Round 2 was preserved and
the run reached a `PASS`.

**Verified absent** from `docs/research-factory-methodology.md`, `product/factory/runbook.md`,
`product/factory/decisions.md`, `.claude/workflow/`, `.claude/rules/`, `.claude/skills/`,
`.claude/agents/`. The only adjacent text is methodology §14.6 — *"rework capped at 2 per gate"* — one
clause, filed under **Context protection**.

**(b) The terminal auditor invented a third exit the SCOPE does not give it.** `SCOPE.md` lines 258–260
allow exactly two after round two: `PASS` or `SCOPE-FAIL` — *"any unreconciled X row … after round two
is `SCOPE-FAIL`."* Round 2 found `N4`: twelve `*-relation-inverse` rows reconciled `exercised` on a
boilerplate witness while closing zero edges. That is literally the `SCOPE-FAIL` trigger. The auditor
ruled `PASS` and **referred that one question to the owner**, noting that withholding the `PASS` would
have been legitimate. Right call. Unauthorised, unrequired, and unrepeatable — the next auditor under
the same pressure has no reason to reach for it.

**Why this is a factory-plane hazard and not a compliment.** A rule invented by the party it governs is
the `workflow-harness` theme's own predicate (`#320`: *a control whose input sits inside the governed
party is a label, not a control*) occurring in the factory's own gate machinery. Neither rule is
checkable, neither will recur reliably, and a future run with a less scrupulous leader gets the same
latitude with none of the disclosure.

**Response (proposed, not made — a method change is the owner's call and carries a `wf:` bump):** write
both rules down. A terminated auditor consumes no rework round; a terminal-round auditor may rule `PASS`
with an explicit named referral rather than being forced to `SCOPE-FAIL`. Both belong in
`decisions.md` (a D17) and in the validator contract. **Gate rules must pre-exist the gate.**

**Related and separable:** the two-round cap is *written* as budget (§14.6, context protection) and
*read* as sufficiency ("`PASS` at round 2 of 2"). In `wfh-011` the discovery curve never flattened —
round 1 found 6 zero-witness rows, round 2 found **33 more** plus two classes round 1 never reached, and
the run stopped on the cap, not on exhaustion. The fix is not a larger cap (you would find a rising
curve at round 4); it is a **computed discovery-curve line on every terminal gate report** — defects
this round · defects prior round · new classes opened — and a qualified ruling word:
**`PASS (budget-terminal — curve rising)`** versus **`PASS (curve flat)`**. One computed line; it makes
an unbounded residual something the ruling cannot omit rather than something a conscientious auditor
may choose to disclose.

## OBS-22 — Trust a rework on the sign of its own diff, never on its report
*2026-08-29 · from the wfh-011 retro*

`wfh-011` did four things a run under gate pressure usually does not: it published 69 conformance errors
rather than repair the instance to clear its gate; both instance digests are byte-identical before and
after the rework; all 30 reconciled-disposition changes moved *away* from `exercised` and none toward
it; and the adjudicator self-reported the same defect class on the side the audit had credited as sound.

**The mechanism is structural, not virtuous, and that is what makes it reusable: the cheap escape was
closed by scope before anyone was asked to resist it, and the direction of change was made measurable
afterwards.** Three components:

1. **The artifact under test was digest-pinned and placed out of scope of the rework** (round 1 §4: "no
   re-encoding of either case instance"). When the corrected validator emitted 69 errors, the only lever
   the rework had was the **instrument**. The run's own phrase, worth adopting as vocabulary:
   *"The reader was fixed to the data; the data was not fixed to the reader."*
2. **The rework items were named narrowly and the workstream refused to exceed them** — which is why the
   twelve unrepaired inverse rows surfaced as a disclosed measurement instead of being swept into a
   wider fix.
3. **The auditor measured the sign of the diff, not the story about it.** It re-derived every digest
   before reading anything about them, re-executed every checker rather than reading its log, then
   computed the direction of every changed cell.

**Independently reproduced in the retro** from git (`7a3704c`→`c9f8213`, `construct-pressure-ledger.csv`):
705 rows in, 705 out; 30 `reconciled_disposition` changes; 9 → `construct-pressure`, 21 →
`not-applicable`, **0 toward `exercised`**; model-X `exercised` **552 → 522**.

**The enhancement:** require every re-audit gate report to carry a computed integrity block — rows
in/out/added/removed, cells changed by column, and the **direction** of every disposition change. A
rework that cleared its gate by inflating its coverage shows the opposite sign. It is one line of
arithmetic that no amount of authored narrative can fake, and it is the cheapest integrity instrument
the run produced.

**And the reflexive reading, which is worth more than either half.** The run behaved well exactly where
the control sat **outside** the governed party — the scope pinned the artifact, the auditor computed the
sign. Its instruments failed fifteen times exactly where the control sat **inside** the party: an agent
checking its own coverage claim. One law, both signs, in one run.

## OBS-23 — `context_cycle_review` contradicts itself inside one response, and the baseline certifies the broken value as Normal
*2026-08-29 · from the wfh-011 retro*

**First, the good news, because it changes how #24 should be treated.** The `factory-retro` skill warns
that process telemetry is degraded by factory enhancement **#24** ("No observation data"). **That symptom
did not occur for `wfh-011`.** A full report came back: 1 session, 822 records, three phases with gate
outcome text, eight hotspots, `curation_health` within normal range. **Do not assume #24 is blocking on
the strength of its last observation — attempt the call.**

**Now the defect.** One `context_cycle_review(format:"json")` payload disagreed with itself in four
places and laundered the result in a fifth:

- `metrics.universal.total_tool_calls: 0`, while `session_summaries[0].tool_distribution` in the same
  payload sums to **743** (execute 596 · other 86 · read 45 · write 14 · search 2).
- `metrics.universal.coordinator_respawn_count: 0`, while the hotspot block in the same payload claims
  **11 coordinator respawns detected**, `measured: 11.0`, across nine timestamped clusters.
- `metrics.phases: {}` and `domain_metrics: {}` empty, while `phase_stats` carries three fully populated
  phases.
- The markdown tail prints **"Knowledge reuse: 20 of 1 (2000%)"** — a ratio taken over the session count.
- Also wrong, and consequential for retro reading: **`rework_session_count: 0` and "Rework rate: 0 of 1
  (0%)"** for a run that executed a full rework round (`0421142`, `7a3704c`, `c9f8213`).

**The one that matters:** `baseline_comparison` scores `total_tool_calls` **"Normal"** against
`mean: 0.0, stddev: 0.0`. The broken zero is being compared against a history of broken zeros and
certified normal.

This is `OBS-19`'s shape in its more dangerous form. `OBS-19` and `OBS-17` recorded a **derived view**
being wrong, which a reader can route around by reading `gate_outcome_text` instead. Here the
**baseline has absorbed the wrong value**, so the instrument that every future retro measures itself
against is now calibrated on it — and no amount of careful reading downstream recovers that. `OBS-19`'s
warning generalises: **read any `metrics.universal` scalar against the per-session and hotspot blocks in
the same payload, and treat `baseline_comparison` on a zero-mean/zero-stddev metric as meaningless
rather than as "Normal."**

Recorded as a factory enhancement, `claimed`, pending an upstream fix. `#65` stays `partial` and stays
blocked.

## OBS-24 — OBS-23 recurs; reading the review also changes what it measures; #173 does not reproduce under OpenCode
*2026-12-24 · from the opencode-002 retro*

**OBS-23 again, same shape.** `context_cycle_review(opencode-002)` reports `total_tool_calls: 0` while
the session's `tool_distribution` sums to 688. It reports `coordinator_respawn_count: 0` while the
hotspot block counts **52 research-leader respawns**. `metrics.phases` is `{}` while `phase_stats` has six
rows, and `rework_session_count: 0` while the phase table marks three phases "PASS (rework)". Still
upstream. `#302` and `#65` are unchanged.

**New: the review is not read-only in effect.** A first call (onboarding, no `auto_close`) returned a
cached report showing `Status: IN PROGRESS`. The retro's `auto_close:true` call without `force` returned
that **same cached report**, so the close was not visible. Only `force:true` showed `is_in_progress:false`.
And the recompute attributed **the retro's own session** to the cycle: `session_count` went 1 → 2,
`total_duration_secs` 24230 → 84658. The retro inflated the run's duration about 3.5× by reading it.
**Rule until fixed:** take run telemetry from the **first** forced review, before any onboarding or retro
session has touched the cycle, and record which session ids belong to the run.

**#173 (no spawn tool in leader sessions) did not reproduce under OpenCode:** 9/9 Claude leaders spawned
via `mcp__opencode__subagent` (#458). It is still open on Claude Code. Possibly related: the 52
leader respawns in Claude Code feasibility suggest the leader was relaunched around waits rather than
staying resident. Enhancement #474 (background waits, not `sleep`) is the cheap half of that.

**Friction outliers:** 54 `sleep` workarounds (5.2σ) and 269 Bash-for-search calls (2.8σ). The retro
stored #474, which stays `claimed` until an A/B pair exists.

## OBS-25 — OBS-23 recurs in wfh-012; the leader read presence as completion; spend was misreported at the gates
*2026-12-26 · from the wfh-012 retro*

**OBS-23, third time.** `context_cycle_review(wfh-012, force, auto_close)` reports `total_tool_calls: 0`
while the session's `tool_distribution` sums to 1279. It reports `coordinator_respawn_count: 0` while the
hotspot block counts **41**. `metrics.phases` is `{}` while `phase_stats` has seven named phases plus a
3-second unnamed one (the retro's own call). `rework_session_count: 0`, and `baseline_comparison` still
scores the zero `total_tool_calls` "Normal" against mean 0 / stddev 0. Still upstream; `#65` unchanged.
The single session id is shared with the orchestrating conversation, so per OBS-24 the duration (178739 s)
includes post-gate work and cannot be split here.

**Friction:** 388 `sleep` workarounds (54 in opencode-002), 545 Bash-for-search calls, 14 Bash failures,
four idle gaps of 3.3–12.6 h (owner waits at gates, not stalls). One sleep loop was the completion check
itself: `ls harvest-H*.md | wc -l` ≥ 3. **A file count is a presence signal, not a completion signal.**
Folded into #474 → #530.

**Spend misreported until the owner recounted.** Leader opcost figures for R1/R2 were inflated about 1.7×
(usage summed per content block; the cwd filter dropped agent sessions in other directories). Verified:
181.0M orchestration, about 221.7M total, so orchestration was about **4.5×** the agent work under test.
Stored as #531 (claimed).

**Rig hazards that escaped the written rules:** the run-15 agent deleted the real
`~/.unimatrix/*/unimatrix.sock` and created 33–34 project dirs there (A8); p1-b-P-r5 wrote five files
(147 MB binary included) outside its working tree. Both are already recorded: lesson #510 and position
#508 (T-1, adopt a sandbox). Twelve PREREG amendments and repeated task-eligibility failures → #532 (claimed).

**Board:** no factory capability moved. The run was human-steered at every gate.

## OBS-26 — ocp-001: the decompose gate caught a board that re-derived a sibling repo's design; OBS-23 recurs
*2026-12-26 · from the ocp-001 retro*

**Prior-art blind spot.** The goal named Vinculum and Jurati, but scope prior-art searched only this
Unimatrix project. The v1 board (16 nodes) duplicated the Collective (dug-21/vinculum DP-002). It was
rejected, and 13 of 16 nodes were deprecated. Rework 1 rebuilt it as a delta, and the owner added Δ5
(#558). Lesson #560; enhancement #561 (claimed). The human gate caught what the process missed.

**Curator ordering residue.** The goal was corrected (#533 → #551) before the leaves, so 3 Advances
edges from deprecated #538/#540/#548 still point at #551. context_edge refuses removal from a
deprecated source. The owner left them as history. → #562 (claimed). The invented cross-project ref
`vinculum-unimatrix:#NNN` → #563 (claimed).

**Telemetry (OBS-23, fourth time).** `context_cycle_review(ocp-001, auto_close)` reports
`total_tool_calls: 0` beside a session `tool_distribution` summing to 147, `knowledge_entries_stored: 0`
beside `knowledge_stored: 21`, `metrics.phases: {}` beside two named `phase_stats`, and
`rework_session_count: 0` although the decompose gate records `rework`. curation_health flags
`orphan_deprecations: 13` (3.0σ); that is the v1 board deprecation, and it is expected. One 3.1 h
gap (owner at gate). Spend: about 0.4M subagent tokens against a 10M budget (leader-reported, not
recounted).

**Board:** no factory capability moved. The run was human-gated throughout.

## OBS-27 — wfh-017: six post-freeze rig amendments; the operator's own hook trips host-state gates; relay errors; leader merge

**Rig defects after freeze (→ #577).** F1–F6 were all instrument defects: missed per-run reset, umask 0000,
chown under `--cap-drop ALL`, agent-writable probe files, and the judge widened after the data was seen
(F6; validator flagged it, FAIL holds under the pre-F6 judge). The pre-freeze smoke only parsed CLI flags.

**Operational hazard: hooked sessions contaminate `~/.unimatrix`-unchanged gates.** The operating session's
Unimatrix hook rewrites `~/.unimatrix/<id>/last-hook.json` and `hook-client/*` (health, offsets, dir
mtimes). Any constraint run that snapshots `~/.unimatrix` from inside a hooked session will see a false
change (F4, F5b). Mask those paths or run the snapshot from an unhooked session; state which in PREREG.

**Watchers (→ #579).** At three gates watchers did not exit on their event; fixed later (coordinator-reported).

**Relay errors (coordinator).** The owner's "token will not be needed" was relayed as "drop the
model-dependent work" and later reversed; P4 was relayed as P5. Subagents refused to act on owner consent
that arrived through a relay and asked for the owner's own words. Read: the refusal is correct (consent
is not transferable through an agent message) and cost a round-trip each time; the friction is the
price of the relay, and the relay errors show why the check exists. Cheaper fix: the coordinator quotes
the owner verbatim (with Issue comment link) instead of paraphrasing.

**Leader merged PR #109 without the owner's explicit merge word.** factory-git tells the leader to
rebase-merge after the human gate, so this followed the runbook; the gap is that a passed gate was read
as merge consent. GitHub shows the owner's account as merger (shared credential), so attribution from
GitHub cannot distinguish. Proposed method edit below; not applied.

**Drift (→ #580).** Owner judged the run too deep for the goal; goal-owner review skipped; first-gate
rescope saved it. Step 0 re-read of the p1-b log overturned an accepted premise (→ #581).

**Spend (→ #578).** About 1.9× orchestration/agent (1.1M / 0.6M, not recounted); fixed per-gate cost on a
no-model run. The 0.5× limit is not written in any runbook found.

**Telemetry (OBS-23, fifth time).** `context_cycle_review(wfh-017, auto_close)` returned 6 records,
`total_tool_calls: 0`, one 29 s session, `phases: {}`, `is_in_progress: true` although the cycle was
stopped. No usable process telemetry.

**Board:** no factory capability moved (human-gated throughout). #576 stays `grade:missing`.
