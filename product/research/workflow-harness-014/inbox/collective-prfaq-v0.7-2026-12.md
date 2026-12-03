# PRFAQ — The Collective: An Autonomous Development Team You Steer, Not Babysit
*Draft v0.7 — December 3, 2026. Supersedes v0.6.*

**New in v0.7** (from validating the command structure against the Unimatrix protocols and the Research Garage workflows)
- **The five verbs are unchanged.** They cover everything both repos do repeatedly.
- **Runs can suspend and resume.** A run that reaches a human gate suspends; your `rule` resumes the same thread from the files the workflow already wrote.
- **Four objective kinds added:** `fix`, `review`, `retro`, `release`.
- **Credential profiles have three axes** (repo contents, issues and comments, knowledge writes), because research and review are not strictly read-only.
- **Standing orders can fire on events, not only on time,** and use the delegation envelope the Research Garage already defined.
- **`sever` has a hold mode.** A held run keeps its resume point.
- **A packet can carry several questions,** each with its own ruling.
- **Stall recovery.** The runner detects a stalled run and resumes it. Resuming consumes no new authority.
- **The runner derives events** from the surfaces a workflow already keeps (issue, cycle, git). Agents get no extra reporting duty.
- **Deterministic first is now a stated requirement.** A model is assigned nothing that a deterministic method can do effectively.

**From v0.6**
- **One key authorizes action in v1: yours.** The Vinculum holds no signing key. Auto-run work comes from a schedule you signed once.
- **Direction is verified once, at the Drone Runner**, which sits outside the agents' reach. Projects no longer validate direction themselves.
- **The signature is on the command, not the commit.** Each command is a file with a detached signature, so the trust model survives the later move off git.
- **The Drone Runner is the first thing built**: a host daemon on the dev server (shell script first, then Rust).
- **Upward events are written by the runner, never by the agent.** This closes the push-or-pull open question.
- **The in-repo harness is named.** Each repo's existing CLAUDE.md, agents, skills, protocols and PO skill are the Product Owner agent. Jurati sits above them and is not a harness.
- **Added:** credentials by objective kind, expiry on every directive, admission control, outcome telemetry, a trust ladder, Jurati's own memory, and model and auth settings per objective kind.
- **No single-ecosystem dependency is now a stated requirement.** The runner calls agents through an adapter; Claude Code is the first, OpenCode the planned second.
- **Moved out of v1:** the PWA and iPad approval (laptop ruling first), and Vinculum-signed delegation.
- **Repo:** `dug-21/collective` is renamed `dug-21/vinculum`. Its existing release rail becomes the `install` objective kind.

"The Collective" is the whole system. The protocol component is **the Vinculum**.

---

## Press Release

**The Collective turns one person into a full development team, with the decisions still made by that person.**

Independent builders who use agentic development hit the same wall. Agents can write code, but the human is still the integration layer, and often the scheduler too. They keep several IDE windows open, start each agent by hand, carry context from one repo to the next, and investigate by hand to find out what happened. As the number of projects grows, the human becomes the bottleneck.

**The Collective** is a set of capabilities that work together. Projects run on their own, knowledge builds up over time, and only real decisions reach the human, with enough depth to decide well:

- **Jurati (the queen):** chief of staff. She follows every project, triages, drafts commands for your signature, and escalates.
- **Product Owner agents:** one per repo. Each is that repo's existing harness (methodology, agents, skills, protocols) run headless, and owns its product's direction.
- **The Vinculum:** the protocol hub. Commands, events, standing orders, skills, and the validated view of every project. Everything passes through it.
- **The Drone Runner:** the execution plane and the single checkpoint. It verifies your signature, starts agents headless, bounds them, and records what happened.
- **Unimatrix:** long-term knowledge, one project space per repo, plus one for Jurati.
- **The Research Garage:** structured research and prototypes. It also owns improvements to model routing.

**Complex work, from a very small instruction set.** The whole Collective runs on three commands and two events. Jurati can propose work, relay your rulings, and stop things; projects can report and escalate. That is all. Multi-project efforts are composed from these few typed pieces, each one signed by you, verified at the runner, and linked to the ones before it. A small vocabulary is what makes the system accurate: every instruction is unambiguous, every step can be traced, and there is nothing for an agent to improvise.

