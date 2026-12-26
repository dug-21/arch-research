# ocp-001 — Decompose: the owner control plane (Jurati + Vinculum + central definitions and run state)

**Status:** scope (decompose-scope, scope phase) — awaiting owner gate
**Confidence-required:** directional (desk research only: no compute, no rigs, no runs)
**Cycle topic / Issue:** `ocp-001` · GitHub Issue dug-21/arch-research#107
**Theme:** `theme:workflow-harness`, priority thread 3 (central control plane), with threads 1 (served harness) and 2 (evaluation) as the same integration layer
**Source inputs (draft, revise not adopt):** `product/factory/themes.md` priority threads (seeds H1, H3, H4, H6, H7, H9, H10, H11); owner goal statement relayed by main session.

---

## 1. Goal sentence (§7)

**Draft the cycle started with:**
> Decompose an owner control plane in which versioned protocols, roles and skills live in a central definition store, a central workflow engine holds run state, and Jurati, the owner's cross-project proxy, dispatches each request through Vinculum with its definitions to the target project and oversees progress from artifact-derived status, while approve, merge, spend and the firewall stay with the owner.

**Proposed (refined):**
> Decompose an owner control plane in which versioned protocols, roles and skills live in a central definition store, a central workflow engine holds run state, and Jurati, the owner's cross-project proxy, delivers each request with the definitions it needs to the target project and oversees progress from status the executing agents cannot forge, while approve, merge, spend and the firewall stay with the owner.

**What changed and why:**
- "through Vinculum" removed. The owner said *how delivery works is to be decided by research*; naming Vinculum in the goal presupposes the transport answer and also the plane-boundary question (H7: is Vinculum transport only, or does an operations plane live inside the knowledge engine?). Vinculum stays the **leading candidate** in the decomposition (Q4), not a premise.
- "artifact-derived status" replaced by "status the executing agents cannot forge". That is the *requirement* (cf. D6: identity is self-asserted; wfh-012 judge false-passes). Artifact/event derivation (design idea b) is one way to meet it, alongside GitHub-native signals or a signed runner channel; the owner also left the report mechanism to research.
- **Tension for the owner:** the draft encoded two design ideas (b, Vinculum) as goal facts. If the owner *wants* them fixed as constraints, restore the wording and move them to §4 as givens; otherwise the refined sentence keeps them falsifiable.

## 2. Success criteria (for this decompose run)

1. A capability map (each capability a behavioral sentence with a `done_when`) that, taken together, delivers the goal; every owner-goal clause (1–4) traces to at least one capability.
2. Each capability tagged **exists / assemble / build / park**, with the existing prior-art node or candidate technology named (reuse-first; no duplicate of nodes in §5).
3. NFRs attached by `About` to the capabilities they constrain: durability, authority, identity, plane boundary, provider portability, assemble-before-build.
4. Dependency order (`Prerequisite`) identifies the **first provable slice**, i.e. the smallest end-to-end path (one request → one project → status back to Jurati) worth a validated POC.
5. The determining constraint is named, and each delivery/status mechanism question is left as an explicit option set, not decided.
6. Nothing graded above `claimed`; no node pins (versions/hashes) in node text.

## 3. Decomposition questions

Draft capabilities (revise): definition store; workflow state engine; owner interface (Jurati); dispatch and transport; context packaging; executor adapters and isolation; status reporting; oversight and follow-through; authority and identity; evaluation and improvement; knowledge (Unimatrix, exists).

