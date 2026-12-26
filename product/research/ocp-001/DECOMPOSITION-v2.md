# ocp-001: Decomposition v2 (rework 1 of 2): evolve the Collective

**Status:** decompose phase, rework after board #533–#549 was NOT APPROVED (Issue dug-21/arch-research#107).
**Owner ruling:** the Collective (dug-21/vinculum) is current state. Start from it. Evolve it where we can do better.
**Method:** desk reading of the sources in §7 only. Status words below describe *design* state as the source documents give it. Build state is a doc-claim that was not verified here, and no grade moves.

**Boundary (HANDOFF-vinculum.md):** the garage ran the Collective's only POC (workflow-harness-015). Vinculum builds everything else. The garage remains a registered project and owns model routing. Garage deltas are therefore **research and proposals into Vinculum's map**, not a parallel build.

**Terminology:** COMMANDS.md (DP-004) prevails over DP-002 wording. DP-002's `rule`/`sever`/`refresh` became `decide`/`stop`/`query`, and DP-002 N2's "runner records `report`/`escalate`" became runner-only `record` + project `report`/`escalate`. Vinculum node ids below are the DP-002/003/005 "Applied" ids. Several were reissued later (#236→#242, goal floors →#350–#352), so the curator resolves each with `mode:"current"` in Vinculum's project.

---

## 1. Mapping: v1 board → Collective counterpart

Status: **EXISTS** (decided and designed in the Collective, a node exists) · **DESIGNED-NOT-BUILT** (in vision or decision text, post-v1, no node) · **DELTA** (not in the Collective).

| v1 | Node | Counterpart (repo · path · Vinculum node) | Status | Action |
|---|---|---|---|---|
| C1 versioned definitions from one central store | #540 | vinculum · PRODUCT-VISION "Where this is going" (signed definition registry) · COMMANDS `direct` kind `install` (candidate) · DP-003 D12 · N8 #237 (one-off install of skills by digest) | install: EXISTS (designed) · per-run definitions: **DELTA** | **Correct** → Δ1 (per-`direct` delivery of pinned definitions) |
| C2 run ledger survives failure | #539 | vinculum-log README (append-only commands/events) · PV principle "Every action is an event" · DP-003 D6 · N6 #235 (resume from files; stalled run resumes) | EXISTS | **Deprecate**, naming vinculum-log + #235 |
| C3 deterministic next step | #538 | vinculum · PV "Deterministic first… Models never sequence work" + "Where this is going" (sequencing moves into the runner, with a signed definition registry) | DESIGNED-NOT-BUILT | **Correct** → Δ2 (signed registry + runner sequencing) |
| C4 request delivered with pinned package | #537 | COMMANDS envelope (`subject`, `thread`, `expires`, signature over payload digest) · N1 #230 · N8 #237 · DP-005 #347 remote round trip | EXISTS (designed) | **Deprecate**, naming #230/#237/#347. Its "pinned definitions" clause moves to Δ1 |
| C5 executor runs package in isolation, one contract | #536 | vinculum PV Collective table (Drone Runner) · principle "agents are started through an adapter; no vendor named" · #242 (was N7 #236) · DP-003 anchor "Agent runtime" (garage wfh-016) | EXISTS (designed; H9 failed in ASS-004) | **Deprecate**, naming #242 + PV adapter principle. Isolation research stays with wfh-016 |
| C6 unforgeable status | #535 | COMMANDS Events (`record` runner-only; project `report`/`escalate` are claims; Rule 4) · N2 #231 · DP-003 D6/H3 | EXISTS (designed; H3 research evidence) | **Deprecate**, naming #231 + COMMANDS `record` |
| C7 Jurati tracks obligations across projects | #534 | vinculum PV Collective table (Jurati: priorities, briefs, triage, drafting commands; never signs; no repo access) · N4 #233 (brief from the Vinculum's view alone) · `thread`/`causes` ids (COMMANDS "Deliberately absent": no thread objects) · N6 #235 (stall) · #348 read/draft boundary | EXISTS (designed) | **Deprecate**, naming #233 + #348. A separate obligation register is rejected by COMMANDS ("no object to keep consistent") |
| C8 widenable authority envelope | #541 | COMMANDS `set tier` / `set standing-order` (autonomy) vs `pause` / `membership` (integrity), "every setting is marked integrity or autonomy, never both" · DP-003 D7/D9 (permission from what is signed; scoped trusted-keys list) · #345 · DP-005 addendum (Jurati key autonomy-class only) | EXISTS (designed; seam built per DP-005) | **Deprecate**, naming COMMANDS `set` + #345 |
| N1 durability | #542 | vinculum-log · #235 · DP-003 D6 | EXISTS | **Deprecate** (folds into C2's counterparts) |
| N2 authority outside the agent | #543 | DP-003 anchors table + H2 · #242 · #243 (signed framework artifacts) | EXISTS | **Deprecate**, naming #242/#243 |
| N3 attested identity | #544 | unimatrix PV `trusted-identity` · V2-ProductVision `trusted-identity` (T1–T3, identity only narrows) · jurati PV goal #4 (★ primary) · Collective: authority comes from signature (D7), never identity | EXISTS (owned outside this project) | **Deprecate**, naming Unimatrix `trusted-identity` + Jurati goal #4 |
| N4 plane boundary | #545 | unimatrix V2-ProductVision "Boundary" (not an orchestration engine) + principle 11 ("answers and never initiates") · vinculum PV Collective table (Unimatrix owns knowledge, not orchestration; Vinculum owns the event log and views) | EXISTS (decided) | **Deprecate**, naming V2 principle 11. The test clause carries into Δ3 done_when |
| N5 provider portability | #546 | vinculum PV "No single-ecosystem dependency" + COMMANDS Rule 4 | EXISTS | **Deprecate** |
| N6 unforgeable status | #547 | same as C6 | EXISTS | **Deprecate** (duplicate of C6's counterpart) |
| N7 run reproducibility | #548 | DP-003 D4 (framework rules pinned by digest) covers framework code only. Per-run harness definitions are not pinned or recorded today: the PO agent is "the repo's own harness" (DP-002 #153 note) | **DELTA** | **Correct** → ΔN1 |
| N8 multi-project generality | #549 | COMMANDS `set membership` (registration is a signed setting, not code) · #240 | EXISTS | **Deprecate**, naming `set membership` |
| Goal | #533 | vinculum root goal #220 ("one person → full development team") | — | **Correct** with the §4 sentence |

**Net:** 2 caps and 1 NFR are corrected into deltas. 6 caps and 7 NFRs are deprecated by naming their counterpart. New: Δ3, Δ4, ΔN2.

---

## 2. Garage delta capabilities

Each delta extends the Collective **without a new verb or event**. COMMANDS "Changing this language" requires a new kind/setting with a registry entry, or else a decision record. ΔN2 governs this.

### Δ1 (corrects #540): each `direct` runs against pinned, versioned harness definitions *(thread 1)*
**Statement:** A run receives the exact definition set (protocols, roles, skills) its signed command names, and the record shows which set ran.
**Architecturally significant requirements:**
- The command references the definition set **by digest**, under the existing signature rule (Rule 2). No definitions are pasted ("content travels by reference").
- Delivery mode is the open research question: **(a) materialize before session** into executor-native form in the isolated workspace, or **(b) serve per step** (served harness, H9). (a) fits D12 and the adapter principle. (b) needs a channel the agent can reach, which is in tension with #242 ("no agent reaches the runner or Vinculum"). Evaluate (b) only as runner-mediated.
- It must not override project ownership. Vinculum Boundaries say "projects keep their own methods", and Jurati PV says "each project adopts, pins, and evolves its own". Per-project opt-in is via `set membership` (integrity, owner only).
- It goes beyond `install` (#237). `install` is one-off and persistent. Δ1 is per run and ephemeral, and it leaves the project's repo unchanged.

**done_when:** (1) two consecutive `direct`s to one project run different signed definition digests, each recorded in the runner's `record`, with no commit to the project. (2) A digest mismatch is refused before any agent starts. (3) A project not opted in runs its own harness unchanged.
**Examine:** #469 (OpenCode/Claude Code native config, dual-home), #452 (step hook), #164 (H4 lossless round-trip, only if (a)), Claude Code `--settings`/`--agents`/plugin dirs, `opencode serve`.
**Configuration, deferred:** which definitions are central vs project-local, and which projects opt in.

### Δ2 (corrects #538): a signed definition registry, and sequencing in the runner *(thread 1; Vinculum post-v1)*
**Statement:** Workflow definitions are signed, versioned registry entries. The runner, not the model, computes each next step from the definition plus the event log.
**Architecturally significant requirements:** the registry follows P2/D10–D11 versioning rules (exact version, support window). Definitions are signed under the code-identity duty, kept separate from command authority (D8). A model may propose and the runner records the transition. Gates are `escalate`/`decide` round trips (N5/N6, #234/#235), never a new event. Replay of a log reproduces the same transitions.
**done_when:** (1) replaying a recorded thread through the runner yields identical transitions. (2) An unsigned or out-of-window definition is refused and recorded. (3) A gate step suspends and resumes only on a signed `decide`.
**Examine:** Temporal (#207), Restate/DBOS-class durable execution (no nodes), statecharts, gh-aw compiled workflows (#198), #184 (declare vs evaluate). Evidence against relying on the model: the jurati-001 SCOPE FAIL.
**Prerequisite of:** Δ1, Δ4.

### Δ3 (new): real-time delivery layered on the durable log *(Vinculum post-v1: event log "from git to a real event platform")*
**Statement:** Commands and events reach their consumers within seconds while the append-only log stays authoritative.
**Architecturally significant requirements:** the log is the source of truth and the real-time path is a projection (lossy is allowed, authority is not). Arrival is atomic (HANDOFF input 5). Exactly one runner per inbox (input 4). Delivery does not depend on Unimatrix (V2 principle 11).
**done_when:** (1) with the real-time path killed mid-thread, the thread completes from the log with nothing lost or duplicated. (2) With Unimatrix down, delivery and recording are unaffected (this is the plane-boundary test carried from N4). (3) Measured end-to-end latency is recorded against the git baseline.
**Examine:** NATS JetStream, Redis Streams, Kafka-class, git-as-transport (current). Configuration, deferred: platform choice and retention.

### Δ4 (new): harness evaluation and continuous improvement from run data *(thread 2; wfh-017 T-1, wfh-018 M-1 attach here)*
**Statement:** Runner-recorded run data is used to evaluate definition versions and model routing. Improvements come back as owner-approved proposals.
**Architecturally significant requirements:**
- Inputs are `record` observations only, never `report` claims (the observation/claim split).
- Every result is attributable to a definition digest (Δ1/Δ2) and a model.
- An improvement is an `escalate` carrying a proposed directive (COMMANDS, "request"/"decline" pattern). Definition changes are owner-signed and never self-applied (Jurati PV "not autonomously self-modifying").
- Model routing is the garage's (HANDOFF), and it feeds per-kind `model` settings. It does not touch trust-ladder decisions (#244/H8, which are Vinculum's). Cross-vendor review sits where measured to pay.

**done_when:** (1) an ablation over two definition versions on recorded runs yields a ranked comparison that traces to `record` events. (2) The winning change reaches a project only through a signed `decide` → `direct`/`install`. (3) A cheaper-model routing change is justified by recorded agreement data.
**Examine:** wfh-017 (T-1), wfh-018 (M-1), #155 OTel GenAI, #506 (thread-2 link), DSPy/GEPA-class optimizers, eval harnesses. Configuration, deferred: metrics, thresholds.

---

## 3. Delta NFRs and edges

| ΔNFR | Statement | About |
|---|---|---|
| **ΔN1 (corrects #548) Run reproducibility** | Every run's definition set, model and kind settings can be recovered exactly from the log by digest. | Δ1, Δ2, Δ4 |
| **ΔN2 (new) Language-conservative extension** | Every delta is expressed as a new kind, setting or registry entry of the existing language. A new verb, event or envelope field requires a Vinculum decision record (COMMANDS "Changing this language"). | Δ1, Δ2, Δ3, Δ4 |

**Edges (this project only):** Δ1–Δ4 `Advances` → goal #533 (corrected). ΔN1, ΔN2 `About` → their listed caps. `Prerequisite`: Δ2 → Δ1. Δ2 → Δ4. Δ1 → Δ4.
**Cross-project (cites: fields, never edges):** vinculum #220, #230, #231, #233, #234, #235, #237, #242, #243, #244, #345, #347, #348. Unimatrix `trusted-identity`. Jurati goal #4.

---

## 4. Corrected goal sentence (#533)

> Evolve the Collective, taking its signed command language, runner-recorded event log and owner-only authority as current state, so that each run executes pinned, signed harness definitions sequenced by the runner rather than the model, owner-facing delivery becomes real-time over the durable log, and recorded run data drives evaluated, owner-approved improvement of the harness and its model routing.

Claim-floor: Δ1–Δ4, ΔN1–ΔN2.

---

## 5. Confirmation: prior-gate questions

| Q | Answer | Where |
|---|---|---|
| Q2 C2/C3 split | **Answered: split.** The log (vinculum-log, runner `record`) exists and is separate from sequencing, which is post-v1 and moves into the runner. | vinculum-log README. vinculum PV "Where this is going". COMMANDS Events |
| Q3 C6 before oversight | **Answered: yes.** Only the runner writes `record`. Jurati's brief is built from the Vinculum's view alone, and the prerequisite chain N2 #231 → N3 → N4 #233 puts status before oversight. | COMMANDS Events + Rule 4. DP-002 "Applied" prerequisites |
| Q6 definition changes owner-reserved | **Answered: yes.** Only the owner signs. `membership` (incl. the PO entry point the runner launches) is integrity, owner only. A Jurati key would never cover install/membership/tier. | DP-003 D1. COMMANDS `set`. DP-005 addendum "Jurati key" |
| Q1 add evaluation | **Carried → Δ4.** | — |
| Q4 plane boundary | **Decided by current state.** It is stated in V2 principle 11 and the Collective table and is tested in Δ3 done_when (2). | unimatrix V2-ProductVision. vinculum PV |
| Q5 second transfer project | **Unimatrix.** | owner ruling (carried) |

---

## 6. Where sources contradicted the hypothesized mapping

1. **C7→"Jurati repo (queen)".** The queen role (briefs, triage, drafts, never signs) is defined in **vinculum** PV, not jurati PV. jurati PV frames Jurati as the *delivery solution* (spine, roster, firewall, self-improvement) with goal #4 = identity. Cite the vinculum PV Collective table for C7. The two repos' framings of Jurati are not reconciled, and that is an open item for the owner.
2. **C4/C1→"signed `install`" as existing.** `install` is only a *candidate* `direct` kind in COMMANDS (first kind: `query`). N8 #237 is `missing`, so it is DESIGNED-NOT-BUILT.
3. **C6 wording.** DP-002 N2 still says the runner records `report`/`escalate`. COMMANDS supersedes this: runner `record`, project `report`/`escalate`. The hypothesis matches COMMANDS, not DP-002.
4. **"Vinculum holds skills + standing orders" plus per-direct delivery.** Vinculum does hold them. But D12 (no automatic updates; Programs run no Vinculum code) and the Boundaries rule "projects keep their own methods" constrain Δ1. Per-run harness delivery is **not** implied by current state. It needs project opt-in, and possibly a Vinculum decision record.
5. **C8 axes.** The Collective replaces v1's five decision axes with one binary: integrity vs autonomy, plus key scope. "Cross-project" is handled by authority (only the owner sets cross-project priority), not by an axis. The hypothesis holds, but v1's other axes are dropped, not mapped.
6. **Node ids drift.** DP-003/DP-005 reissued several DP-002 ids (#236→#242, goal floors). Resolve them with `mode:"current"` before citing.

## 7. Sources

- vinculum: `product/PRODUCT-VISION.md`, `product/COMMANDS.md`, `product/decisions/DP-002-capability-realignment.md`, `DP-003-collective-integrity.md`, `DP-005-test-pipeline-and-sequence.md` (DP-001 skimmed; USE_CASES not re-read in this pass).
- vinculum-log: `README.md` (repo root).
- unimatrix: `product/PRODUCT-VISION.md`, `product/v2/V2-ProductVision.md`.
- jurati: `product/PRODUCT-VISION.md`.
- local: `product/research/workflow-harness-015/HANDOFF-vinculum.md`, `ocp-001/SCOPE.md` (gate record), `ocp-001/DECOMPOSITION.md`, `product/factory/themes.md` (priority threads).

## Decompose gate record (owner, 2026-12-26): APPROVED WITH AMENDMENT

### Δ5 (added by owner): live cross-project view of workflow state
- **Purpose:** owner-facing and Jurati-facing; both consume it. More views are likely.
- **Architecturally significant requirements:** built only from runner `record` events, never agent claims; a read-only projection of the durable log holding no authority; exists only once Δ2 makes the runner the sequencer (an authoritative current step exists only then).
- **Views named by the owner (open set):** (a) current active workflows by project; (b) the workflow state machine: the definition at its pinned version with each run's live position (current step and gate), elapsed time, spend, blocked/stalled state; (c) per-run detail (project, definition version, step, gate, elapsed, spend).
- **Configuration, deferred:** UI form (dashboard, canvas, brief) and the full view list.
- **Lineage:** theme seeds H1/H2 ("control plane made visible", per-step spend) and the workflow-harness theme title; extends Vinculum's per-project views and #232/#233 (current pull-based state).
- **Edges:** Advances→#551; Prerequisite from Δ2 (#553) and Δ3 (#555).

### Resolved decision (owner, 2026-12-26): Jurati is the queen
Jurati is the queen as defined in the vinculum PRODUCT-VISION: cross-project proxy (priorities, briefs, triage, drafting commands); never signs; no repo access. The dug-21/jurati repo is out of date (dormant while the work moved to vinculum); its product vision is not current state and is not to be cited as such. Δ5's consumers are the owner and Jurati (the queen). Supersedes the earlier open-question entry.

### Residue
Stale Advances edges from deprecated #538, #540, #548 to #551 are left as history (owner ruling).
