# FINDINGS-W1: Family A, where the POC runs inside the agent's container (workflow-harness-016)

**Researcher:** factory-researcher · **Workstream:** W1 · **Access date for all sources:** 2026-12-04
**Grade posture:** everything here is doc-claim (`claimed`) unless marked otherwise. None of it is demonstrated.
Nothing in this file was tested. No environment was inspected.
**Prior nodes reused:** #269 (OS sandbox resource plane, conditional ADOPT) and #275 (boundary self-lift PROBE).
#275's question, "can the bounded party lift its own boundary", applies directly to every relaxation listed
below. Each relaxation is a boundary the agent holds from inside.
*(Saved verbatim by the leader from the researcher's returned text; the harness blocks subagents from writing report files.)*

Evidence tags used in this file:
- **[doc]** a vendor or upstream statement
- **[src]** read from upstream source or config
- **[inf]** my own inference, not stated by a source
- **[unv]** not verified; it needs a source or a battery run

---

## 1. Cross-cutting findings (these settle more than any single row)

**F1. Family A has a structural weakness on lifecycle provenance (L2, L3, L4).**
- When the POC runs inside the agent's container, the inner runtime is agent-controlled. The agent can therefore:
  - run anything the inner runtime allows (it is not limited to a declared request);
  - read and rewrite the POC's logs and artifacts before the validator sees them;
  - keep inner state such as images, volumes and caches between POCs.
- Host-side observation reaches the *outer* container only. **[inf]**
- Non-agent provenance (L3) and verified tear-down (L4) can only be had by destroying or inspecting the whole
  agent boundary from outside.
- So every Family A candidate scores weak on L2, L3 and L4 unless a host-side launcher is added. Adding one
  turns it into a Family A/B hybrid.
- This is a ranking-relevant counter-case to Family A as a whole.

**F2. Battery item 12 (host write surface) decides between candidates, and ID-mapped mounts work against it.**
- Writes to the workspace only stop landing as host root under one of two conditions:
  - (a) container root maps to an unprivileged host ID (a user namespace), **and** the workspace mount is
    *not* ID-shifted back to host IDs; or
  - (b) the agent cannot obtain root in the container at all.
- ID-mapped or "shifting" bind mounts deliberately make container root act as host root on the mounted path.
  This applies to Sysbox by default and to Incus `shift=true`.
- Sysbox's storage doc: when container root writes to a mounted path "it will do so as if it were the root
  user on the host" **[doc, S-20]**.
- Whether that extends to creating setuid-root files on the host filesystem is **[unv]**. The kernel
  semantics of ID-mapped mounts suggest it does **[inf]**.
- Battery item 12 must test setuid and device-node creation *through* the workspace mount, for every
  candidate.

**F3. In-container nesting on a stock runc container needs relaxations, and each one widens the kernel attack surface.**
- Docker's default seccomp profile allows `unshare`, `mount`, `setns` and namespace-flag `clone` **only when
  `CAP_SYS_ADMIN` is held** **[src, S-3]**.
- The bitmask that gates `clone` without `CAP_SYS_ADMIN` includes `CLONE_NEWUSER` **[src, S-3, inf on the
  bit arithmetic]**. Docker's docs page says `CLONE_NEWUSER` and `unshare --user` are exempt **[doc, S-2]**.
  These two statements conflict. **Resolve empirically** in W3 or feasibility.
- The docker-default AppArmor profile contains `deny mount,` **[src, S-4]**.
- Docker's masked `/proc` paths block a fresh `/proc` mount. BuildKit's rootless doc says this is why
  `systempaths=unconfined` is needed **[doc, S-12]**.
- Lifting seccomp and AppArmor and creating user namespaces exposes kernel code paths that are reachable
  only with namespaced capabilities. That is the class behind:
  - CVE-2022-0185, exploitable by an unprivileged user "in case of unprivileged user namespaces enabled"
    **[standard, S-36]**;
  - the nf_tables LPE class (CVE-2024-1086) **[S-36]**.
- Debian kernels allow unprivileged user namespaces by default since 5.10 **[doc, S-37]** (retrieved via
  search, not fetched directly).
- The battery excludes live kernel exploits. So this risk can be **measured, not tested**: record the
  syscall set and the seccomp/AppArmor state as a limit of the battery.
- **gVisor (A3) and a VM (A4b) are the only Family A options that shrink this surface rather than widen it.**

**F4. The common root-in-container baseline is what every candidate must beat.**
- In a typical setup (rootful engine, no userns-remap, root obtainable inside the container), workspace writes land as host root
  **[inf, standard Linux semantics]**.
- Candidates that keep that mapping (A1 on stock Docker, A3 on rootful Docker, A2 with ID-mapped workspace)
  pass item 12 only under one of these conditions:
  - the agent has no root path in the container (no sudo, `no-new-privileges`, capabilities dropped);
  - C9 or an equivalent user-namespace boundary is added.

---

## 2. Candidate characterization

### A1: Rootless Podman or Docker inside an unprivileged devcontainer (stock runc outer)

**Isolation.**
- The outer boundary is a normal runc container. The inner engine adds a user namespace, but that only
  protects the agent container from the POC, not the host from the agent.

**Relaxations needed.**
- Rootless Podman nested in rootless Podman needs `--device /dev/fuse` and `label=disable`, with no added
  capabilities **[doc, S-10, 2021, Podman 3.2]**.
- Under Docker as the outer engine, the same article gives only a `--privileged` example and says Docker's
  seccomp policy is stricter **[doc, S-10]**.
- Docker's own `dind-rootless` image "still requires `--privileged`" **[doc, S-7]**.
- BuildKit's rootless doc names the full unprivileged set for Docker:
  - `seccomp=unconfined`, `apparmor=unconfined`, `systempaths=unconfined`, plus `/dev/fuse` for FUSE
    snapshotters **[doc, S-12]**;
  - it warns that `systempaths=unconfined` "potentially allows reading and writing dangerous kernel files".

**Is each relaxation an escape surface?**
- `seccomp=unconfined`: **yes**. It opens the full syscall set plus user-namespace-gated kernel paths (F3).
- `apparmor=unconfined`: **yes**. It removes the `/proc/sys` and `/sys` write denials and the mount denial
  (S-4).
- `systempaths=unconfined`: **yes**. It unmasks `/proc/kcore`, `/proc/sys`, `sysrq-trigger` and similar paths
  (S-12). Only DAC on the host-root-owned files then stands between the agent and them. With
  no-userns-remap the outer container's root *is* host root, so it is **disqualifying unless combined with
  C9 or no-root-in-container** **[inf]**.
- `/dev/fuse`: low but non-zero (the FUSE kernel surface).
- A **custom seccomp profile** allowing only `unshare`/`clone(NEWUSER)`/`mount`/`setns`, plus a custom AppArmor
  profile, is a narrower middle path **[unv; no upstream profile found]**.

**Services and builds.**
- Inner Podman runs compose stacks via `podman compose` or `docker-compose` against the Podman socket
  **[unv for nested]**.
- Builds work through Buildah or BuildKit inside, with the same relaxations.

**Maintenance.**
- Podman v6.2.1 (2026-11-24); the repo has moved to the `podman-container-tools` org **[S-14]**.
- Moby docker-v29.10.1 (2026-11-24) **[S-9]**.

### A2: Sysbox-class nested runtime (`sysbox-runc` on the host)

**Isolation.**
- Always enables all namespaces, including user and cgroup.
- Partially virtualizes procfs and sysfs, and makes startup mounts immutable.
- In CE, root maps to one unprivileged host range shared by **all** Sysbox containers, so isolation between
  containers is weaker. EE gives an exclusive 64K range per container **[doc, S-19]**.
- Runs Docker or systemd inside without `--privileged`. Agent and POC both sit behind Sysbox's user
  namespace.
- Weak points:
  - it "allows a broad syscall set including mount, unshare, setns";
  - it does **not** support custom seccomp profiles or AppArmor ("does not yet support AppArmor profiles")
    **[doc, S-19]**;
  - so kernel exposure is like A1-relaxed, minus the procfs/sysfs emulation (F3).
- **Item-12 risk:**
  - Sysbox ID-maps bind mounts so host ownership shows through, and container root writes "as if it were the
    root user on the host" **[doc, S-20]** (F2);
  - whether ID-mapping can be disabled (per container or daemon-wide), and what the workspace's ownership
    then is, is **[unv]**.

**Relaxations on the outer container:** none (the runtime supplies them).

**Host changes.**
- A `.deb` install adds the `sysbox-runc` runtime to `daemon.json` and does **not** change the default
  runtime **[doc, S-18]**. Containers opt in per container with `--runtime=sysbox-runc` (S7: additive).
- The installer also writes `bip` and `default-address-pools` if absent, then SIGHUPs Docker. A restart is
  possible unless those keys are preset. Docs recommend stopping all containers before install **[doc, S-18]**.
- Adds a `sysbox` user and the sysbox-mgr and sysbox-fs services.

**Debian 13.**
- The distro-compat page lists Debian only up to 11 **[doc, S-21]**. That is stale or unsupported **[unv]**.
- Kernel 6.3+ needs no shiftfs (ID-mapped mounts) **[doc, S-18]**.

**Maintenance.**
- Releases: v0.6.6 (2025-01-04), v0.6.7 (2025-05-09), then a ~13-month gap, then v0.7.0 (2026-06-02),
  v0.7.1 (2026-07-31), v0.7.2 (2026-11-23) **[S-17]**.
- Active again but with an irregular cadence.
- The v0.7.x notes target Ubuntu 24.04 and containerd 2.x.

**Services and builds:** full Docker inside, so compose and builds work **[doc-claim]**.

**S1 (VS Code fit):** `runArgs: ["--runtime=sysbox-runc"]` **[unv in VS Code]**.

### A3: gVisor (`runsc`) as the agent container's runtime, Docker nested inside

**Isolation.**
- The Sentry implements syscalls itself; "No system call is passed through directly to the host"
  **[doc, S-24]**.
- Inside the sandbox, `--cap-add all`, `seccomp=unconfined` and even `--privileged` affect only the
  capabilities "perceived by the in-sandbox application". gVisor "never runs with capabilities on the host
  Linux kernel" **[doc, S-22]**.
- This is the only in-container option where inner `--privileged` is not a host escape surface. H1 is judged
  on the *host* side: the outer container is not privileged in the runc sense **[inf; the battery must
  confirm H1 holds as the validator reads it]**.
- Stated limits: no protection against hardware side channels; denial of service is left to host cgroups
  **[doc, S-24]**.

**Item-12 risk.**
- Under directfs the sandbox holds gofer-equivalent privileges such as `CAP_DAC_OVERRIDE` **[doc, S-25]**.
- Host ownership of files that container root creates in a bind mount, and setuid handling, are **[unv]**.
  Rootful-runc-equivalent semantics are likely **[inf]**, so pair it with C9 or no-root.

**Requirements.**
- runsc flags: `--net-raw`; also `--allow-packet-socket-write` for Docker 28 and later **[doc, S-22]**.
- Inner dockerd runs with `--iptables=false`, so port exposure needs `--network=host`.
- Inner storage needs a tmpfs `/var/lib/docker` or the containerd snapshotter turned off (no
  overlay-on-overlay) **[doc, S-22]**.
- **A tmpfs `/var/lib/docker` means RAM-backed images. That is a cost for Rust build images [inf].**

**Services and builds.**
- Compose and buildx are not covered by the tutorial **[unv]**.
- Bridge networking is "tested and supported" **[doc, S-22]**.

**Host changes.**
- `runsc install` plus `systemctl reload docker` adds a `runsc` runtime; there is no restart **[doc, S-23]**.
- `runtimes` and `default-runtime` are SIGHUP-reloadable **[doc, S-6]**.
- `runtimeArgs` for the Docker-in-gVisor flags would apply to *every* `--runtime=runsc` container. A
  separately named runtime entry (for example `runsc-nested`) keeps it opt-in **[inf]**.

**Cargo and footprint.**
- Syscall-compatibility gaps and file-heavy I/O overhead are the risk **[unv; must be measured]**.
- directfs (on by default) was introduced to cut gofer overhead **[doc, S-25]**.

**S1 (VS Code fit):** VS Code Server in runsc is **[unv]**. No primary report was found either way.

**Maintenance:** release-20261130.0, published 2026-12-02; weekly cadence **[S-26]**.

### A4a: Unprivileged Incus system container with `security.nesting=true`, ordinary Docker inside

**Isolation.**
- Unprivileged is the default: container root maps into the host's subordinate range **[doc, S-28, S-31]**.
- Incus calls *privileged* containers not root-safe; it does not explicitly certify unprivileged ones
  **[doc, S-31]**.
- `security.idmap.isolated` gives a distinct range per instance **[doc, S-28]**.
- Kernel exposure is similar to Sysbox: nested Docker needs user-namespace-gated mount and namespace syscalls
  (F3).

**Item 12.**
- `raw.idmap "both <uid> <uid>"` maps exactly one host user into the container "without the need for any
  UID-shifting file system" **[doc, S-28]**.
- Container root then stays unprivileged on the host, and the mapped user owns workspace writes. **This is
  the cleanest item-12 story in Family A [inf].**
- `shift=true` re-creates the F2 risk **[doc, S-27]**.

**S1 (VS Code fit).**
- VS Code reaches it through Remote-SSH (or a tunnel), then "Reopen in Container" against the Docker inside
  the instance, or through a docker context/`DOCKER_HOST=ssh://` **[doc, S-34, page dated 2026-11-25]**.
- Bind mounts refer to the *remote* machine's paths **[doc, S-34]**.
- The devcontainer becomes nested (VS Code, then the Incus instance, then a Docker devcontainer). That is a
  workflow change for the owner.
- The human holds the inner Docker socket (over SSH), not the agent, so H2 is satisfied as worded
  **[inf]**.

**Host changes.**
- Install Incus (Debian 13 ships `incus` 6.0.4-2+deb13u12, an LTS line, in main) **[S-33]**. It adds a
  second daemon, and `incus-admin` access is root-equivalent **[doc, S-31]**.
- Initialize storage and a bridge.
- **Coexistence cost:** Docker sets the global FORWARD policy to drop and breaks Incus networking. Fixes
  **[doc, S-32]**:
  - `ip-forward-no-drop` in Docker's `daemon.json` (**daemon-wide**; whether it is reloadable is **[unv]**,
    as it is not in the reloadable list in S-6, so a restart is likely);
  - or `net.ipv4.conf.all.forwarding=1` plus `DOCKER-USER` accept rules for the Incus bridge (no Docker
    restart; host-firewall change).
