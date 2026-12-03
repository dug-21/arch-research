# The Collective — v1 component architecture
*December 2, 2026. Companion to PRFAQ v0.6. The component diagram was drawn in draw.io in the same session; this document is the narrative that goes with it.*

## The shape in one paragraph

You sign commands on your laptop. Signed commands sit in the Vinculum, a private git repo. The Drone Runner on the dev server fetches them, verifies your signature, and runs each repo's existing harness headless in its devcontainer. The agent leaves its result in an outbox file; the runner validates it and records an event in the Vinculum. Jurati reads the Vinculum's view of every project, writes the brief, and drafts the next commands for you to sign. Unimatrix supplies memory to every project and to Jurati.

Two properties hold everywhere:
- **Only your key authorizes action.** No other component can cause work to start.
- **The runner is the single checkpoint.** It is the only place a command is verified and the only writer of events.

## Non-functional requirements

### NFR-1: No single-ecosystem dependency
The Collective is built around Claude Code first. It must not be built so that only Claude Code, or only one model provider, can run it.

- **The runner calls agents through an adapter.** The contract is the same for every harness. In: objective, workspace, credential profile, budget. Out: an outbox file, an exit status, and usage figures. Claude Code is the first adapter. OpenCode (in server mode) is the planned second.
- **Nothing in the protocol names a vendor.** Commands, events, the envelope and the schedule carry no harness-specific or model-specific fields. Harness, model and auth are settings on the objective kind.
- **Harness definitions stay in portable formats.** Use AGENTS.md and the Agent Skills format for methodology and skills. Anything that only one harness supports (hooks, plugins, vendor-specific subagent features) lives inside that harness's adapter and is never required for a command to be carried out correctly.
- **Enforcement never depends on the harness.** Signature checks, budgets, credentials and event validation all sit in the runner, outside whichever harness is running.
- **Telemetry uses one internal schema.** Each adapter translates its harness's usage figures into it, so cost and outcome data stay comparable across harnesses and models.
- **Billing is a per-adapter fact.** A Claude subscription can pay for Claude Code only. Under Anthropic's terms it cannot be used through a third-party harness, so Claude models reached through OpenCode are paid by API key. Other providers and local models have their own arrangements.
- **Test.** The requirement is met when one read-only kind (`refresh`) has run end to end through a second adapter with no change to the Vinculum, the runner core, or the command.

What this costs today: a thin adapter boundary in the runner, and the discipline of keeping Claude-only features out of the protocol path. What it does not require: building or testing the second adapter before v1 ships.

Related existing work: Unimatrix already ships an OpenCode integration (observation only, without subagent-start injection), and the Research Garage has an OpenCode pilot staged.

### NFR-2: One authority, one checkpoint
Only the owner's key authorizes action, and only the runner verifies it.

### NFR-3: Deterministic first
A model is assigned nothing that a deterministic method can do effectively. A model is the least efficient compute there is, so it is the last resort, not the default.

- **The ladder.** For every function, use the first rung that does the job: plain code, then rules or lookups over typed fields, then a statistical classifier trained on our own data, then a small local model, then a large model.
- **Every model call is justified.** Each one in the control plane records why a lower rung is not enough. Each is a standing candidate for replacement as ruling and outcome data accumulates.
- **Models never sequence work.** Ordering, gating, retrying, routing, counting and validating are code. A model that is asked to run a state machine will sometimes stop, which is the stall problem.

| Function | Method |
|---|---|
| Signature, expiry, schema and budget checks | Code |
| Queueing, admission control, stall detection, resume | Code |
| Matching work to standing orders; event triggers | Rules over typed fields |
| Deriving events from issue, cycle and git state | Code |
| Projections and the brief's structure (what changed, what is waiting, cost) | Code |
| Routing a finding to a project | Rules on declared subject fields first; a model only for the remainder |
| Predicting your ruling (trust ladder) | A model at first; a classifier once there is enough ruling data |
| Brief prose and packet summaries | Small model |
| Research, design, implementation, review inside a repo | Model, inside the harness |

**Largest open application.** Inside each repo, a coordinator agent currently runs the workflow's sequence: spawn order, gates, rework counts, phase transitions. That is a state machine executed by a model. Moving that sequencing into the runner, phase by phase, would apply this requirement where it saves the most and would remove the main source of stalls. It is proposed for after v1.

### NFR-4: Private by default
Everything connects over the tailnet. Nothing is exposed publicly. The most sensitive work is the first to move to local models.

## Topology

