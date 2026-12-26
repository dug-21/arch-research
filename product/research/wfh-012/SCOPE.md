# wfh-012 — ruvnet's work, claim by claim: what is true, what is worth trying

**Status:** done — closed 2026-12-26 at the Round-3 owner gate (Issue #106); follow-on scopes T-1 and M-1 to be opened separately; M-2 parked into theme H9/H10
**Theme:** `theme:workflow-harness`\
**Goal(s):** Continuously-improving research factory (#19) (primary) · shd sovereign loop (#242)\
**Capability target(s):** **none directly.** This run is a three-round funnel that ends in *trial
candidates*. The trials are separate validated runs. Candidate downstream targets: C2 #245 / C3 #244
(tool track) and #66 reflexive loop (method track).\
**Confidence-required:** directional (rounds 1–3); any spot-reproduction in round 2 is owner-gated.\
**Cycle topic / Issue:** `wfh-012` / _to be opened at launch_

---

## The question

ruvnet (ruflo — which bundles agentic-flow — then metaharness and ruvector) publishes a large, fast-moving body of
methodology and tooling whose stated aims match the owner's end state. The owner trusts the **messaging**
and does not trust the **implementations**: past versions broke between releases, their internals were
opaque, and some behaviour was hardcoded without being declared.

> Which of ruvnet's claims about development methodology and tooling are worth our attention, which are
> supported, possible, or refuted by evidence, and which, if any, are worth a real trial by us?

## Two positive outcomes (the run succeeds if it produces either)

- **T — Tool track:** a component that accelerates our objective, adopted, assembled, or rebuilt from its
  idea, with a pinning and containment strategy that answers the "it moved too fast and broke" history.
- **M — Method track:** a method or strategy that accelerates our own development (delivery methodology,
  workflow harness, factory). Lead case: *"wrapping a strong model in more structure didn't buy quality,
  but routing each query to the right, cheapest model was a measurable win"* (quoted second-hand in
  Cockcroft's retort `metaharness-blog.md`; no design, data, or link is given there).

A run that finds **nothing** worth trying is also a valid result, if the reasons are recorded per claim.

## Prior art — build on, do not redo

- **wfh-008** (REPORT, closed): metaharness @ `6f8c602`, static: *take concepts, not code* (#319); three
  package ecosystems (#316, #317). Opened about a third of the packages.
- **wfh-009** (#67, **held**; tech-discovery W1–W4 complete, audit + synthesis not started): concepts
  from the unopened metaharness packages. **Its findings files are inputs to round 1.** Whether to finish
  wfh-009 separately or close it into this run is an owner decision (see below).
- **ruflo:** #200 (security/policy subtree, richest primitives, inert by default; ASSEMBLE the subtree,
  not the product), #89 (harness-with-embedded-router, not a standalone router).
- **#196 / #254:** the inert-control position. A control that is present, configured, believed, and does
  nothing. This is the lens for "hardcoded without declaration."
- **External third party:** Cockcroft's retort (exp-107…114): judge-feedback repair cut cost about 20×;
  Haiku matched Opus at 1/5 cost; a ruvnet knowledge-base tool helped one requirement and did not change
  pass/fail. The only independent data we have so far.

## Rounds (each ends at an owner gate)

### Round 1 — Triage claims → *the interesting-claims shortlist*

- **Harvest.** From each project's README, ADRs, release notes, docs, gists, and posts, list claims as
  one-line statements, with source, date, project, and pinned commit. Two surfaces: **methodology**
  (how to develop: structure, swarms, SPARC, ADR-driven work, routing, memory, self-improvement) and
  **tooling** (what a component does, and how well).
- **Dedup** against Unimatrix and wfh-008/009 (reuse, not re-research).
- **Triage** each claim on two questions only: does it bear on our goals (T or M), and would it change
  what we do if true? Cut everything else.
- **Output:** `round-1-claims.md` — full ledger, plus the **shortlist (target 15–25 claims)**, each
  tagged T or M and with why it is interesting.
- **Gate:** owner confirms or edits the shortlist. Nothing in round 2 runs on a cut claim.

### Round 2 — Are the shortlisted claims supported, possible, or refuted?

Vocabulary is deliberately **not** `proven`: under the firewall only our own artifact proves anything.
External evidence grades:

| Grade | Means |
|---|---|
| **supported** | published design + data, or independently reproduced (e.g. retort) |
| **possible** | plausible mechanism, documented, no usable evidence either way |
| **refuted** | evidence against it, or the mechanism is absent / stubbed / inert at the pinned commit |
| **unverifiable** | the claim cannot be tested as stated: recorded, not argued |

For each claim, two independent columns (a good idea in a broken implementation is a real outcome):

1. **Claim evidence.** What benchmark, design, or data backs it? Who else has reproduced or contradicted
   it? A challenge-mode scout looks for disagreement in the wider literature, including evidence that
   structure *does* help (agentic-workflow, scaffolding, test-feedback literature).
2. **Mechanism audit** (static, pinned commit, T-track claims and M-track claims that ship as code).
   Is the mechanism **declared** (config, ADR, docs), **hidden** (hardcoded defaults, undeclared
   behaviour), **stubbed**, or **inert** (#196)? Plus a **stability profile** per project: release
   cadence, breaking-change rate, test presence and CI state, number of contributors. That turns
   "it moved too fast" into numbers.

- **Optional, owner-gated: spot-reproduction.** For at most 2–3 M-track claims where a cheap test exists,
  a sandboxed run (no ruvnet package installed in our main environment; see wfh-016 devcontainer work).
  Its result is *our* artifact, so it can grade a technology at most `partial`, never `proven`.
- **Output:** `round-2-verdicts.md` — per claim: evidence grade, mechanism column, stability note.
- **Gate:** owner reviews the verdicts.

### Round 3 — Whittle to something worth trying (if any)

- Goal-owner triage (the neck): for each surviving claim, **adopt / assemble / rebuild-from-idea /
  park**, asking "does this already exist?" before "should we build it?"
- For each candidate: a **trial design** ready to be a validated scope: what we would run, against which
  baseline, the decision rule written in advance, cost, and the pin/containment strategy.
- The M-track lead case becomes the **structure-ablation trial** (full delivery protocol vs a thin harness
  with external gates vs a bare model, across models, hidden acceptance tests), if round 2 leaves it alive.
- **Output:** `REPORT.md` — 0 to N trial candidates, split T and M, each with its trial design, plus the
  reasons each cut claim was cut.

## Binding constraints

1. **Claim-driven, not repo-driven.** Round 2 work happens only on the round-1 shortlist. This is the
   guard against an unbounded catalogue of three fast-moving repositories.
2. **Pinned commits, static by default.** Nothing from the ruvnet ecosystem is installed or executed in
   the main environment. Any execution is sandboxed and owner-gated.
3. **Claim and mechanism are graded separately.**
4. **Undeclared behaviour is a finding** in its own right, even when the feature works.
5. **Nothing reaches `proven`** in this run. Trials are follow-on validated scopes.
6. Integrity controls (firewall, single writer) are not scored on output quality. If a claim argues for
   removing them, it is assessed on integrity evidence (fabrication caught, misgrades caught).

## Owner decisions (2026-12-24)

1. **Projects, in order:** **ruflo first** (owner: a superset that bundles agentic-flow; verify that at
   the pin and record it), then metaharness, then ruvector. **agentdb is out of scope.**
2. **wfh-009 is closed into this run.** Its four findings files (`../wfh-009/findings-W1..W4.md`, metaharness
   @ `6f8c602`) are round-1 inputs; its held coverage audit and synthesis are not run separately.
3. **Round-2 spot-reproduction: allowed on up to 3 claims**, sandboxed, never in the main environment.
4. **Budget:** no cap set (the garage has no budget method yet). The leader records spend per round
   from `opcost` transcripts, not from `context_cycle_review` (OBS-23/24).
5. **Distil to Unimatrix at the end** so this evaluation does not have to be repeated: every shortlisted
   claim with its round-2 verdict, per-project stability profiles, and round-3 positions. Each claim node
   records the pinned commit, so a later run can re-check only what changed since.

## Proof bar *(D7)*

No capability or technology moves to `proven`. Technologies discovered may be stored at `grade:claimed`;
a sandboxed spot-reproduction may support `grade:partial` on a validator-checked artifact. Positions
(round-3 verdicts) are `finding` nodes tagged `position`.
