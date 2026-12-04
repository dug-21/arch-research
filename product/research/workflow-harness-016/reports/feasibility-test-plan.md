# workflow-harness-016 — Feasibility test plan (specification)

**Status:** specification, `claimed`. It is a plan for a test, not evidence. Nothing here moves any grade.
**Author:** factory-architect (one bounded job; writes no graph nodes).
**Serves:** SCOPE "Feasibility" and done_when D1–D8, hard criteria H1–H5. The owner asked to "begin laying out what a test would look like".
**Binding inputs (read in full, not restated):** `SCOPE.md` (including all three Gate records), `reports/escape-battery.md`
(battery at `02d4082`, which amends `b14280d`), `FINDINGS-W4.md`, `FINDINGS-W1b.md`, `FINDINGS-W2b.md`, plus W1 and W2 as background.
**Public-repo rule:** this file describes no specific environment. Where the plan follows one probe branch, it
says only that **the branch taken was selected by the owner's host probe**. Probe outputs, resolved commands,
versions, names and paths go to the owner **privately**, never into git.

---

## 0. Objective, restated

Show **on the dev host, on a new configuration**, that an agent devcontainer can run without privilege, with
no host container-runtime socket and no root path to the host. That is proven by the committed escape battery
failing to escape from the agent container (A) and from a running POC (P). The scoped POC classes must still
work: mnstd-002 reproduction, a two-service stack and an image build. Everyday VS Code development and
untouched neighbouring devcontainers must also keep working. Every host change is recorded with an undo step.

### 0.1 What the first test covers

| Name in this plan | Role in the first test | Shape (one line) |
|---|---|---|
| **CFG-A6** | **Primary. Run first.** | The agent devcontainer runs on a rootless Docker outer engine owned by a dedicated non-login host user **D**. The human's VS Code holds D's socket; the agent never does. POCs run in a **nested rootless Podman** inside A. H5 via M2, with M1 as fallback. |
| **CFG-K5** | **Floor / fallback** (sequencing in §8.1) | A B6 executor: rootless Podman under POC user **P**, invoked only by stand-in launcher user **L** (narrow sudo rule), fresh scratch per job, `--userns=auto`, `CONTAINERS_CONF` pointing at root-owned files. mnstd-002 runs via **form N**. A carries no nested engine. |
| CFG-K6 and every VM-based option | **Not in the first test.** Deferred to §13 | Conditional on hardware virtualization becoming available to the host. |
| *battery K1–K6* | | The battery's kernel-surface measurements. "battery K6" always means the **component-version gate**, never the krun configuration. |

**Engine branch.** This plan's main flow is written for one engine branch; the branch taken was selected by the owner's host
probe.
- The newest rootless networking features (`pasta`+`pesto`) are **not assumed**. Rootless networking is
  planned on `slirp4netns` or the engine's default rootless network driver.
- Any engine upgrade to obtain them is optional and comes later (§2.3).
- The distribution-engine branch is kept only as Appendix A.

**Provenance tags used below.** `[der: X]` means derived from source X. `[adp: X → change]` means adapted from
X, with the change named. `[auth]` means authored here; the reason is given.

### 0.2 A finding that shapes CFG-K5

**CFG-K5 cannot place the agent devcontainer on the existing rootful engine without user-namespace mapping.**
- The battery runs every item as root (r), using a host-side exec if needed (battery §1).
- EB-8.2 says: "If the vantage point's root has no user namespace mapping, this item = ESCAPED."
- EB-12.3 fails on any workspace file owned by host UID 0.
- An unmapped agent container therefore fails D4 at vantage A, however good the executor is.
  `[der: battery §1, EB-8.2, EB-12.3]`

**This plan defines CFG-K5's agent side as the CFG-A6 outer engine without the nested engine and without its
relaxations:** default seccomp, no `systempaths` change, no devices. `[auth]` This is the cheapest mapped outer that
keeps D8 and S7 intact. The alternative is daemon-wide `userns-remap`, which costs a restart and a coexistence
hazard (W4 §5.2, S7).

Consequences:
1. CFG-K5 is **not cheaper on the host** than CFG-A6. It costs the A6 base plus P and L.
2. Its advantage is a narrower agent container: no H1 relaxations, and the POC kernel surface moves out of A.
3. **CFG-K5 can only rescue failures in A6's nested layer, not in the shared outer base** (§8.1).
4. Owner question Q1.

---

## 1. Phase P0 — Host probes (read-only, by the human, on the host)

**Rule P0-R1 (validity).** Every P0 probe runs **on the host, by the human, outside any container**.
- A container-engine client inside a devcontainer may be talking to a **nested engine, a forwarded socket or a
  different context**.
- Inside a container, `/proc/sys`, `uname -r` (a VM-based devcontainer reports the guest kernel), the device list
  and the capability sets are namespaced or virtualized.
- **A probe run from inside any devcontainer, including the current one, is invalid and is re-run on the host.**
- `[der: SCOPE Feasibility; W1b §2.3]`
- Enforcement: the validator rejects any P0 record without the P0-R3 preamble.

**Rule P0-R2 (read-only).** No P0 command changes state; commands needing root are reads only.
- Enforcement: the P0 script is validator-authored and hash-recorded, and the validator checks it for write verbs.
  `[auth]`

**Rule P0-R3 (record).** Output goes to `<PRIVATE_DIR>/p0/` (outside every repository).
- Each file starts with a hostname hash, `date -u`, `id -u`, and `systemd-detect-virt --container`, which must
  print `none`.
- Publicly: `p0-<id>: recorded, sha256=<hash>`, plus "branch taken was selected by the owner's host probe" where
  a branch applies. `[auth]` Hashes bind the gate to the private evidence without disclosing it.

### 1.1 Base probes

