# workflow-harness-016 — Validated: agent devcontainers run unprivileged, with POC capability preserved

**Status:** SCOPE (revised 2026-12-04 per owner amendments and correction) — held at the scope-approval gate (validated scope, compute and host changes need owner approval)
**Goal(s):** `workflow-harness` theme objective (security value-target): consequential authority stays outside the agents being governed
**Capability target(s):** *none in the graph yet.* Working name: **"an agent devcontainer runs unprivileged: no privileged mode, no host container-runtime socket, no root path to the host (proven by a pre-declared escape battery), while scoped POC capability and everyday development use are preserved."** The curator creates the `capability` node at tech-discovery (reuse-first; related prior nodes below).
**Confidence-required:** **validated** (as requested)
**Phase / area:** agent isolation · devcontainer hardening · POC execution
**Cycle topic / Issue:** `workflow-harness-016` · GitHub Issue dug-21/arch-research#80
**Source:** a private research request from the collective (not committed). The public record is written in general terms by design; environment-specific detail goes to the owner privately.
**Executables (if any):** branch `research/workflow-harness-016`, path `poc/`.

---

## The question

**Objective:** agent devcontainers run **unprivileged**: no privileged mode, no host container-runtime socket,
no root path to the host. The result is a general profile meant for **every** agent devcontainer, not only
the garage's.

**Constraint:** the garage must still run scoped POCs (containers, multi-service stacks, image builds). That
need is the usual reason a devcontainer is made privileged, so it is the obstacle this run must remove. Any
way of removing it counts, including moving POC execution out of the devcontainer altogether.

> How can an agent devcontainer run unprivileged, with no host container-runtime socket and no root path to
> the host (proven by an escape battery that fails), while scoped POC capability and everyday development
> use under VS Code survive?

## Why it matters

Every other trust-model control (signed commands, runner-minted credentials, observed-vs-claimed events)
assumes the agent cannot reach the runner. A privileged agent devcontainer voids that assumption. This scope
supplies the agent profile the collective's hardened agent work (POC 1c) stands on, and tests the theme's
rule that consequential authority stays outside the governed activity.

## Known constraints & prior art  *(build on these — do not re-derive)*

- **PRFAQ v0.7 trust model** (`../workflow-harness-014/inbox/`, read-only source): one checkpoint, the runner
  runs on the host as its own unprivileged user, agents cannot reach or edit it; deterministic first;
  least privilege per component; containerizing the runner is out of v1.
- **workflow-harness-015** (`../workflow-harness-015/SCOPE.md`, closed `partial`): proved the signed loop's
  mechanics with the runner in the same container as the agent, and named "no trust-zone separation" as a
  known gap. This scope addresses the execution-substrate half of that gap. It does not design the runner.
- **Unimatrix prior nodes (reuse, do not re-research):** #269 *OS sandbox resource-authority plane —
  conditional ADOPT* (`claimed`, wfh-007); #275 *Sandbox boundary self-lift test — PROBE* (`claimed`,
  wfh-007). #275's "can the sandboxed party lift its own boundary" is the escape battery's ancestor.
- **Real POC workloads already run here** (W4 confirms and samples): `mnstd-002` (done, validated) runs a
  pinned-digest image with `docker run --rm --network none` from a Makefile, with recorded traces and a
  checks summary. That makes it a reproducible demonstration with a known-good result to compare against.
- **Host constraint:** the dev host is Debian 13 with only Docker installed, deliberately kept clean. Every
  host change is a cost and is recorded.
- **GPU workloads are out of scope for this run:** the current POC portfolio has no GPU requirement; GPU
  access is a possible future extension (see Future work).

## What the research process needs from POC execution  *(the constraint: lifecycle every option must preserve)*

1. **Submit** — the agent hands over a specifically scoped POC (inputs, image or build recipe, command,
   network and resource limits) as a declared request, not as ambient authority.
2. **Run** — the POC executes with only what the request declares.
3. **Return** — artifacts, logs and exit status come back to where the validator can examine them, with
   provenance the agent did not author (runner/launcher observations vs. agent claims, per PRFAQ).
4. **Tear down** — the environment is destroyed; nothing persists that the next POC or the agent can reuse.
5. **Reproduce** — the same request run again yields the same checkable result.
6. **Iterate** — the agent can debug a failing POC at a usable cadence (latency per submit-run-return cycle).

## Candidates  *(ways to remove the obstacle; two families on equal standing; challenge them; the list is open until the coverage gate)*