```text
Laptop (authority)            Lab host (control + knowledge)
  You -> Vinculum CLI   <----   Jurati v0  ---->  Unimatrix
         | signed commands       ^ validated view     ^ knowledge
         v                       |                    |
  +----------------- Vinculum (private git repo) -----------------+
  | Commands | Schedule + skills | Event log | Projections        |
  +---------------------------------------------------------------+
         | fetch + verify              ^ records events
         v                             |
Dev server (execution)
  Drone Runner --headless run--> Devcontainers (untrusted zone)
       |                          unimatrix | arch-research | med-search
       |                               | all egress
       v                               v
  GitHub program repos           Egress proxy -> model provider, web
  (branch + PR, scoped token)
```

## Trust zones

| Zone | Holds | Trusted to |
|---|---|---|
| Laptop | Your signing key | Authorize everything |
| Vinculum repo | Signed commands, schedule, events | Carry and store; it authorizes nothing by itself |
| Runner (host process) | Your public key, App private keys, its own event-attestation key | Verify, bound, record; never to decide |
| Devcontainers | A checkout, a short-lived credential for the kind of work | Nothing. Everything produced here is a claim |
| Jurati | Read access to projections, write access to drafts | Summarize and propose; never to act |

## Components

### You
- **Role:** final authority.
- **Scope:** sign `direct`, `rule` and `sever`; sign the schedule that allows read-only work to run unattended.
- **Not in scope:** starting agents, carrying context between repos, checking what happened.

### Vinculum CLI (laptop)
- **Role:** the only place a signature is made.
- **Scope:** pull Jurati's drafts; show the command itself for readback (target, objective, scope, budget, gate, expiry); sign it; commit it to the Vinculum. Show packets and briefs.
- **Not in scope:** any model call. It is deterministic.
- **Later:** the PWA takes over reading first, then signing once mobile key custody is decided.

### Vinculum (protocol hub)
- **Role:** the one place commands and events live, and the definition of what they may contain.
- **Scope:**
  - Command and event schemas, and the closed list of objective kinds.
  - Signed commands, and signed standing orders for read-only kinds.
  - The event log (append-only).
  - Projections: the current view of each project, derived from events.
  - Skills and contract releases, through the existing release rail (the `install` kind).
- **Not in scope:** deciding, signing, scheduling, or running anything. In v1 it is a repo plus schemas, not a service.
- **Later:** the event log moves to a real event platform in the lab. The envelope and the signature do not change.

### Drone Runner (dev server)
- **Role:** execution plane and single checkpoint.
- **Scope:**
  - Fetch commands; verify signature, expiry and objective kind; match unattended work to signed standing orders.
  - Queue runs with a concurrency limit, and back off on provider rate limits.
  - Mint the credential profile for the kind of work.
  - Bring up the devcontainer headless and run the repo's harness under time and spend budgets, with a kill switch.
  - Read the agent's outbox, validate it against the schema, add its own observations (exit code, cost, duration, diff size), and record the event.
  - Raise an escalation automatically on failure or exhausted budget.
  - Record run telemetry for every run.
- **Not in scope:** choosing what to do, interpreting results, calling a model itself.
- **Form:** a shell script first, then one Rust binary under systemd, as its own unprivileged user on the host.

### Product Owner agents (one per repo)
- **Role:** own each product's direction, and run its methodology.
- **Scope:** the repo's existing harness (CLAUDE.md, agents, skills, protocols, PO skill) run headless. Publish status, carry out objectives, raise decision packets with a proposed directive.
- **Not in scope:** priorities across projects; writing to the Vinculum; holding credentials beyond the current run.
- **Trust:** none assumed. The PO works on untrusted content, so its output is always a claim until a gate or you say otherwise.

### Jurati (lab host)
- **Role:** chief of staff.
- **Scope:** read projections; triage findings; write the cross-project brief; draft commands for your signature; raise conflicts between projects; record the ruling she expects before you rule.
- **Not in scope:** repo access of any kind; signing; overruling a PO.
- **Form in v1:** a deterministic rollup of the event log, with a small model used only for the summary. This is the first workload to move to a local model.

### Unimatrix (lab host)
- **Role:** long-term knowledge.
- **Scope:** one project space per repo, used by that repo's agents; one space for Jurati holding your preferences and past rulings.
- **Not in scope:** orchestration, task state, or anything a workflow depends on to run.
- **Parallel track:** V2 hardening (simpler onboarding, OAuth, a separate admin role). Off the v1 critical path.

### Research Garage (arch-research)
- **Role:** research and prototypes; owner of model routing.
- **Scope:** a registered project like any other. Its scheduled research produces findings as `report` events that Jurati triages toward other projects.
- **Not in scope:** directing other projects. A finding becomes work only through a command you sign or your schedule allows.