"I stopped being the glue," said the first user. "A directive goes out, the drones pick it up overnight, and in the morning I read one brief instead of opening five windows. I ask two questions, sign the ruling, and move on. I open VS Code only when I want to."

The Collective is secure by default. Trust comes from one signature, not from what content claims. Every component gets least privilege, and every action is an auditable event.

---

## FAQ — External (user-facing)

**Who is this for?**
First, a solo systems thinker running several agentic projects. It is built to be shareable later, but the first goal is the author's own delivery capability.

**What can I do with v1?**
Manage **existing** projects without being the glue:
1. You sign commands on your laptop. The Drone Runner verifies them and runs each repo's harness headless in its devcontainer, with no VS Code session needed.
2. Product Owner agents publish status and raise decision packets.
3. Jurati rolls this up into one brief you can read on any device on your tailnet, and brings you decision packets with diagrams and a Q&A thread.
4. You approve, reject, revise, or ask a question from the laptop CLI. The ruling is a signed command.

**How can so few commands do complex work accurately?**
Because the variety lives in structured, typed objectives rather than in free-form instructions.

| Going down (the only things projects act on) | Coming up (what projects send back) |
|---|---|
| `direct` — do a piece of work | `report` — results, findings, status |
| `rule` — your answer to a decision | `escalate` — a decision that needs you |
| `sever` — stop a run, or revoke access | |

Three things make this accurate:
- **Every instruction is typed.** A `direct` carries a structured objective with a scope, budget, gate and expiry. Free text never crosses into a project as an instruction.
- **Every step is linked.** All the commands and events in one piece of work share a thread ID.
- **Approval carries its own action.** A decision packet can include the directive it proposes. Your signature covers the digest of that exact directive, so nothing is re-typed between deciding and doing.

**Example: a research finding that improves Unimatrix**

1. Under a signed standing order, the Research Garage runs a research directive and finds a retrieval technique that could improve Unimatrix. The runner records a `report` marked as a finding relevant to Unimatrix.
2. Jurati triages the finding and drafts a `direct` to Unimatrix to **evaluate** it. Evaluation is read-only work covered by a standing order, so it runs without a new signature. The finding is passed by reference, never pasted.
3. Unimatrix's PO investigates inside its own project, then raises an `escalate`: a decision packet with options, a recommendation, diagrams, and the proposed directive to build it.
4. Jurati puts the packet in your morning brief. You ask one question (a `rule` with the outcome "ask"), the PO answers on the same packet, and you approve it with a priority.
5. Your signed approval activates the proposed directive. The runner queues it against the other projects' priorities and carries it out. Progress comes back as `report` events on the same thread.

**What stays interactive?**
Two things, by design. **Scoping:** the research and design workflows refuse to start on an incomplete scope and say to ask you, never assume. You write scope with an agent in VS Code or with Jurati, and the result is referenced by the `direct`. **Strategy sessions** such as product direction and the capability map are conversations, not runs.

**What stays under my control?**
In v1, every decision. Jurati **triages, drafts and escalates only**. Only kinds that change no code (research, evaluation, status refresh, PR review, retrospectives) run without a fresh signature, and only because you signed the standing order that allows them. Anything that changes code, skills, or the project registry needs your signature on that specific command.

**Do I have to leave VS Code?**
No. Drones run in the same devcontainers you attach to, so you can step in, watch, or take over at any time.

**How is it secure?**
- **One key authorizes action.** Yours, held on your laptop. Text claiming to be trusted counts for nothing.
- **One checkpoint.** The Drone Runner verifies the signature, the expiry and the objective kind before anything runs. Agents cannot reach or edit the runner.
- **Jurati never touches a repo.** She reads the Vinculum's validated view and writes only drafts. She holds no repo credentials.
- **Agents never write to the Vinculum.** An agent leaves its result in an outbox file. The runner validates it against the schema and records the event.
- **Events separate what was observed from what was claimed.** Exit codes, cost, duration and diff size are the runner's observations. Everything the agent wrote is a claim, and is shown as one.
- **Credentials follow the objective kind.** No kind that runs unattended can change code. Write kinds get a short-lived token for one repo that can push a branch and open a PR, and never merge.
- **You see what you sign.** The CLI shows the directive itself in structured form, not Jurati's summary of it.
- **The network is private.** Everything connects over Tailscale, and nothing is exposed publicly.
- **Every action is an event**, kept in an append-only log.