- **Q1 Definition store.** What is the unit of versioning (protocol, role, skill, bundle)? Is the DB the source of truth with executor-native materialization (`.claude/`, `opencode.json`) into the isolated worktree pre-session (design idea a), or are definitions served live per step (thread 1, H9)? Is lossless round-trip (H4 / wfh-002) a prerequisite or optional? Does Unimatrix hold these (category `factory`?) or a separate store?
- **Q2 Workflow state engine.** Is run state a durable-execution engine (Temporal candidate, #207), GitHub-native (gh-aw, #198), or Unimatrix cycles extended? Which survives a hub outage mid-run (N2)? Where does "next action" get decided — deterministic engine vs LLM (jurati-001 failed probe is evidence here)?
- **Q3 Owner interface (Jurati).** One proxy across all projects: what does the owner say, what does Jurati do unaided (prioritize, route, track, draft) vs escalate? How does Jurati itself avoid being the authority root it governs (theme lens)?
- **Q4 Dispatch and transport.** Options: Vinculum (durable + real-time), GitHub Issues/PRs as the bus, a queue, direct session APIs (`claude -p` tested; `opencode serve` next). What must the transport guarantee (at-least-once, ordering, offline buffering)? Is Vinculum transport only (H7)?
- **Q5 Context packaging.** What travels with a request: definitions by reference vs by value, Unimatrix briefing, authority envelope, budget? How is the package pinned so a run is reproducible?
- **Q6 Executor adapters and isolation.** One contract for Claude Code and OpenCode (#469 dual-home)? Worktree/devcontainer isolation reuse from wfh-016 (#426, #428)?
- **Q7 Status reporting.** Which signals are unforgeable by the executing agent: git/CI/runner events, GitHub state, signed runner observations, Unimatrix cycle events? Agent self-report allowed only as a labelled claim?
- **Q8 Oversight and follow-through.** How are open decisions/issues/obligations tracked until fulfilled or cancelled (obligation register lineage, positions #503–#508)? What staleness triggers a nudge vs escalation?
- **Q9 Authority and identity.** Where do effect credentials live (merge, spend)? D6 says `agent_id` is self-asserted — what attested identity is a prerequisite before status can be trusted?
- **Q10 Evaluation and improvement.** How do threads 2 (wfh-017, wfh-018) instrument the control plane itself?
- **Q11 Cross-cutting.** Which capabilities are one-project-today (exists in this repo) and only need multi-project generalization?

## 4. Out of scope

- Building, deploying, or benchmarking anything (directional; no compute).
- Selecting the transport or status mechanism (option sets only); proving any capability.
- Jurati product design/UI; multi-user or SaaS (H8 parked); local-model routing (parked in #469).
- Changing Unimatrix internals; redesigning the firewall or the curator single-writer rule.
- Writing nodes (curator does, after the gate).

## 5. Prior art and reuse

**Goal-reuse verdict:**
- **#19** (continuously-improving research factory, `factory` category): **does not cover.** It is the garage's reflexive self-improvement goal, single-repo; this goal is a cross-project operations control plane. Related: Q10 capabilities may also `Advance` #19.
- **#242** (sovereign local-first dev/research loop): **does not cover.** Overlaps on provider portability and sovereignty NFRs, not on central definitions, run state, dispatch or oversight.
- **Recommendation:** create **one new goal node** (refined §1 sentence); link shared capabilities to #19/#242 by `Advances` where they genuinely serve them, rather than widening either goal.

**Nodes to link, not duplicate:**
| Node | Use |
|---|---|
| #163 H3 one JURATI across many repos | Seed for Q3/Q4. **Still titled PARKED** — curator should correct to *unparked and extended* per themes.md priority thread 3 (owner, 2026-12-26). |
| #164 H4 ontology-first (→ wfh-002) | Seed for Q1 (definitions as data, lossless round-trip). |
| #166 H6 build-once ecosystem | Seed for multi-project reuse (Q11). |
| #184 Option C: graph declares, queen evaluates (provisional) | Q1/Q2 split between declaration and evaluation. |
| #179 invariants are unenforced prose | Evidence for Q9 (enforcement must sit outside the agent). |
| #198 gh-aw (ADOPT-evaluate) · #207 Temporal assemble candidate | Q2/Q4 assemble-before-build candidates. |
| #199 CASA · #200 ruflo security subtree · #203 MCP gateway · #204 AI gateway | Q9 authority / spend enforcement legs. |
| #469 opencode-002 dual-home position | Q6 provider portability. |
| #426, #428 (wfh-016 isolation) | Q6 isolation reuse. |
| #503–#508 (wfh-012 Round-3 positions, incl. #506 M-1, #508 T-1) | Q8 obligations, Q9/Q10 judge audit and write confinement. |
| #528 wfh-009 agent-state/coordination signals | Q7 signal inventory. |
| jurati-001 (closed SCOPE FAIL) | Q2/Q3 evidence: deterministic next-action contract did not validate. |

Not found in graph: no technology node for Vinculum itself or for `opencode serve`; the scope must treat both as candidates to characterize, not as existing nodes.

## 6. Open questions for the owner (gate)

1. **Goal wording:** keep Vinculum and artifact-derived status as fixed constraints (draft), or as candidates under research (refined)?
2. **Plane boundary (H7):** may the operations plane (run state, dispatch, status) live in or beside Unimatrix/Vinculum, or must knowledge and operations be separate systems?
3. **Jurati's authority envelope:** confirm the proxy may prioritize, route, track and draft across all projects with no per-project approval, and that approve/merge/spend/firewall never delegate — including whether Jurati may *launch* runs within a coordinator-style envelope.
4. Is the first provable slice required to survive a hub outage (N2, today's outage as the test instance), or is durability a later increment?
5. Which second project is the transfer test for "all projects"?

## Scope gate record (owner rulings, 2026-12-26)
Approved; proceed to decompose with these amendments.
- **Goal sentence:** accepted as refined above.
- **Q1 Vinculum:** preferred candidate, not a constraint. The owner owns Vinculum and can reshape it; today it has no notion of status. Decompose the *capability* (dispatch and transport, status flow), not Vinculum's present shape. Artifact-derived status stays a candidate under "status agents cannot forge".
- **Q2 workflow state location:** totally undecided; no location exists. The decomposition must answer the necessary components, each one's core capabilities, and existing technology to examine for each (assemble before build: e.g. Temporal, gh-aw, workflow engines generally).
- **Q3 Jurati authority:** owner decides; it evolves, starting restricted. Jurati will have its own protocols, managed possibly differently (undecided). Capture now: a designed **mechanism** for restricting Jurati's autonomous action that can widen over time, plus architecturally significant **decision types** (e.g. reversible vs consequential, owner-reserved vs delegable, single- vs cross-project). Do NOT enumerate approved actions (configuration).
- **Governing principle (all capabilities):** capture architecturally significant requirements (component boundaries, core capabilities, NFRs, mechanisms, decision types); name lists, thresholds, approved actions and vendor choices only as "configuration, deferred" where it shows the boundary. Keep the board focused on critical areas. Revise the 11-capability draft ("pretty good") under this principle.