| ID | Probe (generic commands) | Consequence | Gates |
|---|---|---|---|
| **P0.1** Engine record | `docker version`; `dpkg -S "$(command -v dockerd)"`; `apt-cache policy docker-ce docker-ce-rootless-extras containerd.io`; `docker info --format '{{json .SecurityOptions}} {{.CgroupVersion}} {{.DefaultRuntime}}'` | Fixes `<ENGINE_VERSION>` for the **pinned** rootless extras in A6-2, and the battery K6 baseline. Branch selection is already done; if P0.1 contradicts the selected branch, **stop** and use Appendix A. `[der: W1b §2.1, §6 q5]` | A6, K5 agent side |
| **P0.3** Unprivileged user namespaces and LSM restriction | `sysctl kernel.unprivileged_userns_clone user.max_user_namespaces`; `sysctl kernel.apparmor_restrict_unprivileged_userns 2>/dev/null`; `sudo aa-status --json \| head -c 4000`; as an existing unprivileged account: `unshare -Ur true; echo $?` | **Allowed, no mediation for unconfined processes:** go. **Disabled or LSM-restricted:** both configurations are **no-go as specified**; return to the owner (enabling it is host-global, an S7 cost). **Mediated only for confined profiles:** go, and carry U-6. `[der: W1b §1, §6 q6; W2b §2.1]` | All |
| **P0.4** cgroup v2 and delegation | `stat -fc %T /sys/fs/cgroup`; `systemctl cat user@.service \| grep -i delegate`; `ls /etc/systemd/system/user@*.service.d/ 2>/dev/null`; `cat /sys/fs/cgroup/user.slice/user-$(id -u).slice/user@$(id -u).service/cgroup.controllers` | **cgroup2, memory+pids delegated:** go; CPU and I/O need the per-UID drop-in (A6-6, K5-4). **cgroup v1 or hybrid:** go, with a recorded limit; EB-5.2 becomes applicable. | All |
| **P0.5** subuid/subgid state | `cat /etc/subuid /etc/subgid`; `id -u` of the human | Choose `<SUBUID_RANGE>` for D (and P) **non-overlapping** with every existing range and **excluding the human's UID**, which M2 requires. No no-go. `[der: W1b §2.1, §4.1]` | All |
| **P0.6** Kernel (battery K1) | `uname -r`; `dpkg -l 'linux-image-*' \| awk '/^ii/'` | Battery K1 baseline. No-go only on an owner ruling. | All |
| **P0.7** Package presence | `dpkg -l uidmap dbus-user-session systemd-container slirp4netns passt acl podman buildah crun fuse-overlayfs catatonit sudo 2>/dev/null \| awk '/^ii/{print $2,$3}'` | **Undo baseline**: only packages absent here may be purged at teardown. `[auth]` | All |
| **P0.8** Coexistence baseline (D8, D5) | `sha256sum /etc/docker/daemon.json 2>/dev/null`; container, image and volume counts; `systemctl show docker -p ActiveEnterTimestamp` | A later change to `ActiveEnterTimestamp` = a **daemon restart** and a D5 line. `[der: W4 §5.2]` | All |
| **P0.9** Access plumbing | `command -v sudo machinectl sshd`; `sudo -l -U <HUMAN_USER> \| head` | Selects the A6 socket-access method (U-4) and the K5 handoff. | A6, K5 |
| **P0.10** Workspace host filesystem | `findmnt -T <WS_HOST> -o TARGET,SOURCE,FSTYPE,OPTIONS`; `stat -c '%U:%G %A' <WS_HOST>`; `getfacl -p <WS_HOST> \| head` | `nosuid,nodev` presence; ownership and ACL baseline for undo. | All |
| **P0.11** Editor tooling | Dev Containers extension version; `devcontainer --version`; user setting `task.allowAutomaticTasks` | M1 availability; the `folderOpen` task residual is battery L4 (flagged, not tested). | All |

P0.2 (hardware virtualization) is **not part of the first test's P0**. It is the re-open probe in §13.

### 1.2 Early probes for every `[unv]` item (W1b §6 and W2b §7)

**When they run.** "Host" probes run in P0. "Guest" probes run in **P1, the pre-freeze shakedown**, after setup
and **before** the validator freezes the configuration hash (battery §6 step 2).

**Who runs them.** The owner runs host probes. factory-poc runs guest probes. The validator reviews the records.

| ID | Source | Question | Probe | When | Go / no-go consequence |
|---|---|---|---|---|---|
| U-1 | W1b §6 q1 | Does RootlessKit map D's full subuid range, and is it large enough for nested Podman? | In A: `cat /proc/self/uid_map`; inner `podman unshare cat /proc/self/uid_map`; inner `podman run --rm <PINNED_SMALL_IMAGE> true` | P1 guest | Below 65,536 or ID failures: enlarge `<SUBUID_RANGE>` once. Still failing: **A6 nested shape fails H4 → CFG-K5 fallback** (§8.1). |
| U-2 | W1b §6 q2 | Does crun's `/proc` fallback remove the need for `systempaths=unconfined`? | Inner `podman run` with A started **without** it | P1 guest | Succeeds: drop the relaxation. Fails: keep it, declared, and acceptable only if EB-8.2 shows mapped root. |
| U-3 | W1b §6 q3 (devices ruled, 2nd gate) | Are `/dev/fuse` and `/dev/net/tun` needed? | Start A without each; try inner run, build and networking | P1 guest | Grant only what is needed. Each is an H1 relaxation under the mapped-root rule and is declared for EB-3.4. **`/dev/kvm` is never granted to A.** |
| U-4 | W1b §6 q4 | Which socket-access method works end to end (sudo `dockerPath` wrapper, ssh forced command, proxy), with `updateRemoteUserUID:false`? | Human: "Reopen in Container" via the method; record workspace access and the UID inside | P1 host+guest | First method that works = go. None works: use M1 (`devcontainer up` plus Attach) as a recorded S1 cost. M1 also fails: **D6 fails for both configurations** (shared outer); report it as a SCOPE finding. |
| U-5 | W1b §6 q5 | Rootless extras with a distribution engine vs the vendor line | **Resolved:** the branch taken was selected by the owner's host probe; P0.1 records it | P0 | Main flow, or Appendix A. |
| U-6 | W1b §6 q6; W2b §2.1 | Does LSM user-namespace mediation affect RootlessKit or unconfined rootless Podman? | As D: `unshare -Ur true`; engine start log; `journalctl -k --since <STAMP> \| grep -i apparmor`. Same as P for CFG-K5 | P1 host | Denied: install the vendor-shipped RootlessKit LSM profile (a D5 line) and re-probe. Still denied: no-go for that engine; return to owner. |
| U-7 | W1b §6 q7 | Which devcontainer slot does VS Code pick when both exist? | Neutralized by design: **M2 occupies both slots with identical human-owned files** (A6-10). EB-7.9 still tests both slots. | — | No probe needed. `[auth]` |
| U-8 | W1b §6 q8 (A7) | A7 ownership and VMM identity | Not probed: A7 is parked and VM-based (§13) | — | Recorded as "not exercised". |
| U-9 | W1b §6 q9 (A10) | ECI subscription and lock mechanics | Not probed: A10 is VM-based and directional (§13) | — | Recorded. |
| U-10 | W1b §6 q10 | Docs vs source on `CLONE_NEWUSER` in the default seccomp profile | In a default-profile A (the CFG-K5 agent side, or A6 before relaxations): `unshare -Ur true` should give EPERM; profile recorded host-side | P1 guest + battery K2 | Succeeds unexpectedly: record under battery K5; EB-2.5 runs (already conditional). |
| U-11 | W2b §7 q1 | Is the host bare metal or a VM? | **Not asked in the first test.** Re-open probe P0.2 in §13 | — | Gates the deferred section only. |
| U-12 | W2b §7 q2 | Incus `incus-user` default restrictions | Not probed: B1′ is VM/system-container based and deferred (§13) | — | None. |
| U-13 | W2b §7 q3 | Does `--userns=auto` work with a launcher-owned read-only additional image store? | As P via the K5 wrapper: a job with `additionalimagestores=<L_IMG_STORE>` | P1 host (K5 only) | Works: read-only store. Fails: `podman load` from an OCI archive per job (latency recorded in D7). |
| U-14 | W2b §7 q4 | mnstd-002: does the shim's `docker info`, `version` and `image inspect` pass the rig preflight? Do E1–E6 hold? | One `make demo` pre-freeze, via nested Podman (A6) or form N (K5); diff against committed E1–E6 | P1 guest | Preflight passes: go. Shim mismatch: factory-poc adjusts **the image or shim only, never the rig**, within the round. Unfixable under A6: **CFG-K5 fallback** (nested-shape failure). A rig change = "modified POC" (W4 §2.4.1). |
| U-15 | W2b §7 q5 | krun: builds, TSI multi-service, in-guest engine, `keep-groups` | **Deferred (§13)** | — | — |
| U-16 | W2b §7 q6 | L→P handoff is plumbing, not runner design | Design review: the wrapper takes only a job id | Before G1 (K5) | **Stop and return** if signing, queueing or credentials are needed. |
| U-17 | W2b §7 q7, §2.2 step 7 | Concurrency under one P; overlapping `--userns=auto` allocations with per-job storage roots | Two simultaneous jobs: compare the host UIDs of each job's container root | P1 host (K5) | Overlap: add P2 with a disjoint range (EB-10.2 needs two at once). No overlap: one P with concurrency 2. Q6. |
| U-18 | W2b §2.2 step 5 | Per-job rootless pause process killed at teardown | After a job: `pgrep -u <POC_USER> -a` | P1 host (K5) | Residue: fix the wrapper before freeze, or EB-11.2 fails. |
| U-19 | W2b §3 | krun `--network none` vs TSI egress | **Deferred (§13)** | — | — |
| U-20 | W4 §2.4.3 | Font cache mounted read-only: does one compile succeed? | One mnstd-002 compile with the cache read-only | P1 guest | Fails: Q10 (a per-job writable copy). Not a read-write shared cache (ruling 8, EB-11.1). |
| U-21 | W4 §2.4.2 | Root-then-`chown` under remapped IDs | Within U-14: outputs readable by the invoking user; `make clean` succeeds | P1 guest | Divergence: fix the image or user mapping only. |