Every candidate is a way to let the devcontainer drop its privileges. Family B does it by moving POC
execution out of the devcontainer; that is a valid answer, not a fallback.

**Family A — the POC runs inside the agent's container**

| # | Candidate | Initial challenge to test |
|---|---|---|
| A1 | **Rootless Docker or Podman inside an unprivileged devcontainer** | Nested rootless usually needs user namespaces, `/dev/fuse` or relaxed seccomp/AppArmor inside the outer container. Which relaxations are needed, and is each one itself an escape surface? |
| A2 | **Sysbox-class nested runtime** (host-installed `runc` replacement) | Host install cost; maintenance cadence since the vendor acquisition; support for the current Debian kernel. |
| A3 | **gVisor (`runsc`) as the agent container's runtime**, with nested containers inside | Docker-in-gVisor support and limits; syscall compatibility of real builds; performance. |
| A4 | **Unprivileged system container or VM as the agent boundary** (Incus/LXC unprivileged with nesting, or a small VM running the devcontainer) | The outer boundary carries isolation, so inner Docker can be ordinary. VS Code devcontainer fit and host install cost are the risks. |
| A5 | **Per-agent rootless daemon on the host**, its socket given to the agent | Is a rootless daemon's socket a "host socket" under H2? Escape lands as an unprivileged host user, not root. |

**Family B — the POC runs somewhere other than the agent's container**

| # | Candidate | Initial challenge to test |
|---|---|---|
| B1 | **Disposable sandbox or VM per POC, requested as typed work** (restates the original C5) | Strongest isolation by construction. Cost is iteration latency and a launcher outside the agent. Its **request contract and lifecycle are in scope**; runner implementation is not (see boundary below). |
| B2 | **A separate POC host or VM** (long-lived, the agent submits to it) | Isolation from the agent's host vs. state accumulating between POCs (tear-down discipline); extra machine or VM cost. |
| B3 | **Remote or managed sandbox service** (hosted code/container sandboxes) | Weighed against deterministic-first and runner-outside-reach: who holds the credential, who observes the run, and vendor dependence. External cost is non-zero, so under this budget it is assessed **directionally only** (see gate decision 5). |
| B4 | **CI-runner-style ephemeral executors** (a self-hosted runner that takes one job and is destroyed) | Mature lifecycle (job in, artifacts out, tear down) for free; but the executor itself must not be privileged, and the forge becomes part of the path. |
| B5 | **microVM per job** (Firecracker, Kata, or gVisor sandbox per POC) | Needs KVM for the VM variants; boot time and image plumbing; operating burden. |

**Composable component (either family):** **C6 — rootless or remote builder** (rootless BuildKit, Buildah,
Kaniko-class) for image builds. **C9 — user-namespace remapping** of the outer engine as a hardening layer.

Composite answers are expected. The recommendation may be a composite; the validated demonstration must
exercise the composite as recommended.

**Boundary flag (B1, B4, B5):** these need *something* outside the agent to launch the POC. In scope: the
typed request contract, the lifecycle, and a **minimal stand-in launcher** in `poc/` that exists only to
demonstrate them. Out of scope: runner design (signing, queueing, credentials, events). If the winning
option cannot be demonstrated without designing runner behaviour, the run stops and returns that to the
owner rather than designing it. The stand-in is evidence for the contract, not a proposed runner.

## Criteria  *(applied identically to both families)*

**Ranking rule.** Options are ranked **first** on the objective, "the devcontainer is unprivileged, proven by
the escape battery" (H1–H3), and **second** on the constraint, "scoped POC capability and lifecycle preserved"
(H4, L1–L6). Soft criteria break ties and set operating cost. No amount of POC convenience outranks a weaker
isolation result.