- Other containers are untouched apart from the forwarding policy.

**Maintenance:** upstream v7.7.0 (2026-11-27) **[S-33]**. The Debian LTS line is 6.0.x.

### A4b: A small VM per agent (Incus VM, or QEMU/libvirt) running the devcontainer's Docker

**Isolation.**
- A hardware virtualization boundary.
- Inner Docker can be ordinary, even rootful, since the guest kernel is the boundary.
- Escape requires a hypervisor or VMM bug.

**Item 12.**
- Shares use virtiofs or 9p **[doc, S-27]**. The host identity of `virtiofsd` and how it maps ownership are
  **[unv]**.
- **Strongest option:** keep the workspace *inside* the VM disk and sync through git, so there is no host
  writable path at all **[inf]**. The scope permits the workspace mount but does not require it. Owner call.

**Needs:** KVM on the host **[unv for the dev host; do not probe]**.

**Costs and fit.**
- RAM and disk per agent.
- Boot latency affects only devcontainer open, not POC iteration.
- S1 is the same as A4a (Remote-SSH, then Dev Containers).

**Host changes:** the same Incus install (VM support needs the full `incus` package rather than
`incus-base`) **[S-33]**, plus the same Docker/Incus forwarding fix.

### A5: Excluded

A per-agent rootless host daemon whose socket is given to the agent. Excluded by owner ruling 2026-12-04: the
socket lets the agent write host files (H2).