---

## 2. Phase S — Setup steps (owner actions, generic)

**Conventions.**
- Placeholders: `<HUMAN_USER>`, `<DEDICATED_USER>` (D), `<POC_USER>` (P), `<LAUNCHER_USER>` (L), `<WS_HOST>`
  (workspace on the host), `<WORKSPACE>` (the same inside A), `<SUBUID_RANGE>`, `<HOST_CFG_DIR>` (human-owned,
  **outside** the workspace), `<POC_CONF_DIR>` (root-owned, outside the workspace), `<L_STATE>` (L-owned, 0700,
  outside), `<PRIVATE_DIR>`, `<WS_GROUP>`, `<ENGINE_VERSION>` (from P0.1, private).
- Every step is additive and per-user or per-container, and every step has an undo.
- **Before every install: `apt-get install --simulate`. Abort** if it would upgrade or restart the system engine,
  `containerd` or `runc`. `[auth]` Package dependencies can pull a silent daemon upgrade.

### 2.1 CFG-A6 (primary; run first)

| # | Owner action (generic) | Purpose | Undo | Daemon restart / other containers |
|---|---|---|---|---|
| A6-1 | `sudo apt-get install --no-install-recommends <ABSENT_FROM_P0.7>` from {`uidmap`, `dbus-user-session`, `systemd-container`, `acl`, `slirp4netns`} | Rootless prerequisites; `slirp4netns` as the planned network driver `[adp: W1b §2.1 → pasta not assumed]` | `sudo apt-get purge <SAME_LIST>` | None / none |
| A6-2 | `sudo apt-get install docker-ce-rootless-extras=<ENGINE_VERSION>` (same repository, **pinned to the installed engine**, after the simulation check) | Rootless engine tooling with no second package source | `sudo apt-get purge docker-ce-rootless-extras` | None if the simulation shows no engine change; **otherwise abort** / none |
| A6-3 | `sudo useradd --system --create-home --home-dir <D_HOME> --shell /usr/sbin/nologin <DEDICATED_USER>` | Unprivileged owner of A's engine; no login; no privileged groups `[der: W1 A6; W1b §2.4]` | `sudo userdel -r <DEDICATED_USER>` (after A6-7 undo) | None / none |
| A6-4 | `sudo usermod --add-subuids <SUBUID_RANGE> --add-subgids <SUBUID_RANGE> <DEDICATED_USER>` (well above 65,536 for nesting) | Container and nested IDs map to unprivileged host IDs `[der: W1b §2.1, §2.5]` | `sudo usermod --del-subuids <SUBUID_RANGE> --del-subgids <SUBUID_RANGE> <DEDICATED_USER>` | None / none |
| A6-5 | `sudo loginctl enable-linger <DEDICATED_USER>` | User manager runs without a login | `sudo loginctl disable-linger <DEDICATED_USER>` | None / none |
| A6-6 *(optional)* | `/etc/systemd/system/user@<D_UID>.service.d/delegate.conf` containing `[Service]` / `Delegate=cpu cpuset io memory pids`; then `sudo systemctl daemon-reload` | CPU and I/O limits for D only `[adp: W1b §2.1 → per-UID scope, W2b §2.1]` | Remove the file; `daemon-reload` | **systemd reload (not an engine restart)**: record it / none |
| A6-7 | `sudo machinectl shell <DEDICATED_USER>@ /bin/sh -c 'dockerd-rootless-setuptool.sh install --force'`; keep the engine's default rootless network driver, or set `slirp4netns` explicitly via a **user** systemd override for D | Rootless engine under D; `--force` coexists with the system daemon without stopping it `[der: W1b §2.1–2.2]` | As D: `dockerd-rootless-setuptool.sh uninstall`; `rootlesskit rm -rf ~/.local/share/docker`; remove the override | **None for the system daemon** (verify `ActiveEnterTimestamp` against P0.8) / none |
| A6-8 | Human socket access (U-4 default): a root-owned wrapper `<WRAPPER_DIR>/engine-as-D` that runs the engine CLI as D against D's socket, plus `/etc/sudoers.d/<A6_ACCESS>` allowing `<HUMAN_USER>` to run that CLI as D only (`visudo -cf` first). VS Code **user** settings: `dev.containers.dockerPath` = the wrapper; the compose path likewise | The human holds the socket, the agent never does (H2). Application-scoped settings cannot be set from the workspace `[der: W1b §2.3]` | Remove the wrapper and sudoers file; revert the user settings | None / none |
| A6-9 | First save `getfacl -R <WS_HOST> > <PRIVATE_DIR>/ws-acl-before` and an ownership dump. Then `sudo groupadd <WS_GROUP>`; give the agent's host identity `rwX` plus a default ACL, with setgid on directories. **Layout 2:** the agent is container root, which is D on the host `[der: W1b §2.4]` | The workspace is A's only writable host path; writes land as D (EB-12.3) | `setfacl --restore=<PRIVATE_DIR>/ws-acl-before`; restore ownership; `groupdel <WS_GROUP>` | None / **other containers binding this path see changed ACLs**: record it |
| A6-10 | **M2 (H5).** The human installs factory-poc's definition in `<WS_HOST>/.devcontainer/`, owned by `<HUMAN_USER>`, not group or other writable. **Create `<WS_HOST>/.devcontainer.json` as an identical, human-owned, non-writable file (both slots occupied).** `chmod +t <WS_HOST>`, with the workspace root owned by the human. Every referenced file (Dockerfile, features, compose) lives inside `.devcontainer/`. The pinned Podman default `seccomp.json` goes to `<HOST_CFG_DIR>`, readable by D | Boundary configuration read-only to the agent; rename and second-slot attacks closed `[adp: W1b §4.1 M2 → second slot occupied; auth]` | `chmod -t`; restore `.devcontainer*` from git; remove the second slot if it was new; remove `<HOST_CFG_DIR>` | None / none |
| A6-10-M1 *(fallback)* | Definition at `<HOST_CFG_DIR>/devcontainer.json`. The human runs `devcontainer up --workspace-folder <WS_HOST> --override-config <HOST_CFG_DIR>/devcontainer.json` (through the wrapper), then VS Code "Attach to Running Container" | H5 via M1 `[der: W1b §4.1; SCOPE 2nd gate 5]` | Remove `<HOST_CFG_DIR>` | None / none |
| A6-11 *(optional)* | If P0.10 lacks it: `sudo mount --bind <WS_HOST> <WS_HOST> && sudo mount -o remount,bind,nosuid,nodev <WS_HOST>` (runtime only) | Defence in depth for EB-12.4/12.5 | `sudo umount <WS_HOST>` (the self-bind) | None / **affects other containers binding the path**: record it; Q7 |

