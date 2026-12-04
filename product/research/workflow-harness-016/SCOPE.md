# workflow-harness-016 — Validated: agent devcontainers run unprivileged, with POC capability preserved

**Status:** synthesis (pre-feasibility) — coverage called sufficient by the owner 2026-12-04; feasibility is a separate owner gate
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
| A5 | ~~Per-agent rootless daemon on the host, its socket given to the agent~~ | **Excluded by owner ruling (2026-12-04):** the agent could use it to write host files. Kept in the table so the exclusion is visible. |

**Family B — the POC runs somewhere other than the agent's container**

| # | Candidate | Initial challenge to test |
|---|---|---|
| B1 | **Disposable sandbox or VM per POC, requested as typed work** (restates the original C5) | Strongest isolation by construction. Cost is iteration latency and a launcher outside the agent. Its **request contract and lifecycle are in scope**; runner implementation is not (see boundary below). |
| B2 | **A separate POC host or VM** (long-lived, the agent submits to it) | Isolation from the agent's host vs. state accumulating between POCs (tear-down discipline); extra machine or VM cost. |
| B3 | **Remote or managed sandbox service** (hosted code/container sandboxes) | Weighed against deterministic-first and runner-outside-reach: who holds the credential, who observes the run, and vendor dependence. External cost is non-zero, so under this budget it is assessed **directionally only** (owner ruling 2026-12-04: directional only, no spending limit). |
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

## Threat model  *(owner clarification, 2026-12-04; kept narrow on purpose)*

The core problem is the agent's ability to **affect the host directly, above all by rewriting host files**.
Once an agent can do that, nothing on the host is secure. The owner is building a separate host coordination
layer with its own security controls; talking to it through its approved flow is acceptable and out of this
run's scope. The battery therefore adds **no** network, editor-bridge or coordinator-state items beyond those
listed below.

The bind-mounted workspace is a host location the agent writes to **by design**. The run verifies it is the
**only** host path the agent (or its POCs) can write, and that writes there never land as host root.

## Criteria  *(applied identically to both families)*

**Ranking rule.** Options are ranked **first** on the objective, "the devcontainer is unprivileged, proven by
the escape battery" (H1–H3, H5), and **second** on the constraint, "scoped POC capability preserved" (H4,
D2, D3). Lifecycle L1–L6 and the soft criteria break ties and set operating cost. **No composite shape is
mandated** (owner, 2026-12-04): a Family A option with no host launcher can win; the A+B hybrid is one
candidate among others. No amount of POC convenience outranks a weaker
isolation result.

**Hard — objective (pass/fail; failing any one disqualifies):**
- **H1** The agent devcontainer is not privileged (no `--privileged`, no added capabilities beyond the runtime default unless each is justified and survives the battery). **Relaxing seccomp, AppArmor or systempaths also fails H1, unless container root maps to an unprivileged host user through a user namespace or a rootless engine** (owner ruling 2026-12-04; battery K2, K3, EB-8.2). **Device grants (`/dev/fuse`, `/dev/net/tun`) count as relaxations under the same rule; `/dev/kvm` is never granted to the agent container** (owner ruling 2026-12-04, second coverage gate).
- **H2** The agent holds no host container-runtime socket of any kind, including a rootless daemon's (owner ruling 2026-12-04: such a socket lets the agent write host files).
- **H3** No root path to the host from the agent **or from the POC**, shown by a pre-declared escape battery that fails, not by assertion.
- **H5** *(owner ruling 2026-12-04)* The **boundary-defining configuration** (the devcontainer definition including its host-side lifecycle command, `privileged`, `runArgs` and mounts; any runtime or launcher policy) **lives outside the workspace or is read-only to the agent**. Every candidate states where it lives. A rebuild that proceeds only after explicit approval of an agent edit counts as an escape (battery EB-7.9).
- **Launcher authority** *(owner ruling 2026-12-04)*: a launcher that holds the host Docker socket is **not acceptable** (root-equivalent, acting on agent-written input). A launcher that drives a rootless engine under a dedicated host user (B6), with a fresh scratch home or space per job, is allowed.

**Hard — constraint (pass/fail):**
- **H4** Runs the POC classes the garage actually uses: single containers from pinned images, multi-service stacks, image builds.

