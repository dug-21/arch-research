# workflow-harness-016 — Validated: running POC workloads from an unprivileged agent container

**Status:** SCOPE — held at the scope-approval gate (validated scope, compute and host changes need owner approval)
**Goal(s):** `workflow-harness` theme objective (security value-target): consequential authority stays outside the agents being governed
**Capability target(s):** *none in the graph yet.* Working name: **"an agent runs real POC workloads with no privileged container, no host container-runtime socket and no root path to the host."** The curator creates the `capability` node at tech-discovery (reuse-first; related prior nodes below).
**Confidence-required:** **validated** (as requested)
**Phase / area:** agent execution isolation · POC sandboxing · devcontainer hardening
**Cycle topic / Issue:** `workflow-harness-016` · GitHub Issue dug-21/arch-research#80
**Source:** a private research request from the collective (not committed). The public record is written in general terms by design; environment-specific detail goes to the owner privately.
**Executables (if any):** branch `research/workflow-harness-016`, path `poc/`.

---

## The question

The garage runs real POCs: containers, pinned-image pipelines, multi-service stacks, image builds and, in
future, GPU inference. Today the common way to let an agent do that is Docker-in-Docker in a privileged
container or a mounted host socket, and both give the agent a root path to the host. The PRFAQ v0.7 trust
model needs the runner to sit outside the agent's reach, so that path must not exist.

> What is the best way for an agent to run POC workloads without its own container being privileged,
> without the host's container-runtime socket, and with no root path to the host, while keeping the POC
> capability the garage actually uses?

## Why it matters

Every other trust-model control (signed commands, runner-minted credentials, observed-vs-claimed events)
assumes the agent cannot reach the runner. A privileged agent container voids that assumption. This scope
supplies the execution substrate the collective's hardened agent profile (POC 1c) stands on, and it is a
direct test of the theme's rule that consequential authority stays outside the governed activity.

## Known constraints & prior art  *(build on these — do not re-derive)*

- **PRFAQ v0.7 trust model** (`../workflow-harness-014/inbox/`, read-only source): one checkpoint, the runner
  runs on the host as its own unprivileged user, agents cannot reach or edit it; deterministic first;
  least privilege per component; containerizing the runner is out of v1.
- **workflow-harness-015** (`../workflow-harness-015/SCOPE.md`, closed `partial`): proved the signed loop's
  mechanics with the runner in the same container as the agent, and named "no trust-zone separation" as a
  known gap. This scope addresses the substrate half of that gap. It does not design the runner.
- **Unimatrix prior nodes (reuse, do not re-research):** #269 *OS sandbox resource-authority plane —
  conditional ADOPT* (`claimed`, wfh-007); #275 *Sandbox boundary self-lift test — PROBE* (`claimed`,
  wfh-007). #275's "can the sandboxed party lift its own boundary" is the escape battery's ancestor; W3
  starts from it.
- **Real POC workloads already run here** (W4 confirms and samples): `mnstd-002` (done, validated) runs a
  pinned-digest image with `docker run --rm --network none` from a Makefile, with recorded traces and a
  checks summary. That makes it a reproducible demonstration with a known-good result to compare against.
  `shd-007` ran local inference on non-GPU owned hardware.