**Can I use cheaper or private models?**
Yes, by design. Model and credentials are set per objective kind, so each kind of work can move independently. Jurati's rollup and triage are the first candidates for a local model: the inputs are typed, the reasoning load is modest, and the content is the most sensitive.

---

## FAQ — Internal (builder-facing)

**Who owns what?** (Decided: federation.)

| Component | Plane | Owns | Doesn't own |
|---|---|---|---|
| **You** | — | Final authority; the only signing key | — |
| **Jurati** | Control | Cross-project priorities, conflicts, your attention, briefs, triage, drafting commands | Any product's direction; signing; execution; any repo access |
| **PO agents** | Product | Each product's direction, roadmap and trade-offs; the in-repo methodology | Priorities across projects |
| **Vinculum** | Protocol | Command and event schemas, the objective-kind list, signed standing orders, skills, the event log, per-project projections | Decisions; signing |
| **Drone Runner** | Execution | Verifying, starting, bounding and recording runs; minting scoped credentials; validating events | What to do |
| **Unimatrix** | Knowledge | Long-term memory per project, and Jurati's memory of your preferences and past rulings | Orchestration |
| **Research Garage** | R&D | Research, prototypes, model routing | — |

**What is the trust model in v1?** (Decided.)
- Every command is a file with a detached signature made by your key. Git carries it; git is not the trust anchor.
- The runner holds your public key and nothing that can authorize work.
- **Signed standing orders** are the only form of delegation in v1. Each one names a project and kind and carries an envelope in the shape the Research Garage already uses: what may be launched (confidence level, concurrent runs, follow-on depth), what may be spent, and what must always be escalated.
- A standing order fires **on a time** (a heartbeat `refresh`, a weekly scan) or **on an event** (a PR merged starts `retro`; a PR opened starts `review`; a finding inside the envelope starts its follow-on).
- Inside its envelope, a project's coordinator can launch its own next run. Outside it, the proposal becomes a packet for you.
- The runner has its own key, used only to attest the events it records. It cannot authorize anything.
- Vinculum-signed delegation returns when there is evidence to justify it (see the trust ladder).

**How do Jurati and the PO agents interact?**
Only through the Vinculum. POs publish charters, roadmaps and status as `report` events. Jurati drafts **intent, not tasks**, as `direct` commands for your signature. POs escalate through decision packets. Jurati cannot overrule a PO; she can only escalate to you.

**What is the command structure?** (Decided.)

*Down:*

| Command | Signed by | Purpose |
|---|---|---|
| `direct(objective)` | You, or covered by a signed standing order | Do work |
| `rule(packet, outcome)` | You only | Answer an escalation: `approve \| reject \| revise \| ask`, with a priority |
| `sever(target, mode)` | You; the runner also stops its own run when a budget is exhausted | `hold` parks a run at its last safe point; `kill` ends it; `revoke` stops a project |

*Up (recorded by the runner; Jurati may raise `escalate` for cross-project conflicts):*

| Event | Purpose |
|---|---|
| `report` | Results, findings, status. Each field is marked observation or claim. |
| `escalate` | A decision packet, optionally carrying a `proposed_directive` |

*Objective kinds* for `direct` are a closed, versioned list: `research`, `evaluate`, `refresh`, `review`, `design`, `implement`, `fix`, `retro`, `release`, `install`, `register`. Each kind declares its risk tier, its credential profile, its model and auth setting, what it must return, and its gate.

*Rules:*
1. **Everything goes through the Vinculum.** No repo talks to Jurati or to another repo. Content travels by reference (event ID plus digest), never pasted.
2. **Reads are projections.** Jurati reads the Vinculum's view of each project, never the repo.
3. **Approving a packet activates its proposed directive.** The signature covers the directive's digest.
4. **Every `direct` expires.** An unstarted directive past its expiry is dropped and reported. A packet with no ruling is raised again in the next brief.
5. **Changing course means a new `direct` with `supersedes`.** There is no amend command.
6. **A run that needs you suspends; it does not end.** The `escalate` names the gate it stopped at. Your `rule` resumes the same thread at the step after that gate. `approve` continues, `revise` runs the workflow's rework path and escalates again, `reject` closes the thread.
7. **Resume is re-entry from files.** The workflow's own artifacts (scope, decision register, phase markers) are the state. The runner starts a fresh session at the recorded step; it does not depend on a session being kept alive.
8. **A held run is not a failed run.** `sever` with `hold` records what completed and the smallest safe resume point. A `direct` with `resumes: <id>` picks it up.

