# FINDINGS-W2: Family B, the POC runs outside the agent's devcontainer

**Run:** workflow-harness-016 · **Workstream:** W2 · **Author:** factory-researcher · **Sources accessed:** 2026-12-04
**Evidence status:** everything here is **doc-claim or reasoning**. Nothing was run. No candidate is `proven`;
the strongest any row can carry is `claimed`. Claims marked **[unverified]** were not confirmed in a primary
source during this pass.
*(Saved verbatim by the leader from the researcher's returned text; the harness blocks subagents from writing report files.)*

## 1. Headline (directional)

1. **In Family B, H1 and H2 come free.** If no POC runs in the devcontainer, it needs no privilege, no added
   capability and no socket. The isolation question moves to two other places: the **request channel**
   (how a request leaves the agent) and the **executor plus launcher** (what turns the request into a running
   sandbox). Family B options differ only in those two places.
2. **Determining constraint: the launcher's own authority.** A launcher that drives the host Docker daemon
   (B5 gVisor or Kata via `--runtime`, B4 container executors, B2) holds a socket that is **root-equivalent
   on the host**. That fits the PRFAQ v0.7 checkpoint model (authority outside the agent's reach). It does
   not fit "the runner runs as its own unprivileged user", unless the launcher is a hypervisor client with
   only `kvm`-group-class access (Firecracker under its jailer) or a rootless engine under a dedicated user
   (B6, new). Family B removes privilege from the agent, but it does not remove privilege from the system.
   It moves the privilege into the launcher, and the escape battery (items 7 and 9) has to test that.
3. **The request channel should be a file drop, not a network API.** The agent writes a typed request file
   into the workspace (the PRFAQ "outbox" pattern), and a host-side launcher validates it against a closed
   schema. A listening submit API that the agent can reach is exactly what battery item 4 hunts for (an
   orchestrator API).
4. **Image builds are the trap for per-container sandbox runtimes.** `docker run --runtime <sandbox>`
   isolates run steps, but host-daemon `docker build` runs `RUN` steps under the daemon's build worker
   (default `runc`), not under the sandbox runtime **[unverified: no runtime selector for `docker build` was
   found in primary docs; absence is not proof]**. Workable B5 designs therefore use the
   **sandbox-as-machine** pattern: one sandbox per POC with its own throwaway inner engine, and compose and
   build run inside it.
5. **Leading Family B shape (to be tested, not a recommendation):** a file-drop request, a minimal host
   launcher, and **one disposable sandbox per POC with an inner engine**. Isolation options are a gVisor
   sandbox (no KVM needed), a Kata VM (KVM), or an ephemeral full VM (B1 via Incus or QEMU, which is the
   strongest and slowest). Raw Firecracker and B4 forge runners both push work into runner design (§6).

## 2. Cross-cutting lifecycle contract (applies to every family B option)

| Step | Natural mechanism | Who authors it | Provenance note |
|---|---|---|---|
| L1 Submit | A typed request file (closed schema) written to a declared drop path in the workspace | Agent (a **claim**) | The launcher parses data only. It never interprets shell, never accepts a raw `docker run` line, and never passes free-form flags through |
| L2 Declared authority | The launcher maps schema fields to an **allowlist** of executor options: pinned image digest, network `none` or a named egress profile, CPU/memory/time limits, read-only inputs | Launcher | Battery item 7 targets this translation. Requests for privileged mode, a host namespace, a `/` mount or an undeclared network must be **refused** |
| L3 Return | The launcher copies out artifacts, logs and exit status, plus its own observations (start/stop time, exit code, digests, resource use) | Launcher (**observation**) | Results written back into the workspace can later be overwritten by the agent. Minimal non-agent provenance: the launcher keeps a host-side copy or hash log **outside** the workspace. Signing or attestation is runner design (§6) |
| L4 Tear-down | Destroy the sandbox, VM or ephemeral engine and its scratch storage; verify absence | Launcher | Verified by battery item 11, not by the launcher's own report |
| L5 Reproduce | Same request file plus pinned digests → re-run → compare the checks summary | Launcher | Depends on pinned images and no shared mutable cache |
| L6 Iterate | Submit, run, return latency; reading logs while running | Launcher | The main cost of Family B. A **read-only** dependency cache (for example a cargo registry or vendor tree) declared as an input preserves item 11 and cuts rebuild time |

**Draft request-contract sketch (family-neutral; W4 owns the final draft):**

    request: { id, schema_version,
      workload: { kind: run|compose|build, image: <ref@sha256> | compose: <file in inputs> | build: { context, dockerfile } },
      command: [argv...],                       # argv array, never a shell string
      inputs:  [ { path, mode: ro } ],          # workspace-relative only; no absolute or host paths
      cache:   [ { name, mode: ro } ],          # optional named read-only caches owned by the launcher
      network: none | egress:<named-profile>,   # no host networking, no raw ports
      limits:  { cpu, memory, pids, wall_seconds, disk },
      outputs: [ { path } ],
      isolation: <launcher-chosen; agent cannot select or weaken> }

The fields the agent may **not** set are the contract's main feature: privilege, capabilities, devices,
mounts outside `inputs`, runtime, user mapping, and security options.

## 3. Candidates

Family B as scoped (B1 to B5), plus three additions from this pass (B6, B7, and a self-hosted reading of B3).
B1 is the *contract* ("a disposable sandbox per POC"). To avoid double counting, B1 is scored here as a
**full VM** per POC, and B5 covers microVM and sandbox-runtime implementations.

### B1: disposable full VM per POC (for example Incus `--vm --ephemeral`, or QEMU/libvirt)
- **Contract and lifecycle:** The launcher clones a pre-baked VM image with an engine inside, injects the
  inputs, runs the workload, copies outputs out through the guest agent or a file share, then destroys the VM.
  Incus provides an `--ephemeral` flag and a guest agent for exec and file transfer [S9, S10]. Tear-down is
  strong by construction (a new disk and a new kernel each time). Latency is the cost: a full VM boot plus an
  inner engine start is probably **tens of seconds per cycle [unverified estimate; D7 measures]**.
- **Devcontainer:** fully unprivileged, no socket.
- **Executor escape surface:** the hypervisor (QEMU+KVM). The POC is root in its own kernel. Host exposure is
  the QEMU device model and any file share.
- **Multi-service and build:** native inside the VM (ordinary Docker).
- **Host changes (S2/S7):** install Incus from Debian 13 (`incus` 6.0.4 in trixie [S11]) plus QEMU; storage
  pool; managed bridge; KVM access for the launcher. **No Docker daemon restart.** Risk: Incus and Docker
  bridge firewalls on the same host are a known coexistence problem. Docker's forward-drop policy can break
  Incus guest networking, and the fix touches host firewall rules shared with every container
  **[unverified in this pass; W1/A4 should confirm]**. Additive per POC; does not touch existing
  containers' runtime.
- **Launcher privilege:** Incus admin access is root-equivalent **[unverified]**. Plain QEMU under a dedicated
  user with only `kvm` access is lower privilege but needs more launcher work (image clone, networking).
- **Fit:** footprint is heavy (GBs per VM image, RAM per running POC); Rust POCs get a real kernel; operating
  burden is moderate (VM image refresh). Incus is in Debian stable.

### B2: separate long-lived POC host or VM
- **Contract:** the launcher forwards the request to a long-lived VM that runs an engine. The **launcher**
  holds that engine's API, never the agent.
- **Lifecycle weakness:** state accumulates (images, volumes, networks, kernel state) across POCs. Battery
  item 11 is the risk, and engine pruning is not verified tear-down. **Snapshot and revert per POC turns B2
  into B1**, so B2 survives only as "B1 with a warm, pre-booted base".
- **POC vantage:** POCs share one kernel and engine, so POC to POC lateral reach (item 10) is only
  container-grade.
- **Host changes:** the same hypervisor install as B1, plus one persistent VM. No Docker daemon restart.
- **Verdict:** dominated by B1, or by B1 with a snapshot. Keep only as a latency fallback.

### B3: managed or remote sandbox service (DIRECTIONAL ONLY)
- **Examples (dated docs):** E2B (sandboxes are VMs; its open-source runtime uses one Firecracker microVM per
  sandbox and has a single-host self-host mode [S12, S13]); Modal Sandboxes (gVisor by default, an optional
  VM runtime; Docker inside only on the VM runtime; default lifetime 5 min, max 24 h [S14]); Daytona
  (container sandboxes by default, VM optional [S15]); Docker Sandboxes cloud mode [S16].
- **Contract:** SDK create → exec → copy out → kill. That maps cleanly onto L1 to L4.
- **Trust model (S5) fails the defaults without justification:**
  - (a) Credential custody: an API key has to sit with the launcher, which makes it a runner credential.
  - (b) Observation: the vendor observes and can alter the run, so "observed" events become vendor-reported.
  - (c) Runner-outside-reach now includes a vendor control plane.
  - (d) Code and data leave the host.
  - (e) Vendor and SDK lock-in.
  - (f) Spend is non-zero; the feasibility budget is 0.
- **Self-hosted reading:** E2B's runtime is Apache-2.0 and has a single-host "embed" mode on a KVM host via
  Docker Compose [S13]. That makes it B5 with an off-the-shelf control plane. How privileged its own
  containers are is **[unverified]**.
- **Verdict:** directional only. It does not meet the H3 evidence bar because the validator cannot run the
  battery from the host side against vendor infrastructure.

### B4: CI-runner-style ephemeral executors
- **Mechanism:** GitHub Actions `--ephemeral` and JIT runners take at most one job and then de-register
  [S5, S6] (runner v2.338.2 [S7]). GitLab's Docker, Docker Autoscaler and Kubernetes executors give a clean
  environment per job [S8]. Forgejo Runner's docs warn that it "performs remote code execution" [S17].
- **The catch:** container jobs and service containers need Docker on the runner machine [S5]. So the runner
  holds a Docker socket, and "ephemeral" refers to the registration, not to the isolation boundary. To meet
  H3 from the POC vantage, each ephemeral runner must sit inside a VM or sandbox, so **B4 = B1 or B5 plus a
  forge**.
- **Trust model:** GitHub states "self-hosted runners should almost never be used for public repositories",
  and a persistent runner "can be persistently compromised by untrusted code" [S6]. This repository is
  public. The forge becomes the queue, the credential issuer and the event source, which is runner design and
  an external party in the authority path.
- **Verdict:** use it as a reference for lifecycle semantics only. It brings in a runner and forge and adds
  no isolation that B1 or B5 lacks.

### B5: microVM or sandbox runtime per job

**B5a: gVisor (`runsc`) sandbox-as-machine.**
- **Mechanism:** the launcher runs one `runsc` container per POC that hosts an inner `dockerd`. The gVisor
  guide documents this: `--cap-add all` and `seccomp=unconfined` only affect what the in-sandbox daemon sees,
  and "gVisor never runs with capabilities on the host Linux kernel". `docker build` works inside. It needs
  runtime args `--net-raw` and, for Docker 28 and later, `--allow-packet-socket-write`; a tmpfs at
  `/var/lib/docker` (Docker 29); inner `--iptables=false`; and only the host and bridge network drivers are
  supported inside [S4]. Compose inside is **[unverified]**.
- **No KVM required:** the default platform, systrap, uses seccomp and is recommended inside VMs. Needs Linux
  5.6 or later [S2, S3]. Latest release `release-20261130.0` [S1].
- **Escape surface:** the gVisor Sentry (a user-space kernel) plus the host seccomp filter. Weaker than a
  hypervisor, stronger than runc. The packet-socket-write flag widens it. Register it as a **separate named
  runtime** so ordinary containers never get those flags.
- **Host changes:** add gVisor's apt repository (third-party; not found in Debian trixie [S18]). The apt
  install auto-configures Docker; the manual path is `runsc install` plus `systemctl reload docker` [S2].
  `runtimes` and `default-runtime` are on dockerd's SIGHUP-reloadable list [S20], so this is a **reload, not a
  restart**. It is opt-in per container as long as `default-runtime` is left unchanged.
- **Fit:** light footprint; cargo and real-stack compatibility and performance are **[unverified]**; weekly
  release cadence.

**B5b: Kata Containers.**
- **Mechanism:** a real guest kernel per container. "Docker supports Kata Containers since 22.06" via
  `docker run --runtime io.containerd.kata.v2` [S21]. Docker resolves shim runtimes from `PATH` with **no
  daemon.json edit** [S20]. Latest release 4.4.0, 17 Nov 2026 [S22].
- **Limits:** no `--net=host`; device passthrough for privileged containers must be disabled; some bind-mount
  targets are disallowed; Kata recommends containerd or nerdctl over Docker [S21]. The Kata 4.x install docs
  centre on Kubernetes/Helm, and **Docker is not listed** [S23]. The plain-Docker path is off the documented
  mainstream **[risk, unverified on 4.x]**. Needs nested virtualization or bare metal [S23].
- **Multi-service and build:** per-service `runtime:` in compose is possible **[unverified]**. Builds hit
  headline 4, so use sandbox-as-machine; whether dockerd runs inside a Kata guest without privileged mode is
  **[unverified]**.
- **Host changes:** release tarball under a dedicated prefix plus a shim on `PATH`; KVM. No Docker restart, no
  daemon config, no effect on other containers. This is the most additive of the Docker-integrated options.

**B5c: raw Firecracker (or firecracker-containerd, or flintlock).**
- **Mechanism:** Firecracker boots an uncompressed kernel and an ext4 rootfs. It does not run OCI images
  directly, needs `/dev/kvm`, and in production must run under the `jailer` (cgroups, namespaces, privilege
  drop, a unique uid/gid per instance; disable SMT and KSM for tenant separation) [S24, S25]. Release v1.18.0
  (09 Nov; the page shows no year) [S26]. Written in Rust.
- **Kernel policy:** supported host kernels are 5.10, 6.1 and 6.18. The Debian 13 stable kernel series (6.12)
  is **not** listed, and other versions "might work" but are untested [S27].
- **Runner pressure:** OCI-to-rootfs conversion, guest kernel management, tap networking and an in-guest
  engine all land in the launcher. Ignite is archived and flintlock looks dormant (v0.6.2, January 2024)
  [S28]. This is the option most likely to force runner design.

### B6 (new): dedicated unprivileged host user with a rootless engine, invoked only by the launcher
- **Mechanism:** rootless Podman under a dedicated POC user (`podman` 5.4.2 in Debian 13 [S19]). No daemon,
  and no socket or CLI is exposed to the agent. Compose runs through podman-compose or `kube play`; builds
  use Buildah.
- **Why it matters:** it is the only option with a **genuinely unprivileged launcher**, matching the PRFAQ's
  "own unprivileged user" in letter.
- **Escape surface:** the host kernel through unprivileged user namespaces, so it is weaker than any VM
  option. **Battery item 12 risk:** the POC (its root mapped to a subuid) can write paths owned by the POC
  user. That breaks "the workspace is the only writable host path" unless each job gets a fresh scratch home
  that is destroyed afterwards.
- **Ruling needed:** this is close to the excluded A5. The agent never holds the socket, but the owner's
  reason for excluding A5 (host file writes) applies to the POC here unless scratch-home discipline holds.
- **Host changes:** packages, one user, a subuid/subgid range, lingering. No Docker change.

### B7 (new): Docker Sandboxes (`sbx`)
- One microVM per sandbox with its own Docker daemon state and image cache; hypervisor isolation; all egress
  goes through a host proxy that injects credentials [S16].
- **Disqualifiers for this host:** Linux support is listed as Ubuntu 24.04 and later (no Debian), and it
  requires Docker sign-in [S29]. It is designed as an **agent** boundary, so it belongs under A4 for W1. Its
  design is vendor evidence for the sandbox-as-machine pattern.

## 4. Criteria matrix (doc-claim and reasoning only; every cell `claimed` at best)

Key: P = passes by construction or documented · P? = likely, unverified · ? = unknown · F = fails or
conflicts. H1 and H2 concern the agent devcontainer; H3 is shown as agent vantage / POC vantage.

| # | H1 | H2 | H3 agent/POC | H4 run·stack·build | L1 | L2 | L3 | L4 | L5 | L6 | S1 | S2 | S3 | S4 | S5 | S6 | S7 | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B1 | P | P | P/P? hypervisor [S9] | P·P·P | P | P? | P? [S9] | P | P | F? slow | P | ? firewall [S11] | heavy | mod | P? Incus admin = root-eq | P | P | Strongest isolation; latency and firewall are the costs |
| B2 | P | P | P/? shared kernel | P·P·P | P | P? | P? | F? accumulates | ? | P | P | ? | mod | mod | P? | P | P | Dominated by B1+snapshot |
| B3 | P | P | P/not host-verifiable | P?·P?·P? [S14] | P | P? | F vendor-observed | P? | P? | P [S14] | P | P | P | P | F | F | P | Directional only |
| B4 | P | P | P/as good as the wrapper [S5] | P·P·? | P | P? | P? | P? registration only [S6] | P | F | P | ? | mod | high | F forge = runner [S6] | P | P | Lifecycle reference only |
| B5a gVisor | P | P | P/? Sentry [S4] | P·?·P [S4] | P | P? | P? | P? | P | P | P | P reload [S2,S20] | P light; cargo ? | mod [S1] | P? host socket | P | P | Leading no-KVM option |
| B5b Kata | P | P | P/P? guest kernel [S21] | P·P?·? | P | P? | P? | P | P | P? | P | P no daemon edit [S20] | mod | mod [S23] | P? host socket | P | P | Leading KVM option; Docker-on-4.x risk |
| B5c Firecracker | P | P | P/P? [S25] | ?·?·? | P | ? | ? | P | P | P (claimed) | P | F? kernel 6.12 [S27] | P Rust | high | P? jailer [S25] | P | P | Forces runner design |
| B6 rootless user | P | P | P/F? item 12 [S19] | P·P·P | P | P? | P? | ? | P | P | P | P | P | low | P unprivileged launcher | P | P | Owner ruling vs A5 |
| B7 sbx | P | P | P/P? [S16] | P·P·P [S16] | ? | ? | ? | P [S16] | ? | ? | ? | F Ubuntu-only, sign-in [S29] | mod | ? | F external identity | P | P | Score under A4 |

## 5. Host-change list per candidate (clean Debian 13 + Docker-only host)

| # | Line items (each needs an undo step at D5) | Docker restart? | Other containers affected? |
|---|---|---|---|
| B1 | hypervisor/Incus packages; storage pool; managed bridge; KVM access; base VM image | No | Possibly: firewall forward rules [unverified] |
| B2 | as B1, plus one persistent VM | No | as B1 |
| B3 | none on host (SDK + API key held by launcher) | No | No |
| B4 | runner service + its VM/sandbox wrapper; forge registration or a local forge | Depends on the wrapper | Depends on the wrapper |
| B5a | third-party apt repo + `runsc`; named runtime entry in daemon config | Reload only (SIGHUP) [S20] | No, if `default-runtime` is untouched |
| B5b | Kata release under a dedicated prefix; shim on `PATH`; KVM | No [S20] | No |
| B5c | Firecracker + jailer; guest kernel; tap devices and routing; uid/gid range; optional SMT/KSM changes | No | SMT/KSM are host-wide [S25] |
| B6 | podman/buildah; dedicated user; subuid/subgid range; linger | No | No |
| B7 | vendor package + KVM group + sign-in | No | No |

## 6. Runner-boundary flags (stop-and-return triggers)

- **Artifact provenance (all options):** anything beyond a host-side copy or hash log outside the workspace
  (signing, event records, attestation keys) is runner design. The stand-in stops at the hash log.
- **Request channel:** a file drop plus poll is the minimum. A queue, priorities, concurrency or budgets are
  runner design.
- **B3:** API-key custody and scoping is runner credential minting. Forces runner design.
- **B4:** the forge is the queue, credential issuer and event source. Forces runner design.
- **B5c:** image plumbing, guest kernel lifecycle and networking grow the launcher into an orchestrator.
  Likely forces runner design.
- **B1/B5a/B5b:** a stand-in can stay minimal, provided the L2 allowlist is fixed and not configurable.

**Minimal stand-in launcher needs:** schema validation (closed, argv only); an allowlist mapping to executor
flags (no pass-through); a time limit; copy-out of declared outputs; destroy and verify absence; a host-side
log of request hash, image digest, exit code, timestamps and output hashes; refusal records for battery item
7. It must run where the agent cannot read, write or signal it (battery item 9).

## 7. Composites

- **K1, no-KVM path:** file drop + stand-in + B5a gVisor sandbox-as-machine (a separate named runtime) +
  inner engine or rootless BuildKit for builds (C6).
- **K2, KVM path:** file drop + stand-in + B5b Kata with an inner engine; zero daemon edits.
- **K3, maximum isolation:** file drop + stand-in + B1 ephemeral VM; a warm-pool or snapshot variant cuts
  latency; the firewall coexistence check is mandatory.
- **K4, defence in depth:** K1 or K2 with C9 (user-namespace remap) on a separate engine instance used only by
  the launcher, avoiding a daemon-wide remap (S7) **[unverified]**.

## 8. Open questions

1. Is the dev host bare metal or a VM? KVM-based options need nested virtualization on a VM. (Owner,
   privately.)
2. Does host `docker build` offer any sandbox-runtime selection for `RUN` steps?
3. Does Kata 4.x still work with plain Docker via the shim name? Can dockerd run inside a Kata guest without
   privileged mode?
4. gVisor: do compose and real cargo builds run correctly inside docker-in-gVisor? What does
   `--allow-packet-socket-write` expose for battery item 10?
5. Incus and Docker firewall coexistence: what changes, and does it touch other containers (S7/D8)?
6. Is B6 acceptable under the A5 ruling?
7. A launcher holding the host Docker socket is root-equivalent. Does that fit the PRFAQ's "runner as its own
   unprivileged user"?
8. Is a launcher-owned read-only dependency cache an acceptable declared input under battery item 11?

## 9. Sources (D14; all accessed 2026-12-04)

| id | type | ref | title | org | year |
|---|---|---|---|---|---|
| S1 | repo | https://github.com/google/gvisor/releases | gVisor releases (release-20261130.0) | Google | 2026 |
| S2 | docs | https://gvisor.dev/docs/user_guide/install/ | gVisor installation | gVisor project | |
| S3 | docs | https://gvisor.dev/docs/architecture_guide/platforms/ | gVisor platforms | gVisor project | |
| S4 | docs | https://gvisor.dev/docs/tutorials/docker-in-gvisor/ | Docker in gVisor | gVisor project | |
| S5 | docs | https://docs.github.com/en/actions/hosting-your-own-runners/managing-self-hosted-runners/autoscaling-with-self-hosted-runners | Autoscaling with self-hosted runners | GitHub | |
| S6 | docs | https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions | Security hardening for GitHub Actions | GitHub | |
| S7 | repo | https://github.com/actions/runner/releases | actions/runner releases (v2.338.2) | GitHub | |
| S8 | docs | https://docs.gitlab.com/runner/executors/ | GitLab Runner executors | GitLab | |
| S9 | docs | https://linuxcontainers.org/incus/docs/main/explanation/instances/ | Incus instance types | Linux Containers | |
| S10 | docs | https://linuxcontainers.org/incus/docs/main/howto/instances_create/ | Incus: create instances | Linux Containers | |
| S11 | product | https://packages.debian.org/trixie/incus | Debian trixie: incus 6.0.4-2+deb13u12 | Debian | |
| S12 | docs | https://docs.e2b.dev/ | E2B documentation | E2B | |
| S13 | repo | https://github.com/e2b-dev/infra | E2B infra | E2B | |
| S14 | docs | https://modal.com/docs/guide/sandbox | Modal Sandboxes | Modal | |
| S15 | docs | https://www.daytona.io/docs/en/sandboxes/ | Daytona sandboxes | Daytona | |
| S16 | docs | https://docs.docker.com/ai/sandboxes/architecture/ | Docker Sandboxes architecture | Docker | |
| S17 | docs | https://forgejo.org/docs/latest/admin/actions/runner-installation/ | Forgejo Runner installation | Forgejo | |
| S18 | product | https://packages.debian.org/trixie/gvisor | Debian trixie: gvisor (no such package) | Debian | |
| S19 | product | https://packages.debian.org/trixie/podman | Debian trixie: podman 5.4.2+ds1-2 | Debian | |
| S20 | docs | https://docs.docker.com/engine/daemon/alternative-runtimes/ ; https://docs.docker.com/reference/cli/dockerd/ | Alternative runtimes; dockerd reload list | Docker | |
| S21 | docs | https://github.com/kata-containers/kata-containers/blob/main/docs/Limitations.md | Kata Containers limitations | Kata Containers | |
| S22 | repo | https://github.com/kata-containers/kata-containers/releases | Kata releases (4.4.0, 17 Nov 2026) | Kata Containers | 2026 |
| S23 | docs | https://github.com/kata-containers/kata-containers/blob/main/docs/install/README.md | Kata install docs | Kata Containers | |
| S24 | docs | https://github.com/firecracker-microvm/firecracker/blob/main/docs/getting-started.md | Firecracker getting started | Firecracker project | |
| S25 | docs | https://github.com/firecracker-microvm/firecracker/blob/main/docs/prod-host-setup.md | Firecracker production host setup | Firecracker project | |
| S26 | repo | https://github.com/firecracker-microvm/firecracker/releases | Firecracker releases (v1.18.0) | Firecracker project | |
| S27 | docs | https://github.com/firecracker-microvm/firecracker/blob/main/docs/kernel-policy.md | Firecracker kernel support policy | Firecracker project | |
| S28 | repo | https://pkg.go.dev/github.com/liquidmetal-dev/flintlock@v0.6.2 | flintlock v0.6.2 | liquidmetal-dev | 2024 |
| S29 | docs | https://docs.docker.com/ai/sandboxes/install/ | Docker Sandboxes install | Docker | |
| S30 | docs | https://github.com/containers/libkrun | libkrun | Containers project | |

**Coverage note (K=3 rule):** libkrun/krun (a possible rootless-Podman-plus-KVM hybrid, not scored) and
Docker Sandboxes surfaced as new candidates, so the search is not yet dry.
