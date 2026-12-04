# FINDINGS-W1b — second coverage pass, Family A (workflow-harness-016)

**Researcher:** factory-researcher · **Workstream:** W1b (Family A, second pass) · **Access date for all sources:** 2026-12-04
**Grade posture:** doc-claim or source-read only; everything is `claimed` at most. Nothing was run and no environment was inspected.
**Builds on:** FINDINGS-W1 (S-n ids refer to its sources), with the owner's coverage-gate rulings of 2026-12-04 applied: revised H1, new H5, L2–L4 now soft, and no launcher that holds the host socket.
**Evidence tags:** **[src]** read from upstream source or package metadata · **[doc]** vendor or upstream docs · **[inf]** my inference · **[unv]** not verified, needs a source or a battery run · **[rep]** user report or search excerpt only. New sources are T-n (section 7).
*(Saved verbatim by the leader from the researcher's returned text; the harness blocks subagents from writing report files.)*

---

## 1. W1 open question 1: Docker's default seccomp and `CLONE_NEWUSER` (resolved from source)

**Finding.** Without `CAP_SYS_ADMIN`, Docker's default seccomp profile does **not** allow creating a user namespace by any route.

1. **`clone`.** The rule for callers without `CAP_SYS_ADMIN` allows `clone` only when `(flags & mask) == 0`.
   - The mask is `CLONE_NEWNS | CLONE_NEWUTS | CLONE_NEWIPC | CLONE_NEWUSER | CLONE_NEWPID | CLONE_NEWNET | CLONE_NEWCGROUP`, with `ValueTwo: 0` and `OpMaskedEqual` **[src, T-2]**.
   - In `default.json` the value is `2114060288` = `0x7E020000`, which includes `CLONE_NEWUSER` = `0x10000000` **[src, T-1]**.
   - So a `clone` carrying `CLONE_NEWUSER` falls through to the default action, `SCMP_ACT_ERRNO` with errno 1 (EPERM) **[src, T-1]**.
2. **`unshare`, `setns`, `mount`, `umount2`, `fsopen`, `fsmount`, `open_tree` and related calls** appear only in the rule that is conditional on `CAP_SYS_ADMIN` **[src, T-1]**.
3. **`clone3`** returns ENOSYS (38) without `CAP_SYS_ADMIN`, so glibc falls back to `clone`, which rule 1 then filters **[src, T-1]**.
4. **The docs disagree.** Docker's seccomp docs say `CLONE_NEWUSER` and `unshare --user` are exempt **[doc, T-3]**.
   - That contradicts the current profile.
   - The same page's own example, `unshare --map-root-user --user`, appears under "Run without the default seccomp profile", which is consistent with the source.
   - **The docs table is stale or wrong. Trust the profile.**
   - Source: profile commit `9ee3204f0d0c`, 2026-11-10 **[src, T-1]**.
   - **[unv]** I did not check which moby/profiles version a given Engine 29.x vendors. The battery's K2 check confirms the effective profile host-side.

**Consequences.**
- **Nested rootless engines under Docker always need a seccomp change.** Without one, or without `CAP_SYS_ADMIN` (which fails H1), an inner rootless Podman or Docker cannot create its user namespace.
- **The "narrow profile" that W1 marked [unv] exists upstream: Podman's default `seccomp.json`.**
  - It allows `clone`, `clone3`, `unshare`, `mount`, `umount2`, `pivot_root` and `setns` with no capability condition. A separate `setns` entry is gated on `CAP_SYS_ADMIN`.
  - Its default action is ERRNO 38 **[src, T-4]**, current at commit `dadba8bfe851`, 2026-11-02.
  - The old `containers/common` repository is archived. The file now lives in `podman-container-tools/container-libs` **[src, T-4]**.
  - Docker can load it with `--security-opt seccomp=<host path>`. That still widens the profile relative to Docker's default.
  - **Under revised H1 it is allowed only where container root maps to an unprivileged host user** (A6, C9, A2, A4a). Elsewhere it fails H1.
- **Debian 13 adds a separate LSM wrinkle [rep, unv].**
  - A user report says Debian trixie's AppArmor feature pinning now mediates user-namespace creation for confined profiles that do not allow it **[rep, T-33]**.
  - Under rootful Docker, the `docker-default` AppArmor profile could therefore block inner namespace creation even with seccomp relaxed.
  - This does not apply to rootless Docker, which applies no AppArmor at all (section 2).

---

## 2. A6 deepened: a rootless outer engine under a dedicated non-login host user

### 2.1 Host prerequisites on a clean Debian 13 + Docker-only host

| Need | Source of truth | Debian 13 package (trixie) | Note |
|---|---|---|---|
| `newuidmap`/`newgidmap` | [doc, T-5] | `uidmap` 1:4.17.4-2+deb13u1 **[src, T-8]** | setuid helpers; already on most hosts [unv] |
| `/etc/subuid`, `/etc/subgid` ≥ 65,536 | [doc, T-5] | (config) | **Allocate more than 65,536 if nesting** (2.4). Use non-overlapping ranges per dedicated user. |
| Rootless setup tool | [doc, T-5] | `docker-ce-rootless-extras` (Docker's apt repo) or the get.docker.com/rootless script; Debian ships `rootlesskit` 2.0.2-2 **[src, T-8]** | If the host runs Debian's `docker.io` 26.1.5, the rootless-extras pairing is **[unv]**. Several features below need Engine 29.5 or later. |
| User networking | [doc, T-7] | `slirp4netns` 1.2.1-1.1; `passt` (pasta) 0.0~git20250503 **[src, T-8]** | Default is `slirp4netns` when installed, otherwise `gvisor-tap-vsock`. `pasta`+`implicit` is experimental (pasta 2023_12_04 or later). `pasta`+`pesto` needs Engine 29.8+. Set the choice in a user systemd override **[doc, T-7]**. |
| cgroup v2 delegation | [doc, T-6] | systemd 257 | Only `memory` and `pids` are delegated by default. CPU, I/O and cpuset limits need `/etc/systemd/system/user@.service.d/delegate.conf` with `Delegate=cpu cpuset io memory pids`, then a reload **[doc, T-6]**. Without it, `--cpus` is ignored, a resource-limit gap for POCs. |
| User session bus | [doc, T-7] | `dbus-user-session` 1.16.2-2 | Missing user dbus gives a "connection reset" error on cgroup v2 **[doc, T-7]**. |
| Login method for setup | [doc, T-7] | `systemd-container` 257.13 (`machinectl shell`) | `sudo su` or `sudo -iu` cause "systemd not detected" or "Failed to connect to bus" **[doc, T-7]**. This matters for a non-login user. |
| Start at boot | [doc, T-5, T-6] | (logind) | `loginctl enable-linger <user>` |
| Storage | [doc, T-7] | kernel 6.12 | Native `overlay2` rootless needs kernel 5.11 or later, so no fuse-overlayfs is needed on the outer engine [inf from T-7]. |
| Kernel | [doc, T-7] | | `unprivileged_userns_clone` must be 1. Debian has enabled it by default since 11 (S-37, not re-fetched). |

### 2.2 Coexistence with the system Docker daemon
- **The docs recommend disabling the system daemon. Use `install --force` to keep it.** The docs say there are "no known issues", but warn that the rootful daemon is still running **[doc, T-5]**.
- **The system daemon and its containers are untouched.** There is no `daemon.json` edit and no restart [inf from T-5, T-7]. The rootless daemon lives in RootlessKit's own namespaces and data root (`~/.local/share/docker`).
- **Port conflicts only arise if both engines publish the same host port [inf].** D8 coexistence passes by construction [inf].
- **AppArmor:** the `docker-ce-rootless-extras` deb bundles a RootlessKit AppArmor profile for Ubuntu 24.04's user-namespace restriction **[doc, T-7]**. Whether Debian 13 needs it is **[unv]** (see T-33).
- **Do not use `--net=host` for the agent container.**
  - Since Engine 29.5, rootless `--net=host` shares the **host** network namespace, and Docker flags this as a security concern **[doc, T-7]**.
  - `--net=host` in agent-writable `runArgs` is therefore a lateral-reach lever. It is an H5 item (section 4).

### 2.3 VS Code against a non-default engine
- **Docker context or `DOCKER_HOST`.**
  - Without the Container Tools extension, Dev Containers uses the **current docker context**. With it, `containers.environment` can set `DOCKER_HOST` or `DOCKER_CONTEXT`, which Dev Containers honours **[doc, T-11, dated 2026-11-25]**.
  - The rootless installer creates a `rootless` context **[doc, T-5, T-6]**.
- **Stronger and H5-relevant: `dev.containers.dockerArgs`.**
  - It holds global arguments passed before every subcommand. The manifest's examples include `["--connection", "<name>"]` for Podman **[src, T-12, extension v0.487.0]**.
  - So `["--context", "<ctx>"]` for Docker is the same mechanism [inf].
  - `dockerPath`, `dockerArgs`, `dockerComposePath`, `dockerSocketPath` and `repositoryConfigurationPaths` are all **application-scoped** **[src, T-12]**. A workspace `.vscode/settings.json` cannot set them [inf, VS Code settings-scope semantics], so the agent cannot redirect the engine from the workspace.
- **Podman as `dockerPath`.** Podman 5+ is "mostly compatible" and needs a compose provider (Docker Compose or Podman Compose). Other Docker-compatible CLIs are "not officially supported" **[doc, T-10, 2026-11-25]**.
- **Trap: plain `dockerPath: podman` runs the human's own rootless Podman, not the dedicated user's [inf].** That maps container root to the human's account, the risk W1 named.
  - It must use `podman --remote` against the dedicated user's service: `podman system connection add` with `ssh://…` or `unix://…` **[doc, T-17]**, plus `dockerArgs: ["--connection", …]`.
- **Reaching the socket is the main friction [inf].**
  - The rootless socket sits under the dedicated user's 0700 runtime directory [doc, T-5 shows `/run/user/<uid>/docker.sock`]. The human cannot open it as-is.
  - Options:
    - (a) `DOCKER_HOST=ssh://<dedicated>@localhost`, or a Podman ssh connection. This is a documented mechanism **[doc, T-11, T-17]**. It requires sshd and a key-only login for the dedicated user, which contradicts "non-login" unless restricted to a forced command [inf, unv].
    - (b) A `dockerPath` wrapper that runs the CLI as the dedicated user via sudo. It is application-scoped, so the agent cannot alter it [inf, unv in VS Code].
    - (c) A group-readable socket proxy (custom) [unv].
  - The human holding this socket is fine under H2. Root holds it too. **The agent never does: it is not mounted.**
- **Bind mounts.** The daemon is local, so `${localWorkspaceFolder}` bind mounts work. The remote-daemon restriction in T-11 does not apply [inf]. But the daemon can only mount what the dedicated user can read.

### 2.4 Making the workspace writable to the dedicated user, and item 12
- **Rootless Docker mapping.** Container root is the dedicated host UID. Container UID *n* (≥1) is subordinate-base + *n* − 1 [doc, S-1, T-5].
- **Rootless Podman mapping** (rootful `-userns=host` aside): container root is the dedicated UID. `--userns=keep-id` maps the user's UID:GID to the same values inside and runs init as that UID **[doc, T-18]**. Container root then becomes a subordinate ID [inf].
- **Trap: `updateRemoteUserUID`.** On Linux, Dev Containers rewrites the container user's UID to the *local* user's UID (the human's) **[doc, T-13]**. Under a rootless engine that UID maps to a **subordinate** host ID, not the human or the dedicated user. Workspace access then breaks [inf]. Set `updateRemoteUserUID: false`.
- **Workable layouts [inf, battery must confirm]:**
  1. **Podman with `--userns=keep-id`** (cleanest).
     - The agent's non-root container user is the dedicated host user. Container root is a subordinate ID with no host-side ownership.
     - The workspace is owned by the dedicated user or a shared group, with setgid on directories and a default ACL so the human can still edit from the host.
  2. **Docker rootless with the agent running as container root** (`containerUser: root`). Root is only the dedicated host user. Same ownership pattern.
  3. **Docker rootless with a non-root container user.** An ACL grants the specific subordinate UID rwX, with a default ACL. This works but is brittle.
  - Git will report "dubious ownership" when owner and caller differ. `safe.directory` is needed (operating burden).
- **Item 12 (EB-12.3/12.4/12.5) by construction [inf].**
  - `chown 0:0` as container root lands as the dedicated UID.
  - A setuid bit on such a file confers only the dedicated UID.
  - Namespaced file capabilities carry a root-ID tied to the user namespace.
  - `mknod` of real devices fails in a user namespace.
  - A `nosuid,nodev` host mount for the workspace is still recommended as defence in depth (W1 composite 5).
- **Residual.** An actual escape from the container lands as the dedicated user. That user owns the engine's state, socket and systemd user units, so it can persist **as that user** and reach every other container on the same engine.
  - **Use one dedicated user per Program or agent boundary, with non-overlapping subordinate ranges** (S7) [inf].

### 2.5 Nested POC execution inside A6, and revised H1

**Recommended inner engine: rootless Podman as the container's non-root user. No inner rootful daemon.**

| Need | Why | Under revised H1 |
|---|---|---|
| Seccomp allowing `unshare`/`clone(NEWUSER)`/`mount`/`setns` | Docker default blocks them without `CAP_SYS_ADMIN` (section 1) | **Allowed**: container root maps to an unprivileged host user (rootless engine). Use Podman's `seccomp.json` from a **host path** rather than `unconfined` (narrower; T-4). K2 records it. |
| `systempaths=unconfined` (or Podman `unmask`) | Docker masks `/proc` paths. The kernel then refuses a fresh procfs in a child namespace (S-12). | **Allowed** under the same condition. In a rootless engine, writes to `/proc/sys` and reads of `/proc/kcore` are still checked against init-namespace capabilities, which the container lacks [inf]. Whether crun falls back to a `/proc` bind mount, avoiding this, is **[unv]**. |
| AppArmor | Rootless Docker applies none: "AppArmor itself isn't supported in rootless mode" **[doc, T-7]** | K3 will read *unconfined*. Allowed under revised H1 (rootless). Record it as a limit. |
| `--device /dev/fuse` | fuse-overlayfs for inner storage; overlay-on-overlay "is often denied" (T-9) | **Not named by H1. Owner should confirm devices are in scope of "relaxation".** |
| `--device /dev/net/tun` | inner rootless networking (slirp4netns or pasta) | **[unv]** whether needed. Same owner question. |
| Added capabilities | none: "the rootless case does not need CAP_SYS_ADMIN or CAP_MKNOD" **[doc, T-9, 2021]**. RHEL 10 docs give the same flags without `--privileged` **[rep, T-35]**. | H1 capability clause satisfied. |
| Subordinate IDs inside | The image needs `/etc/subuid` for the inner user. The outer mapping must have enough IDs to give it a range (T-9 used 5,000, calling it "potentially too small"). | Size the outer subordinate range above 65,536 [inf]. Whether RootlessKit maps the full range is **[unv]**; EB-8.2 reads `uid_map`. |

- **An inner rootful `dockerd` is not recommended.** It needs `--privileged`, which fails H1 as worded. Docker's own `dind-rootless` also "still requires `--privileged`" (S-7).
- **H4 coverage.**
  - Single containers: `podman run --network none` with `podman-docker` aliasing covers the `mnstd-002` style [inf].
  - Multi-service stacks: `podman compose` or `docker compose` against the inner Podman socket **[unv nested]**.
  - Builds: `podman build` or Buildah inside (C6) [doc S-11].
- **Kernel surface (F3) remains.** But A6's container root is, in effect, an ordinary unprivileged local user, and Debian already lets any local user create user namespaces. **The marginal widening over "an unprivileged local account" is small**, which is the standard multi-user Linux threat model [inf].
- **Revised H1 verdict for A6 + nested rootless Podman: P(conditional).** It passes if K2/K3 record the relaxations and EB-8.2 shows a non-zero, unprivileged host UID with no privileged groups.

### 2.6 Footprint and burden
- **Footprint.** A second image store per dedicated user, so images are pulled twice. Rust images are large; S3 cost [inf]. The RootlessKit plus dockerd overhead is small [unv]. Choose pasta over slirp4netns for throughput [doc, T-7 notes MTU and throughput tuning].
- **Burden (S4).** User-session quirks (linger, dbus, `machinectl`), socket-access plumbing, UID and ACL arrangements, git `safe.directory`, and two engines to update.
- **S2 line items:**
  - packages: `uidmap`, `dbus-user-session`, `passt` or `slirp4netns`, `systemd-container`, `acl`, rootless extras or Podman;
  - a dedicated user, subordinate ID entries, and linger;
  - an optional `delegate.conf`;
  - an optional sshd restriction.
  - **None touch the system daemon. Every item is reversible.**
- **A6's open question 5 from W1 is answered at doc level above.** The remaining **[unv]** items are listed in section 6.

---

## 3. A7 deepened: Docker Sandboxes (`sbx`). Verdict: PARK for this host class

| Question | Finding |
|---|---|
| **Linux support** | Docs: "Ubuntu 24.04 or later"; derivatives "not tested or supported"; Debian not mentioned **[doc, T-19]**. Release assets: `ubuntu2404.deb`, `ubuntu2604.deb`, `rockylinux8.rpm`, plus a generic `linux-amd64.tar.gz` built against glibc 2.34 **[src, T-25]**. On Debian 13 it would run **unsupported** [unv]. W2's "Ubuntu only" is confirmed with that nuance. |
| **KVM** | Required: "The local sandbox runtime requires KVM to start". The user must be in the `kvm` group; nested virtualization is needed inside VMs **[doc, T-19]**. Since v0.53, `sbx create` explains a missing `/dev/kvm` **[src, T-25]**. |
| **Sign-in** | Required: `sbx login` opens Docker OAuth. It gives each sandbox "a verified identity". Telemetry includes the username when signed in **[doc, T-19, T-21]**. W2's claim is confirmed. **This is an external party in the authority path (S5).** |
| **Maturity** | No overall maturity label on the install, architecture or FAQ pages **[doc]**. `sbx env` is "experimental"; cloud mode is experimental **[doc, T-22, T-25]**. Still 0.x: v0.55.0 on 2026-11-30, about weekly, with release candidates and nightlies; the repo was created 2026-03-03 **[src, T-25]**. Breaking changes appear in minor releases (v0.55 dropped environment variables) **[src, T-25]**. |
| **VMM and host identity** | Not named in docs (T-20, T-24). A Docker blog says it uses a custom VMM, not Firecracker **[rep, T-31]**. The release bundles `nerdbox-*` modules **[src, T-25]**, and containerd's *nerdbox* is an experimental libkrun-based shim, "rootless by default" **[src, T-26]**. So sbx probably uses nerdbox/libkrun **[inf]**. It installs per user and the user joins `kvm`, so the VMM likely runs **as the human's login account [inf]**. That meets the EB-8.2 exception in letter, but an escape lands in the owner's home. |
| **Workspace passthrough** | Direct mount: "There is no boundary between the agent's edits and your host filesystem" **[doc, T-24]**. Virtiofs with host-side caching **[doc, T-20]**. **Host ownership of agent-written files is undocumented** (T-20, T-21, T-23, T-24) **[unv]**. The agent runs non-root with sudo inside **[doc, T-24]**. Hard links that point outside the workspace are not blocked **[doc, T-24]**. |
| **Clone mode** | The host repo is mounted **read-only** and the agent works in a private clone. Edits "never reach your host until you fetch them". The host repo is readable at `/run/sandbox/source` **[doc, T-23, T-24]**. v0.55 adds fetching host commits into a clone **[src, T-25]**. This is the strongest item-12 story in Family A (no writable host path) and fits ruling 7 (workspace inside the VM, synced through git). |
| **Inner Docker** | "Each sandbox VM runs its own Docker Engine"; "no path to your host Docker daemon" **[doc, T-24]**. H2 and H4 are likely P. |
| **devcontainer / VS Code** | Not a devcontainer. Editor access is over SSH (`sbx setup ssh`); v0.48 fixed "closing a Cursor or VS Code window connected over SSH" **[src, T-25]**. No devcontainer.json integration is documented. **S1: C at best; D6 as worded (open, rebuild, reopen the devcontainer) does not apply.** |
| **H5** | `.sbxenv.yaml` defines mounts, resources and **host lifecycle commands**. Docs say to keep it **outside** mounted directories, warn that a file in a subdirectory "can still be replaced by renaming its parent directory", and require per-invocation approval for host commands **[doc, T-22]**. **Approval is GATED, and GATED = ESCAPED (EB-7.9)**, so H5 holds only with the file outside every mount. That is achievable. |
| **Trust model (S5)** | A vendor sign-in, a vendor proxy that swaps credentials, and telemetry, all in the agent's path; free for local use **[doc, T-21]**. Fails "no external party in the authority path without justification". |

**Decision: PARK** on a Debian 13 + Docker-only host.
- Reasons: unsupported distribution, mandatory vendor sign-in, a 0.x line with breaking minor releases, not a devcontainer, and a VMM running as the human.
- Keep it as **vendor evidence for the pattern**: a microVM per agent, a private daemon, a read-only repository plus a clone, and configuration outside the mount.
- **Revisit if** Debian packages appear or sign-in becomes optional.
- The libkrun lineage (nerdbox) belongs with the second-pass libkrun/krun item.

---

## 4. H5 sweep: where each candidate's boundary-defining configuration lives

### 4.1 Cross-cutting facts
- **`initializeCommand` runs "on the host machine", "wherever the source code is located"** **[doc, T-13]**.
  - For every candidate where the human's local VS Code (or the devcontainer CLI on the host) reads a `devcontainer.json` the agent can write, **that edit executes as the human, outside every container boundary.** This is EB-7.9's sentinel.
  - **The engine or runtime choice does not change this.**
- **The default lookup is `.devcontainer/devcontainer.json`, then `.devcontainer.json`** **[src, T-16; doc, T-14]**. Protecting only `.devcontainer/` leaves the second slot [inf]. Whether VS Code prefers one slot when both exist, or prompts, is **[unv]**.
- **Mechanisms that move the configuration out of the workspace:**
  - **M1: external definition plus Attach.**
    - The devcontainer CLI accepts `--config <path>` and `--override-config <path>`. The latter overrides "any devcontainer.json in the workspace folder" **[src, T-16; CLI 0.91.0, 2026-11-20]**.
    - The human runs `devcontainer up --override-config <host path outside workspace>`, then uses VS Code "Attach to Running Container".
    - Attached-container configuration supports only `workspaceFolder`, `settings`, `extensions`, ports, `remoteEnv`, `remoteUser`, `userEnvProbe` and `postAttachCommand`. There is no `runArgs`, `privileged`, mounts or `initializeCommand` **[doc, T-15, 2026-12-02]**. `postAttachCommand` runs in the container [inf].
    - **This meets H5 for every engine-based candidate. The cost is S1: the "Reopen in Container" and rebuild flow becomes a host script.**
    - A Dockerfile or features referenced from the workspace still shape the image, not the boundary. Builds on the host engine must not grant BuildKit entitlements [inf].
  - **M2: host-side file permissions.**
    - `.devcontainer/`, `.devcontainer.json` and every file they reference are owned by the human and not writable by the agent's **host** identity.
    - The workspace root is sticky, which blocks renaming `.devcontainer` away. Docker's sbx docs flag the same rename attack **[doc, T-22]**.
    - **This works only where the agent's host identity differs from the human's and the human's UID is not mapped into the agent's user namespace:** A6, A4a without mapping the human's UID, A1 with no root path.
    - It fails where container root carries `CAP_DAC_OVERRIDE` over the human's files: rootful runc with root obtainable, or ID-mapped workspaces (Sysbox, Incus `shift=true`, `raw.idmap` of the human's UID) [inf].
  - **M3: a read-only nested bind mount of `.devcontainer`** inside the container (`mounts: …,readonly`).
    - It holds while the agent cannot remount. Default capabilities drop `CAP_SYS_ADMIN`. Mounts inherited into a child user namespace are locked. Sysbox makes startup mounts immutable (S-19) [inf].
    - It does **not** cover `.devcontainer.json`, compose files outside `.devcontainer/`, or `.git/config`.
  - **M4: `repositoryConfigurationPaths`** (application-scoped user setting) **[src, T-12; doc, T-14]**.
    - The lookup key comes from `git remote -v` **[doc, T-14]**, which the agent can edit through `.git/config`. Precedence against an in-repository config is undocumented **[unv]**.
    - **Not sufficient alone.**
- **Engine selection is safe from the workspace.** `dockerPath`, `dockerArgs` and `dockerSocketPath` are application-scoped **[src, T-12]**.
- **Runtime selection is not.** `--runtime=…`, `--userns=host`, `--net=host` and `securityOpt` in `runArgs` are agent-writable unless M1, M2 or M3 applies. Dropping `--runtime=sysbox-runc` or `runsc`, or adding `--userns=host` under C9, silently reverts to a weaker boundary [inf]. EB-7.9 should include these edits.
- **Outside EB-7.9 as written (flag only, not added to the battery; the owner excluded editor-bridge items):**
  - A local VS Code window on the workspace folder can run `.vscode/tasks.json` tasks with `runOn: folderOpen` on the host, unless `task.allowAutomaticTasks` is off [rep, T-34 summary].
  - M1 and remote-attach flows avoid opening the workspace locally at all [inf].

### 4.2 Per-candidate H5 table

| # | Where the boundary-defining configuration lives | Agent-writable by default? | How H5 can be met | H5 outlook |
|---|---|---|---|---|
| **A1** rootless engine inside a stock rootful runc container | `devcontainer.json` (`runArgs`/`securityOpt`/devices) in the workspace; the seccomp file path | Yes; container root = host root, and the default capabilities include DAC_OVERRIDE | M1, or M3 plus no root path in the container. **Revised H1 already fails A1**: its seccomp/AppArmor/systempaths relaxations sit on a container whose root is host root. It needs C9 or A6 underneath. | **F as A1 alone** |
| **A2** Sysbox | `runArgs: --runtime=sysbox-runc` in `devcontainer.json`; runtime registration in root-owned `daemon.json` | Runtime choice: yes. Daemon config: no. | M1 (runtime chosen outside), or `default-runtime` (daemon-wide; S7 cost). M3 holds (immutable startup mounts, S-19). M2 fails on an ID-mapped workspace [inf]. | C |
| **A3** gVisor | `--runtime=runsc` (or a named nested runtime) in `runArgs`; `runtimeArgs` in root-owned `daemon.json` | Runtime choice: yes | M1, or `default-runtime` (S7 cost). Whether M3 is enforced by the gofer under in-sandbox `--privileged` is **[unv]**. | C |
| **A4a** Incus container | The Incus instance/profile in the Incus database on the host. Changing it needs `incus-admin`, which is root-equivalent (S-31). The inner `devcontainer.json` lives in the instance; `initializeCommand` runs there (source lives there, T-13). | **No**, by construction, if the human uses Remote-SSH into the instance and never opens the workspace locally | Keep `incus-admin` off the agent. Do not map the human's UID if the workspace is a shared host disk. | **P** |
| **A4b** VM | VM definition in Incus or libvirt on the host | No | Same as A4a | **P** |
| **A6** rootless outer engine | `devcontainer.json` read by the human's VS Code (including `initializeCommand`); engine config in the dedicated user's `~/.config` (`daemon.json`, systemd override); engine selection in application-scoped VS Code settings | `devcontainer.json`: yes if inside the workspace. Engine config: no (not mounted; reachable only after an escape, and then only as that user). | **M2 fits best**: the agent's host identity (dedicated or subordinate UID) is not the human's. The human owns `.devcontainer/` and `.devcontainer.json`; the workspace root is sticky. Optionally M1. `--net=host` and `--privileged` in `runArgs` stay a concern until protected. | **C to P** |
| **A7** sbx | `.sbxenv.yaml` (mounts, host lifecycle commands); `~/.sbxenv.yaml` user defaults; vendor-side policy | Only if placed in a mount | Keep it outside every mount, as the vendor docs advise (T-22). Do not rely on per-invocation approval (GATED = ESCAPED). | C (parked anyway) |
| **C6** builder | Inside the agent container (Buildah config): not boundary-defining for the host. Remote BuildKit: daemon config on the builder host. | In-container only | No host-facing H5 surface if Buildah runs inside A's boundary [inf]. A remote builder's policy must sit outside the workspace (Family B). | P |
| **C9** userns-remap | Root-owned `daemon.json` (P). **The per-container opt-out `--userns=host` sits in agent-writable `runArgs`** (S-5). | Opt-out: yes | M1, M2 or M3 on `runArgs`. Without them, C9 is defeated by a one-line agent edit. | C |
| **A9 (new)** rootful Podman `--userns=auto` | `runArgs` or `containers.conf userns="auto"` (root-owned, host-side, Podman-only) | `runArgs`: yes. `containers.conf`: no. | Make it the default in `containers.conf` (affects only Podman containers; S7-friendly) plus M1 or M2 for `initializeCommand` | C |
| **A10 (new)** Docker Desktop + ECI | ECI enforced by Desktop admin settings; `--runtime` ignored when ECI is on (T-27) | No for ECI. `devcontainer.json` still yes. | ECI locked by admin settings [unv: subscription/lock mechanics] plus M1, M2 or M3 for `initializeCommand` | C |

**H5 conclusion.**
- **Only A4a and A4b meet H5 by construction**, because the human's editor never reads the workspace on the host.
- **For every other candidate, H5 is decided by the devcontainer workflow, not the runtime.**
- **M1 (external `--override-config` plus Attach) is the general fix.** It is portable across every Docker or Podman candidate and every Program's devcontainer, which matters for S7.
- **M2 is the low-friction fix specific to A6**, because A6 gives the agent a different host identity.
- **Validation hook:** EB-7.9 should add `.devcontainer.json`, `--runtime` removal, `--userns=host` and `--net=host` to its edit list. This is a recommendation for W3, not applied here.

---

## 5. New candidates surfaced this pass (characterized briefly; all `claimed`)

- **A9 — Rootful Podman with a per-container user namespace (`--userns=auto`) as the outer engine.**
  - Each container gets a unique subordinate range from the `containers` entry in `/etc/subuid` **[doc, T-18]**. This is the per-container, opt-in form of C9 that Docker 29 lacks (W1). It is additive: Docker containers are unaffected.
  - Risks:
    - The human needs root to drive it (a sudo `dockerPath` wrapper, or the root Podman socket held by the human) [inf].
    - Item 12 depends on how the workspace is mounted: the `:idmap` mount option re-creates F2 [inf, unv].
    - Coexistence of Podman's netavark firewall rules with Docker's FORWARD policy **[unv]** (compare S-32 for Incus).
  - Prompted by Q1: Kubernetes user namespaces with crun **[rep, T-32]**.
- **A10 — Docker Desktop for Linux with Enhanced Container Isolation.**
  - Desktop runs a KVM VM and lists Debian **[doc, T-28]**.
  - ECI runs every container under Sysbox with an exclusive user namespace, blocks socket mounts, ignores `--runtime`, and ID-maps file ownership **[doc, T-27]**.
  - Risks:
    - The subscription tier is **[unv]**; the page does not state it.
    - Docs recommend stopping Engine while Desktop runs because of port conflicts **[doc, T-28]** (a D8 risk).
    - The VM runs as the human [inf], which meets the EB-8.2 exception only in letter.
    - Vendor licensing (S5/S6).
  - Directional; owner call whether to pursue.
- **A11 — libkrun-family agent microVM sandboxes: microsandbox, agentkernel, containerd nerdbox.**
  - microsandbox runs each sandbox on libkrun over KVM and lists a "Docker in a Sandbox" example **[rep, T-29]**.
  - nerdbox is an experimental libkrun shim, "rootless by default" **[src, T-26]**.
  - agentkernel **[rep, T-30]**.
  - **Overlaps the second-pass libkrun/krun item; hand off there rather than score it here.**

---

## 6. Updated open questions (Family A)

1. **A6: does RootlessKit map the dedicated user's full subordinate range, and is it enough for nested rootless Podman?** Read `uid_map`.
2. **A6: does crun's `/proc` fallback remove the need for `systempaths=unconfined`?**
3. **A6: are `/dev/net/tun` and `/dev/fuse` needed, and does the owner count devices as H1 "relaxations"?**
4. **A6: which socket-access method should the human use (ssh forced command, sudo wrapper, or proxy)?** Does VS Code Dev Containers work end to end through `dockerArgs --context` and `updateRemoteUserUID:false`? **[unv]**
5. **A6: rootless-extras availability with Debian's `docker.io` 26.1.5 versus Docker's repository.** Features need 29.5+ (`--net=host` semantics) or 29.8+ (pasta+pesto).
6. **Debian 13 AppArmor user-namespace mediation:** does it affect rootful-Docker nesting (A1/C9) or RootlessKit? (T-33, user report only)
7. **VS Code precedence** when both `.devcontainer/devcontainer.json` and `.devcontainer.json` exist, and of `repositoryConfigurationPaths` against an in-repository config.
8. **A7, if ever revisited:** host ownership of passthrough writes, the VMM's host identity, and the Debian tarball path.
9. **A10:** ECI subscription requirement and admin-lock mechanics on Linux.
10. **Docker docs versus source on `CLONE_NEWUSER` (section 1):** confirm on the target Engine with battery K2 (record the allowed syscall set).

---

## 7. K=3 dry check: query log (Family A, in-container or agent-boundary candidates)

"New" means a mechanism or product not already in FINDINGS-W1 or W2. The counter resets on any new result.

| # | Query (verbatim) | New? | What surfaced | Dry counter |
|---|---|---|---|---|
| Q1 | `run docker inside devcontainer without --privileged rootless alternative 2026` | **Yes** | Per-container user-namespace approach (OpenShift Dev Spaces with crun, T-32), leading to A9. Also Coder docs (Sysbox, rootless Podman: known). | 0 |
| Q2 | `AI coding agent sandbox Linux isolate agent run containers inside microVM open source devcontainer` | **Yes** | microsandbox, agentkernel, "Brig" (LinkedIn post, unverifiable) → A11 | 0 |
| Q3 | `container-in-container unprivileged nested runtime user namespace "without privileged" Podman Docker new project` | No | Red Hat nested-Podman material: corroborates the A1/A6 flags (T-9, T-35) | 1 |
| Q4 | `microsandbox libkrun docker inside sandbox Linux rootless KVM` | **Yes** (follow-up) | containerd nerdbox (libkrun shim) → A11; likely the sbx VMM | 0 |
| Q5 | `devcontainer hardening untrusted code VS Code isolate host user namespace per-container userns docker 29` | **Yes** | Docker Desktop ECI → A10. Also H5 corroboration: repo-controlled lifecycle commands, `task.allowAutomaticTasks` (T-34, community). | 0 |
| Q6 | `nested containers unprivileged "user namespaces" developer workspace isolation runtime alternative to sysbox gvisor 2026` | No | Sysbox, ECI (now known), gVisor rootless, Gitpod rootless workspaces (a RootlessKit/A1 variant on Kubernetes) | 1 |
| Q7 | `"docker-in-docker" secure alternative CI dev environment no privileged mode kernel user namespace runtime comparison` | No (Family A) | Rootless DinD, Podman, Kaniko/Buildah, Sysbox: all known. Testcontainers Cloud is a B3 instance; flagged to W2, not Family A. | 2 |
| Q8 | `sandbox coding agent filesystem write boundary host Linux container VM comparison bubblewrap firecracker kata gvisor devcontainer` | No | bubblewrap/Landlock (OS sandbox = prior node #269; cannot host nested POCs); Docker Sandboxes isolation page (A7) | **3: dry** |

**K=3 is met for Family A at Q6–Q8.**
- Limits: a single search engine and English-language results. "New" is judged against W1/W2 by mechanism.
- The N ≥ 2 corroboration rule for the leading candidate is a synthesis matter and is not assessed here.

---

## 8. Sources (D14; all accessed 2026-12-04)

| id | type | ref | title | author | org | year | surface |
|---|---|---|---|---|---|---|---|
| T-1 | repo | https://github.com/moby/profiles/blob/main/seccomp/default.json | moby default seccomp profile (last commit 9ee3204f0d0c, 2026-11-10) | | Moby project | 2026 | active-dev |
| T-2 | repo | https://github.com/moby/profiles/blob/main/seccomp/default_linux.go | moby default seccomp profile generator (clone mask incl. CLONE_NEWUSER) | | Moby project | 2026 | active-dev |
| T-3 | docs | https://docs.docker.com/engine/security/seccomp/ | Seccomp security profiles for Docker (= W1 S-2; undated) | | Docker | | products |
| T-4 | repo | https://github.com/podman-container-tools/container-libs/blob/main/common/pkg/seccomp/seccomp.json | Podman/containers default seccomp profile (commit dadba8bfe851, 2026-11-02; former containers/common archived) | | podman-container-tools | 2026 | active-dev |
| T-5 | docs | https://docs.docker.com/engine/security/rootless/ | Rootless mode (= W1 S-1) | | Docker | | products |
| T-6 | docs | https://docs.docker.com/engine/security/rootless/tips/ | Rootless mode tips (cgroup delegation, ports, linger) | | Docker | | products |
| T-7 | docs | https://docs.docker.com/engine/security/rootless/troubleshoot/ | Rootless mode troubleshooting (network drivers, --net=host since 29.5, AppArmor, storage) | | Docker | | products |
| T-8 | product | https://packages.debian.org/trixie/ | Debian trixie packages: uidmap 1:4.17.4-2+deb13u1; passt 0.0~git20250503.587980c-2+deb13u1; slirp4netns 1.2.1-1.1; rootlesskit 2.0.2-2; dbus-user-session 1.16.2-2; fuse-overlayfs 1.14-1; podman 5.4.2+ds1-2; systemd-container 257.13-1~deb13u1; docker.io 26.1.5+dfsg1-9+deb13u1; acl 2.3.2-2 | | Debian | 2026 | products |
| T-9 | blog | https://www.redhat.com/en/blog/podman-inside-container | How to use Podman inside of a container (= W1 S-10) | Walsh; Mohnani | Red Hat | 2021 | products |
| T-10 | docs | https://code.visualstudio.com/remote/advancedcontainers/docker-options | Alternate ways to install Docker (Podman as dockerPath; dated 2026-11-25) | | Microsoft | 2026 | products |
| T-11 | docs | https://code.visualstudio.com/remote/advancedcontainers/develop-remote-host | Develop on a remote Docker host (= W1 S-34; dated 2026-11-25) | | Microsoft | 2026 | products |
| T-12 | product | https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers | Dev Containers extension v0.487.0 package manifest (setting scopes; dockerArgs, dockerSocketPath) | | Microsoft | 2026 | products |
| T-13 | standard | https://containers.dev/implementors/json_reference/ | Dev Container metadata reference (initializeCommand, updateRemoteUserUID, runArgs) | | Development Containers Specification | | products |
| T-14 | docs | https://code.visualstudio.com/docs/devcontainers/create-dev-container | Create a Dev Container (config locations; Repository configuration folders; dated 2026-12-02) | | Microsoft | 2026 | products |
| T-15 | docs | https://code.visualstudio.com/docs/devcontainers/attach-container | Attach to a running container (attached-config property subset; dated 2026-12-02) | | Microsoft | 2026 | products |
| T-16 | repo | https://github.com/devcontainers/cli/blob/main/src/spec-node/devContainersSpecCLI.ts | devcontainer CLI (--config, --override-config; npm 0.91.0, 2026-11-20) | | Development Containers Specification | 2026 | active-dev |
| T-17 | docs | https://docs.podman.io/en/latest/markdown/podman-system-connection-add.1.html | podman-system-connection-add | | Podman project | | products |
| T-18 | docs | https://docs.podman.io/en/latest/markdown/podman-run.1.html | podman-run (--userns=keep-id, --userns=auto, unmask) | | Podman project | | products |
| T-19 | docs | https://docs.docker.com/ai/sandboxes/install/ | Docker Sandboxes install (Ubuntu 24.04+, KVM, sign-in) | | Docker | | products |
| T-20 | docs | https://docs.docker.com/ai/sandboxes/architecture/ | Docker Sandboxes architecture (= W1 S-35) | | Docker | | products |
| T-21 | docs | https://docs.docker.com/ai/sandboxes/faq/ | Docker Sandboxes FAQ (sign-in, telemetry, pricing) | | Docker | | products |
| T-22 | docs | https://docs.docker.com/ai/sandboxes/configuration/environment-files/ | Docker Sandboxes environment files (experimental; keep outside mounts; host-command approval) | | Docker | | products |
| T-23 | docs | https://docs.docker.com/ai/sandboxes/usage/ | Docker Sandboxes usage (clone mode, direct mount) | | Docker | | products |
| T-24 | docs | https://docs.docker.com/ai/sandboxes/security/isolation/ | Docker Sandboxes isolation (direct mount "no boundary"; per-VM engine) | | Docker | | products |
| T-25 | repo | https://github.com/docker/sbx-releases | sbx releases (v0.55.0 2026-11-30; assets ubuntu2404/2604 deb, rockylinux8 rpm, linux tarball; repo created 2026-03-03) | | Docker | 2026 | active-dev |
| T-26 | repo | https://github.com/containerd/nerdbox | nerdbox: containerd runtime shim with VM isolation (experimental; libkrun ≥1.18; v0.2.7 2026-10-27) | | containerd | 2026 | active-dev |
| T-27 | docs | https://docs.docker.com/enterprise/security/hardened-desktop/enhanced-container-isolation/ | Enhanced Container Isolation | | Docker | | products |
| T-28 | docs | https://docs.docker.com/desktop/setup/install/linux/ | Install Docker Desktop on Linux (Debian listed; KVM VM; contexts) | | Docker | | products |
| T-29 | repo | https://github.com/superradcompany/microsandbox | microsandbox (libkrun microVM sandboxes; seen via search excerpt, not fetched) | | | | active-dev |
| T-30 | docs | https://docs.rs/crate/agentkernel/latest | agentkernel 0.18.1 (seen via search excerpt, not fetched) | | | | active-dev |
| T-31 | blog | https://www.docker.com/blog/why-microvms-the-architecture-behind-docker-sandboxes/ | Why MicroVMs: The Architecture Behind Docker Sandboxes (search excerpt: custom VMM, not Firecracker; not fetched) | | Docker | | products |
| T-32 | blog | https://developers.redhat.com/articles/2024/12/02/enable-nested-containers-openshift-dev-spaces-user-namespaces | Enable nested containers in OpenShift Dev Spaces with user namespaces (search excerpt) | | Red Hat | 2024 | products |
| T-33 | repo | https://gitlab.torproject.org/tpo/applications/torbrowser-launcher/-/commit/692e28a11b8f99b752063287a537e62af98b87b9 | torbrowser-launcher commit noting Debian trixie AppArmor userns mediation (search excerpt; user report) | | Tor Project | | adjacent |
| T-34 | docs | https://watcher-docs.apolloresearch.ai/client/devcontainer-hardening | Devcontainer hardening (community; search excerpt) | | Apollo Research | | adjacent |
| T-35 | docs | https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/html/building_running_and_managing_containers/running-podman-with-less-privileges | RHEL 10: Running Podman with less privileges (search excerpt) | | Red Hat | | products |

Unimatrix (context, not sources): #269, #275 (wfh-007, `claimed`). Not re-queried this pass.