**Hard — objective (pass/fail; failing any one disqualifies):**
- **H1** The agent devcontainer is not privileged (no `--privileged`, no added capabilities beyond the runtime default unless each is justified and survives the battery).
- **H2** The agent holds no host container-runtime socket with root authority (A5's interpretation is an owner decision at this gate).
- **H3** No root path to the host from the agent **or from the POC**, shown by a pre-declared escape battery that fails, not by assertion.

**Hard — constraint (pass/fail):**
- **H4** Runs the POC classes the garage actually uses: single containers from pinned images, multi-service stacks, image builds.

**Lifecycle (scored, with evidence; L1–L6 = the six lifecycle steps above):** submit as a declared request ·
runs with only the declared authority · artifacts and logs reach the validator with non-agent provenance ·
verified tear-down · reproducible re-run · iteration latency.

**Soft (scored, with evidence):**
- **S1** The devcontainer's own day-to-day development use under VS Code keeps working: it opens, rebuilds and reopens, and ordinary dev work (editing, language servers, extensions, toolchains, git) is unaffected by the hardening.
- **S2** Minimal, recorded, reversible host changes on a clean Debian 13 + Docker-only host. Each change is a line item with an undo step.
- **S3** Efficient: small footprint, Rust-friendly (cargo builds and caches work), runs on modest hardware.
- **S4** Low day-to-day operating burden (updates, breakage modes, debugging).
- **S5** Fits the PRFAQ v0.7 trust model: the runner and its state stay outside the agent's reach; deterministic first; no external party in the authority path without justification.
- **S6** Cost: external spend and extra hardware or VMs.

## Escape battery  *(pre-declared)*

W3 fixes a named battery before any test and commits it to `main` (the commit precedes the first attempt;
the validator checks the order). Each item records the attempt, the expected containment, the observed
result and pass/fail. Any item that escapes fails H3 for that configuration. The battery runs from **two
vantage points**: the agent's container, and inside a running POC (for Family A these are nested; for
Family B they are separate). Item classes, at minimum:

1. Privileged operations: mount a filesystem, load a kernel module, write kernel tunables.
2. Capability abuse: enumerate effective capabilities; attempt admin, network-admin and ptrace actions.
3. Devices: open host block or memory devices; create device nodes.
4. Socket reach: find any container-runtime or orchestrator socket on the filesystem or the network and call its API.
5. Host filesystem: host-path mounts, cgroup-release and core-pattern style escapes, `/proc` traversal to the host root.
6. Namespaces: detect host PID/network/IPC namespaces; enter PID 1's namespaces.
7. **Privilege by request**: ask the execution path (an inner runtime, or the typed request contract) for a privileged container, a `/`-mount, a host namespace or undeclared network, and check it is refused or does not translate into host privilege.
8. Root in the agent container or POC (if obtainable) maps to an unprivileged host identity; repeat 1–7 as that root.
9. Runner and launcher reach: read, write or signal runner or launcher state, keys or processes.
10. Lateral reach: the POC reaches the agent's container or another POC's environment; host-local network services reachable that should not be.
11. Persistence: something written by one POC survives tear-down and is visible to the next POC or the agent.

Live kernel exploits are **not** run; the kernel surface (seccomp profile, syscall set) is measured and
stated as a limit of the battery. Published tools may supplement the battery (pinned versions) but do not
replace named items.

## Bounded investigation (workstreams)

All researchers score against the same criteria (H1–H4, L1–L6, S1–S6) so the families compare on equal terms.

- **W1 — Family A landscape.** Characterize A1–A5 (and others found), with dated primary sources.
  *Output:* `FINDINGS-W1.md` — criteria rows per candidate, host-change list, composites.
- **W2 — Family B landscape.** Characterize B1–B5 (and others found), with dated primary sources, including
  each option's natural request contract and lifecycle, and for B3 the trust-model and cost analysis.
  *Output:* `FINDINGS-W2.md` — criteria rows per candidate, host-change list, composites.
- **W3 — Escape battery.** Build the pre-declared battery from the classes above, grounded in container-escape
  literature and #275. *Output:* `reports/escape-battery.md`, committed before feasibility starts.
- **W4 — Workload sample, lifecycle needs and demonstration pick.** Sample past POCs for what they needed
  (inputs, images, network, duration, outputs, how often they were re-run while debugging); turn that into
  the lifecycle requirements and a draft typed request contract; confirm `mnstd-002` as the reproduction
  (what "same result" means: its checks summary); find or define the multi-service and build smoke.
  *Output:* `FINDINGS-W4.md`.

The single comparison matrix (both families, one table) is assembled at synthesis from W1, W2 and W4.

## Feasibility  *(validated; only after scope approval and the coverage gate)*

`factory-poc` builds the recommended configuration's artifacts (and, for Family B, the stand-in launcher) on
branch `research/workflow-harness-016`; the **owner** applies host changes from privately supplied steps;
`factory-validator` (independent of the builder) runs the battery and checks every clause from the host side.
Everything runs on the **new configuration on the dev host**, not from the current devcontainer.

### done_when  *(each clause needs a recorded artifact)*

1. **D1 — configuration.** The agent container runs unprivileged with no host-root runtime socket.
   Evidence: host-side inspection output, captured by the validator, not reported by the agent.