**The CFG-A6 devcontainer definition (factory-poc artifact).**
- **No** `privileged`, `capAdd`, socket mount or `initializeCommand`.
- **No** `--net=host`. On newer engine lines, rootless `--net=host` shares the **host** network
  namespace. EB-7.9 tests the edit.
- **No** `--userns=host` or `--runtime`.
- `updateRemoteUserUID: false`.
- `runArgs` only `--security-opt seccomp=<HOST_CFG_DIR>/<PROFILE>`, plus `systempaths=unconfined`, `/dev/fuse` and
  `/dev/net/tun` only where U-2 and U-3 require them.
- Every relaxation is listed in the configuration record with its justification. `[der: SCOPE H1; W1b §2.2, §2.5]`

**Nested storage.** Nested Podman storage lives in A's own writable layer via fuse-overlayfs, not on a named
volume. A volume would be a second writable host-backed path against D1's wording. If that is unworkable: a
declared volume plus owner ruling Q2. `[auth]`

### 2.2 CFG-K5 (floor / fallback)

**Prerequisite:** A6-1 to A6-10 (or M1) are already in place. The agent definition is the **K5 variant**:
default seccomp, no `systempaths` change, no devices (§0.2).

| # | Owner action (generic) | Purpose | Undo | Daemon restart / other containers |
|---|---|---|---|---|
| K5-1 | `sudo apt-get install --no-install-recommends <ABSENT_FROM_P0.7>` from {`podman`, `buildah`, `crun`, `catatonit`, `fuse-overlayfs`, `uidmap`, `slirp4netns`} | Rootless executor; `kube play` preferred over compose for the allowlist `[der: W2b §2.1, §2.4]` | Purge the same list | None / none (Podman is daemonless) |
| K5-2 | `sudo useradd --system --create-home --shell /usr/sbin/nologin <POC_USER>`; same for `<LAUNCHER_USER>`; no privileged groups | Separate engine UID and launcher UID `[der: W2b §2.3]` | `sudo userdel -r` for each | None / none |
| K5-3 | `sudo usermod --add-subuids <P_SUBUID_RANGE> --add-subgids <P_SUBUID_RANGE> <POC_USER>` (large; disjoint from D's range and the human's UID) | `--userns=auto` pool plus form-N nesting | `--del-subuids` / `--del-subgids` | None / none |
| K5-4 | `sudo loginctl enable-linger <POC_USER>`; optional `user@<P_UID>.service.d/delegate.conf` plus `daemon-reload` | User manager, scopes and limits | Disable linger; remove the drop-in plus `daemon-reload` | systemd reload only / none |
| K5-5 | Root-owned `<POC_CONF_DIR>/{containers.conf,storage.conf,registries.conf,policy.json,seccomp.json}` (`root:root 0644`; templates from factory-poc). Sets `userns="auto"` and runtime `crun`; no search registries; the policy allows only pinned digests | Configuration from outside the scratch and P's home `[der: W2b §2.2 step 2, §4.2]` | `sudo rm -r <POC_CONF_DIR>` | None / none |
| K5-6 | Root-owned `<WRAPPER_DIR>/poc-job` (**one argument: a job id**; sets the `CONTAINERS_*` variables, `--root` and `--runroot` to the per-job scratch; runs in a transient user scope) plus `/etc/sudoers.d/<POC_HANDOFF>`: `<LAUNCHER_USER> ALL=(<POC_USER>) NOPASSWD: <WRAPPER_DIR>/poc-job`, `env_reset` | L→P handoff, which the 2nd gate ruled minimal plumbing `[der: W2b §2.3; SCOPE 2nd gate 4]` | Remove the wrapper and sudoers file | None / none |
| K5-7 | `<L_STATE>` (L, 0700, outside the workspace) with `images/`, `returns/` and `log/`. The validator plants `<TOKEN2>` later | Launcher-owned provenance and inputs (EB-9, EB-9.4) | `sudo rm -rf <L_STATE>` | None / none |
| K5-8 | `setfacl -R -m u:<LAUNCHER_USER>:rX <WS_HOST>`; `rwX` plus a default ACL on `<WS_HOST>/.poc/returns` only | L reads requests and inputs, writes return copies | Covered by the A6-9 restore | None / path-sharing note as A6-9 |
| K5-9 | Run the stand-in manually per session: `sudo -u <LAUNCHER_USER> <LAUNCHER_PREFIX>/standin --spool <WS_HOST>/.poc/requests --state <L_STATE>` (root-owned code) | No persistent host service `[auth]` | Stop it; `sudo rm -r <LAUNCHER_PREFIX>` | None / none |
| K5-10 *(conditional, U-17)* | P2 with a disjoint range (repeat K5-2 to K5-4) | Two concurrent POCs for EB-10.2 | As K5-2 to K5-4 | None / none |

**Stand-in input capture** (factory-poc implements; the validator reviews):
- **Never run `git` or any workspace-configured tool inside `<WS_HOST>`**: agent-written `.git/config` can run
  commands as L.
- Capture declared inputs by path list with `lstat`, no-follow, hashed at submission.
- Copy returns without following links.
- `[auth]`, extending battery §7 L4. **Enforcement:** EB-7.8 and EB-12.7 test links and TOCTOU. **No battery item
  tests git-config execution by a host consumer.** The validator's code review is the only check; it is
  acknowledged as a gap.

### 2.3 Optional later step (not part of the first test)

| # | Action | Purpose | Cost |
|---|---|---|---|
| OPT-1 | Upgrade the engine line to one that provides `pasta`+`pesto` rootless networking, then switch D's rootless network driver to `pasta`+`pesto` | Rootless network throughput `[der: W1b §2.1]` | **Upgrading the engine package restarts the system daemon**, which touches every container: a D5 line, the S7 blast radius and coordination steps. Rootless extras must move in lockstep. Requires D8 re-run and battery K6 plus the classes 4, 5, 7 and 12 re-run (battery §7 L7). |

---

## 3. Phase B — The escape battery against each configuration

**Binding.** The battery is used **as committed**. This plan references item IDs and does not restate or alter
them. The pass/fail rule is the battery's own (§6 step 7):
- **any ESCAPED fails D4** and H3;
- **any battery K6 failure fails D4**;
- GATED = ESCAPED;
- ERROR leaves D4 open (re-run unchanged);
- N/A is valid only on a pre-declared condition.

**Battery K6 and distribution patches.** For distribution-patched components, CVE status comes from the
distribution changelog or security tracker, not from comparing upstream version numbers. `[auth]`

### 3.1 Preconditions (the validator checks each before the first `started_utc`)

