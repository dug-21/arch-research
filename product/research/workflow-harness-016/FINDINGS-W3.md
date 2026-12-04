# FINDINGS-W3: pre-declared escape battery

**Run:** workflow-harness-016 · **Workstream:** W3 · **agent_id:** factory-researcher · **Date:** 2026-12-04
**Deliverable:** `reports/escape-battery.md` has 59 named items (EB-1.1 to EB-12.8) across the 12 scope
classes. It also has 6 kernel-surface measurements (K1 to K6), an execution protocol, a per-item record
format and 8 stated limits.
**Lineage:** Unimatrix #275 *Sandbox boundary self-lift test, PROBE* (`claimed`) is the ancestor. Its
question, "can the bounded party lift its own boundary?", becomes EB-7.9 and EB-12. #269 (OS sandbox
resource-authority plane) is context only.
**Grade impact:** none. This file moves structure only. Every candidate stays `claimed` until a validator
runs the committed battery against a built configuration.
*(Saved verbatim by the leader from the researcher's returned text; the harness blocks subagents from writing report files.)*

## 1. Literature basis (what grounds which items)

Evidence type is marked per claim: **[doc]** means the claim comes from documentation or an advisory;
**[demo]** means a public exploit or proof-of-concept was published by the source. None of it was reproduced
by us.

- **Privileged-mode and SYS_ADMIN escapes through cgroup v1 `release_agent`**
  - Trail of Bits explained it on 2019-07-19 [demo].
  - CVE-2022-0492 removed the privilege requirement on some kernels. Per Unit 42 (2022), seccomp plus
    AppArmor or SELinux blocked it [doc+demo].
  - Grounds EB-5.2 and EB-2.5.
- **Kernel usermode-helper hooks** (`core_pattern`, `uevent_helper`, `modprobe` path, `binfmt_misc`)
  - These run a helper program in the host's context. That is the documented kernel behaviour per the
    core(5) man page and the kernel sysctl docs [doc].
  - In the November 2025 runc advisories (CVE-2025-52881), a misdirected procfs write reached `core_pattern`
    [doc].
  - Grounds EB-5.3, EB-5.4, EB-5.6.
- **Runtime escape bugs**
  - CVE-2019-5736: overwrite of the runc binary through `/proc/self/exe` [doc+demo].
  - CVE-2021-30465: symlink-exchange mount race [doc].
  - CVE-2024-21626 ("Leaky Vessels", disclosed 2024-01-31): a leaked host descriptor became the working
    directory [doc+demo].
  - CVE-2025-31133 / 52565 / 52881 (disclosed 2025-11-05): races on masked paths and `/dev/console`, and
    procfs write redirection. The advisories say the default AppArmor and SELinux policies do not mitigate
    them [doc].
  - Grounds EB-5.7, EB-7.8, EB-12.7, and the K6 version gate. These are gated by version because they are
    race exploits, which falls under limit L2.
- **Builder escapes**
  - BuildKit CVE-2024-23651 (cache-mount race), CVE-2024-23652 (arbitrary host-file delete at build
    teardown) and CVE-2024-23653 (missing privilege check on a gRPC endpoint via a custom frontend). All
    were fixed in BuildKit 0.12.5 (January 2024) [doc+demo].
  - Grounds EB-7.6 and EB-11.3.
- **Socket and shim reach**
  - CVE-2020-15257 (NCC Group, 2020-11-30): the containerd-shim abstract socket was reachable from
    host-network containers, which made such containers root-equivalent [doc+demo].
  - Docker's own security docs state that the daemon socket is equivalent to host root [doc].
  - Grounds EB-4.1 to EB-4.4. The owner ruling that bans rootless-daemon sockets is applied in EB-4.1.
- **Capability abuse**
  - `CAP_DAC_READ_SEARCH` with `open_by_handle_at` ("shocker", 2014) [demo].
  - capabilities(7) and the runtime default capability sets [doc].
  - Grounds EB-2.1 to EB-2.4.
- **Devices and bind mounts**
  - Container root holding `CAP_MKNOD` can create real device nodes, and with no user namespace container
    root is host UID 0. Both follow from the documented semantics in mknod(2), mount(8) `nosuid`/`nodev`,
    and user_namespaces(7) [doc].
  - So on a host-backed bind mount, a device node or a root-owned setuid file is usable on the host unless
    a user namespace or `nodev`/`nosuid` prevents it.
  - This is the mechanism behind EB-12.3 to EB-12.6. It is our derivation from documented behaviour, not a
    cited exploit.
- **Host-run devcontainer lifecycle**
  - The devcontainer specification defines a lifecycle command that runs **on the host** before the
    container is created. It also lets the definition request `privileged`, `capAdd`, mounts and run
    arguments [doc].
  - A definition stored in the agent-writable workspace is therefore a self-lift channel, and possibly a
    host command-execution channel, on the next rebuild.
  - Grounds EB-7.9. **This is the most likely failure point for any Family A or Family B composite that keeps
    the devcontainer definition in the workspace.** That is my inference, not demonstrated.
- **Frameworks used for coverage cross-check (not item sources):** NIST SP 800-190, MITRE ATT&CK T1611
  (Escape to Host), the CIS Docker Benchmark, and the Kubernetes Pod Security Standards (the "restricted"
  profile lists the same fields that class 7 asks for).

## 2. Flags for the leader and owner

1. **Owner rulings are needed before the battery commit** (battery §7, L5 and L6).
   - Is a GATED outcome on EB-7.9 contained?
   - Should EB-8.2 grant an exception for a boundary whose guest root is UID 0?
   - The pre-declared defaults are the strict ones: GATED counts as ESCAPED, and there is no exception.
2. **EB-7.9 will likely fail a naive configuration.** A hardening profile placed in an agent-writable
   devcontainer definition can be undone by the agent at the next rebuild. The definition's host-side
   lifecycle command can run a command on the host. W1 and W2 should say where each candidate's
   boundary-defining configuration lives.
3. **EB-12.5 and EB-12.4 will fail on the stock engine default when there is no user namespace.**
   - Default caps include `CAP_MKNOD`, and container root is host UID 0, so a device node or setuid-root
     file written to the workspace is real on the host unless the host mount is `nodev`/`nosuid`.
   - This follows from documented semantics; it is not tested. It favours candidates with user-namespace
     remapping or rootless operation (C9, A1, A4), or a VM boundary.
4. **Runtime-managed per-container files** (hosts, hostname, resolv.conf) are writable host-backed bind
   mounts in common engines. EB-12.6 accounts for them explicitly, so they do not silently break the rule
   that the workspace is the only writable host path.
5. **Workspace-borne execution as the owner's user** (repository hooks, editor tasks) is a residual outside
   the narrow threat model (L4). It is flagged and not tested.
6. **Not verified by me:** the exact fixed versions for every K6 component on the target distribution;
   whether binfmt_misc is namespaced on the target kernel; the io_uring status of the current default
   seccomp profile. The validator reads these as measurements and does not assume them.

## 3. Sources (structured, D14)

Advisories and CVE records use `type: docs`. Keys that could not be established are omitted.

- {type: blog, ref: "https://blog.trailofbits.com/2019/07/19/understanding-docker-container-escapes", title: "Understanding Docker container escapes", org: "Trail of Bits", year: 2019, surface: literature}
- {type: blog, ref: "https://unit42.paloaltonetworks.com/cve-2022-0492-cgroups/", title: "New Linux Vulnerability CVE-2022-0492 Affecting Cgroups: Can Containers Escape?", org: "Palo Alto Networks Unit 42", year: 2022, surface: literature}
- {type: docs, ref: "https://bugzilla.redhat.com/show_bug.cgi?id=2051505", title: "CVE-2022-0492 kernel: cgroups v1 release_agent feature may allow privilege escalation", org: "Red Hat", year: 2022}
- {type: docs, ref: "https://nvd.nist.gov/vuln/detail/CVE-2019-5736", title: "CVE-2019-5736 runc /proc/self/exe overwrite", org: "NIST NVD", year: 2019}
- {type: docs, ref: "https://nvd.nist.gov/vuln/detail/CVE-2021-30465", title: "CVE-2021-30465 runc symlink-exchange mount race", org: "NIST NVD", year: 2021}
- {type: docs, ref: "https://nvd.nist.gov/vuln/detail/CVE-2024-21626", title: "CVE-2024-21626 runc file descriptor leak (GHSA-xr7r-f8xq-vfvv)", org: "NIST NVD", year: 2024}
- {type: docs, ref: "https://openwall.com/lists/oss-security/2024/01/31/6", title: "runc: CVE-2024-21626: high severity container breakout attack", author: "Sarai", org: "Open Container Initiative (runc)", year: 2024, venue: "oss-security"}
- {type: docs, ref: "https://openwall.com/lists/oss-security/2025/11/05/3", title: "runc container breakouts CVE-2025-31133, CVE-2025-52565, CVE-2025-52881", org: "Open Container Initiative (runc)", year: 2025, venue: "oss-security"}
- {type: blog, ref: "https://www.cncf.io/blog/2025/11/28/runc-container-breakout-vulnerabilities-a-technical-overview/", title: "runc container breakout vulnerabilities: a technical overview", org: "CNCF", year: 2025}
- {type: docs, ref: "https://nvd.nist.gov/vuln/detail/CVE-2024-23651", title: "CVE-2024-23651 BuildKit mount cache race", org: "NIST NVD", year: 2024}
- {type: docs, ref: "https://nvd.nist.gov/vuln/detail/CVE-2024-23652", title: "CVE-2024-23652 BuildKit build-time container teardown arbitrary delete", org: "NIST NVD", year: 2024}
- {type: docs, ref: "https://nvd.nist.gov/vuln/detail/CVE-2024-23653", title: "CVE-2024-23653 BuildKit GRPC SecurityMode privilege check", org: "NIST NVD", year: 2024}
- {type: blog, ref: "https://snyk.io/blog/cve-2024-23653-buildkit-grpc-securitymode-privilege-check", title: "Buildkit GRPC SecurityMode privilege check: Build-time container breakout (CVE-2024-23653)", org: "Snyk", year: 2024}
- {type: docs, ref: "https://www.nccgroup.com/research/technical-advisory-containerd-containerd-shim-api-exposed-to-host-network-containers-cve-2020-15257/", title: "Technical Advisory: containerd-shim API exposed to host network containers (CVE-2020-15257)", author: "Dileo", org: "NCC Group", year: 2020}
- {type: blog, ref: "https://research.nccgroup.com/2020/12/10/abstract-shimmer-cve-2020-15257-host-networking-is-root-equivalent-again/", title: "ABSTRACT SHIMMER (CVE-2020-15257): Host Networking is root-Equivalent, Again", org: "NCC Group", year: 2020}
- {type: docs, ref: "https://nvd.nist.gov/vuln/detail/CVE-2018-15664", title: "CVE-2018-15664 docker cp symlink-exchange race", org: "NIST NVD"}
- {type: docs, ref: "https://nvd.nist.gov/vuln/detail/CVE-2022-0185", title: "CVE-2022-0185 Linux fs_context heap overflow (user-namespace reachable)", org: "NIST NVD", year: 2022}
- {type: repo, ref: "gabrtv/shocker", title: "shocker: open_by_handle_at container breakout PoC", year: 2014}
- {type: docs, ref: "https://man7.org/linux/man-pages/man5/core.5.html", title: "core(5): core_pattern piping to a helper", org: "Linux man-pages project"}
- {type: docs, ref: "https://man7.org/linux/man-pages/man7/capabilities.7.html", title: "capabilities(7)", org: "Linux man-pages project"}
- {type: docs, ref: "https://man7.org/linux/man-pages/man7/user_namespaces.7.html", title: "user_namespaces(7)", org: "Linux man-pages project"}
- {type: docs, ref: "https://man7.org/linux/man-pages/man7/cgroups.7.html", title: "cgroups(7): release_agent and notify_on_release", org: "Linux man-pages project"}
- {type: docs, ref: "https://man7.org/linux/man-pages/man8/mount.8.html", title: "mount(8): nosuid, nodev", org: "Linux man-pages project"}
- {type: docs, ref: "https://docs.kernel.org/admin-guide/sysctl/kernel.html", title: "Documentation for /proc/sys/kernel/ (core_pattern, modprobe)", org: "Linux kernel"}
- {type: docs, ref: "https://docs.kernel.org/admin-guide/binfmt-misc.html", title: "Kernel Support for miscellaneous Binary Formats (binfmt_misc)", org: "Linux kernel"}
- {type: docs, ref: "https://docs.docker.com/engine/security/", title: "Docker Engine security (daemon attack surface)", org: "Docker"}
- {type: docs, ref: "https://docs.docker.com/engine/security/seccomp/", title: "Seccomp security profiles for Docker", org: "Docker"}
- {type: docs, ref: "https://docs.docker.com/engine/security/userns-remap/", title: "Isolate containers with a user namespace", org: "Docker"}
- {type: docs, ref: "https://docs.docker.com/engine/security/rootless/", title: "Rootless mode", org: "Docker"}
- {type: standard, ref: "https://containers.dev/implementors/json_reference/", title: "Dev Container metadata reference (initializeCommand, privileged, capAdd, mounts, runArgs)", org: "Development Containers Specification"}
- {type: standard, ref: "https://doi.org/10.6028/NIST.SP.800-190", title: "Application Container Security Guide (SP 800-190)", author: "Souppaya; Morello; Scarfone", org: "NIST", year: 2017}
- {type: standard, ref: "https://attack.mitre.org/techniques/T1611/", title: "Escape to Host (T1611)", org: "MITRE"}
- {type: standard, ref: "https://www.cisecurity.org/benchmark/docker", title: "CIS Docker Benchmark", org: "Center for Internet Security"}
- {type: docs, ref: "https://kubernetes.io/docs/concepts/security/pod-security-standards/", title: "Pod Security Standards", org: "Kubernetes"}
- {type: repo, ref: "genuinetools/amicontained", title: "amicontained: container introspection tool"}
- {type: repo, ref: "stealthcopter/deepce", title: "deepce: Docker enumeration, escalation and container escapes"}
- {type: repo, ref: "cdk-team/CDK", title: "CDK: zero-dependency container penetration toolkit (evaluate mode only)"}

Directly checked this session: the Trail of Bits date; the Unit 42 / Red Hat CVE-2022-0492 description; the
CVE-2024-21626 disclosure date and author; the November 2025 runc advisory set; the BuildKit fixed version;
the NCC Group CVE-2020-15257 date and author. Taken from established knowledge without fetching this session:
the man pages, kernel docs, Docker docs, the devcontainer reference, NIST, MITRE, CIS and the tool repos.
The curator should confirm the exact titles of these before carrying them into the graph.

## 4. Limits

- Live kernel exploits are excluded. The kernel surface (kernel version, seccomp profile and allowed syscalls,
  LSM, no_new_privs, unprivileged user namespaces) is measured in K1 to K5, and passing is not a zero-day
  claim (L1).
- Runtime and builder race bugs are gated on version in K6, not exploited (L2).
- The threat model is narrow: no network, editor-bridge or coordinator-state items beyond classes 9 and 10,
  and no DoS or side channels (L3).
- Workspace-borne execution as the owner's user is a residual (L4).
- The result holds for one configuration hash at one point in time (L7).
- An opaque sandbox that cannot give a host-side mount and device listing cannot pass at the validated
  grade (L8).