*Readback.* Before you sign a command Jurati drafted, the CLI shows the command itself: target, objective, scope, budget, gate, expiry. You sign that, not a paraphrase.

**How does the Drone Runner work?**
It is a daemon on the dev server, running on the host as its own unprivileged user under systemd. It polls the Vinculum with `git fetch` (one minute is enough in v1). For each command it:
1. Verifies the signature, the expiry and the objective kind, or matches the work to a signed standing order.
2. Queues the run. Concurrency starts at one or two, and the queue backs off when the model provider signals rate limiting.
3. Mints the credential profile for that kind and brings up the repo's devcontainer headless.
4. Runs Claude Code non-interactively with the repo's own harness, under a time and spend budget, with a kill switch.
5. Reads the agent's outbox file, validates it, adds its own observations, and records a `report` or `escalate`. Where a workflow already keeps an issue, a cycle and git artifacts, the runner derives the event from those. Agents get no extra reporting duty.
6. Suspends the thread at a human gate, and resumes it when a `rule` arrives.
7. Watches for events that standing orders depend on, such as a merge you perform in GitHub.
8. Refuses a `direct` whose scope is incomplete. Scoping is done with you, not guessed.

A failed run or an exhausted budget produces an escalation automatically. The first version is a shell script that proves the loop on one repo; the Rust daemon replaces it once a signed directive has gone in and a report has come out.

**What happens when an agent stalls?**
Agents sometimes stop without failing: a coordinator's child returns and nothing continues, or a session goes quiet. Today that means you checking in and resuming by hand.

- **The runner watches every run.** No output for a set time, or a session that ended without an outbox, counts as a stall.
- **The runner resumes it.** It re-enters at the last recorded step, up to a small retry limit, and records each firing as an event. Each one is a workflow defect to fix in retro, as the Unimatrix stall backstop already says.
- **Resuming consumes no new authority.** The directive is already signed, unexpired and inside its budget, so nothing new is being authorized. The same reasoning lets a failed coordinator be replaced with the same approved packet.
- **When retries run out,** the run is held and you get an escalation with what completed and where it stopped.
- **After v1,** Jurati can request a resume or a hold on a signed, unexpired directive without your signature. She still cannot change its scope, budget or expiry.

**Which credentials does each kind get?**

Each kind declares what it may touch on three axes, and whether it may run unattended. Spend is set by the directive's budget or the standing order's envelope. Project settings can narrow a profile, never widen it.

| Kind | Repo contents | Issues and comments | Knowledge writes | Unattended? |
|---|---|---|---|---|
| `refresh`, `evaluate` | Read | Comment | Cycle events only | Yes, under standing orders |
| `research` | Read; documents are committed by the runner to a declared path | Open and comment | Cycle events; graph writes only after their gate | Yes, within the envelope |
| `review` | Read | Comment on the PR | None | Yes, when triggered by a PR |
| `design` | Read; artifacts stay in the working tree | Comment | Decisions (ADRs) | No |
| `implement`, `fix` | Push a branch, open a PR, never merge | Comment | Cycle events | No |
| `retro` | Read | Comment | Lessons, patterns, procedures | Yes, when triggered by a merge or a cycle close |
| `release` | Tag and push | Comment | None | Never. Always a fresh signature |
| `install`, `register` | Push a branch, open a PR, never merge | Comment | None | No |

Merging stays with you, in GitHub. The runner observes the merge and records it.

Private Apps, one per role. App private keys live only on the runner host, never in repos or containers. There is no Jurati App.

**Which model, and which billing, for which work?**
Both are settings on the objective kind, because the provider's rules for headless use changed more than once in 2026. Starting points, to be revised from measured results:

| Work | Model tier | Auth |
|---|---|---|
| Jurati rollup, triage, brief | Small (Haiku class) | API key |
| PO `refresh` | Mid (Sonnet class) | Subscription token |
| `research`, `evaluate`, decision packets | Mid or large | Subscription token |
| `design`, `implement` | Whatever is used interactively today | Subscription token |