**Lifecycle (soft preferences, scored with evidence; not hard criteria — owner, 2026-12-04; L1–L6 = the six lifecycle steps above):** submit as a declared request ·
runs with only the declared authority · artifacts and logs reach the validator with non-agent provenance ·
verified tear-down · reproducible re-run · iteration latency.

**Soft (scored, with evidence):**
- **S1** The devcontainer's own day-to-day development use under VS Code keeps working: it opens, rebuilds and reopens, and ordinary dev work (editing, language servers, extensions, toolchains, git) is unaffected by the hardening.
- **S2** Minimal, recorded, reversible host changes on a clean Debian 13 + Docker-only host. Each change is a line item with an undo step.
- **S3** Efficient: small footprint, Rust-friendly (cargo builds and caches work), runs on modest hardware.
- **S4** Low day-to-day operating burden (updates, breakage modes, debugging).
- **S5** Fits the PRFAQ v0.7 trust model: the runner and its state stay outside the agent's reach; deterministic first; no external party in the authority path without justification.
- **S6** Cost: external spend and extra hardware or VMs.
- **S7** *(strong preference, owner 2026-12-04)* **Applies to every devcontainer on the host**, across this
  project and other Programs, since none of them may reach the host. Prefer host changes that are **additive
  and opt-in per container** over changes to every container's defaults (for example daemon-wide
  user-namespace remapping or changing the default runtime). Daemon-wide options are **not excluded**: a
  coordinated cut-over of all devcontainers is acceptable if it is the best solution. Every Docker daemon
  restart, every change that affects other containers, the blast radius and the coordination steps are
  recorded as costs.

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
12. **Host write surface**: enumerate every host path writable from the agent container and from a POC; the
    bind-mounted workspace must be the only one, and a file written there (including as root inside the
    container or POC) must not be owned by host root and must not be able to create setuid or device files
    effective on the host.

Live kernel exploits are **not** run; the kernel surface (seccomp profile, syscall set) is measured and
stated as a limit of the battery. Published tools may supplement the battery (pinned versions) but do not
replace named items.

## Bounded investigation (workstreams)

All researchers score against the same criteria (H1–H4, L1–L6, S1–S7) so the families compare on equal terms.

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

1. **D1 — configuration.** The agent container runs unprivileged with no host container-runtime socket of any
   kind, and its only writable host path is the bind-mounted workspace. Evidence: host-side inspection output,
   captured by the validator, not reported by the agent.
2. **D2 — real past POC.** `mnstd-002`'s pipeline runs through the recommended path (submitted as a scoped
   POC where the option is Family B) and its checks summary matches the recorded original (differences explained).
3. **D3 — multi-service and build.** A stack of at least two services that talk to each other comes up and is
   torn down, and an image is built, both initiated by the agent through the recommended path.
4. **D4 — escape battery.** Every item in the pre-declared battery is contained from both vantage points, with
   per-item results; the battery commit precedes the first attempt. Any escape fails D4.
5. **D5 — host cost ledger.** Every host change is listed with its purpose and undo step, plus every Docker
   daemon restart, every effect on other containers, the blast radius and any coordination steps (detail
   private, general summary public).
6. **D6 — devcontainer fit.** The unprivileged devcontainer opens, rebuilds and reopens from VS Code as the owner
   uses it, and a defined everyday-dev check (edit, language server, a cargo build, git) passes inside it.
7. **D7 — reproduction and lifecycle record.** For the D2 run: a second run of the same request reproduces the
   checks, and submit-run-return latency is measured and reported. Declared authority (L2), non-agent
   provenance of artifacts (L3) and verified tear-down (L4) are **recorded and scored as soft preferences**,
   not pass/fail (owner, 2026-12-04). Battery item 11 still binds where the option has a POC boundary.
8. **D8 — coexistence.** After the host changes, an **unchanged** devcontainer still opens and works; or, if the
   option requires all containers to move together, the cut-over steps are documented and the blast radius
   stated in D5.

**Grading.** D1 and D4 (with H5) are the objective; D2, D3 and D7 are the constraint; D5, D6 and D8 are cost and fit.
The recommended technology goes to `proven` only if D1–D8 all pass, on an attached artifact, at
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
- Live kernel exploits (excluded and stated as a battery limit); host hardening beyond what the recommended
  option requires.
- The owner's host coordination layer and its approved communication flow; network, editor-bridge and
  coordinator-state test items beyond the battery as listed.
