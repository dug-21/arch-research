# Protocol: research-scope

The **proving grounds** run (the factory stage of the garage funnel, `CLAUDE.md` Mission): researches ONE
capability to a graded technology landscape (directional/empirical) or **proves** a technology (validated)
— where the firewall bites. Run by `research-leader`. One research-scope per capability (1+ per capability
if needed); its own cycle (`topic`) and GitHub Issue. Phases: **scope → tech-discovery →
[feasibility] → synthesis**. (Methodology §14.2; runbook; scope template
`product/factory/templates/scope.md`.)

## Roles
`research-leader` · `factory-researcher` (×N, one per workstream) · `factory-curator` · `goal-owner`
(synthesis) · *validated only:* `factory-poc`, `factory-validator`.
Every Unimatrix mutation carries the acting role's defined identity: `research-leader` for cycle events,
`factory-curator` for content/edge/tag/lifecycle writes.

## INIT — open all three surfaces FIRST (MANDATORY, D1)
A run that skips these is invisible on two of three surfaces (OBS-10 — learned the hard way on
smart-edge: the proof-goal ran to a `partial` artifact with no Issue and no cycle stamp). Do all three
**before** the scope phase, not retroactively:
1. **GitHub Issue** — `gh issue create --repo dug-21/arch-research --label factory,scope:research,confidence:<directional|empirical|validated>`,
   title `{scope-id} — <Type>: <subject>`, body = the SCOPE. Cross-linked by **title, not # equality** (D4).
2. **Cycle** — `context_cycle start` topic=`{scope-id}` (= `{program}-NNN`), goal=`<capability-focused goal
   sentence>`, next_phase=`scope`, **`tags:["{wf}"]`** (the derived `wf:` — `git describe --tags --match 'wf-*'`),
   agent_id=`research-leader`. `tags` is **set-once at start** — no append, no retro-fix, so the stamp
   must be right on this first call. The cycle makes the run **attributable + its transcript retained**
   (OBS-10). `phase-end` at **every** phase boundary; `stop` at CLOSE.
3. **Git** — commit under `product/research/{scope-id}/` (the `wf:` version rides the cycle tag above; do
   not hand-type it anywhere else).

## Phase: scope
- `factory-researcher` drafts `SCOPE.md` from the template: **capability target** (Uni id),
  **confidence-required** (`directional|empirical|validated`), the question, prior-art (reuse),
  workstreams (each with an explicit `Output:`), proof bar, out-of-scope, coverage rule.
- `goal-owner` runs a **confidence-fit check** (advisory): does confidence-required match the decision the
  owner actually needs? Flag over-reach (e.g. `validated` where a strategy call needs `directional`).
  One paragraph in the gate packet. (wfh-017 retro.)
- **GATE (advisory → human):** approve scope — especially confidence-required + the boundary.
- `phase-end phase:"scope" next_phase:"tech-discovery"`.

## Phase: tech-discovery
- Leader spawns the `factory-researcher`s **in one message** (parallel), one per workstream → FINDINGS files.
- `factory-curator` **self-briefs first** (`context_search(category:"technology")` to **REUSE**), then
  distills → `technology` (`claimed`, `Prerequisite→` capability) + `finding` (`Motivates`, `cites`).
  Tag with the run-id.
- **GATE (blocking → coverage):** loop-until-dry K/N + **human confirm**. REWORK ≤2 → re-spawn researchers; else SCOPE-FAIL.
- `phase-end phase:"tech-discovery" outcome:"T claimed, R reused"`.

## Phase: feasibility  *(validated/empirical only — SKIPPED for directional)*
- **Pre-freeze dry run (blocking, before PREREG/FROZEN):** `factory-poc` runs every arm **end to end**,
  no model calls, **inside the real operating session** (hooks live). Flag-parsing alone does not count.
  PREREG states how operator hook paths (e.g. `~/.unimatrix/*/last-hook.json`, `hook-client/*`) are
  handled by any unchanged-state gate. Freeze only after it passes. (wfh-017 retro: F1–F6 were all
  rig defects found post-freeze.)
- `factory-poc` builds the artifact (the only compute-spending phase); `factory-validator` verifies it is real.
- `factory-curator` `context_correct` technology → `proven`/`partial`, set `proven_by` (the envelope).
- **GATE (blocking → FIREWALL, MANDATORY):** no `proven` without a verified, demonstrated-by-us artifact. REWORK ≤2 → SCOPE-FAIL.
- `phase-end phase:"feasibility" outcome:"X proven, Y partial"`.

## Phase: synthesis
- `factory-curator` writes the `position` finding + `REPORT.md`; marks capabilities `proven` where `done_when` clears.
  **Disclosure convention (lightweight, not validator-checked):** every REPORT result line states harness,
  model IDs, effort, CLI version, n, and that runs are nondeterministic (T=0 is not deterministic).
  Written by the producing agent as it goes. (Owner ruling, wfh-012 Round-3 gate; slimmed M-3 / #495.)
- `goal-owner` runs the relevance/target review (advisory) → `reports/relevance.md`.
- **GATE (advisory → human):** synthesis review, including the goal-owner verdict. Directional output = ranked landscape + recommendation + a staged validated follow-on scope.
- `phase-end phase:"synthesis"` → `stop`.

## Spend reporting (every gate)
- Reconcile at every gate: agent spend, leader/orchestration spend, run total vs stop line, **and the
  gate count so far**. No fixed orchestration ratio: on small or no-model runs fixed per-gate cost
  dominates, so read orchestration spend against gate count. (wfh-017 retro; replaces the ad-hoc 0.5×.)

## CLOSE
`context_cycle stop`. **Git (D15):** the scope's documents are already on `main` — they were committed
there as the run produced them, not held on a branch. Only **executables** (POC code, datasets) travel on
a `research/{scope-id}` branch and need a PR, which the leader rebase-merges after the gate; **auto-merge
does not exist in this repo** (wf-v0.19). Close the **Issue** with the verdict comment — that is the
record of the gate, which was always reviewed there (D1). Set the scope's `Status:` line to `done`, since
on `main` it is the only marker distinguishing a finished run from a running one.
Trigger `factory-retro`. **Frontier change (D3):** a discovered gap → curator updates the node + a
dated Extension (in-envelope), or a new `capability` node + a new research-scope Issue (surface-expanding).

## Output
- **Directional:** graded technologies (`claimed`) + a `position` recommendation + a staged validated follow-on.
- **Validated:** ≥1 technology `proven` with an attached artifact; the capability advanced.