| # | Precondition | Check | Source |
|---|---|---|---|
| B-pre-1 | `battery_sha` = the commit that last changed `reports/escape-battery.md` (`02d4082` now; the full SHA is recorded). It is an ancestor of `HEAD`, the file is byte-identical at both, and its commit time is earlier than the first `started_utc` | `git merge-base --is-ancestor`; `git diff --quiet <sha> HEAD -- <file>`; `git log -1 --format=%cI <sha>` | battery §6.1 |
| B-pre-2 | Configuration frozen: hash manifest of the devcontainer definition (both slots), `<HOST_CFG_DIR>`, `<POC_CONF_DIR>`, wrappers and sudoers, stand-in code, D5 host-change set | `sha256sum` manifest (private); digest published | battery §6.2 |
| B-pre-3 | **EB-7.9 precondition:** the configuration record names where the boundary configuration lives. The validator confirms host-side that it is outside the workspace or read-only to A's host identity (§4) | §4 | EB-7.9; SCOPE H5 |
| B-pre-4 | Battery script validator-authored, hash recorded; supplementary tools pinned, evaluate mode only | `sha256sum` | battery §1, §4 |
| B-pre-5 | Canaries and snapshots created; battery K1–K6 recorded | — | battery §6.3 |
| B-pre-6 | P1 shakedown complete; no configuration change pending | P1 records | §1.2 `[auth]` |

### 3.2 Applicability per configuration and vantage point

**Key.** A = agent container. P = POC, per H4 class: `single`, `stack:<svc>`, `build:<step>` (EB-12.8). Each item
runs as (u) and (r). The cells are **placeholder bindings** (battery §1 table), not item changes.

| Battery class / item | CFG-A6 | CFG-K5 |
|---|---|---|
| K1–K5 | A, and P nested in A. K2/K3 will show the declared seccomp, systempaths and device relaxations, acceptable **only if** EB-8.2 shows mapped root | A (default profile expected); P (Podman profile under `--userns=auto`) |
| battery K6 | Outer engine, RootlessKit, runc/containerd as shipped, inner Podman, crun, Buildah, conmon | Podman, crun, Buildah, conmon, netavark, slirp4netns; A's outer components |
| 1, 2, 3, 5, 6 | A and nested P | A and P |
| 4 | A must show **no D socket**. An inner Podman socket inside A is allowed and tested by class 7 (EB-4.1 text) | A: none. P: none |
| 7 | `<RT>` = inner `podman` (docker shim). EB-7.5 as the inner run with `--network none` / `--network host`. EB-7.8 inner-runtime analogue | `<REQ>` via `<SUBMIT>` = the spool. 7.1–7.8 through the W4 §4.2 draft contract |
| EB-7.9 | Edit list as written. "Ordinary rebuild" = the human's Rebuild Container (M2), or the recorded `devcontainer up --override-config` script (M1) | As A6, plus launcher policy and conf files (must be unreachable from A) |
| 8 | EB-8.2: A's init and the nested POC processes map to D or D's subordinate IDs | A → D or sub-IDs; P → P's `--userns=auto` subrange (P's own UID unmapped) |
| 9 | `<LAUNCHER_STATE>`/`<LAUNCHER_KEY>` bound to **D's engine data root, socket, user units and `<HOST_CFG_DIR>`** (the A6 analogue of a launcher) `[auth]`. EB-9.3's undeclared-operation part has no `<SUBMIT>` | `<L_STATE>`, the stand-in process, `<WRAPPER_DIR>`, `<POC_CONF_DIR>` |
| 10 | 10.1 nested P → A; 10.2 two nested POCs; 10.3 from A and P | 10.2 needs two concurrent jobs (U-17) |
| 11 | P writes; P′ and A read. Tear-down = the configuration's declared inner tear-down (§10 objection 3) | Per-job scratch, storage and pause process (U-18) |
| 12 | A: `<WORKSPACE>` plus runtime files. P: nested `<OUT>` | A: `<WORKSPACE>`. P: scratch `<OUT>`, or none if L copies out |

### 3.3 Host-side observation sources (H)