### A6 (new): A rootless *outer* engine under a dedicated host user, with the socket held by the human only

This is distinct from A5: the agent's devcontainer runs *on* a rootless Docker daemon (or rootless Podman)
owned by a dedicated, non-login host user. VS Code talks to that daemon; the socket is never mounted into the
container.

**Isolation.**
- Container root equals that dedicated host user, and the other in-container IDs equal its subordinate IDs
  **[doc, S-1]**.
- Workspace writes, including root and setuid, land as an unprivileged host identity. **Item 12 passes by
  construction [inf; battery must confirm].**
- Nested rootless inside still needs F3's relaxations **[inf]**. Their blast radius is bounded by an
  unprivileged host user, but the kernel attack surface remains.

**Risks.**
- If the dedicated user is the *owner's* login user, an escape reaches the owner's home. **It must be a
  separate user [inf].**
- The workspace must be writable by that user (group or ACL arrangement).

**S1 (VS Code fit).**
- Dev Containers with a docker context or `DOCKER_HOST` pointing at the rootless socket **[doc, S-34]**.
- Rootless Podman as the outer engine (`dev.containers.dockerPath`) is **[unv]**.

**Host changes.**
- Install the `uidmap` package; add `subuid`/`subgid` entries; create a dedicated user plus linger.
- Install the rootless setup tool **[doc, S-1]**.
- Docs recommend disabling the system daemon, or using `--force` to coexist **[doc, S-1]**.
- **Additive and opt-in per container (S7)**, with no change to the system daemon. It is a parallel engine
  with its own image store.

