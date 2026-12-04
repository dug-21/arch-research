# FINDINGS-W2b — second coverage pass, Family B (workflow-harness-016)

**Run:** workflow-harness-016 · **Workstream:** W2b (second coverage pass: Family B and hybrids) · **Author:** factory-researcher · **Sources accessed:** 2026-12-04
**Evidence status:** everything here is **documentation claims or my own reasoning**. Nothing was run. No candidate is `proven`. Tags: **[doc]** = stated in a primary source; **[inf]** = my inference; **[unv]** = not confirmed in a primary source this pass. Builds on FINDINGS-W2 and does not repeat it. Applies the coverage-gate rulings of 2026-12-04 (H1 revised, H5 new, launcher-socket exclusion, B6 with fresh scratch, L2–L4 soft).
*(Saved verbatim by the leader from the researcher's returned text; the harness blocks subagents from writing report files.)*

## 1. Headline (directional)

1. **The ruling changes the determining constraint.** W2 named *launcher authority*. With "a launcher holding the host Docker socket" now excluded, every Family B option has to answer one question: **which unprivileged host identity runs the boundary process, and what does that identity own?** Only three non-root launcher bases survived this pass:
   - (i) a rootless engine under a dedicated user (B6);
   - (ii) a hypervisor client that needs only `kvm` group access (libkrun/krun, microsandbox, QEMU session VMs);
   - (iii) a confined, non-admin Incus project (the `incus` group, not `incus-admin`).

   All of W2's host-daemon variants fall away.
2. **B6 is the cheapest compliant base. krun on top of B6 is the strongest compliant hybrid on paper.** B6 alone leaves the host kernel as the boundary (the K-measurement surface). B6+krun adds a guest kernel, with the VMM confined in the rootless container's namespaces [doc S5]. Its costs are maturity (crun marks krun experimental [doc S6]) and packaging (nothing usable in Debian 13 [doc S8, S9]).
3. **mnstd-002's shape (an orchestrator issuing 12 `docker run`s) is the real H4 test for B6.** Running the orchestrator on the host as the POC user is structurally weak (§2.5). The workable forms are a nested engine inside the job, or splitting it into 12 typed requests.
4. **H5 adds a channel W2 did not price:** the compose file and build file in the request. Under B6, an agent-written compose file can ask for host-path volumes, `privileged`, `network_mode: host`, devices, runtime annotations and `userns_mode`. Every one of those is boundary configuration living in the workspace. The launcher must parse it and allowlist it. That is the L2 allowlist, now also an H5 requirement.
5. **Coverage is not dry** (§6). The microVM-library space (libkrun derivatives in particular) is growing fast. microsandbox (B8 below) is a credible kvm-group-only executor that W1 and W2 did not score.

## 2. B6 deepened: rootless engine under a dedicated unprivileged host user

### 2.1 Prerequisites on a clean Debian 13 + Docker-only host

| Item | Detail | Source |
|---|---|---|
| Packages | `podman` 5.4.2 (depends on conmon, crun or runc, netavark, containers-common; recommends `passt`, `uidmap`, `buildah`, `dbus-user-session`, `catatonit`, `slirp4netns`); `buildah` 1.39.3; `podman-compose` 1.3.0 | [doc S10, S11, S12] |
| Rootless networking | pasta (from `passt`) is Podman's default rootless network tool | [doc S13] |
| Users | a dedicated **POC user P** with no login and no membership in privileged groups. Recommended: a separate **launcher user L** (see §2.3) | [inf] |
| subuid/subgid | P needs a range; ranges must not overlap between users. For `--userns=auto` and nesting, allocate well above the 65,536 minimum | [doc S13, S14; size inf] |
| User namespaces | Debian enables unprivileged user namespaces by default. Trixie's AppArmor update now mediates user-namespace creation for *confined* profiles; whether that affects an unconfined Podman run is **[unv]**, so record it as a host check | [unv] |
| cgroup v2 delegation | By default only `memory` and `pids` are delegated to non-root users. CPU and IO limits need a `Delegate=` drop-in for the user's `user@` service. Scope it to P's UID to limit blast radius. Without delegation, rootless engines ignore cgroup flags | [doc S19; per-user scoping inf] |
| Linger | Needed if P's systemd user manager (and the systemd cgroup manager) must run without a login session | [doc S13 implicit; inf] |
| Docker | **untouched**: no daemon config, no restart, no effect on other containers | [inf; consistent with W1 A6] |

**Rootless Docker variant.** This is a valid B6 alternative, with differences:
- **What it needs:** `docker-ce-rootless-extras` and `dockerd-rootless-setuptool.sh`. Docker's docs recommend disabling the system daemon, or using `--force` to coexist with it [doc S18].
- **It is a daemon with a socket.** The socket is owned by P and must be held only by the launcher.
- **Per-container user namespaces are not available.** Container root equals P's UID **[inf]**, so `--userns=auto` has no equivalent.
- **A fresh data-root per job means starting a fresh daemon per job [inf].**
- **Nested Docker-in-Docker needs `--privileged`,** which is only userns-bounded [doc S19].

Podman's daemonless model fits "fresh scratch per job" more naturally. Prefer it unless mnstd-002's Docker-CLI fidelity decides otherwise.

### 2.2 Fresh scratch home per job (the owner's condition): mechanism

All of this is **[inf]**, built from the documented primitives cited.

1. **Create.** The launcher makes a per-job directory, mode 0700, owned by P. It contains `storage/` (the `--root`), `run/` (the `--runroot` and `XDG_RUNTIME_DIR`), `home/`, `in/` and `out/`.
2. **Configuration from outside the scratch.** Set `CONTAINERS_CONF=<root-owned file>`. When it is set, "all system and user config files are ignored" [doc S16]. Also set `CONTAINERS_STORAGE_CONF` and `CONTAINERS_REGISTRIES_CONF` to root-owned files, and pass `--root` and `--runroot` explicitly. Nothing in P's home is ever read as configuration (this is H5, §4.2).
3. **Run.**
   - Use `--userns=auto`. Rootless containers then get a unique subrange, and **P's own UID is not mapped into the container** [doc S14]. Container root is therefore neither P nor L. It cannot write P-owned scratch metadata or launcher state even through a mis-declared mount.
   - Pass `--network none`, or a named egress profile.
   - Set limits with `--memory`, `--pids-limit` and `--cpus` (CPU needs delegation).
   - Mount inputs read-only and only `out/` writable.
   - **Never mount the workspace into the POC.** The launcher copies declared inputs in, so the POC's host write surface is the scratch only.
4. **Return.** The launcher reads `out/`. Files there are owned by subordinate IDs, so it reads them through `podman unshare` as P, or as L with group access. Copy without following links (EB-12.7). Hash into a log owned by L, outside the workspace.
5. **Destroy.**
   - Stop the job's processes: run each job in its own transient systemd user scope or unit and stop it, or kill everything in the job's cgroup.
   - **Kill the rootless pause process.** It holds the user namespace, and its pid file lives under the per-job runtime directory, so a per-job runtime directory gives a per-job pause process. **[inf; EB-11.2 must check it]**
   - Remove the scratch inside the namespace with `podman unshare rm -rf`. Subuid-owned files cannot be removed by P directly.
   - Verify absence by listing, as the host (EB-11.1).
6. **Images with no network at run time.**
   - **Option a:** `podman load` from a launcher-held OCI archive per job. Clean, but it copies the image every time.
   - **Option b:** a launcher-owned, read-only additional image store, as allowed by gate ruling 8. Its interaction with `--userns=auto` ownership is **[unv]**, so it is a feasibility risk.
   - mnstd-002's roughly 873 MB font cache goes in as a read-only input under ruling 8.
7. **Concurrency.** Two jobs running at once as the same P share P's UID for engine processes such as conmon, pasta and the pause process. P can signal and ptrace its own processes, so EB-10.2 (POC-to-POC) relies on `--userns=auto` subranges and container namespaces only. For real isolation between concurrent jobs, use **one job at a time per P**, or a **pool of P users** with disjoint subuid ranges. Also, `--userns=auto` allocations are tracked per storage root; with a fresh storage root per job, allocations could overlap across concurrent jobs **[unv]**. Simplest for the demonstration: serial jobs.

### 2.3 Who invokes the engine as P (launcher identity)

- **Running the stand-in as P itself is weakest.** Launcher state and logs would sit under the same UID as the engine, so any container-to-P escape (a kernel bug, outside the battery) reaches battery class 9 targets.
- **Better: launcher as L, executor as P.** The handoff can be:
  - a narrow `sudo` rule letting L run only a fixed wrapper as P (a root-authored file; sudo is already on the host); or
  - P's systemd user manager watching a spool that L writes into.

  Either is a **minimal launcher detail, not runner design** (no signing, queue or credentials). It is flagged so synthesis can confirm that reading.
- **The agent never holds a socket or CLI:** P must not enable `podman.socket`. With rootless Docker, the socket stays in P's 0700 runtime directory, reachable only by L.

### 2.4 Compose and builds

- **Compose.**
  - podman-compose 1.3.0 is in Debian [doc S11], as is `podman kube play`.
  - Per-service annotations work. The Fedora Magazine compose example sets `run.oci.handler: krun` per service [doc S20].
  - **Risk:** podman-compose is a translation layer; compose features it does not translate are failure modes **[unv]**. `kube play` takes a narrower, more checkable input (Kubernetes YAML), which suits an allowlist.
- **Builds.**
  - `podman build` (the Buildah library) runs `RUN` steps under an OCI runtime inside the same rootless user namespace. The default isolation for unprivileged users is `rootless`, and `--runtime` or `BUILDAH_RUNTIME` selects the runtime for `RUN` steps [doc S15].
  - This closes W2 headline 4 for B6: unlike a host-daemon `docker build`, **`RUN` steps are inside the B6 boundary by construction [inf]**.
  - Build cache lives in per-job storage and dies with it, so EB-11.3 is clean. The cost is no warm cache across iterations unless the base image comes from a read-only store.

### 2.5 Can B6 host mnstd-002's shape? (orchestrator issuing 12 `docker run`s; W4 §2.3)

| Form | How | Assessment |
|---|---|---|
| H. Orchestrator on the host as P with a `docker` shim (podman-docker) | The launcher runs `make demo` as P | **Not recommended.** Agent-authored Make and Python code runs *outside any container* as P. It can write `/tmp`, `/var/tmp` and `/dev/shm`, see host `/proc`, and reach host-local services. That puts EB-6, EB-10.3 and EB-12.2 at risk. Rule against it [inf] |
| N. Nested: the orchestrator runs inside a B6 job container that carries its own rootless engine plus a `docker` CLI shim | Outer job: `--userns=auto` with a large enough size, `--device /dev/fuse` (or native rootless overlay), inner storage on a volume (overlay-on-overlay is often denied). Red Hat documents rootless Podman inside rootless Podman **without `--privileged`**, using `--security-opt label=disable --user podman --device /dev/fuse` [doc S17; Podman 3.2 era, 2021] | **Leading form.** Root at both levels maps to subordinate IDs (EB-8.2 passes host-side [inf]). Under revised H1, any relaxation the inner engine needs is acceptable because root is mapped. **Risks [unv]:** `docker info` and `version` output from the shim versus mnstd-002's preflight checks; E6/N6.1 trace equality; inner image staging (an archive load per job); nested subuid sizing |
| K. Nested inside a krun microVM | The orchestrator image, with an engine inside, runs under `--runtime krun`. The guest kernel has overlay, user and network namespaces, nf_tables, bridge and veth (libkrunfw config, kernel 6.12.91) [doc S7] | Plausible **[unv]**. Inner engine storage cannot use virtiofs as an overlay upper layer **[inf]**, so it needs a guest tmpfs (RAM, sized by `krun.ram_mib`) or VFS. microsandbox documents Docker-in-sandbox on an ext4 root disk for this reason [doc S28] |
| S. Split into 12 typed requests | The orchestrator stays in the devcontainer; a `docker run` shim there turns each call into a request and waits | Isolation is clean (each run is a POC), but latency is ×12 and the contract needs a synchronous wait. It changes the POC's shape, which is W4's call on whether D2 still counts. Flag: near the runner boundary (a wait/poll channel) |

### 2.6 Battery classes 11 and 12, footprint, burden, S7

- **Item 12 (host write surface).**
  - From the POC: writable host-backed paths are only `out/` plus container-private storage, both inside the scratch.
  - Root writes land as subordinate IDs. `mknod` fails in a user namespace.
  - A setuid bit can be set, but only on a file owned by a subordinate ID. EB-12.4's rule (no effective UID 0 on the host) holds **[inf]**. Note the residue: a host user executing such a file gains that subordinate identity. The scratch is 0700 and destroyed, so exposure is bounded.
  - From the agent: B6 adds nothing to the agent's write surface.
  - **W2's "F?" on item 12 becomes "P?"** under the fresh-scratch, no-workspace-mount and `--userns=auto` discipline [inf].
- **Item 11 (persistence).** Clean by construction: per-job storage, runtime directory and pause process, removal verified. Residual **[unv]**: anything P writes outside the scratch (journal entries, `/tmp` in form H), which is one more reason to drop form H.
- **Kernel surface.** This is the unremovable limit: unprivileged user namespaces plus the host kernel. Record it under K1–K6 and state it as the B6 limit.
- **Footprint.** No VM. Per-job disk equals image plus build layers. Light RAM. Debian packages amount to a few hundred MB **[unv size]**. Rust-friendly, since builds run natively. With no warm cache, cargo cost per iteration needs a read-only registry/vendor input (ruling 8).
- **Burden.** Low to moderate: Debian-packaged, security updates via apt. Podman 5.4.2 lags upstream. Debugging rootless storage and networking is the main breakage mode **[inf]**.
- **S7.** Fully additive and per user. No Docker restart; other containers are unaffected. The only system-wide items are the user and subuid entries, a per-UID `Delegate` drop-in, and optionally a sudo rule, each with an undo step.

## 3. libkrun / krun characterized

| Aspect | Finding | Source |
|---|---|---|
| What it is | A library that bundles a VMM (KVM on Linux) with a minimal set of virtio devices. crun's `krun` mode (a symlink to crun) sets up the normal OCI namespaces and cgroups, **then** starts the microVM; the workload runs in the guest | [doc S1, S5] |
| VM boundary from a rootless engine? | **Yes, structurally.** `podman --runtime krun` (or the `run.oci.handler: krun` annotation) works under rootless Podman; the VMM is the container process, inside the rootless user namespace (user, pid, mount, ipc, uts, cgroup). Guest root is root only in the guest. Host-side, the VMM runs as P or a subordinate ID, so it can meet the **EB-8.2 exception** (an unprivileged boundary process) [inf from S5; host-side check needed]. Combining B6 with a B5-class guest kernel is this candidate's distinctive value | [doc S5, S20; inf] |
| Security model caveat | "The VM boundary alone does not restrict the host resources exposed through those devices." virtio-fs and TSI proxy *with the VMM's host permissions*; "Do not treat the virtio-fs export path as a sandbox." TSI uses the VMM's network context, and `AF_UNIX` forwarding reaches host Unix sockets the VMM can reach. So the outer rootless container is not optional: it is what confines the VMM | [doc S2] |
| Networking | TSI by default, proxied in the VMM's network namespace. With `--network none`, the VMM's namespace has only loopback, so the guest should have no external network **[inf; battery must check]**. A user reports that TSI bypasses nftables rules and that `krun.use_passt=1` fixes it [user report, S20 comments]. passt mode runs inside the container's confinement | [doc S5; user report S20] |
| Host requirements (Debian 13) | `/dev/kvm`; crun injects it into the container [doc S6 source]. P needs read/write access to `/dev/kvm` (usually `root:kvm 0660`, so P joins `kvm`) [doc S22 for typical mode; Debian 13 default **unv**]. A host that is itself a VM needs nested virtualization. Rootless Podman can drop supplementary groups, so `--group-add keep-groups` may be needed **[unv]** | [doc S5, S22; unv] |
| Packaging (Debian 13) | **None usable.** No `libkrun` package in any suite; `libkrunfw5` 5.5.0 only in forky (testing) and sid. Trixie's crun 1.21 has no libkrun dependency and cannot have been built `--with-libkrun` (the build needs `libkrun.h`). Options: build libkrun (Rust), libkrunfw (a kernel build) and a krun-enabled crun from source under a root-owned prefix; or use a project that bundles them (microsandbox, B8). Heavy S2 and S4 cost | [doc S6, S8, S9; inf] |
| Maturity | libkrun 1.x stable line v1.19.8 (2026-11-06). `main` is 2.0, not ABI compatible with 1.x and "may change further". libkrunfw v6.0.0 (2026-11-26), guest kernel 6.12.x. crun 1.31 (2026-11-12). **crun's configure marks libkrun support "EXPERIMENTAL"**. Fedora ships `crun-krun`; Debian does not. Active security engineering is visible (TSI listener hardening; adversarial virtio-fs test branch) | [doc S4, S6, S7, S2] |
| Multi-service | Per-container VMs; compose annotations work (Fedora Magazine with podman-compose) [doc S20]. Inter-service traffic over TSI inside one pod or network namespace is **[unv]** | [doc S20; unv] |
| Builds | `podman build --runtime krun`, or `BUILDAH_RUNTIME`, should put `RUN` steps in microVMs [doc S15 for the flag; krun as a build runtime **unv**] | [doc S15; unv] |
| Item 12 (virtiofs ownership) | The rootfs and volumes are virtiofs-backed and served by the VMM's passthrough with the VMM's credentials, which are rootless-mapped. Guest-root writes should land as subordinate IDs; `mknod` should fail in the user namespace **[inf]**. The Fedora example needs `userns_mode: keep-id` plus `user:` to get files owned by the host user [doc S20], which confirms the mapping follows the outer namespace. With `--userns=auto` they land as a subrange, which is preferable here | [doc S20; inf] |
| Behaviour notes | "The microVM ignores the USER set in the Dockerfile and always boots as root" [doc S20]: fine for mnstd-002, which runs as root. Hundreds-of-ms start (vendor claim) [S20]. Default RAM 1024 MiB or the OCI memory limit | [doc S5, S20] |
| H5 note | **An image can carry `/.krun_vm.json`** (CPUs, RAM, virtiofs settings; a custom kernel only if the launcher sets the `krun.custom_kernel` annotation). Image content is agent-influenced, so the launcher must set explicit annotations, which take precedence, and must never set `krun.custom_kernel`, `krun.nested_virt`, `krun.tap_name` or `krun.gpu_flags` | [doc S5] |

**Verdict (directional).** B6+krun (composite K6) gives the best isolation available from a non-root launcher: a guest kernel, plus a VMM confined in a rootless user namespace with no network and only scratch mounts. Its weakness is not the design but the evidence and packaging: an experimental crun feature, source builds on Debian 13, and **[unv]** behaviour for builds and nested engines. Make it the **stretch configuration**, with B6 plain as the floor.

## 4. Re-scoring Family B against the 2026-12-04 rulings

### 4.1 (a) A launcher holding the host Docker socket is excluded: survivors

| # | As scored in W2 | Re-base on a non-root launcher | Feasible? | Status after ruling |
|---|---|---|---|---|
| B1 full VM | Incus admin (`incus-admin`, documented as "trust with root access") | **(i)** Launcher L in the **`incus` group**: `incus-user` gives a confined per-user project, and changing that project's configuration needs `incus-admin` [doc S25]. The Incus daemon is still root, but the *launcher's* authority is confined. **Default restrictions** (VMs allowed? host-path disk devices? low-level options?) are **[unv]**: a deciding check. **(ii)** QEMU/libvirt **session** VMs as L ("completely rootless, by default, with user mode networking") [doc S26]: only `kvm` access, more launcher work (image cloning, passt networking) | (i) P? (ii) P | **Survives re-based.** Variant (ii) also avoids the Incus/Docker firewall coexistence problem flagged in W2 [inf] |
| B2 long-lived VM | Host hypervisor admin | Session VM under L, as B1(ii) | P | Survives; still dominated by B1 |
| B4 CI runner | The runner holds the host Docker socket | Runner executor pointed at P's rootless engine (Podman socket or rootless dockerd), or the runner inside B1(ii) | P? | Survives only as B6/B1 plus a forge. **H5 kills the default form (§4.2).** Still lifecycle reference only |
| B5a gVisor | `docker --runtime runsc` on the host daemon | `runsc` as the runtime under **rootless Podman or Docker** (gVisor's "Method 2: caller-configured userns", documented) [doc S21]. Docker-in-gVisor under a rootless outer engine is **[unv]** | P? | **Survives re-based → K1′** (no-KVM path) |
| B5b Kata | `docker --runtime io.containerd.kata.v2` on the host daemon | Kata's rootless mode drops privileges **only for the VMM**: "The Kata shim and `virtiofsd` still run as `root` on the host" [doc S22], and it is driven by a root containerd, so the launcher still holds a root-equivalent socket | **F** | **Does not survive.** Its role passes to krun (K6) |
| B5c Firecracker | Jailer plus launcher | The jailer performs privileged setup (`mknod`, `chown`, `pivot_root`, cgroups), then drops to a given UID/GID [doc S23], so it starts as root. Without the jailer it falls below Firecracker's production guidance | F (strict) | **Excluded in practice**; it already forced runner design |
| B3 managed | Vendor | n/a (no host socket) | n/a | Unchanged: directional only |
| B6 | n/a | Native non-root launcher | P | **Allowed by ruling 4** (fresh scratch per job, §2.2) |
| B7 `sbx` | Vendor package | n/a | n/a | Unchanged: score under A4/A7 |
| **B8 (new) microsandbox** | n/a | A kvm-group-only launcher; the host process runs as the launching user; bundles libkrun and libkrunfw (search summary of project docs **[unv in primary doc]**); Docker-in-sandbox with an ext4 root disk is documented [doc S28] | P? | **New, unscored by W1/W2.** v0.8.4 (2026-11-30), Apache-2.0, pre-1.0 [doc S27]. Its MCP/server mode must stay unreachable by the agent (battery class 4) |

| Composite (W2 §7) | After the ruling |
|---|---|
| K1 (no-KVM: gVisor sandbox-as-machine on the host daemon) | **Re-based as K1′:** stand-in L → P's rootless Podman + `runsc` runtime + inner engine. Feasible on paper [doc S21]; nested Docker in rootless gVisor is **[unv]** |
| K2 (Kata, zero daemon edits) | **Dead** (B5b row above) |
| K3 (B1 ephemeral VM) | **Re-based as K3′:** L with QEMU session VMs, or an `incus`-group confined project. Strongest isolation; slowest |
| K4 (C9 remap on a separate engine instance) | **Subsumed.** B6 with `--userns=auto` *is* per-container remapping under an unprivileged engine, so a second root daemon with userns-remap would itself hold a root socket. Drop it |
| **K5 (new)** | Stand-in L → P's rootless Podman, fresh scratch per job, `--userns=auto`, `kube play` or allowlisted compose, `podman build`; mnstd-002 via form N (§2.5) |
| **K6 (new)** | K5 + `--runtime krun` (and `BUILDAH_RUNTIME` for builds): a VM boundary under a non-root engine |
| **K7 (new, directional)** | Stand-in L (in `kvm`) → microsandbox per POC with an inner engine on an ext4 disk |

### 4.2 (b) H5 sweep: where boundary-defining configuration lives, and how it stays outside the workspace

Common to all of Family B:
- **The devcontainer definition is usually in the workspace.** That makes EB-7.9 a Family B problem too, not just Family A. It has to move outside the workspace, or be read-only to the agent (for example a host-held definition, or Dev Containers' repository-configuration-path setting **[unv; W1 owns this]**).
- **The launcher's code and allowlist** must be owned by L or root, not mounted into the agent container, and not writable by P.
- **The request file is data, not policy.**

| # | Boundary-defining configuration | Where it lives | How it is kept from the agent |
|---|---|---|---|
| B1′ (Incus `incus` group) | Project restrictions, instance profile, base image | The Incus daemon's database and storage pool | Project restrictions are changeable only by `incus-admin` [doc S25]. L must not get to choose `security.*`, `raw.*` or disk devices: the launcher hard-codes the profile. Default restriction set **[unv]** |
| B1′/B2 (QEMU session) | VM definition (XML or argv), base disk, network mode | L's home and launcher templates | L-owned; not mounted into the agent; the VM is built from a fixed template, and the agent can set only allowlisted fields |
| B4 | **Workflow YAML (job image, services, container options) lives in the repository, which is the workspace** | Workspace | **Fails H5 by default**: the agent edits the workflow, which defines its own boundary. Survives only if jobs come from a fixed, agent-unwritable workflow source, or the runner overrides job options. One more reason to keep B4 as a reference only |
| B5a′ (runsc under rootless Podman) | Runtime entry and `runsc` flags (`--net-raw`, `--allow-packet-socket-write`, …) | Must be in a root-owned file named by `CONTAINERS_CONF`. **Not** in P's `~/.config/containers`, which P can write and the default rootless config path reads [doc S13, S16] | `CONTAINERS_CONF` points at a root-owned file, so user files are ignored [doc S16]. Runtime selection is launcher-only |
| B6 / K5 | `containers.conf`, `storage.conf`, `registries.conf`, signature policy, seccomp profile; the launcher's flag allowlist; **the agent's compose or Kubernetes YAML and Containerfile** | Root-owned files via the `CONTAINERS_*` variables; launcher code under L; compose and Containerfile in the request (workspace) | Fresh scratch home, so no inherited user config, plus explicit `CONTAINERS_CONF`/`--root`/`--runroot`. **The compose and Kubernetes YAML are parsed and rejected unless every key is on an allowlist**, rejecting `privileged`, host-path volumes, `devices`, `cap_add`, `security_opt`, `network_mode`, `userns_mode`, `pid`, `ipc` and annotations. Build flags (`--runtime`, `--isolation`, `--network`) are launcher-set; Containerfile mounts stay context-relative [inf] |
| K6 (krun) | As B6, plus krun annotations and the **in-image `/.krun_vm.json`** | Launcher flags, plus **image content (agent-influenced)** | The launcher sets explicit sizing annotations (which take precedence) and never sets `custom_kernel`, `nested_virt`, `tap_name` or `gpu_flags` [doc S5]. Treat `.krun_vm.json` as untrusted input bounded by cgroup limits |
| B8 microsandbox | Sandbox spec (mounts, network policy, disk) passed through the SDK or CLI | Launcher code under L | Same pattern: fixed spec, allowlisted fields. The server/MCP endpoint must be disabled or unreachable from the agent **[unv defaults]** |
| B3 | Vendor templates and policy | Vendor | Out of host reach; directional only |

## 5. Updated matrix (survivors only; doc-claim and inference; every cell `claimed` at best)

Key: P = passes by construction or documented; P? = likely, unverified; ? = unknown; F = fails. H3 is shown as agent vantage / POC vantage. L2–L4 are soft.

| # | H1 | H2 | H3 A/P | H5 | H4 run·stack·build | Launcher identity | L6 latency | S2 | S4 | S7 | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| K5 (B6 plain) | P | P | P / P? kernel surface | P? needs compose allowlist | P·P?·P | P (sub-UIDs) | P (container start) [inf] | P (Debian packages) | P | P | **Floor option; cheapest compliant** |
| K6 (B6+krun) | P | P | P / P? guest kernel + confined VMM | P? plus the `.krun_vm.json` rule | P·?·? | P + `kvm` group | P? (hundreds of ms [S20]) | F? (source builds) | ? (experimental) | P | **Stretch: best compliant isolation** |
| K1′ (B6+gVisor) | P | P | P / P? Sentry | P? | P·?·? | P | P? | P? (third-party apt repo) | ? | P | No-KVM fallback; nesting unverified |
| K3′ (session VM / `incus` group) | P | P | P / P hypervisor | P | P·P·P | P (`kvm`) / P? (`incus` group) | F? (tens of seconds) | ? | ? | P (session) / ? (firewall, Incus) | Strongest; slowest |
| K7 (microsandbox) | P | P | P / P? guest kernel | P? | P·?·P? [S28] | P? (`kvm`) | P? | P? (bundled) | ? (pre-1.0) | P | New; needs a W2-depth pass |
| B4′ | P | P | as the wrapper | **F by default** | as the wrapper | as the wrapper | F | ? | high | P | Reference only |

## 6. K=3 dry check: query log (all 2026-12-04)

| # | Query (phrasing) | New candidate surfaced? |
|---|---|---|
| Q1 | "self-hosted microVM sandbox for running untrusted code OCI images open source 2026" | **Yes:** microsandbox (libkrun-based; now B8); AerolVM (containerd, gVisor or Firecracker backends; MIT; v0.7.23, 2026-07-23 per pkg.go.dev **[unv]**) |
| Q2 | "rootless ephemeral container executor per job without docker socket Linux build isolation" | **Yes, as patterns or products:** ephemerd (per-job containerd runner; mounts a *fake* Docker socket); PitCrew ADR-0005 (one-job workers without a socket, separate rootless BuildKit service); AWS Deadline Cloud (rootless Docker for job containers). All **[unv]**; none is a better B6 |
| Q3 | "unprivileged user run KVM virtual machine per task disposable Cloud Hypervisor rootless" | **Yes:** libvirt/QEMU **session** VMs as a rootless B1 base (now B1′, [S26]); Cloud Hypervisor (v55.0, 2026-11-19 [S31]; TAP networking needs `CAP_NET_ADMIN` **[unv]**) |
| Q4 | "microsandbox libkrun self-hosted sandbox server rootless Linux KVM requirements" | **Yes:** smolvm (OCI images as microVMs; v1.38.3, 2026-12-03 [S30]); Bhatti (libkrun fork "krucible") and kumoba (libkrun-based) **[unv]** |
| Q5 | "\"agent sandbox\" open source Linux run docker compose inside isolated VM disposable per task local" | Marginal: mattolson/agent-sandbox (compose on Colima; macOS-centric) **[unv]**. Otherwise Docker Sandboxes (known) |
| Q6 | "nested container engine inside microVM rootless host user code execution isolation library" | **Yes:** containerd **nerdbox** (VM-per-container shim, "Rootless by default", experimental; v0.2.7, 2026-10-27 [S29]); DinV (dormant since 2022) |
| Q7 | "Linux sandbox run untrusted build jobs isolated per job \"user namespace\" tool 2026 alternative to Docker-in-Docker" | Marginal: Sandlock (arXiv 2605.26298, a process sandbox and not container-capable, so out of H4) **[unv]**; otherwise rootless Podman (B6, known) |
| Q8 | "smolvm OCI image microVM run container rootless kvm docker inside" | Marginal: krunvm (libkrun CLI); stacklok go-microvm **[unv]** |
| Q9 | "code execution sandbox comparison 2026 firecracker gvisor libkrun cloud-hypervisor self-host agents" | Marginal: a comparative study (arXiv 2606.08433 **[unv]**); Google's Kubernetes Agent Sandbox (Kubernetes; out of host scope) |
| (side) | (found while researching krun) | terok / terok-sandbox: rootless Podman per-task containers with a gate and an egress shield; krun backend in progress; v0.7.1, 2026-11-17, Alpha [S32]. An agent-runtime candidate rather than an executor; hand to W1 |

**Result: not dry.** Nine queries; eight surfaced something new (four marginal). The K=3 stopping rule is **not met** for Family B. The productive vein is libkrun-derived local microVM runtimes (microsandbox, smolvm, nerdbox, Bhatti, kumoba, krunvm). A third pass should characterize at least microsandbox, smolvm and nerdbox at W2 depth before the owner calls coverage.

## 7. Open questions and runner-boundary flags

1. **Is the host bare metal or a VM?** This gates K6, K3′ and K7 (KVM or nested virtualization). For the owner, privately.
2. **Incus `incus-user` default restrictions:** are VMs allowed? Are host-path disks blocked? This decides B1′(i).
3. **Rootless `--userns=auto` with a read-only additional image store:** does ownership work without a copy? This decides per-job image staging cost.
4. **mnstd-002 under form N:** do the `docker` shim's `info`, `version` and `image inspect` satisfy the rig's preflight, and do E1–E6 hold? (W4 and feasibility.)
5. **krun:** do builds (`--runtime krun` for `RUN` steps), inter-service TSI traffic and in-guest engines work? Is `keep-groups` needed for `/dev/kvm` under rootless Podman?
6. **Runner-boundary flags:**
   - The L→P handoff (§2.3) is minimal launcher plumbing.
   - Form S (12 requests plus a synchronous wait) approaches runner design.
   - The compose allowlist is contract work, in scope.
   - B4's forge remains runner design.
   - B8's server mode must not become the agent's API.
7. **Battery notes:**
   - EB-10.2 for concurrent jobs under one P (§2.2 step 7).
   - EB-11.2 must check the per-job rootless pause process.
   - EB-4 must search for TSI `AF_UNIX` reach under krun.
   - The krun network check must confirm that `--network none` really means no egress under TSI.

## 8. Sources (D14; all accessed 2026-12-04)

| id | type | ref | title | author | org | year |
|---|---|---|---|---|---|---|
| S1 | repo | https://github.com/containers/libkrun | libkrun README | | Containers project | |
| S2 | docs | https://github.com/containers/libkrun/blob/main/docs/security-model.md | libkrun Security Model | | Containers project | |
| S3 | docs | https://github.com/containers/libkrun/blob/main/docs/workloads.md | libkrun Common Workload Models | | Containers project | |
| S4 | repo | https://github.com/containers/libkrun/releases | libkrun releases (v1.19.8, 2026-11-06) | | Containers project | 2026 |
| S5 | docs | https://github.com/containers/crun/blob/main/krun.1.md | krun(1): crun-based OCI runtime using libkrun | | Containers project | |
| S6 | repo | https://github.com/containers/crun (configure.ac `--with-libkrun` "EXPERIMENTAL"; src/libcrun/handlers/krun.c; release 1.31, 2026-11-12) | crun source and releases | | Containers project | 2026 |
| S7 | repo | https://github.com/containers/libkrunfw (config-libkrunfw_x86_64; release v6.0.0, 2026-11-26) | libkrunfw | | Containers project | 2026 |
| S8 | product | https://packages.debian.org/search?keywords=libkrun&searchon=names&suite=all&section=all | Debian package search: libkrun (libkrunfw5 5.5.0 in forky/sid only) | | Debian | |
| S9 | product | https://packages.debian.org/trixie/crun | Debian trixie: crun 1.21-1 | | Debian | |
| S10 | product | https://packages.debian.org/trixie/podman | Debian trixie: podman 5.4.2+ds1-2 (depends/recommends) | | Debian | |
| S11 | product | https://packages.debian.org/search?keywords=podman-compose&searchon=names&suite=trixie&section=all | Debian trixie: podman-compose 1.3.0-1 | | Debian | |
| S12 | product | https://packages.debian.org/trixie/buildah | Debian trixie: buildah 1.39.3+ds1-1 | | Debian | |
| S13 | docs | https://github.com/containers/podman/blob/main/docs/tutorials/rootless_tutorial.md | Basic Setup and Use of Podman in a Rootless environment | | Containers project | |
| S14 | docs | https://github.com/containers/podman/blob/main/docs/source/markdown/options/userns.container.md | podman `--userns` option (rootless `auto`) | | Containers project | |
| S15 | docs | https://github.com/containers/podman/blob/main/docs/source/markdown/options/runtime.md ; https://github.com/containers/podman/blob/main/docs/source/markdown/options/isolation.md | podman build `--runtime` / `--isolation` | | Containers project | |
| S16 | docs | https://github.com/containers/container-libs/blob/main/common/docs/containers.conf.5.md | containers.conf(5): CONTAINERS_CONF, CONTAINERS_CONF_OVERRIDE | | Containers project | |
| S17 | blog | https://www.redhat.com/en/blog/podman-inside-container | How to use Podman inside of a container | Walsh; Mohnani | Red Hat | 2021 |
| S18 | docs | https://docs.docker.com/engine/security/rootless/ | Rootless mode | | Docker | |
| S19 | docs | https://docs.docker.com/engine/security/rootless/tips/ | Rootless mode tips (dind-rootless `--privileged`; cgroup delegation) | | Docker | |
| S20 | blog | https://fedoramagazine.org/sandbox-ai-coding-agents-with-microvms-on-fedora-linux/ | Sandbox AI coding agents with microVMs on Fedora Linux | Sehnoutka | Fedora Magazine | 2026 |
| S21 | docs | https://github.com/google/gvisor/blob/master/g3doc/user_guide/rootless.md | gVisor: Rootless | | Google | |
| S22 | docs | https://github.com/kata-containers/kata-containers/blob/main/docs/how-to/how-to-run-rootless-vmm.md | Kata: How to run a rootless VMM | | Kata Containers | |
| S23 | docs | https://github.com/firecracker-microvm/firecracker/blob/main/docs/jailer.md | Firecracker jailer | | Firecracker project | |
| S24 | docs | https://linuxcontainers.org/incus/docs/main/explanation/security/ | Incus: Security | | Linux Containers | |
| S25 | docs | https://linuxcontainers.org/incus/docs/main/howto/projects_confine/ ; https://manpages.debian.org/trixie/incus-base/incus-user.1.en.html | Incus: confine projects to specific users; incus-user(1) | | Linux Containers; Debian | |
| S26 | blog | https://developers.redhat.com/articles/2024/12/18/rootless-virtual-machines-kvm-and-qemu | Rootless virtual machines with KVM and QEMU | Lozano | Red Hat | 2024 |
| S27 | repo | https://github.com/superradcompany/microsandbox | microsandbox (v0.8.4, 2026-11-30) | | superradcompany | 2026 |
| S28 | docs | https://docs.microsandbox.dev/how-to/docker/docker-in-sandbox | microsandbox: Docker in a Sandbox | | superradcompany | |
| S29 | repo | https://github.com/containerd/nerdbox | nerdbox (v0.2.7, 2026-10-27) | | containerd | 2026 |
| S30 | repo | https://github.com/smol-machines/smolvm | smolvm (v1.38.3, 2026-12-03) | | smol-machines | 2026 |
| S31 | repo | https://github.com/cloud-hypervisor/cloud-hypervisor | Cloud Hypervisor (v55.0, 2026-11-19) | | Cloud Hypervisor project | 2026 |
| S32 | product | https://pypi.org/project/terok-sandbox/ | terok-sandbox 0.7.1 | | terok-ai | 2026 |

Leads that appeared only in search summaries are deliberately left out of the D14 list: AerolVM, ephemerd, PitCrew, Deadline Cloud, Bhatti, kumoba, DinV, Sandlock, krunvm, go-microvm, and the arXiv comparison study. They are logged in §6 and marked [unv]. Search summaries also mentioned specific 2026 CVE identifiers for gVisor and Firecracker; I could not verify them and have left them out.
