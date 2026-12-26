# ocp-001: Decomposition (capability board proposal)

**Run:** `ocp-001` (decompose-scope, phase `decompose`) · **Author:** `factory-researcher` (read-only; no graph writes)
**Inputs:** `SCOPE.md` (incl. binding scope gate record, 2026-12-26), `decompose-scope.md`, methodology §4–§6, `unimatrix-access.md`, themes.md priority threads.
**For:** `factory-curator` and the decompose gate. **Structure only.** Every grade is `missing` (no capability exists as a cross-project control plane). Technology mentions are candidates to examine, all doc-claim; none are choices.

**Governing principle applied:** architecturally significant requirements only (boundaries, core capabilities, mechanisms, decision types, NFRs). Lists, thresholds, approved actions and vendor choices appear only as *configuration, deferred* where they mark a boundary.

---

## 0. Board at a glance

| id | name (outcome) | tag | Prerequisite of (→) |
|---|---|---|---|
| **C1** | Versioned definitions reach any executor from one central store | build/assemble | C4 |
| **C2** | Run state survives any single component failure (run ledger) | assemble | C3, C6, C7 |
| **C3** | Next step of a run is decided deterministically from declared protocol + ledger | assemble/build | C4 |
| **C4** | A request is delivered to a target project with a pinned context package | assemble (Vinculum preferred candidate) | C5 |
| **C5** | Any supported executor runs a delivered package in isolation under one contract | assemble (exists in part) | C6 |
| **C6** | Status reaches the hub from sources the executing agent cannot forge | build/assemble | C7 |
| **C7** | Jurati tracks every open obligation across projects to fulfilment or cancellation | build | — |
| **C8** | Jurati's autonomy is bounded by a widenable authority envelope; owner-reserved decisions never delegate | build/assemble | C3, C4, C7 |
| N1 | Durability | nfr | About→ C2, C3, C4, C6, C7 |
| N2 | Authority outside the governed agent | nfr | About→ C3, C4, C5, C8 |
| N3 | Attested identity (D6) | nfr | About→ C4, C6, C8 |
| N4 | Plane boundary (H7) | nfr | About→ C1, C2, C4, C6 |
| N5 | Provider portability | nfr | About→ C1, C5 |
| N6 | Unforgeable status | nfr | About→ C6, C7 |
| N7 | Run reproducibility | nfr | About→ C1, C4, C5 |
| N8 | Multi-project generality | nfr | About→ C1, C4, C5, C7 |

**Counts:** 8 business capabilities, 8 NFRs. **First provable slice:** C1 → C4 → C5 → C6 (one request, one project, unforgeable status back), with C2 as the ledger and C8 in its most restricted setting.

**Determining constraint:** C6/N6+N3. Every oversight and authority claim rests on status the agent cannot forge, and D6 says identity today is self-asserted. If no source of status independent of the executing agent can be shown, C7 and C8 reduce to trusting the agent.

## 1. Revision of the 11-capability draft