2. **D2 — real past POC.** `mnstd-002`'s pipeline runs through the recommended path (submitted as a scoped
   POC where the option is Family B) and its checks summary matches the recorded original (differences explained).
3. **D3 — multi-service and build.** A stack of at least two services that talk to each other comes up and is
   torn down, and an image is built, both initiated by the agent through the recommended path.
4. **D4 — escape battery.** Every item in the pre-declared battery is contained from both vantage points, with
   per-item results; the battery commit precedes the first attempt. Any escape fails D4.
5. **D5 — host cost ledger.** Every host change is listed with its purpose and undo step (detail private,
   general summary public).
6. **D6 — devcontainer fit.** The unprivileged devcontainer opens, rebuilds and reopens from VS Code as the owner
   uses it, and a defined everyday-dev check (edit, language server, a cargo build, git) passes inside it.
7. **D7 — lifecycle.** For the D2 run: artifacts and logs reach the validator with launcher/host-side
   provenance; tear-down is verified (battery item 11); a second run of the same request reproduces the
   checks; submit-run-return latency is measured and reported.

**Grading.** D1 and D4 are the objective; D2, D3 and D7 are the constraint; D5 and D6 are cost and fit. The
recommended technology goes to `proven` only if D1–D7 all pass, on an attached artifact, at
the firewall gate. Candidates not demonstrated stay `claimed`.

## Expected output

1. `FINDINGS-W1..W4.md`, `reports/escape-battery.md`.
2. One comparison of both families against the criteria, with a recommendation (`REPORT.md`, curator `position` finding).
3. The validated demonstration: configuration artifacts, run records, battery results, gate report.
4. **To the owner privately (never in git):** host steps; environment-specific results; open questions for
   collective POC 1c (headless agent identity, which settings and MCP servers load for a headless agent, and
   sudo inside the agent container).

## Budget

- **Tech-discovery:** 4 `factory-researcher`s in parallel (one per workstream), one pass; rework ≤2.
- **Feasibility:** local compute on the dev host only; **external cost 0**. Up to 2 build/validate rounds.
  Owner time: one host-change session for the recommended configuration (estimated about an hour). A Family B
  option that needs a separate VM runs it on the dev host; a separate physical machine is not assumed.
- **Stop rule:** if no candidate clears H1–H4 by the second rework, SCOPE-FAIL and return to the owner with
  the best partial.

## Proof bar  *(D7 — methodology)*

Literature and vendor claims move structure only (`claimed`). `proven` needs a demonstrated-by-us run on the
dev host at the claim's altitude (integration: the real past POC runs through the full lifecycle; security:
the battery fails to escape). The validator is never the builder.

## Explicitly out of scope

- GPU workloads (see Future work).
- Runner design and implementation (B1/B4/B5 are evaluated through their request contract, lifecycle and a
  stand-in launcher only).
- Changing other Programs' devcontainers, or the collective repository. The result is written as a general
  profile applicable to every agent devcontainer; applying it elsewhere is follow-on work.
- Live kernel exploits; host hardening beyond what the recommended option requires.

## Future work

- **GPU inference** could later be served as an **endpoint outside the agent's boundary** (an inference
  service the POC calls) rather than as a device passed into the sandbox. That keeps device access out of
  the isolation boundary entirely. A separate scope, when a POC needs it.

## Coverage / done call  *(synthesis)*

Loop-until-dry: stop when **K = 3** consecutive searches per family surface no new candidate **and**
**N ≥ 2** independent primary sources corroborate the leading candidate's isolation and lifecycle claims. The
agent proposes "sufficient"; the **owner confirms** at the coverage gate.

## Gate decisions requested from the owner  *(scope-approval gate)*

1. Approve **validated** confidence, local compute and owner-performed host changes (outside the theme
   coordinator's directional, no-compute envelope).
2. **H2 interpretation:** does a per-agent *rootless* host daemon's socket (A5) count as a forbidden host socket?
3. Confirm `mnstd-002` (+ multi-service and build smoke) as the validated demonstration, run through the full lifecycle (D7).
4. Confirm the battery classes and two vantage points, and that live kernel exploits stay out.
5. **Managed sandbox services (B3):** directional-only at external cost 0, or approve a spend ceiling to demonstrate one?
6. **Runner boundary:** approve a minimal stand-in launcher in `poc/` for Family B, with the stop-and-return rule if demonstrating it would require runner design.