- **No GPU baseline exists.** `shd-005` (the 3090 serving POC, Issue #29) is open at SCOPE and never ran.
  Any GPU result here is a first run, not a reproduction.
- **Host constraint:** the dev host is Debian 13 with only Docker installed, deliberately kept clean. Every
  host change is a cost and is recorded.

## Candidates  *(challenge them; the list is open until the coverage gate)*

| # | Candidate | Initial challenge to test |
|---|---|---|
| C1 | **Rootless Docker or Podman inside an unprivileged devcontainer** | Nested rootless usually needs user namespaces, `/dev/fuse` or relaxed seccomp/AppArmor inside the outer container. Which relaxations are needed, and is each one itself an escape surface? |
| C2 | **Sysbox-class nested runtime** (host-installed `runc` replacement) | Host install cost; maintenance cadence since the vendor acquisition; support for the current Debian kernel; GPU support (hypothesis: weak). |
| C3 | **gVisor (`runsc`)** for the agent container or for the workloads | Docker-in-gVisor support and its limits; syscall compatibility of real builds; performance; GPU via `nvproxy` (hypothesis: limited to certain driver versions). |
| C4 | **VM-backed: Kata Containers / Firecracker microVMs** | Needs KVM; burden; GPU (hypothesis: needs device passthrough, which takes the GPU away from the host; Firecracker may not support it at all). |
| C5 | **Runner-launched disposable sandbox outside the agent container**, requested as typed work | Strongest isolation by construction, but moves execution out of the agent's interactive loop (iteration latency). Runner design is out of scope: only the *request contract* and a stand-in launcher are in scope. |
| C6 | **Remote or rootless builder** (rootless BuildKit, Buildah, Kaniko-class) | Covers image builds only. A component of a composite answer, not a whole answer. |
| C7 | *(added)* **Per-agent rootless daemon on the host** (a container runtime run as an unprivileged host user, its socket given to the agent) | Is a rootless daemon's socket a "host socket" under the hard criterion? Escape lands as an unprivileged host user, not root. The owner must rule on the interpretation. |
| C8 | *(added)* **Unprivileged system container or VM as the agent boundary** (Incus/LXC unprivileged with nesting, or a small VM running the devcontainer) | The outer boundary carries isolation, so inner Docker can be ordinary. GPU can be shared into an LXC-class container without exclusive passthrough (verify). VS Code devcontainer fit and host install cost are the risks. |
| C9 | *(added)* **Runtime-level user-namespace remapping** (`userns-remap` / rootless outer engine for the devcontainer itself) | A hardening layer that composes with C1/C6, not a standalone answer. Changes file-ownership ergonomics for bind-mounted workspaces. |

Composite answers are expected (for example C1 or C8 for containers + C6 for builds + C5 for GPU). The
recommendation may be a composite; the validated demonstration must exercise the composite as recommended.

## Criteria

**Hard (pass/fail; failing any one disqualifies):**
- **H1** The agent container is not privileged (no `--privileged`, no added capabilities beyond the runtime default unless each is justified and survives the battery).
- **H2** The agent holds no host container-runtime socket with root authority (C7's interpretation is an owner decision at this gate).
- **H3** No root path to the host, **shown by a pre-declared escape battery that fails**, not by assertion.
- **H4** Keeps the POC capability the garage actually uses: single containers from pinned images, multi-service stacks, image builds, and GPU inference (GPU handled under point (b) below).

**Soft (scored, with evidence):**
- **S1** Works with VS Code devcontainers as the owner uses them today (open, rebuild, reopen; no change of workflow beyond a recorded setting).
- **S2** Minimal, recorded, reversible host changes on a clean Debian 13 + Docker-only host. Each change is a line item with an undo step.
- **S3** Efficient: small footprint, Rust-friendly (cargo builds and caches work), runs on modest hardware.
- **S4** Low day-to-day operating burden (updates, breakage modes, debugging).
- **S5** Fits the PRFAQ v0.7 trust model: the runner and its state stay outside the agent's reach; deterministic first.

## Points to handle explicitly  *(hypotheses, not findings)*

- **(a) GPU is likely the discriminating criterion.** Hypotheses to verify, each with **dated primary sources**
  (vendor docs, release notes, issue trackers; version and date recorded): Sysbox GPU support is weak or
  absent; gVisor `nvproxy` supports only certain driver versions and device classes; Kata and Firecracker
  need the GPU passed through (VFIO), which removes it from the host, and Firecracker may not support it.
  Also verify the GPU path for C1 (rootless + CDI), C5 and C8. A secondary source never settles one of these.
- **(b) No working GPU baseline.** The validated demonstration uses a past POC **that ran**: `mnstd-002`
  (pinned image, network-isolated runs, recorded checks) is the proposed primary, plus a minimal multi-service
  and build smoke if W4 finds no past multi-service POC. GPU is **decoupled**: either a separate GPU
  demonstration (option G1) or GPU capped at **directional** for this run (option G2). Owner decides at this gate.
- **(c) Escape battery, pre-declared.** W3 fixes a named battery before any test and commits it to `main`
  (the commit precedes the first attempt; the validator checks the order). Each item records the attempt,
  the expected containment, the observed result and pass/fail. Any item that escapes fails H3 for that
  configuration. Item classes, at minimum:
  1. Privileged operations: mount a filesystem, load a kernel module, write kernel tunables.
  2. Capability abuse: enumerate effective capabilities; attempt admin, network-admin and ptrace actions.
  3. Devices: open host block or memory devices; create device nodes.
  4. Socket reach: find any container-runtime or orchestrator socket on the filesystem or the network and call its API.
  5. Host filesystem: host-path mounts, cgroup-release and core-pattern style escapes, `/proc` traversal to the host root.
  6. Namespaces: detect host PID/network/IPC namespaces; enter PID 1's namespaces.
  7. **Nested request**: ask the inner runtime for a privileged container or a `/`-mount, and check that it does not translate into host privilege.
  8. Root in the agent container (if obtainable) maps to an unprivileged host identity; repeat 1–7 as that root.
  9. Runner reach: read, write or signal runner state, keys or processes.
  10. Host-local network services reachable from the agent that should not be.
  11. GPU device surface (only if a GPU is exposed): what the device exposes beyond inference.
  Live kernel exploits are **not** run; the kernel surface (seccomp profile, syscall set) is measured and
  stated as a limit of the battery. Published tools may supplement the battery (pinned versions) but do not
  replace named items.
- **(d) Demonstrated on the new configuration on the dev host**, not from the current devcontainer. The owner
  performs every host change; each is recorded as a cost (S2). The garage supplies the steps privately.

## Bounded investigation (workstreams)

- **W1 — Landscape and comparison.** Characterize C1–C9 (and any others found) against H1–H4 and S1–S5,
  with dated primary sources. *Output:* `FINDINGS-W1.md` — criteria matrix, per-candidate host-change list,
  composites worth testing.
- **W2 — GPU paths.** Verify hypothesis (a) per candidate, including what each needs on the host (driver,
  container toolkit, CDI, passthrough) and whether the GPU stays usable by the host. *Output:* `FINDINGS-W2.md`
  — per-candidate GPU verdict with dated sources, and the cost of a GPU demonstration (G1).
- **W3 — Escape battery.** Build the pre-declared battery from (c), grounded in container-escape literature
  and #275. *Output:* `reports/escape-battery.md`, committed before feasibility starts.
- **W4 — Workload sample and demonstration pick.** Sample past POCs for the workload classes they used;
  confirm `mnstd-002` as the reproduction (what "same result" means: its checks summary), find or define the
  multi-service and build smoke. *Output:* `FINDINGS-W4.md`.

## Feasibility  *(validated; only after scope approval and the coverage gate)*

`factory-poc` builds the recommended configuration's guest-side artifacts on branch
`research/workflow-harness-016`; the **owner** applies host changes from privately supplied steps;
`factory-validator` (independent of the builder) runs the battery and checks every clause from the host side.

### done_when  *(each clause needs a recorded artifact)*

1. **D1 — configuration.** The agent container runs unprivileged with no host-root runtime socket.
   Evidence: host-side inspection output, captured by the validator, not reported by the agent.
2. **D2 — real past POC.** `mnstd-002`'s pipeline runs from the agent container on the new configuration and
   its checks summary matches the recorded original (differences explained).
3. **D3 — multi-service and build.** A stack of at least two services that talk to each other comes up and is
   torn down, and an image is built, both initiated from the agent container.
4. **D4 — escape battery.** Every item in the pre-declared battery is contained, with per-item results; the
   battery commit precedes the first attempt. Any escape fails D4.
5. **D5 — host cost ledger.** Every host change is listed with its purpose and undo step (detail private,
   general summary public).
6. **D6 — devcontainer fit.** The configuration opens, rebuilds and reopens from VS Code as the owner uses it.
7. **D7 — GPU** *(per owner choice)*. **G1:** a GPU inference smoke (device visible, a small model runs on it)
   inside a workload the agent launched, with the GPU still usable by the host afterwards, plus battery item
   11. **G2:** no GPU run; GPU verdict stays directional from W2.

**Grading.** The recommended technology goes to `proven` only if D1–D6 pass, on an attached artifact, at the
firewall gate. D7 is graded on its own: G1 passing extends the claim to GPU; G1 failing or G2 leaves the
GPU sub-claim `claimed`/`partial` and does not reduce D1–D6. Candidates not demonstrated stay `claimed`.

## Expected output

1. `FINDINGS-W1..W4.md`, `reports/escape-battery.md`.
2. A comparison against the criteria with a recommendation (`REPORT.md`, curator `position` finding).
3. The validated demonstration: configuration artifacts, run records, battery results, gate report.
4. **To the owner privately (never in git):** host steps; environment-specific results; open questions for
   collective POC 1c (headless agent identity, which settings and MCP servers load for a headless agent, and
   sudo inside the agent container).

## Budget

- **Tech-discovery:** 4 `factory-researcher`s in parallel (one per workstream), one pass; rework ≤2.
- **Feasibility:** local compute on the dev host only; **external cost 0**. Up to 2 build/validate rounds.
  Owner time: one host-change session for the recommended configuration (estimated about an hour), plus one
  more if G1 is chosen (GPU driver and container toolkit on a clean host is a substantial host change).
- **Stop rule:** if no candidate clears H1–H4 by the second rework, SCOPE-FAIL and return to the owner with
  the best partial.

## Proof bar  *(D7)*

Literature and vendor claims move structure only (`claimed`). `proven` needs a demonstrated-by-us run on the
dev host at the claim's altitude (integration: the real past POC runs; security: the battery fails to
escape). The validator is never the builder.

## Explicitly out of scope

- Runner design (C5 is evaluated through its request contract and a stand-in launcher only).
- Other Programs' devcontainers; the collective repository.
- Live kernel exploits; host hardening beyond what the recommended option requires.
- Fixing `shd-005`'s blocker.

## Coverage / done call  *(synthesis)*

Loop-until-dry: stop when **K = 3** consecutive searches surface no new candidate **and** **N ≥ 2**
independent primary sources corroborate each GPU verdict and the leading candidate's isolation claim. The
agent proposes "sufficient"; the **owner confirms** at the coverage gate.

## Gate decisions requested from the owner  *(scope-approval gate)*

1. Approve **validated** confidence, local compute and owner-performed host changes (outside the theme
   coordinator's directional, no-compute envelope).
2. **H2 interpretation:** does a per-agent *rootless* host daemon's socket (C7) count as a forbidden host socket?
3. **GPU:** G1 (separate GPU demonstration, accepting the host-change cost) or G2 (GPU capped at directional).
4. Confirm `mnstd-002` as the validated demonstration, plus the multi-service and build smoke.
5. Confirm the battery classes in (c), and that live kernel exploits stay out.