**Where is a model allowed?**
Only where judgment or creation is needed and no deterministic method does the job effectively. A model is the least efficient compute there is, so it is the last resort. For every function we use the first rung that works: plain code, rules over typed fields, a classifier trained on our own data, a small local model, then a large model.

- **Code:** signature and schema checks, budgets, queueing, stall detection and resume, event triggers, deriving events, projections, and the structure of the brief.
- **Rules first, model for the remainder:** routing a finding to a project.
- **Model:** the brief's prose, packet summaries, predicting your ruling (until a classifier can), and the work inside each repo.

Every model call in the control plane records why a lower rung is not enough, and is a candidate for replacement as data accumulates. Models never sequence work: ordering, gating, retrying and counting are code. The largest open application is inside the repos, where a coordinator agent runs each workflow's sequence today. Moving that sequencing into the runner is proposed for after v1; it would also remove the main source of stalls.

**Are we tied to Claude Code?**
No, by requirement. v1 is built around Claude Code, but the runner starts agents through an adapter with one contract: objective, workspace, credentials and budget in; outbox file, exit status and usage out. Nothing in a command or event names a vendor. Methodology and skills stay in portable formats (AGENTS.md, Agent Skills), and every enforcement point sits in the runner, outside the harness. OpenCode is the planned second adapter, which opens up other model providers and local models. One constraint to plan around: a Claude subscription pays for Claude Code only, so Claude models reached through another harness are billed by API key. The requirement is met when a `refresh` runs through a second adapter with no change to the Vinculum, the runner core, or the command.

**How do we know whether runs are any good?**
Every run records cost, duration, outcome and the gate result. Every ruling is a label on the packet that produced it. This is the data that later justifies delegation, tunes model routing, and trains or selects local models. It is captured from the first run.

**How does trust get extended?** (The trust ladder.)
Before you rule, Jurati records the ruling she expects. Her agreement rate, per decision type, is the evidence for delegating that type. Nothing is delegated on confidence alone.

**What are the core primitives?**
- **Event envelope:** `id`, `type`, `source`, `subject`, `time`, `expires`, `causation_id`, `correlation_id`, `payload`, `signature`.
- **Commands:** `direct`, `rule`, `sever`. **Events:** `report`, `escalate`.
- **Objective:** the typed payload of a `direct` (kind, subject, goal, scope, budget, gate, references).
- **Decision packet:** context, one or more questions (each with options, a recommendation and its own ruling), the gate it suspends, a reason code, an optional proposed directive, diagram source, a Q&A thread, and the outcome.
- **Standing order:** a signed envelope plus a time or event trigger.
- **Skill:** a versioned capability distributed by the Vinculum's existing release rail.
- **Project:** a registered repo with a PO agent, a Unimatrix project space, and a gate policy.

**Where does Unimatrix V2 fit?**
It is a hardening track for the personal-cloud deployment: simpler onboarding, OAuth, and an administration role separate from operational access. It is valuable and it is not on the critical path for v1. It becomes a dependency when the runner and Jurati need their own scoped identities in Unimatrix.

**What does v1 explicitly leave out?**
The PWA and iPad approval, push notifications, voice, Apple Pencil markup, a private LLM, delegated authority beyond signed standing orders, a Vinculum signing key, setting up new projects end to end, a message bus, containerizing the runner, and multiple users.

**What has to be true for v1 to ship?**
1. A signed `direct` is verified and executed by the runner with no human starting it, and the result is recorded. An unsigned, altered or expired command is refused.
2. A scheduled `refresh` produces a status report from each of three registered repos (suggested: med-search, arch-research, unimatrix).
3. Jurati turns those reports into one cross-project brief using only the Vinculum's view.
4. A decision packet goes from a PO to you and back as a signed `rule`, and approval activates its proposed directive.
5. The worked example above runs end to end on one thread.
6. A run suspends at a human gate and resumes from files after a `rule`, on a workflow with at least two gates (the Unimatrix design session).
7. A deliberately stalled run is detected and resumed by the runner with no human action.
8. A security review passes: no agent can write to the Vinculum or reach the runner, Jurati has no repo access, no unattended kind holds a credential that can change code, App keys never reach containers, and claims are distinguishable from observations in every packet.