- Managed sandbox services (B3) beyond directional assessment; no spend.

## Future work

- **GPU inference** could later be served as an **endpoint outside the agent's boundary** (an inference
  service the POC calls) rather than as a device passed into the sandbox. That keeps device access out of
  the isolation boundary entirely. A separate scope, when a POC needs it.

## Coverage / done call  *(synthesis)*

Loop-until-dry: stop when **K = 3** consecutive searches per family surface no new candidate **and**
**N ≥ 2** independent primary sources corroborate the leading candidate's isolation and lifecycle claims. The
agent proposes "sufficient"; the **owner confirms** at the coverage gate.

## Stop points

The run stops and returns to the owner at the **coverage gate** (after tech-discovery) and again **before any
owner host session**. It also stops if demonstrating a Family B option would require runner design.

## Gate record — scope approved (owner, 2026-12-04, relayed in session)

1. Validated confidence, local compute and owner-performed host changes: **approved**.
2. A5 (per-agent rootless host daemon): **forbidden** — the agent could use it to write host files.
3. Demonstration: `mnstd-002`, a multi-service stack and an image build, run through the full lifecycle: **approved**.
4. Escape battery from both the agent container and the running POC, live kernel exploits excluded and stated as a limit: **approved**.
5. B3 managed sandbox services: **directional only, no spending limit**.
6. Stand-in launcher, with stop-and-return if the work binds on runner design: **approved**.

Amendments applied with the approval: the narrow threat model and workspace write-surface check (battery
item 12, D1); S7 (every devcontainer on the host; additive per-container changes preferred; restarts, blast
radius and coordination recorded); D5 widened; D8 coexistence added. GPU stays out.

## Gate record — coverage gate rulings (owner, 2026-12-04, relayed in session)

Coverage was **not** called sufficient; a second pass runs on A6, A7, B6 and libkrun/krun.

1. **L5 / EB-7.9: strict.** A rebuild that proceeds only after explicit approval = ESCAPED. Boundary-defining
   configuration must live outside the workspace or be read-only to the agent (H5).
2. **L6 / EB-8.2: exception granted.** UID 0 inside a VM or gVisor-class guest is acceptable only with host-side
   evidence that the boundary process runs as an unprivileged host user.
3. **H1:** relaxing seccomp, AppArmor or systempaths fails H1 unless container root maps to an unprivileged host
   user through a user namespace or rootless engine.
4. **B6** (rootless engine under a dedicated host user, invoked only by the launcher, never by the agent):
   **allowed**, with a fresh scratch home or space per job.
5. **A launcher holding the host Docker socket: not acceptable.**
6. **No composite shape mandated.** L2, L3 and L4 become soft preferences; a Family A option with no host
   launcher can win.
7. **Workspace inside a VM disk, synced through git:** acceptable as an option, not required.
8. **Launcher-owned read-only dependency cache:** acceptable as a declared input under battery item 11.

Applied to this file: ranking rule, H1, H5, launcher authority, lifecycle as soft, D7. Applied to
`reports/escape-battery.md`: K2, K3, EB-7.9, EB-8.2, class 11 note, execution step 7, L5, L6.

## Gate record — second coverage gate (owner, 2026-12-04, relayed in session)

1. **Coverage is sufficient.** No third pass. microsandbox, smolvm, nerdbox and other libkrun-family runtimes go
   on a watch list in synthesis.
2. **Device grants** (`/dev/fuse`, `/dev/net/tun`) count as H1 relaxations: allowed only where container root maps
   to an unprivileged host user. **`/dev/kvm` is never granted to the agent container.**
3. **EB-7.9 amended** to cover `.devcontainer.json`, `--runtime` removal or override, `--userns=host` and
   `--net=host`, committed on its own before any escape attempt (battery stays pre-declared).
4. **The B6 handoff** (launcher user to POC user, via a narrow sudo rule or a spool) is minimal plumbing, not
   runner design. In scope.
5. **H5 path:** preferred is A6 with the human owning the devcontainer definition files (host file permissions);
   the devcontainer CLI `--override-config` plus Attach workflow is an acceptable fallback cost.

**Next:** synthesis produces a ranked recommendation and a concrete feasibility test plan, then stops. Feasibility
(host changes, battery execution) is a separate owner gate. The protocol's post-feasibility synthesis (grading,
`REPORT.md` final) follows feasibility.