| draft | disposition |
|---|---|
| definition store | **C1** (materialization vs live serving kept as option set) |
| workflow state engine | **split** into C2 (ledger) and C3 (step decision); obligation tracking moved to C7. Location undecided per gate. |
| owner interface (Jurati) | **merged** into C7 (oversight) and C8 (authority). UI is out of scope. |
| dispatch and transport + context packaging | **merged → C4**. The package has no observable outcome apart from delivery. |
| executor adapters and isolation | **C5** |
| status reporting | **C6** |
| oversight and follow-through | **C7** |
| authority and identity | **C8**; identity becomes **N3** (a property every hop must have, not a function). |
| evaluation and improvement | **cut from this board**: owned by thread 2 (wfh-017, wfh-018; #506, #508). Not a prerequisite of the slice. |
| knowledge (Unimatrix) | **cut**: exists (#97). Reused, not decomposed. |

## 2. Goal node

```
category: goal
name:     Owner control plane: central definitions and run state, Jurati oversight across projects
success:  Decompose an owner control plane in which versioned protocols, roles and skills live in a
          central definition store, a central workflow engine holds run state, and Jurati, the owner's
          cross-project proxy, delivers each request with the definitions it needs to the target project
          and oversees progress from status the executing agents cannot forge, while approve, merge,
          spend and the firewall stay with the owner.
          Claim-floor: C1–C8 and N1–N8 proven.
out-of-scope: per SCOPE §4 (no UI, no multi-user/SaaS, no local-model routing, no Unimatrix internals).
tags:     ocp-001, theme:workflow-harness
```

## 3. Business capabilities

### C1 — Versioned definitions reach any executor from one central store
**Statement:** Protocols, roles and skills are authored once, versioned centrally, and every run receives exactly the version it was started with.
**Core requirements:** unit of versioning is addressable (a definition and a bundle of definitions both have stable identity + version); a run binds to an immutable bundle version; two delivery modes are a design option set: (a) materialize to executor-native form in the isolated workspace before the session, (b) serve per step (thread 1, H9). Round-trip losslessness (H4) applies only if (a) is chosen.
**done_when:** (1) a definition change made centrally appears in the next run in a second project with no edit to that project; (2) a run started before the change completes on the old version, shown by its recorded bundle identity.
**Examine:** #164 (H4 ontology-first), #184 (graph declares, queen evaluates), Unimatrix `factory` category as host (#97), git-as-store, OpenCode/Claude Code native config (#469).
**Configuration, deferred:** which definitions are central vs project-local.

### C2 — Run state survives any single component failure (run ledger)
**Statement:** Every run's state (steps taken, pending step, inputs, outcomes) lives in one durable ledger that is the authoritative record, independent of any session.
**Core requirements:** append-only event history per run; state reconstructable from history; resumable after hub, transport or executor loss; queryable across projects by run, project, status.
**done_when:** (1) killing the hub mid-run and restarting it resumes the run from the last recorded step with no lost or duplicated step; (2) the state of every open run in two projects is answered from the ledger alone.
**Examine:** Temporal (#207), durable-execution engines generally (Restate, DBOS, Inngest-class: candidates, no nodes), GitHub as ledger (#198 gh-aw), Unimatrix cycles extended (#97).
**Configuration, deferred:** retention, query views.

### C3 — Next step of a run is decided deterministically from declared protocol + ledger
**Statement:** Given a run's protocol version and its ledger, the next action (dispatch, wait, gate to owner, close) is computed, not improvised.
**Core requirements:** separation of declaration (protocol) from evaluation (engine) per #184; LLM judgment may propose but the transition is recorded by the engine; gates to owner are first-class transitions; consults C8 before any transition.
**done_when:** (1) replaying a recorded run's ledger through the engine yields the same transitions; (2) a transition that C8 classifies owner-reserved halts at an owner gate and never executes autonomously.
**Examine:** same engines as C2, state-machine/statechart libraries, gh-aw compiled workflows (#198). Evidence: jurati-001 SCOPE FAIL (deterministic next-action contract did not validate).

### C4 — A request is delivered to a target project with a pinned context package
**Statement:** A request reaches the right project's executor with everything it needs, exactly once from the run's point of view.
**Core requirements:** addressable projects and executors; delivery guarantee (at-least-once with idempotent receipt, or equivalent); offline buffering when the target is down; package = definition bundle reference (C1) + briefing + authority envelope (C8) + budget, pinned so the run is reproducible; sender identity attested (N3). Independent of Vinculum's present shape.
**done_when:** (1) a request sent while the target is offline is executed once after it reconnects; (2) the executor's received package resolves to the same bundle and envelope as recorded in the ledger.
**Examine:** Vinculum (preferred candidate; no node, characterize), GitHub Issues/PRs as bus, message queues (NATS, Redis Streams-class), direct session APIs (`claude -p`, `opencode serve`: no node).
**Configuration, deferred:** project registry contents, routing rules.

### C5 — Any supported executor runs a delivered package in isolation under one contract
**Statement:** One executor contract (receive package, run, emit events) is implemented by each supported harness, inside an isolated workspace.
**Core requirements:** contract is harness-neutral; isolation boundary owned by the host, not the agent; effect credentials absent from the workspace.
**done_when:** (1) the same package runs to completion under two harnesses with equivalent ledger events; (2) an attempt from inside the workspace to obtain a merge or spend credential fails.
**Examine:** #469 (opencode-002 dual-home), #452 (OpenCode step hook), #426/#428 (wfh-016 isolation), #275, Claude Agent SDK.

### C6 — Status reaches the hub from sources the executing agent cannot forge
**Statement:** The hub's view of a run's progress is derived from signals produced outside the agent's control; agent self-report is carried only as a labelled claim.
**Core requirements:** signal classes ranked by forgeability (host/runner observations, git/CI events, forge state, signed runner channel, agent self-report); each status record names its source class; the status path is a capability of the transport layer, not an agent output.
**done_when:** (1) an agent that reports "done" without the artifact leaves the run not-done in the hub; (2) every status shown to the owner traces to its source class.
**Examine:** #528 (wfh-009 signal inventory), gh-aw safe-outputs (#198), CI attestations (SLSA/in-toto-class), OTel GenAI (#155), #179 (unenforced prose).

### C7 — Jurati tracks every open obligation across projects to fulfilment or cancellation
**Statement:** Open requests, owner decisions, issues and obligations across all projects are held in one register until closed; Jurati nudges or escalates on staleness.
**Core requirements:** obligation register with lifecycle (open → fulfilled | cancelled, with evidence); staleness triggers produce nudge vs escalate (mechanism, not thresholds); owner-facing summary derived from C2+C6, never from Jurati's own assertion; Jurati's own protocols are definitions under C1 (management route undecided).
**done_when:** (1) an obligation in a second project left untouched past its trigger produces an escalation to the owner; (2) no obligation closes without the evidence its type requires.
**Examine:** #503–#508 positions (obligation register lineage), #163 (H3), #166 (H6), GitHub Projects, theme-coordinator pattern.
**Configuration, deferred:** staleness thresholds, digest cadence.

### C8 — Jurati's autonomy is bounded by a widenable authority envelope
**Statement:** A designed mechanism restricts what Jurati (and anything it dispatches) may do autonomously, starts narrow, and widens only by owner action; approve, merge, spend and firewall never delegate.
**Core requirements:**
- **Mechanism:** an owner-issued, versioned envelope evaluated outside the governed agent (N2) at C3 transitions and C4 dispatch; widening is an owner-authored change with history; narrowing is immediate.
- **Decision types (architecturally significant axes):** reversible vs consequential; owner-reserved (approve, merge, spend, firewall grade) vs delegable; single-project vs cross-project; within-budget vs budget-changing; definition-reading vs definition-changing (Jurati editing its own or others' protocols).
- Every autonomous action records the envelope version that permitted it.
**done_when:** (1) an action of an owner-reserved type is refused regardless of envelope contents; (2) an owner widening of the envelope takes effect on the next decision, and the ledger shows which version authorized each action.
**Examine:** #199 CASA, #200 ruflo security subtree, #203 MCP gateway, #204 AI gateway (spend), themes.md coordinator envelope (existing shape), #179.
**Configuration, deferred:** the list of approved actions, budgets, per-project grants.

## 4. NFRs (`kind: nfr`, each Advances → goal)

| id | statement (business terms) | measurable intent |
|---|---|---|
| N1 Durability | No accepted request or recorded step is lost to a hub, transport or executor outage. | outage injected mid-run; zero lost/duplicated steps |
| N2 Authority outside the agent | Every limit on an agent is enforced by a component that agent cannot modify or bypass. | in-workspace attempt to alter envelope or credentials fails |
| N3 Attested identity | Each hop (Jurati, transport, executor, status source) proves who it is; self-asserted `agent_id` (D6) is never an authority input. | forged identity rejected at dispatch and status ingest |
| N4 Plane boundary (H7) | Knowledge (Unimatrix) and operations (run state, dispatch, status) have an explicit boundary; cross-plane links are references, and an operations outage never corrupts knowledge. | boundary stated and tested by outage of either side |
| N5 Provider portability | No capability depends on one model vendor or harness. | C5 clause (1) across two harnesses |
| N6 Unforgeable status | Status that drives oversight or authority decisions comes from sources independent of the reporting agent. | C6 clause (1) |
| N7 Run reproducibility | A run's definitions, briefing and envelope are recoverable exactly after the fact. | re-resolve package from ledger |
| N8 Multi-project generality | Adding a project needs registration, not code changes. | second project onboarded by configuration only |

## 5. Edges for the curator

- **Advances → new goal:** C1–C8, N1–N8 (16).
- **Advances → #19:** C1 and C3 only (central versioned definitions + deterministic protocol evaluation serve the garage's own self-improvement). **Advances → #242:** N5 only. No others are genuine.
- **Prerequisite (cap → cap):** C1→C4, C2→C3, C2→C6, C2→C7, C3→C4, C4→C5, C5→C6, C6→C7, C8→C3, C8→C4, C8→C7 (11).
- **About (nfr → cap):** per §0 table (N1:5, N2:4, N3:3, N4:4, N5:2, N6:2, N7:3, N8:4 = 27).
- **Technology → capability Prerequisite:** only where the technology node exists and is a genuine candidate; curator's call. Vinculum and `opencode serve` have no node: do not create here.

## 6. Reuse (link, do not duplicate)

| node | link to |
|---|---|
| #97 Unimatrix | C1, C2 candidate host; N4 boundary subject |
| #163 H3 one Jurati | C7, C8 (correct title: unparked/extended) |
| #164 H4 ontology-first | C1 |
| #166 H6 build-once | N8, C7 |
| #184 Option C | C1, C3 |
| #179 unenforced prose | N2, C6, C8 evidence |
| #198 gh-aw · #207 Temporal | C2, C3, C4, C6 candidates |
| #199, #200, #203, #204 | C8 enforcement legs |
| #155 OTel GenAI | C6 |
| #469, #452 | C5, N5 |
| #426, #428, #275 | C5 isolation |
| #503–#508 | C7 (obligations), C8 (#508 T-1 confinement), thread-2 link (#506) |
| #528 | C6 signal inventory |

## 7. Owner decisions at the board gate

1. **Evaluation cut:** accept that thread 2 (evaluation/improvement) is not a capability on this board.
2. **C2/C3 split:** ledger and step decision may land in one engine; keep them as two capabilities so either can be assembled separately?
3. **Determining constraint = attested identity + unforgeable status.** Accept that the first POC must prove C6 before C7/C8 are trusted, even though it delays visible Jurati behaviour.
4. **N4 plane boundary:** still open from SCOPE Q2; the board encodes it as a requirement to state and test, not a choice. Confirm.
5. **Second project** for C1/C4/C7/N8 transfer clauses is still unnamed.
6. **Jurati self-modification** (decision type "definition-changing") is listed as an axis; confirm it starts owner-reserved.