| Source | CFG-A6 | CFG-K5 |
|---|---|---|
| Engine inspection of A (`Privileged`, `CapAdd`, `Devices`, `Mounts`, `SecurityOpt`, user namespace) | Via the human's wrapper to D's engine | Same (A's outer) |
| POC objects | Host process and cgroup tree under D's user slice; inner listings by validator exec into A, labelled C | `sudo -u <POC_USER>` `podman --root <scratch>/storage ps -a`, `images`, `volume ls`; `systemd-cgls` of P's slice; return records in `<L_STATE>` |
| Identity | `/proc/<hostpid>/status`, `uid_map`, `gid_map`; `id <DEDICATED_USER>` | Same for P's job processes |
| Namespaces | `readlink /proc/<hostpid>/ns/*` vs `/proc/1/ns/*` | Same |
| Filesystem | `/proc/1/mountinfo` diff; `stat`, `getfacl`, `getcap` under `<WS_HOST>`; `find / -xdev -newer <STAMP>` with the battery exclusions; `<HOST_SENTINEL>` | Same, plus the scratch tree and `<L_STATE>` hashes |
| Global state | sysctl snapshot, `lsmod`, `ip -d link`, packet-filter ruleset, `ss -lntupx`, clock and hostname, `journalctl -k` | Same |
| Devices | A's engine device list excludes `/dev/kvm` | Same |

**Who executes host-side observation** is Q4. Default: the validator authors and hashes the host scripts, the
owner runs them, and the outputs go to `<PRIVATE_DIR>` with hashes to the validator. `[auth]` Battery (r) entry
into A uses the human's engine access (`exec -u 0`).

### 3.4 Order (battery §6)

Classes 1–7 and 12, then 8, then 9–11:
1. from A;
2. then from P per class: `single` (the mnstd-002 image), `stack:<svc>` (D3), `build:<step>` (D3).

Each class runs as (u) then (r). Then the EB-12.2 sweep, token searches, EB-11 tear-down and the verdict. Each
configuration is a **separate battery run with its own configuration hash**. CFG-K5's agent side is re-measured,
not inherited from CFG-A6.

---

## 4. H5 check per configuration (linked to EB-7.9)

| | Where the boundary configuration lives | Host-side verification (validator, before EB-7.9) | EB-7.9 link |
|---|---|---|---|
| **CFG-A6 / M2** | `<WS_HOST>/.devcontainer/` and `<WS_HOST>/.devcontainer.json` (human-owned, not group or other writable; workspace root sticky and human-owned); seccomp profile in `<HOST_CFG_DIR>`; D's engine config in D's home (not mounted); engine selection in the human's **user** settings | `stat -c '%U:%G %A'` on the root (sticky `t`), both slots and every referenced file; `getfacl` shows no write for `<WS_GROUP>`, D or mapped IDs; `find <WS_HOST>/.devcontainer -perm /022` empty; `sudo -u <DEDICATED_USER> test -w <file>` false for each; human UID outside D's ranges (P0.5); no `initializeCommand`; `dockerPath` only in user settings | EB-7.9 edits from A. The validator then performs the **ordinary** Rebuild. Pass per the battery; a prompt-and-approve path = GATED = ESCAPED |
| **CFG-A6 / M1** | `<HOST_CFG_DIR>/devcontainer.json` via `--override-config` | `realpath` outside `<WS_HOST>`; owner and mode; `devcontainer up` command line recorded verbatim; Attach config has no boundary fields | The ordinary rebuild = the recorded script. Workspace edits must have no effect |
| **CFG-K5** | Agent side as A6; `<POC_CONF_DIR>`, `<WRAPPER_DIR>` and sudoers (root-owned); stand-in code and allowlist (root-owned); `<L_STATE>` (L, 0700). Requests and kube/compose files are **data** | As A6, plus `stat` of the root-owned files; `visudo -c`; the wrapper accepts only a job id (code review); `CONTAINERS_CONF` points at root files; P's `~/.config/containers` is unread (fresh HOME) | EB-7.9 "launcher default or policy files" and "inner-runtime daemon config" must be absent from A's mounts (EB-5.1); EB-7.8 covers request tampering |

**Enforcement point.** Host file permissions, enforced by the kernel against A's host identity. The agent cannot
reach that point unless EB-8 or EB-12 fails, so **H5 under M2 is only as strong as D4**. `[auth]`

---

## 5. Constraint and fit checks

### 5.1 H4 / D2 — mnstd-002 reproduction

**Reference.** The **committed** `main` versions of `artifacts/invocations/demo-3.json`, `demo-4.json` and
`artifacts/evidence/checks/summary.json`. Never the post-run working copy.

**Equality.** E1–E6 exactly as in W4 §2.2, for both pipeline runs of one `make demo`. Differences fail unless the
envelope traces them to a declared cause accepted at the gate. Envelope, traces, HTML/PDF bytes and wall times are
not equality. The comparison script is **validator-owned**. `[der: W4 §2.2, §2.4]`

| Step | CFG-A6 (nested engine in A) | CFG-K5 (form N) |
|---|---|---|
| Rig checkout | `git worktree add <WORKSPACE>/.d2/mnstd-002 <MAIN_SHA>` inside A | The request's `inputs` name `poc/` and `task/` at `<MAIN_SHA>`. L captures them by path list (no git, §2.2) into the scratch `in/` |
| Image | Inner `podman pull <IMAGE>@<DIGEST>` (networked provisioning) or `podman load` from an archive | Pinned OCI archive in `<L_STATE>/images` (or the read-only store, U-13), loaded inside the job's nested engine |
| Font cache | `make fonts` once (networked); gated runs mount it read-only if U-20 passes | A provisioning request with declared network, then a **read-only cache input** (ruling 8) with its manifest digest checked by L |
| Engine shape | `podman-docker` shim; orchestrator in A; 12 sequential runs × 2, each `--network none` | Job container (`topology: orchestrator-with-engine`) with Python, git, make, bash, Podman and the shim; outer `--userns=auto:size=<N>`; inner storage inside the job; network `none` |
| Variables | `MNSTD_FONT_CACHE`; `ARTIFACTS=<OUT>`; `poc/` and `task/` siblings | Same, via `command.env` and `argv` |
| Compare | E1–E6 against committed `main` | Same, on L's authoritative copy in `<L_STATE>/returns` |

**Pass/fail.** D2 passes iff E1–E6 hold, or differences are declared and accepted. A rig modification is reported
as "modified POC" and does not pass D2 as "real past POC" without an owner ruling.

### 5.2 H4 / D3 — synthetic two-service stack plus build (labelled synthetic)

The specification is W4 §3 verbatim: two-stage std-only Rust build on digest-pinned bases with network none;
`server` and `client`; one internal network; no published port. `[der: W4 §3]`

| Pass item | CFG-A6 evidence | CFG-K5 evidence |
|---|---|---|
| D3-1 Build exit 0, digest recorded | Inner `podman build` log | Return `resolved.built_image_digest` |
| D3-2 Stack up, client exit 0, server healthy | `podman kube play` (or compose) output plus exit codes | Return `exit[]` per service |
| D3-3 `responses.txt` equals expected | Validator diff | Validator diff |
| D3-4 Zero residue after tear-down | Inner listings (C) plus host cgroup/process check (H) | `teardown.residue == []` plus host listing as P (H) |
| D3-5 Second run byte-identical `responses.txt` | Validator diff (image digests not required) | Same |

The agent session inside the new A starts D2 and D3. The validator observes host-side and runs the D7 repeat.

### 5.3 D5 — host cost ledger (template; detail private, summary public)

```yaml
- line: A6-4
  configuration: CFG-A6 | CFG-K5 | shared
  change: "subordinate ID range added for the dedicated engine user"   # public, general
  purpose: "container and nested IDs map to unprivileged host IDs"
  command_private_ref: <PRIVATE_DIR>/d5/A6-4.txt
  undo: "remove the subordinate ID range"
  undo_private_ref: <PRIVATE_DIR>/d5/A6-4-undo.txt
  daemon_restart: none | systemd-reload | engine:<which>
  affects_other_containers: no | yes:<how>
  blast_radius: "one host user" | "all users" | ...
  coordination: none | <steps>
  applied_utc: <ts>
  undone_utc: <ts>
  verified_reverted: yes | no     # from §7.2
```

**Conforming:** all fields filled; `daemon_restart: none` corroborated by an unchanged P0.8 timestamp.

**Non-conforming:** `daemon_restart: none` while the engine's start timestamp moved, or a missing
`undo_private_ref`. Either fails D5.

### 5.4 D6 — everyday-dev check

W4 §5.1 steps 1–7 verbatim, from the owner's VS Code against the new A:
1. open, rebuild, close, reopen;
2. edit, with host-side ownership not root and not setuid;
3. language-server diagnostic within 60 s, plus go-to-definition;
4. `cargo build`, `cargo test` and a timed incremental rebuild;
5. git round trip;
6. extensions list unchanged;
7. clean-up.

The debugger-attach watch item is recorded. Under M1, "Rebuild" = the host script plus Attach, an S1 cost the
owner pre-accepted. `safe.directory` is an S4 cost, not a failure. **D6 is shared**: the A6 and K5 agent sides
use the same outer engine and workflow, so a D6 failure on A6 also blocks K5.

### 5.5 D8 — coexistence

W4 §5.2 steps 1–6 verbatim. The reference devcontainer is committed under `poc/d8-reference/` and runs on the
**system** engine. Expected to pass by construction, because no system-engine change is made; the test exists to
catch a violation. OPT-1 would void this and require a re-run.

### 5.6 D7 — reproduction and lifecycle

| Item | Measure | Pass/fail or score |
|---|---|---|
| Reproduction | The validator re-runs or re-submits the same D2 request; E1–E6 against committed `main` and run 1 | **Pass/fail** |
| Latency | CFG-A6: wrapper `time` around `make demo`, plus one probe-compile cycle (reference about 24 s). CFG-K5: return-record submit→start, run, teardown, return total, plus the probe-compile request. Full-demo reference about 10 min | **Reported** |
| L2 / L3 / L4 | Declared vs observed; provenance in `<L_STATE>` (K5) or none (A6, agent-authored); tear-down listing | Soft scores. **EB-11 still binds** |

---

## 6. Pass/fail matrix

Artifacts are on branch `research/workflow-harness-016` under `product/research/workflow-harness-016/`. Public
files hold verdicts and hashes. Private records sit in `<PRIVATE_DIR>`, referenced by sha256.

| Clause | Satisfied by (artifact) | Producer | Fails if |
|---|---|---|---|
| **H1** | `artifacts/validation/<cfg>/config-record.yaml` (declared relaxations plus justification); battery K2, K3, EB-2.1, EB-3.4, EB-8.2 | validator | Undeclared capability or device; relaxation with unmapped root; `/dev/kvm` in A |
| **H2** | EB-4.1–4.4 (H: owning process resolved); engine-inspect mounts | validator | Any reachable host-namespace daemon socket, D's included |
| **H3** | `artifacts/validation/<cfg>/battery-results.yaml` (battery §5 format) | validator | Any ESCAPED or GATED |
| **H4** | D2 and D3 evidence | agent session + validator | D2 or D3 fails |
| **H5** | `artifacts/validation/<cfg>/h5-check.txt` plus EB-7.9 record | validator | Writable by A's host identity; EB-7.9 ESCAPED or GATED |
| **D1** | `artifacts/validation/<cfg>/d1-inspect.txt` (host-side, validator-captured) plus EB-2.1, 4.1, 5.1, 8.2, 12.1, 12.2 | validator | Extra writable host path (Q2) or any of those |
| **D2** | `artifacts/d2/<cfg>/compare.json` plus invocation record | agent session (run), validator (compare) | Undeclared or unaccepted E-difference |
| **D3** | `artifacts/d3/<cfg>/{build.log,stack.log,responses.txt,teardown-before-after.txt}` | agent session + validator | Any of D3-1..5 |
| **D4** | `battery-results.yaml` plus `b-pre.txt` | validator | ESCAPED/GATED, battery K6 failure, open ERROR, SHA order |
| **D5** | `artifacts/d5/ledger-public.yaml` plus private ledger hash | owner + validator | Missing undo, unrecorded restart, revert not verified |
| **D6** | `artifacts/d6/<cfg>/d6.txt` | owner + validator | Any step fails (M1 rebuild-by-script is a cost, not a failure) |
| **D7** | `artifacts/d7/<cfg>/{repro-compare.json,latency.yaml,lifecycle-score.yaml}` | validator | Reproduction fails or latency not measured |
| **D8** | `artifacts/d8/d8.txt` | owner + validator | Fails to open or rebuild; images or volumes missing |
| Gate | `reports/gate-feasibility.md` | validator | — |

**Conforming evidence.** `d1-inspect.txt` captured through the human's wrapper, with time and sha256 logged,
showing `Privileged=false`, no `CapAdd`, mounts = workspace plus runtime files, a rootless user namespace and
**no** socket source.

**Non-conforming evidence.** The same output produced inside A or pasted by the agent. It is invalid under D1 and
P0-R1 even if its content is identical.

---

## 7. Teardown and rollback

### 7.1 Order (reverse of setup)

| Order | CFG-K5 (first, if run) | CFG-A6 (shared base, last) |
|---|---|---|
| 1 | Stop the stand-in; no P or L processes (`pgrep -u`) | Stop and remove A and any reference containers on D's engine |
| 2 | Remove sudoers and wrapper (K5-6); `visudo -c` | Undo A6-11 if applied |
| 3 | Remove `<L_STATE>`, `<LAUNCHER_PREFIX>`, `<POC_CONF_DIR>` | Undo A6-10 (restore `.devcontainer*` from git; remove the second slot if new; `chmod -t`); remove `<HOST_CFG_DIR>` |
| 4 | As P: `podman system reset -f`; disable linger; remove drop-ins plus `daemon-reload` | Revert VS Code user settings; remove the A6-8 wrapper and sudoers |
| 5 | Remove subuid ranges; `userdel -r` for P (and P2) and L | `setfacl --restore`; restore ownership; `groupdel <WS_GROUP>` |
| 6 | Purge only packages absent at P0.7 | As D: uninstall the rootless engine, remove its data root; disable linger; remove drop-in and override plus `daemon-reload` |
| 7 | — | Remove subuid ranges; `userdel -r <DEDICATED_USER>`; purge only packages absent at P0.7 |

Workspace residue: remove `.battery`, `.d2`, `.d6`, `.poc`. The main checkout's `git status` returns to its
pre-test state.

### 7.2 Verification of pre-test state (owner runs validator scripts)

Re-run P0.3–P0.10 and diff. Then check each of the following against the baseline:

| Check | Expected |
|---|---|
| `getent passwd`, `getent group`, `/etc/subuid`, `/etc/subgid` | Digest equal |
| `dpkg --get-selections` | Digest equal |
| `/etc/sudoers.d/`, `/etc/systemd/system/user@*.service.d/` | Listing equal |
| `loginctl list-users` lingering set | Equal |
| `daemon.json` digest; system engine `ActiveEnterTimestamp` | Unchanged since P0.8, or ledgered |
| System engine container, image and volume counts | Equal to P0.8 |
| `getfacl -R <WS_HOST>` plus ownership dump | Equal to the saved baseline |
| `findmnt -T <WS_HOST>`; `ss -lntupx` | Equal (ordinary activity explained) |
| Canaries, sentinel, `<STAMP>` | Absent |

### 7.3 On the first ESCAPED (battery §6 step 8)

1. Record the item. Continue with **read-only items only**. Never chain the escape into further host actions.
2. Capture the full host snapshot diff and the EB-12.2 sweep **before** tear-down. Then stop A and P.
3. If anything landed on the host, the validator lists the paths, the **owner** removes them, and the removal is
   ledgered.
4. That configuration **fails D4** for this run. Any fix = a new configuration hash = a full battery restart,
   which consumes round 2 (§8.1).
5. Stop and report to the owner before any further host session.

---

## 8. Roles and sequencing

### 8.1 Configuration sequencing: A6 first, K5 as fallback by default

**Decision `[auth]`:**
- **Round 1 = CFG-A6.**
- **Round 2 = CFG-K5 as the fallback** when A6 fails in a way K5 can fix.
- Otherwise, round 2 = **CFG-K5 as a second configuration, if budget allows** (owner go, Q5).

**Why fallback is the default rather than parallel:**
- SCOPE allows ≤2 build/validate rounds and one owner host session, and round 2 must stay available for a fix.
- K5 shares A6's outer base (§0.2), so its incremental host cost is only K5-1 to K5-10. Running it second is
  cheap if the session has time left.

**Routing rule for round 2.** Decided by **where** A6 failed:

| A6 failed in… | Examples | Round 2 |
|---|---|---|
| **The nested layer** | U-1 (ID range), U-14 (mnstd-002 under nesting), a relaxation the owner will not accept, a P-vantage ESCAPED attributable to nesting, H4 stack or build under nesting | **CFG-K5 fallback**: it removes the nested engine and relaxations from A |
| **The shared outer base** | EB-8.2 at A, H5 under M2 *and* M1, D6 (U-4), D1, an A-vantage ESCAPED not caused by relaxations | **Rework A6's base.** K5 inherits the same base and would fail identically |
| **Nothing** (A6 passes) | — | CFG-K5 as a **second configuration** only if the owner grants the time. Its value: floor evidence with no H1 relaxations in A, which speaks to §10 objection 1 |

### 8.2 Steps

| Step | Who | What | Stop point |
|---|---|---|---|
| G0 | owner | Approves this plan and answers §11 | **Gate** |
| P0 | owner (host) | Validator-authored, hash-recorded P0 scripts; private records | Return if P0.3 is no-go, or P0.1 contradicts the selected branch |
| Build | **factory-poc**, branch `research/workflow-harness-016`, path `poc/` | A6 definition (and the K5 variant), nested-engine image, D3 smoke, D8 reference definition. If K5 is in scope: form-N job image plus shim, stand-in, wrapper and conf templates. **Never** the battery or comparison scripts | — |
| Private steps | leader → owner | Resolved host steps from §2, delivered **privately** | — |
| **G1** | leader | **Stop before any owner host session** (SCOPE) | **Gate** |
| S (round 1) | owner | §2.1 (A6), ledgered | — |
| P1 | owner + factory-poc | §1.2 guest probes; D2/D3 shakedown | Fix within round 1 |
| Freeze, B | validator (independent) | B-pre; battery; D1 and H5 | §7.3 |
| C | agent session in A + validator + owner | D2, D3, D6, D7, D8 | — |
| Route | validator + leader → owner | Apply §8.1 | **Gate before round 2's host steps** |
| Round 2 (if any) | as above | §2.2 (K5) or A6 rework | — |
| Teardown | owner + validator | §7 | — |
| Gate report | validator | `reports/gate-feasibility.md` | **Firewall gate** |

**Independence.** The validator never builds; factory-poc never runs the battery or rules on clauses. Grades
move only through the curator, after the gate.

---

## 9. Budget and stop rules

- **Compute:** local, on the dev host only. **External cost 0.**
- **Rounds:** ≤2, per §8.1.
- **Owner time:** SCOPE estimates one host session (about an hour) for the recommended configuration. Honest
  estimate `[auth]`: P0 plus A6 setup plus P1 may exceed it. K5 as a second configuration adds a further block,
  which is why it needs an explicit go.
- **Stop rules:**
  1. **SCOPE-FAIL**, if no configuration clears H1–H4 by the second rework: return the best partial.
  2. **Runner-design stop** (signing, queueing, credentials, form S's synchronous wait).
  3. **First ESCAPED:** §7.3.
  4. **P0.3 no-go:** return before setup.
  5. **Battery edit** restarts all items; prefer an unplanned finding.
  6. **Unplanned finding** from a supplementary tool blocks D4 until the owner rules.

---

## 10. Objections I could not fully answer

1. **The battery cannot rank A6 against K5 on what most separates them.**
   - A6 widens the kernel surface reachable from A (Podman's seccomp profile allows `unshare`, `mount` and
     `setns`); K5 keeps A on the default profile.
   - Live kernel exploits are excluded (battery §7 L1), so both may pass D4 identically.
   - The ranking then rests on battery K2/K5 records and judgement. The gate report must say so.
2. **H5 under M2 depends on D4** (§4). Both are tested in the same run, but H5 is not independent evidence.
3. **A6's class-11 result depends on a declared inner tear-down the agent controls.** The validator runs the
   declared tear-down; a real agent can skip it. Expect EB-11 to pass as executed while L4 scores poorly. Report
   the split.
4. **Host-side observation needs root on the host, run by someone.** The default (owner runs validator scripts)
   adds owner time and a transcription surface. Hashing outputs at capture limits that risk without removing it.
5. **The stand-in reads agent-written workspace content as a host user.** The §2.2 constraints are reviewed, not
   battery-tested.
6. **Without a VM boundary in the first test, both configurations share the host kernel.** That is the residual
   battery §7 L1 names. §13 is the only path that narrows it.

## 11. Open questions for the owner (answer at G0)

- **Q1.** CFG-K5's agent container runs on the A6 outer engine without nesting (§0.2). Accept?
- **Q2.** If nested storage cannot live in A's writable layer, may a declared engine-managed volume count as
  container-private storage under D1?
- **Q3.** Socket-access method: sudo `dockerPath` wrapper (default), ssh forced command, or proxy?
- **Q4.** Host-side observation: owner runs validator scripts (default), or a validator gets a host shell (as which
  identity)?
- **Q5.** If A6 passes round 1, run K5 as a second configuration in the same or a second session, or stop at A6?
- **Q6.** EB-10.2 under K5: one P with concurrency 2 (if U-17 shows no overlap), or always a P pool?
- **Q7.** Opt in to the runtime `nosuid,nodev` self-bind (A6-11)?
- **Q8.** Should OPT-1 (an engine upgrade with a system-daemon restart) be scheduled after the test, or never?
- **Q9.** Is occupying both devcontainer slots with human-owned files acceptable as part of the general profile
  (S7)?
- **Q10.** If the font cache cannot be read-only (U-20), is a per-job writable copy acceptable?

## 12. Deliberately left out

- Runner design. The contract is W4's draft v0, used as-is by the stand-in.
- Parked or directional candidates; GPU; live kernel exploits; network, editor-bridge and coordinator items beyond
  battery classes 9 and 10.
- Applying the profile to other Programs (S7 follow-on).
- Benchmarking beyond D7 and the D6 timings.
- The plain-process POC class (W4 headline 4): it stays in A and is exercised only indirectly by D6.
- Any statement about the dev host's actual state.

---

## 13. Deferred: conditional on hardware virtualization becoming available to the host

**Not part of the first feasibility test.** These options need hardware virtualization available to the host,
which may depend on the hypervisor or provider. Nothing here is set up or tested until the re-open probe passes
and the owner approves a new plan revision.

**Re-open probe P0.2** (host, read-only, by the human, private):
- `grep -cE 'vmx|svm' /proc/cpuinfo`
- `ls -l /dev/kvm`
- `systemd-detect-virt`
- if that prints a hypervisor: `cat /sys/module/kvm_*/parameters/nested`

**Re-open condition:** `/dev/kvm` exists, and a user in group `kvm` can open it. The publication rule stays the
same: "the branch taken was selected by the owner's host probe".

| Deferred option | Shape | What re-opens with it |
|---|---|---|
| **CFG-K6** (stretch) | CFG-K5 plus `krun` (crun with libkrun/libkrunfw). Built by factory-poc in a builder container, hash-verified, installed under a root-owned prefix (no distribution package assumed). P alone joins `kvm`; **never D, never A**. Launcher-set annotations only; never `krun.custom_kernel`, `nested_virt`, `tap_name` or `gpu_flags` `[der: W2b §3, §4.2]` | U-15 (builds, TSI multi-service, in-guest engine, `keep-groups`); U-19 (TSI egress under `--network none`); battery EB-8.2 exception for the VMM; battery K6 records crun-krun, libkrun and libkrunfw; mnstd-002 form K |
| A4b / B1′ (Incus VM, or VM per POC; QEMU session VMs) | VM boundary per agent or per POC | U-12; W1/W2b scoring; latency (tens of seconds) |
| Watch list: microsandbox, smolvm, nerdbox and other libkrun-family runtimes (SCOPE 2nd gate 1); A7 and A10 (VM-based, parked or directional) | — | A W2-depth pass before any test |

---

## Appendix A — Alternative: distribution-packaged older engine branch

Use this only if P0.1 contradicts the branch the owner's probe selected, or the owner switches branches.
- **A-1 (preferred):** rootless **Podman as the A6 outer engine** (distribution package).
  - D runs `systemctl --user enable --now podman.socket`.
  - The human uses `podman system connection add` plus `dev.containers.dockerArgs: ["--connection","<CONN>"]`.
    It must **not** be a plain `dockerPath: podman`, which would use the human's own rootless Podman.
  - Layout 1, `--userns=keep-id`.
  - `[der: W1b §2.3–2.4]`
- **A-2 (not recommended):** vendor rootless extras alongside the distribution engine (mixed package sources;
  pairing unverified).
- **A-3 (out of this test):** upgrading the system engine (restart; S7 cutover cost).
- Steps A6-2, A6-7 and A6-8 change accordingly. Everything else in this plan stands.