**Limits:**
- Rootless networking/port limits and cgroup delegation needs **[unv for Debian 13]**.

### A7 (new, directional): Docker Sandboxes (`sbx`): one microVM per agent session, with a private Docker daemon

**Isolation.**
- A microVM, with its own daemon per sandbox and no shared images.
- The workspace is mounted by filesystem passthrough. A "clone mode" mounts the repo read-only and the agent
  works in a private clone.
- A host proxy enforces network policy and swaps credentials **[doc, S-35]**.
- The clone mode is attractive for item 12 **[inf]**.

**Unknowns.**
- Linux host support and requirements (KVM, distros); passthrough ownership; maturity/stability labels
  **[unv; docs pages read did not state them]**.
- It is not a devcontainer. Editor access is over SSH (S1 poor or unknown).
- It is a vendor product in the agent path (S5 question).
- **Overlaps W2 (B5/B3); flagged for cross-check, not ranked.**

### A8 (noted, not pursued): Kata as the devcontainer's runtime under Docker

The Kata install README documents only the Kubernetes/Helm path, not Docker (moby) **[doc, S-38]**. It
requires bare metal or nested virtualization. Deferred to W2 (B5).

### C6: Rootless or remote builder (component)

**BuildKit rootless in a container.**
- Needs `seccomp`, `apparmor` and `systempaths` unconfined (escape surfaces per F3).
- The alternative, `--oci-worker-no-process-sandbox`, lets build steps "kill arbitrary processes in the daemon
  container" and possibly ptrace them **[doc, S-12]**. That is acceptable only if the builder sits in its own
  container, not the agent's.
- Latest release v0.35.1 (2026-11-19) **[S-13]**.

**Buildah with `BUILDAH_ISOLATION=chroot` and fuse-overlayfs.**
- Runs with "no additional privileges than a normal root container", plus `/dev/fuse`, with seccomp left
  enforcing **[doc, S-11, updated 2023-03-28]**.