### Egress proxy (dev server, phase 2)
- **Role:** limit where an agent holding private code can send data, and keep credentials out of the agent's hands.
- **Scope:** destination policy per objective kind; credential injection; data budgets per destination.
- **Timing:** required before any write kind runs unattended. Until then, write kinds run only on a command you signed.

## Main flows

**Status (unattended).** Schedule fires → runner starts a `refresh` → PO writes status to its outbox → runner records a `report` → projection updates → Jurati's brief includes it.

**Decision.** PO raises a packet with a proposed directive → runner records an `escalate` → Jurati puts it in the brief → you read the directive in the CLI and sign a `rule` → the runner verifies the ruling and queues the proposed directive.

**Stop.** You sign a `sever` → the runner kills the run or stops accepting work for that project. The runner also stops its own run when a budget runs out.

## Direction after v1: the workflow moves out of the model

This is the original intent of the project and the largest application of NFR-3. It is not v1. v1 is shaped so that it is a step toward it: runs already resume from files, one phase at a time.

### What changes

**Today.** In each repo, a coordinator agent runs the workflow: spawn order, gates, rework counts, phase transitions. The rules it follows are files in the repo, which the agents can read and, in principle, edit.

**After.** The runner runs the workflow. Agents are called for one phase at a time, to do the work that needs judgment, and return a typed result.

### The four pieces

**1. A definition registry in the Vinculum.**
- Protocols, agent definitions, skills and gate declarations for every project live in one place, outside the repos.
- Each definition is declarative, versioned, signed by you, and referenced by digest. There is no "latest".
- Each project still authors its own methodology. A change reaches the registry as a proposal you sign. Retrospectives can propose improvements; no agent can apply one.
- Because the definitions are structured data in one place, a UI can be put on them: view a workflow, see its gates and what each phase may touch, review a proposed change as a diff.

**2. The runner splits into a warden and a sequencer.**
- **Warden:** verifies signatures, holds the keys, mints one credential per phase. It is kept as small as possible and contains no workflow logic.
- **Sequencer:** interprets workflow definitions, starts each phase, evaluates gates, counts rework, suspends and resumes. It holds no keys and asks the warden for each phase's credential.
- A fault in the sequencer cannot leak or widen a credential, because it never holds one.

**3. An event-sourced journal.**
- Every transition is an appended record: phase started, agent returned, gate result, suspended, resumed, held.
- The journal is the record of run state. Crash recovery, stall recovery and resume after a ruling are the same operation: replay to the last record and continue.
- It is a local append-only store on the runner host. A message broker is still needed only when events come from several hosts or must be acted on across machines within seconds.
- The Vinculum's event log becomes a signed projection published from the journal.

**4. Authorization derived from the workflow.**
- The credential for a phase is computed from the signed definition (which phase, which agent role, which paths), not requested by the agent. This is the July phase-derived authorization design.
- Gate independence becomes checkable before anything runs: a gate's inputs must lie outside what the phase being exited can write.
- Gate commands run inside the container. The sequencer reads only the result.

### What this buys

- **A security plan the agents cannot rewrite.** The rules, the gates and the permissions all sit outside anything an agent can write to.
- **Gates that are enforced, not requested.** An agent cannot skip a gate or declare it passed.
- **Least privilege per phase,** not per run.
- **No coordinator stalls,** because no model is running a state machine.
- **Fewer model calls,** since orchestration no longer consumes them.
- **Usable beyond one person,** because methodology becomes inspectable, reviewable data.

### What it costs, and what it does not solve

- The sequencer becomes the most consequential code in the system. It needs the full gate-and-evidence rigor.
- Workflow definitions must be expressive enough for real protocols (parallel waves, rework loops, conditional phases) without becoming a programming language.
- The sequencer parses more agent output, so every phase result needs a typed schema.
- It does not address egress, a compromised runner host, or the model provider. Those need their own controls.
- The security claim is a design claim until it is tested. It should be reviewed adversarially before it is relied on or described to others.

### Suggested order

1. Gate evaluation moves to the runner (the runner runs the gate; the agent no longer reports it).
2. Phase transitions and rework counting.
3. Per-phase credentials from the warden.
4. Parallel spawn and wave planning.
5. The registry UI.

Existing durable-execution engines address the journal-and-resume part. Evaluating them against the efficiency constraint is a candidate Research Garage scope.

## What is deliberately absent in v1

- A Vinculum signing key and any delegation beyond signed standing orders.
- A message bus. Polling git once a minute is enough to prove the cycle.
- A containerized runner. It runs on the host.
- The PWA and mobile approval.
- Any path from a devcontainer to the Vinculum, to the runner, or to another repo.