**What has to be true before any write kind runs unattended?**
Egress goes through a proxy that brokers credentials and limits destinations, so an agent holding private code cannot send it anywhere it likes. Until then, write kinds run only on a command you signed.

**What is the riskiest assumption?**
That PO agents will reliably publish status and raise decisions at the right moments. A close second: that headless runs are dependable enough to trust overnight. Both are tested in the first two build steps, before anything else is built on them.

**Suggested build order**
1. **Prove the loop.** A shell script on a timer: fetch, verify a signed `refresh`, run one repo's PO headless, write a report.
2. **The Drone Runner.** The Rust daemon: queue, budgets, kill switch, outbox validation, event recording, run telemetry.
3. **Standing orders** and `refresh` across three repos.
4. **`escalate` and `rule`**, with the laptop CLI and readback.
5. **Jurati v0.** A deterministic rollup of the event log, with a small model only for the summary. Shadow rulings start here.
6. **Write kinds.** Scoped tokens, branch and PR only. Run the worked example end to end.
7. **Hardening.** The egress proxy, then the security review.
8. **The PWA**, once the laptop flow is proven.

---

## Where This Is Going

**From git to an event platform.** The Collective's future is event-driven. Event sources will grow beyond repos to CI failures, CVE alerts, Garage findings and human replies.

- **v1:** the signed envelope is carried over git and polled. Getting one full cycle working matters more than latency.
- **Later:** the same envelope moves to a real event log in the lab, owned by the Vinculum. Because the signature is on the command and not on the commit, nothing that produces or consumes events changes.
- **The event log becomes the system of record.** Briefs are projections over it. Unimatrix learns from it. Replay explains why something happened.

**The workflow moves out of the model.** This was the intent from the start. After v1, the runner runs each project's workflow and agents are called one phase at a time. Protocols, agent definitions, skills and gates move from the repos into a signed registry in the Vinculum. The runner splits into a small warden that holds keys and a sequencer that holds none. Run state lives in an append-only journal, so recovery and resume are the same operation. Each phase's permissions are computed from the signed definition. The result is a security plan the agents cannot rewrite, gates that are enforced instead of requested, and methodology that is structured data a UI can sit on. The architecture document sets out the pieces, the costs and the order.

**Efficient by construction.** The deterministic parts (the runner, validation, the rollup) are small Rust services that can run on modest hardware next to Unimatrix. Models are used only where judgment is needed.

**Closer to home.** Work moves to local models one objective kind at a time, starting with Jurati's triage. The ruling and outcome data captured from day one is what makes it possible to tune small models to this workflow.

**Why Jurati is not the event platform.** Jurati is the component most exposed to model risk. Keeping the log and the checkpoint outside her means the part that must be trusted never sits inside the part that is hardest to trust.

**Later milestones**
- **Soon after v1:** Jurati-requested resume and hold.
- **v1.5:** the PWA, iPad approval, and push notifications. This is when key custody on a mobile device has to be decided.
- **After v1:** a second harness adapter (OpenCode), proven on `refresh`.
- **After v1, in steps:** workflow sequencing moves into the runner (gates first), with the definition registry, the warden and sequencer split, and the journal.
- **v2:** idea to project, voice with readback, the first delegated decision types, the event log transport.
- **Ongoing:** routing to private, local or cheaper models, owned by the Research Garage.

---

## Open Questions
- **Research commits to `main`.** The Research Garage commits documents straight to `main`. Proposed: the runner, not the agent, commits outbox documents to a path the project declares (for example `product/research/**`), so no agent holds push rights. Executables still travel by branch and PR.
- Which reason codes does `escalate` carry? The Unimatrix authority matrix (H1 to H11) is the candidate list.
- What are the stall timeout and retry limit, and are they per kind?
- Who maintains the objective-kind list, and what review does adding a kind require?
- How are gates declared: per project, per objective kind, or both? The July work on gate independence (a gate's inputs must lie outside what the phase can write) is the candidate rule.
- What agreement rate, over how many rulings, justifies the first delegated decision type?
- Does Jurati v0 run on the lab host next to Unimatrix, or on the dev server?
- How does work you do by hand in VS Code get recorded as an observation?
- Where does the signing key live once approval moves to the iPad?