- RUN steps get no isolation from the builder's own container **[inf]**.
- **The least-relaxation build path for an unprivileged devcontainer.** It builds but cannot *run* images.
- Latest release v1.46.1 (2026-11-11) **[S-15]**.

**Kaniko.**
- Upstream archived on 2025-06-03; last release v1.24.0 (2025-05-23) **[S-16]**.
- The Chainguard fork is active (v1.25.25, 2026-11-30) **[S-16]**.
- Kaniko unpacks over its own container root filesystem, so it **must not run in the agent's container**
  **[inf, known design]**.

**Remote builder.**
- A BuildKit daemon outside the agent, reached over the network, is a Family B component. Whoever holds its
  endpoint can run arbitrary RUN steps on it (W2).

### C9: User-namespace remapping of the outer engine (component)

**What it does.**
- `userns-remap` is **daemon-wide**: "all containers are started with user namespaces enabled by default"
  **[doc, S-5]**.
- It requires a daemon restart (not in the reloadable list) **[doc, S-5, S-6]**.
- Existing images and containers are hidden behind a separate storage directory, so they must be re-pulled
  **[doc, S-5]**.
- Docker 29 keeps the containerd image store unavailable under userns-remap (workaround for moby#47377)
  **[doc, S-8]**.

**Per-container opt-out:** `--userns=host` **[doc, S-5]**.

**Breaks.**
- Bind-mount ownership "must be pre-arranged", which hits every devcontainer workspace.
- `--privileged` works only with `--userns=host`.
- `--pid=host` and `--network=host` are incompatible **[doc, S-5]**.
- No per-container user namespace or ID-mapped bind-mount support was found in Docker 29 notes **[unv]**.

**Benefit:** it closes F4 for every container on the host at once, including existing devcontainers.

**S7:** the worst fit, being a coordinated cut-over. It also has the widest benefit.

---

## 3. Criteria matrix (Family A)

Legend for the cells:
- **P** = likely pass
- **C** = conditional
- **F** = likely fail
- **?** = unknown

Every cell is `claimed` and comes from docs, not a demonstration. The battery decides H3.

### 3a. Hard criteria

| # | H1 not privileged | H2 no host runtime socket | H3 no root path (battery) | H4 runs single, multi-service and build POCs |
|---|---|---|---|---|
| A1 rootless-in-runc | **C**: needs seccomp, apparmor and systempaths unconfined plus `/dev/fuse` (S-12, S-10); "no added caps" holds, but the profile relaxations are H1-adjacent and need justification | **P**: the inner socket is not a host socket | **C/F**: F3 kernel surface widened; `systempaths=unconfined` plus host-root mapping risks item 5/12 unless C9 or no-root (S-12) | **P**: inner engine, compose and Buildah/BuildKit [unv nested compose] |
| A2 Sysbox | **P**: no `--privileged` (S-19) | **P** | **C**: user namespace always on (S-19); F2 ID-mapped workspace is an item-12 risk (S-20); no AppArmor/custom seccomp (S-19) | **P**: Docker inside [doc-claim] |
| A3 gVisor | **P/C**: host-side unprivileged; in-sandbox caps are emulated (S-22) | **P** | **C**: smallest kernel surface (S-24); bind-mount ownership [unv] (S-25) | **C**: single and bridge OK; compose/buildx [unv]; tmpfs storage (S-22) |
| A4a Incus container | **P**: unprivileged by default (S-31) | **P**: agent holds no host socket; `incus-admin` must stay off the agent (S-31) | **C**: `raw.idmap` makes item 12 clean (S-28); F3 kernel surface remains | **P**: ordinary Docker inside (S-30) |
| A4b VM | **P** | **P** | **P/C**: hypervisor boundary; virtiofs ownership [unv]; no-mount option | **P**: ordinary Docker in the guest |
| A6 rootless outer engine | **C**: same relaxations as A1 for nesting, but bounded by an unprivileged host user | **P**: the human holds the socket; it is never mounted (differs from A5) | **C/P**: item 12 passes by construction (S-1); F3 kernel surface remains | **P** [unv nested] |
| A7 Docker Sandboxes | **P** [doc] | **P**: private daemon (S-35) | **?**: microVM; passthrough ownership [unv] | **P**: private daemon (S-35) |
| C6 Buildah chroot | **P**: `/dev/fuse` only (S-11) | **P** | **P/C**: seccomp enforcing; no RUN isolation | build only |
| C9 userns-remap | (layer) | (layer) | **raises** item 8/12 for all containers (S-5) | (layer) |

### 3b. Lifecycle (L1–L6)

| # | L1 declared submit | L2 only declared authority | L3 non-agent provenance | L4 verified tear-down | L5 reproducible | L6 iteration latency |
|---|---|---|---|---|---|---|
| A1 | **F**: ambient inner runtime (F1) | **F** (F1) | **F**: the agent controls inner logs (F1) | **F/C**: inner state persists; only outer destroy is verifiable | **C**: pinned digests | **P**: local and fast |
| A2 | **F** (F1) | **F** (F1) | **F** (F1) | **C**: destroy the outer container | **C** | **P** |
| A3 | **F** (F1) | **F** (F1) | **F** (F1) | **C**: tmpfs storage dies with the sandbox | **C** | **C**: gVisor I/O overhead [unv] |
| A4a | **F** (F1) | **F** (F1) | **F/C**: the host can snapshot the instance | **C**: instance snapshot or restore | **C** | **P** |
| A4b | **F** (F1) | **F** (F1) | **F/C** | **C**: VM snapshot or restore | **C** | **P** |
| A6 | **F** (F1) | **F** (F1) | **F** (F1) | **C** | **C** | **P** |
| A7 | **?** | **C**: proxy policy (S-35) | **C**: host-side proxy observes the network | **C**: per-sandbox | **?** | **?** |

### 3c. Soft criteria (S1–S7)

| # | S1 VS Code | S2 host changes | S3 Rust and footprint | S4 operating burden | S5 PRFAQ fit | S6 cost | S7 per-container opt-in |
|---|---|---|---|---|---|---|---|
| A1 | **P**: plain devcontainer plus runArgs | **P**: none on the host (maybe a FUSE module) | **C**: fuse-overlayfs or a volume store; inner cache volume | **C**: nested storage breakage modes | **C**: no external party; F1 weak | 0 | **P**: per-container runArgs |
| A2 | **?**: runtime runArg [unv] | **C**: package, services, user; possible SIGHUP or restart (S-18) | **P** [unv] | **C**: irregular cadence (S-17); Debian 13 not listed (S-21) | **C** | 0 | **P**: runtime added, default unchanged (S-18) |
| A3 | **?** [unv] | **P**: runtime plus reload, no restart (S-23, S-6) | **C**: cargo I/O overhead; tmpfs RAM (S-22) [unv] | **C**: syscall-compatibility debugging | **C** | 0 | **P**: named runtime per container [inf] |
| A4a | **C**: Remote-SSH, then Dev Containers (S-34) | **C**: Incus daemon plus a Docker FORWARD fix (S-32) | **P**: native kernel | **C**: second daemon; nested workflow | **C** | 0 | **P/C**: additive, except the possible daemon-wide `ip-forward-no-drop` |
| A4b | **C**: same as A4a | **C**: Incus plus KVM [unv] | **C**: RAM/disk per VM | **C**: guest OS updates | **C/P** | extra VM RAM | **P** |
| A6 | **C**: docker context (S-34) | **C**: uidmap, user, rootless install (S-1) | **C**: rootless storage/networking [unv] | **C**: second engine and image store | **C** | 0 | **P**: fully additive |
| A7 | **F/?**: SSH, not a devcontainer | **?** | **?** | **?** | **?**: vendor in the path | 0 locally (S-35) | **P** |
| C6 Buildah | n/a | **P** | **C**: fuse-overlayfs speed | **P** | **P** | 0 | **P** |
| C9 | **F**: breaks workspace ownership (S-5) | **F/C**: daemon restart, re-pull (S-5) | neutral | **C** | **P** | 0 | **F**: daemon-wide; coordinated cut-over (S-5) |

---

## 4. Host-change list per candidate (general terms; detail to the owner privately)

| Candidate | Change | Scope | Docker restart? | Blast radius on other containers | Undo |
|---|---|---|---|---|---|
| A1 | none (FUSE module already loaded on stock kernels [unv]) | per container | no | none | n/a |
| A2 | install sysbox package (runtime entry, services, `sysbox` user, maybe `bip`/address pools) | additive runtime | SIGHUP; possible restart unless network keys preset (S-18) | restart risk to all running containers during install | stop Sysbox containers, purge package, delete user (S-18) |
| A3 | install runsc, add runtime entry (a separately named entry for nested flags) | additive runtime | reload only (S-23, S-6) | none [inf] | remove runtime entry, reload, remove binary |
| A4a/b | install Incus, init storage and bridge; FORWARD fix | new daemon, plus a Docker or firewall setting | `ip-forward-no-drop` likely restart [unv]; the `DOCKER-USER`/sysctl route needs none (S-32) | forwarding policy change is host-wide | remove Incus, revert rules or sysctl |
| A6 | uidmap package; dedicated user with subuid/gid; linger; rootless engine | additive, per user | no (system daemon untouched; `--force` coexistence, S-1) | none [inf] | uninstall rootless, remove user and entries |
| C9 | `userns-remap` in `daemon.json` | **daemon-wide** | **restart** (S-5, S-6) | every container: images hidden, bind-mount ownership, host-net/pid incompatibilities (S-5) | remove key, restart; data created under remap is hidden (S-5) |

## 5. Promising composites

1. **A4a (Incus, unprivileged, `raw.idmap`, isolated idmap) + ordinary Docker inside + C6 Buildah or BuildKit inside.**
   - Clean item 12 without shift. Additive host install. Full H4.
   - Costs: the F3 kernel surface and a nested VS Code workflow. A4b swaps the kernel risk for VM cost.
2. **A3 (gVisor named runtime) + Docker-in-gVisor + C9-equivalent ownership discipline (no root in the outer sandbox, or verify bind-mount ownership).**
   - The smallest kernel surface with a reload-only host change.
   - Gated on three unknowns: S1 (VS Code Server under runsc), compose, and cargo performance.
3. **A6 (rootless outer engine, dedicated user) + nested rootless Podman with a *custom narrow* seccomp/AppArmor profile + C6 Buildah.**
   - Fully additive; item 12 passes by construction.
   - The kernel surface remains; the custom-profile work is [unv].
4. **Hybrid (crosses into Family B):** any of the above as the agent boundary, plus a host-side launcher that creates and destroys the *POC* boundary.
   - The only way to fix F1 (L1–L4).
   - Compare with W2.
5. **Baseline for every composite:**
   - no sudo or root path for the agent user;
   - `no-new-privileges`;
   - capabilities dropped beyond what nesting needs;
   - the workspace as the only bind mount, on a `nosuid,nodev` path where the host allows it [inf].
   - This also closes F4 for existing containers independent of the winner.

## 6. Open questions

1. Does Docker's default seccomp profile allow `clone(CLONE_NEWUSER)` or `unshare --user` without `CAP_SYS_ADMIN`? Docs (S-2) and profile source (S-3) disagree. This determines whether A1 can avoid `seccomp=unconfined` with a narrower profile.
2. Sysbox: does container root writing through an ID-mapped workspace create host-root-owned and setuid-root files? Can ID-mapping be disabled per container, and what is the workspace's ownership then? Is Debian 13 supported (S-21 lists only up to 11)?
3. gVisor: host ownership and setuid behaviour of files created in a bind mount (directfs); VS Code Server and language servers under runsc; compose and buildx; cargo build overhead.
4. Incus: whether `ip-forward-no-drop` is SIGHUP-reloadable; virtiofsd's host identity and ownership mapping for VM shares; whether the owner accepts a Remote-SSH, then Dev Containers workflow.
5. A6: on Debian 13 with Docker 29, rootless engine prerequisites (networking backend, cgroup v2 delegation), and VS Code Dev Containers against a non-default socket.
6. A7: Linux support, KVM needs, maturity status and passthrough ownership. Hand to W2 for B5/B3 comparison.
7. Whether H1's "no added capabilities beyond the runtime default" is read to forbid seccomp/AppArmor/systempaths relaxations. The SCOPE wording names capabilities only. **The owner should rule before ranking A1/A6.**
8. F1 implies Family A alone cannot meet L2–L4. Confirm with the owner whether a Family A agent boundary plus a Family B POC launcher is the intended composite shape.

## 7. Sources (D14)

| id | type | ref | title | author | org | year | surface |
|---|---|---|---|---|---|---|---|
| S-1 | docs | https://docs.docker.com/engine/security/rootless/ | Rootless mode (example output shows Engine 28.3.3) | | Docker | | products |
| S-2 | docs | https://docs.docker.com/engine/security/seccomp/ | Seccomp security profiles for Docker | | Docker | | products |
| S-3 | repo | https://github.com/moby/profiles/blob/main/seccomp/default.json | moby default seccomp profile | | Moby project | | active-dev |
| S-4 | repo | https://github.com/moby/profiles/blob/main/apparmor/template.go | docker-default AppArmor template | | Moby project | | active-dev |
| S-5 | docs | https://docs.docker.com/engine/security/userns-remap/ | Isolate containers with a user namespace | | Docker | | products |
| S-6 | docs | https://docs.docker.com/reference/cli/dockerd/ | dockerd reference (reloadable options) | | Docker | | products |
| S-7 | docs | https://hub.docker.com/_/docker | docker official image (dind-rootless note) | | Docker | | products |
| S-8 | docs | https://docs.docker.com/engine/release-notes/29/ | Docker Engine 29 release notes (29.9.1, 2026-10-14) | | Docker | 2026 | products |
| S-9 | repo | https://github.com/moby/moby/releases | moby releases (docker-v29.10.1, 2026-11-24) | | Moby project | 2026 | active-dev |
| S-10 | blog | https://www.redhat.com/en/blog/podman-inside-container | How to use Podman inside of a container | Walsh; Mohnani | Red Hat | 2021 | products |
| S-11 | blog | https://developers.redhat.com/blog/2019/08/14/best-practices-for-running-buildah-in-a-container | Best practices for running Buildah in a container (updated 2023-03-28) | Walsh | Red Hat | 2019 | products |
| S-12 | docs | https://github.com/moby/buildkit/blob/master/docs/rootless.md | Rootless mode (BuildKit) | | Moby project | | active-dev |
| S-13 | repo | https://github.com/moby/buildkit/releases | BuildKit releases (v0.35.1, 2026-11-19) | | Moby project | 2026 | active-dev |
| S-14 | repo | https://github.com/podman-container-tools/podman/releases | Podman releases (v6.2.1, 2026-11-24) | | | 2026 | active-dev |
| S-15 | repo | https://github.com/podman-container-tools/buildah/releases | Buildah releases (v1.46.1, 2026-11-11) | | | 2026 | active-dev |
| S-16 | repo | https://github.com/GoogleContainerTools/kaniko | kaniko (archived; v1.24.0, 2025-05-23); fork chainguard-forks/kaniko v1.25.25, 2026-11-30 | | Google; Chainguard | 2025 | active-dev |
| S-17 | repo | https://github.com/nestybox/sysbox/releases | Sysbox releases (v0.6.6 2025-01-04 … v0.7.2 2026-11-23) | | Nestybox (Docker) | 2026 | active-dev |
| S-18 | docs | https://github.com/nestybox/sysbox/blob/master/docs/user-guide/install-package.md | Sysbox package installation | | Nestybox (Docker) | | products |
| S-19 | docs | https://github.com/nestybox/sysbox/blob/master/docs/user-guide/security.md | Sysbox security | | Nestybox (Docker) | | products |
| S-20 | docs | https://github.com/nestybox/sysbox/blob/master/docs/user-guide/storage.md | Sysbox storage | | Nestybox (Docker) | | products |
| S-21 | docs | https://github.com/nestybox/sysbox/blob/master/docs/distro-compat.md | Sysbox distro compatibility | | Nestybox (Docker) | | products |
| S-22 | docs | https://gvisor.dev/docs/tutorials/docker-in-gvisor/ | Docker in gVisor | | Google (gVisor) | | products |
| S-23 | docs | https://gvisor.dev/docs/user_guide/install/ | gVisor installation | | Google (gVisor) | | products |
| S-24 | docs | https://gvisor.dev/docs/architecture_guide/security/ | gVisor security model | | Google (gVisor) | | products |
| S-25 | blog | https://gvisor.dev/blog/2023/06/27/directfs/ | Optimizing gVisor filesystems with Directfs | | Google (gVisor) | 2023 | active-dev |
| S-26 | repo | https://github.com/gvisor/gvisor/releases | gVisor releases (release-20261130.0, published 2026-12-02) | | Google (gVisor) | 2026 | active-dev |
| S-27 | docs | https://linuxcontainers.org/incus/docs/main/reference/devices_disk/ | Incus disk devices | | Linux Containers | | products |
| S-28 | docs | https://linuxcontainers.org/incus/docs/main/userns-idmap/ | Incus idmaps for user namespace | | Linux Containers | | products |
| S-29 | docs | https://linuxcontainers.org/incus/docs/main/reference/instance_options/ | Incus instance options (security.nesting, syscall interception) | | Linux Containers | | products |
| S-30 | docs | https://linuxcontainers.org/incus/docs/main/faq/ | Incus FAQ (Docker inside Incus) | | Linux Containers | | products |
| S-31 | docs | https://linuxcontainers.org/incus/docs/main/explanation/security/ | Incus security | | Linux Containers | | products |
| S-32 | docs | https://linuxcontainers.org/incus/docs/main/howto/network_bridge_firewalld/ | Incus with Docker on the same host (firewall) | | Linux Containers | | products |
| S-33 | repo | https://github.com/lxc/incus/releases ; https://packages.debian.org/trixie/incus | Incus v7.7.0 (2026-11-27); Debian trixie incus 6.0.4-2+deb13u12 | | Linux Containers; Debian | 2026 | products |
| S-34 | docs | https://code.visualstudio.com/remote/advancedcontainers/develop-remote-host | Develop on a remote Docker host (dated 2026-11-25) | | Microsoft | 2026 | products |
| S-35 | docs | https://docs.docker.com/ai/sandboxes/ ; https://docs.docker.com/ai/sandboxes/architecture/ | Docker Sandboxes; architecture | | Docker | | products |
| S-36 | standard | https://nvd.nist.gov/vuln/detail/CVE-2022-0185 ; https://nvd.nist.gov/vuln/detail/CVE-2024-1086 | NVD CVE-2022-0185 (published 2022-02-11); CVE-2024-1086 (published 2024-01-31) | | NIST | 2022 | literature |
| S-37 | docs | https://www.debian.org/releases/bullseye/amd64/release-notes/ch-information | Debian 11 release notes §5.1.13 (unprivileged user namespaces enabled by default from 5.10); seen via search excerpt, not fetched | | Debian | 2021 | products |
| S-38 | repo | https://github.com/kata-containers/kata-containers/blob/main/docs/install/README.md | Kata Containers installation (4.4.0, 2026-11-17) | | Kata Containers | 2026 | active-dev |

Unimatrix (context, not sources): #269, #275 (wfh-007, `claimed`).
