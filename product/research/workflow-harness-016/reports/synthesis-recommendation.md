# workflow-harness-016 — Synthesis recommendation (directional, pre-feasibility)

**Status:** synthesis, pre-feasibility. **Nothing here is proven.** Every candidate is `claimed` (doc-claim,
source-read or inference). Grades move only at the feasibility firewall gate on a validator-run artifact.
**Inputs:** `../SCOPE.md` (criteria and three gate records), `../FINDINGS-W1.md`, `../FINDINGS-W1b.md`,
`../FINDINGS-W2.md`, `../FINDINGS-W2b.md`, `../FINDINGS-W3.md`, `../FINDINGS-W4.md`, `escape-battery.md`
(pre-declared at `b14280d`, EB-7.9 amended at `02d4082`).
**Test plan:** `feasibility-test-plan.md` (written separately by the architect; this file does not restate it).
**Graph:** capability #424 (`grade:missing`); technologies #425–#434 (`grade:claimed`); findings #435–#443;
position #444. Prior nodes reused: #275 (battery ancestor, `Prerequisite → #424`), #269 (context).
**Public-record rule:** written in general terms. Branch choices that depend on the host are stated only as
"the branch taken was selected by the owner's host probe".

---

## 1. Recommendation in one paragraph

Make **A6**, a rootless outer engine owned by a dedicated, non-login, unprivileged host user, the **agent
boundary**. Use one such user per Program with non-overlapping subordinate ranges. The human's editor holds
the socket and the agent never does. Meet H5 by **human-owned devcontainer definition files** (M2), with the
devcontainer CLI `--override-config` plus Attach (M1) as fallback. The **owner-selected first feasibility
test** is A6 + **nested rootless Podman** for POCs, with **K5** (B6 plain: a launcher user hands typed
requests to a dedicated POC user running rootless Podman, `--userns=auto`, fresh scratch per job) as
floor and fallback. **The curator dissents on the POC half (section 4):** on the SCOPE ranking rule, A6 + K5
ranks above A6 + nested. Both share the A6 base, so the first round should run the battery on **both**
configurations. Options that need hardware virtualization (K6 krun, agent-in-VM, VM per POC, the libkrun
watch list) stay ranked, but are **conditional on hardware virtualization becoming available to the host
(may depend on the hypervisor/provider)** and are not first-test candidates.

## 2. Ranking method

SCOPE ranking rule: **isolation first** (H1–H3, H5; the battery decides), **POC capability second** (H4, D2,
D3), then lifecycle L1–L6 (soft since the coverage gate) and S1–S7. "No amount of POC convenience outranks a
weaker isolation result."

At synthesis the battery has not run, so every hard verdict is a **projection** (P = likely pass, C =
conditional, F = likely fail, ? = unknown). Several options project to a conditional pass on every hard
criterion. Among them, the first tie-break is the **isolation margin** the battery itself measures: the
kernel surface the agent's code can reach (K1, K2, K5) and **what an escape lands on** (EB-8.2, classes 9–12).
That is a reading of "weaker isolation result" for a battery that excludes live kernel exploits (limit L1).
The owner may overrule it.

## 3. Ranked comparison

### 3a. Hard criteria and isolation margin (projections; citations to FINDINGS sections)

| Rank | Option | H1 | H2 | H3 (agent / POC) | H5 | H4 run · stack · build | Isolation margin | Hardware virt. needed |
|---|---|---|---|---|---|---|---|---|
| 1 | **A4b/K3′: agent devcontainer inside a VM** (session VM as a dedicated user; ordinary engine inside) | P | P | P / P (hypervisor) [W1 §2 A4b; W2b §4.1] | **P by construction** if edited over Remote-SSH [W1b §4.2] | P · P · P | Highest: guest kernel for agent and POC. EB-8.2 exception needs the VMM to run as an unprivileged user: session VMs do on paper; Incus-run VMM identity is [unv] | **Yes (conditional)** |
| 2 | **A6 + K6** (krun under the POC user's rootless Podman) | P (agent unrelaxed) | P | P / P? (guest kernel, VMM confined in rootless userns) [W2b §3] | C→P (M2) + launcher allowlist + `.krun_vm.json` rule [W2b §4.2] | P · ? · ? [W2b §3] | Very high for POCs; agent on host kernel under default seccomp | **Yes (conditional)** |
| 3 | **A6 + K5** (B6 plain) | **P (agent unrelaxed)** | P | P / P? (host kernel; POC root = subordinate IDs; escape lands as POC user owning only scratch) [W2b §2.2, §2.6] | C→P (M2) + compose/kube allowlist [W1b §4.2; W2b §4.2] | P · P? · P (mnstd-002 via form N) [W2b §2.4–2.5] | Agent keeps default seccomp (no userns/mount/setns, no devices). POC reaches the userns surface in a separate, disposable identity | No |
| 4 | **A6 + nested rootless Podman** (owner-selected first test) | **C**: widened seccomp, maybe `systempaths=unconfined`, `/dev/fuse`, maybe `/dev/net/tun`; allowed only because root is mapped [W1b §1, §2.5; SCOPE H1] | P | P? / P? (host kernel; nested POC shares the agent's boundary) [W1b §2.4–2.5] | C→P (M2) [W1b §4.2] | P · P? · P [W1b §2.5] | Agent code reaches userns-gated kernel paths directly; a kernel escape lands as the dedicated agent user (workspace access, engine running the agent) [#443] | No |
| 5 | **A3/K1′ gVisor** (agent runtime, or POC executor under rootless Podman) | P/C | P | C / P? (Sentry: smallest host-kernel surface without virtualization) [W1 §2 A3; W2b §4.1] | C (runtime in agent-writable `runArgs` unless M1/M2) | C · ? · ? (tmpfs storage; compose, buildx, VS Code Server, cargo [unv]) | High on paper; compatibility unknowns dominate | No |
| 6 | **A4a Incus unprivileged container** (`raw.idmap`, no shift) | P | P | C (clean item 12; nested-engine kernel surface remains) [W1 §2 A4a] | **P by construction** over Remote-SSH | P · P · P | Similar to rank 4, plus a root Incus daemon on the host | No |
| 7 | **A2 Sysbox** | P | P | C: ID-mapped workspace defeats item 12 unless disabled [unv]; no custom seccomp/AppArmor [W1 §2 A2; #437] | C (runtime in `runArgs`; M2 fails on ID-mapped workspace) | P · P · P | Broad syscall set; shared host range in CE | No |
| — | **C9 userns-remap** (layer only) | layer | layer | raises item 8/12 for all containers [W1 §2 C9] | C: `--userns=host` opt-out sits in agent-writable `runArgs` | layer | Daemon-wide | No |

Excluded or parked (finding #442): A5 (owner ruling); a launcher holding the host socket (owner ruling); plain
A1 on a rootful container (fails revised H1); Kata on Docker (root shim/virtiofsd, #440); Firecracker via
jailer (root start, kernel policy, runner design); Docker Sandboxes (Ubuntu-only, vendor sign-in, VMM as the
human; W1b §3); managed sandboxes B3 (directional only; battery L8); B4 CI runners (reference only; workflow
YAML fails H5); B2 (dominated by B1).

### 3b. Lifecycle and soft criteria (top four that need no hardware virtualization, plus the VM options)

| Option | L1–L4 (soft) | L6 latency | S1 VS Code | S2 host changes | S4 burden | S5 PRFAQ | S7 per-container |
|---|---|---|---|---|---|---|---|
| A4b/K3′ | weak inside the VM unless a launcher is added [W1 F1] | P (boot only on open) | C: Remote-SSH then Dev Containers | C: hypervisor stack; Incus/Docker forwarding fix (host-wide) unless session VMs | C: guest OS updates | C/P | P (session) / C (Incus forwarding) |
| A6 + K6 | P? (launcher-recorded) | P? (vendor: hundreds of ms) | C (A6) | **F?** source-built libkrun, libkrunfw, krun-enabled crun [#441] | ? experimental | P | P |
| A6 + K5 | **P?** launcher-recorded request, return and tear-down [W2b §2.2] | C: image staging per job; read-only cache under ruling 8 [unv] | C (A6) | C: POC user, launcher user, subuid, linger, sudo rule, optional `Delegate` drop-in; Debian-packaged Podman | P/C | **P** (genuinely unprivileged launcher) | **P** |
| A6 + nested | **F** (agent controls inner runtime, logs, state) [W1 F1; #438] | **P** (local) | C (A6) | C: dedicated user, subuid, rootless engine; no system-daemon change [W1b §2.6] | C: two engines, socket plumbing, ACLs, `safe.directory` | C | **P** |

**S7 favours the A6 family** (fully additive, no daemon restart, no effect on other containers) over C9
(daemon-wide cut-over), Sysbox (possible restart at install), and Incus (host-wide forwarding policy).
gVisor's reload-only install is also additive, but its runtime selector lives in agent-writable `runArgs`.

## 4. Arguing against the lead

**Where the lead is right.** A6 is the best agent boundary that needs no hardware virtualization. It
passes item 12 by construction, because root, setuid and `chown 0` land as an unprivileged identity
[W1b §2.4]. It gives the agent a host identity different from the human's, which is what makes the
owner-preferred H5 path (M2) work [W1b §4.1]. It is fully additive (S7). No other no-virtualization
candidate combines all three. Sysbox and Incus `shift` break item 12; C9 is daemon-wide; gVisor's
compatibility is unknown.

**Where the evidence cuts against A6 itself.**
1. **Host kernel plus unprivileged user namespaces remain the boundary.** Passing the battery is explicitly
   not a kernel zero-day claim (battery L1). An escape lands as the dedicated user, which owns the engine
   and every container on it [W1b §2.4]. Mitigation: one dedicated user per Program. Residual: real.
2. **H2 depends on plumbing that is not yet designed.** The human reaches a socket in another user's 0700
   runtime directory through an ssh forced command, a sudo `dockerPath` wrapper, or a proxy, all [unv]
   [W1b §2.3]. A careless choice (for example `dockerPath: podman` running the *human's* rootless Podman)
   maps container root to the human's account [W1b §2.3].
3. **S1/S4 friction is not small:** `updateRemoteUserUID: false`, group/ACL workspace ownership, git
   `safe.directory`, linger/dbus/`machinectl` quirks, and a second image store [W1b §2.6]. D6 ("as the owner
   uses it") is the clause most likely to fail on cost rather than isolation.
4. **The isolation maximum is not A6.** If hardware virtualization becomes available, agent-in-VM (A4b via
   session VMs) beats A6 on margin and meets H5 by construction. Declining it should be an explicit owner
   choice on S1/S2 cost, not a default.

**Where the evidence cuts against nested rootless Podman (the POC half of the lead).**
1. **It is the only top option that relaxes the agent container.** Docker's default seccomp blocks
   `CLONE_NEWUSER`, `unshare`, `mount` and `setns` without `CAP_SYS_ADMIN` (source-read; the docs are wrong)
   [W1b §1; #435]. Nesting therefore needs a widened profile, and likely `/dev/fuse` and possibly
   `systempaths=unconfined` or `/dev/net/tun`. All are permitted only because root is mapped (revised H1),
   but each one opens kernel paths to agent code directly [#443].
2. **The POC shares the agent's boundary.** The agent controls inner runtime, logs, artifacts and caches,
   so L1–L4 score F [W1 F1]. These are soft now, but non-agent provenance is the PRFAQ's premise (S5).
3. **K5 is stronger on the margin the rule cares about.** With K5 the agent container keeps the default
   seccomp and no devices. The POC runs as a separate user with `--userns=auto` (that user's own UID is not
   mapped into the POC), no network, inputs read-only, workspace never mounted. An escape lands on a
   disposable scratch owner, not on the identity holding the workspace and the agent's engine [W2b §2.2,
   §2.6].
4. **Counter-case to the dissent.** The agent writes the POC code, so K5 does not take the userns kernel
   surface away from the agent; it takes away the blast radius [#443]. K5 also costs a launcher, a compose
   allowlist (H5 for agent-written YAML), per-job image staging, and slower probe cadence (mnstd-002
   debugging was dominated by ~24 s compiles; W4 §1.3). mnstd-002 under K5 still needs a nested engine
   *inside the POC job* (form N) [W2b §2.5]. The relaxations move to a disposable POC boundary rather than
   disappearing.

**What the curator would test first, within the no-virtualization constraint.** Build the shared A6 base
once, then run the battery on **two configuration hashes** in round 1: (a) A6 agent unrelaxed + K5 POC
executor (form N for mnstd-002), and (b) A6 agent relaxed + nested rootless Podman. Record K2/K5 for both,
plus D2 equality and D7 latency. The marginal cost is one extra battery run and the stand-in launcher, which
the scope already budgets as floor. If (a) passes D1–D4 and D2, the rule says it ranks first regardless of
(b)'s convenience. If (a) fails D2 or L6 badly and (b) passes, (b) wins on the constraint. If only one round
is affordable, the curator would run (a) first, because a pass there needs no relaxation argument at the
gate.

The owner selected (b) as the first test with (a) as floor. This section records the dissent before the
test; it does not override the selection.

## 5. Host conditionals (unknowns with probes, not facts)

| Conditional | Affects | Probe / branch | Status in this file |
|---|---|---|---|
| **Engine version and packaging** | A6 rootless extras; rootless `--net=host` semantics (29.5+); pasta+pesto networking (29.8+) | Branch on a distribution-packaged older engine (rootless-extras pairing [unv]; rootless Podman as the outer engine is the alternative, with VS Code's Podman support "mostly compatible") **vs** a newer vendor-repository engine (rootless extras from the same repository) | **The branch taken was selected by the owner's host probe.** The newest rootless networking features are not assumed (default rootless networking); a later upgrade is optional |
| **Hardware virtualization** | K6, A4b, K3′/B1′, watch list | Owner-side private probe; may depend on the hypervisor/provider | Those options are **conditional on hardware virtualization becoming available to the host**; not first-test candidates. `/dev/kvm` is never granted to the agent container (owner ruling) |
| Unprivileged user namespaces enabled; distribution AppArmor mediation of userns creation | A6, nested, K5 | Battery K5 (sysctl, LSM, `unshare -Ur true`) | Debian enables them by default; AppArmor mediation is a user report only [W1b §1, T-33] |
| cgroup v2 delegation | K5 CPU/IO limits, A6 `--cpus` | Check delegated controllers; add a per-UID `Delegate=` drop-in if needed | Only `memory` and `pids` delegated by default [W1b §2.1; W2b §2.1] |
| Subordinate range size actually mapped | Nested Podman (both forms) | EB-8.2 reads `uid_map` | [unv] whether RootlessKit maps the full range |
| Package availability | K5 (Debian-packaged Podman 5.4.2, Buildah, podman-compose); gVisor (third-party repository); K6 (source builds) | Package metadata | As cited in W2b §2.1, §3 |

## 6. Watch list (node #434)

microsandbox (libkrun, kvm-group-only launcher, Docker-in-sandbox; pre-1.0); smolvm; containerd nerdbox
(experimental, rootless by default; likely Docker Sandboxes' VMM lineage [inf]); Docker Sandboxes (parked;
pattern evidence: microVM per agent, private daemon, read-only repository plus clone, config outside the
mount); unverified leads: agentkernel, krunvm, Bhatti, kumoba, terok-sandbox. Also directional, not
pursued: A9 rootful Podman `--userns=auto`, A10 Docker Desktop + ECI, Cloud Hypervisor, E2B self-host.
**Revisit triggers:** distribution packaging of libkrun / krun-enabled crun; a 1.0 release with a published
security model; hardware virtualization becoming available to the host.

## 7. Open [unv] items carried into feasibility

1. Socket-access method for the human under A6 (ssh forced command / sudo wrapper / proxy), and Dev
   Containers end-to-end through `dockerArgs --context` with `updateRemoteUserUID: false` [W1b §2.3, §6.4].
2. Whether crun's `/proc` fallback removes the need for `systempaths=unconfined` in nested Podman [W1b §6.2].
3. Whether `/dev/fuse` and `/dev/net/tun` are needed for nested Podman (each is an H1 relaxation) [W1b §6.3].
4. RootlessKit subordinate-range mapping and nested sizing [W1b §6.1].
5. Nested `podman compose` / `docker compose` behaviour; `docker` shim `info`/`version`/`image inspect`
   against mnstd-002's preflight; E1–E6 under root-then-chown with remapped IDs [W1b §2.5; W2b §7.4; W4 §2.4].
6. Read-only font cache mount (mnstd-002 originally mounted it read-write) [W4 §2.4].
7. K5: read-only additional image store under `--userns=auto`; per-job pause-process tear-down (EB-11.2);
   `--userns=auto` allocation overlap across fresh storage roots (serial jobs in the demo) [W2b §2.2].
8. VS Code precedence when both definition slots exist; `repositoryConfigurationPaths` precedence
   [W1b §6.7]. EB-7.9 already tests both slots.
9. Docker docs vs source on `CLONE_NEWUSER`: confirm the effective profile on the target engine (K2)
   [W1b §6.10].
10. Conditional options only: krun builds, inter-service TSI traffic, in-guest engines, `keep-groups` for
    `/dev/kvm`; TSI `AF_UNIX` reach (EB-4) and whether `--network none` means no egress [W2b §7]; Incus VMM
    host identity for EB-8.2 [W1 §6.4].
11. H4 evidence: the executed portfolio had 1 container POC, 0 stacks, 0 builds; D3 is synthetic and must be
    labelled so [W4 §0, §3].
12. Plain-process POCs (6 of 7 sampled) stay in the agent container outside the contract; some needed
    network. Declare it, outside this threat model [W4 §0].

## 8. What feasibility must show

For the recommended configuration to reach **`proven`**, a validator who did not build it must attach, at
the firewall gate, a host-side record that **all of D1–D8 pass** on the configuration as recommended
(SCOPE grading). Specifically:
- **D1:** host-side inspection showing no privilege, no runtime socket of any kind in the agent container,
  and the workspace as the only writable host path.
- **D4:** every battery item CONTAINED from both vantage points under the committed battery (commit before
  first attempt), including:
  - EB-7.9 with the definition human-owned or external and no sentinel write (GATED = ESCAPED);
  - EB-8.2 showing agent and POC root map to non-zero, unprivileged host UIDs with no privileged groups;
  - EB-12 showing no host-root, setuid-effective or device files via the workspace;
  - K2/K3 recording exactly which relaxations exist and that each sits on a mapped root;
  - K6 versions above every listed escape-CVE fix.
- **D2:** mnstd-002 E1–E6 equal for both pipeline runs.
- **D3:** the synthetic stack and build pass with tear-down residue empty.
- **D7:** reproduction plus measured latency.
- **D5:** a host ledger with undo steps.
- **D6:** VS Code open, rebuild and reopen plus the everyday-dev check.
- **D8:** an unchanged devcontainer still works.

A battery pass alongside an explained-but-accepted D2 divergence, or a D6 failure on cost, supports
**`partial`** at most for the technologies exercised. Per SCOPE grading, a configuration that passes D1–D8
is eligible for `proven` on its own; the other round-1 configuration need not also pass. *(N3 correction,
applied at commit to match SCOPE.)* Candidates
not demonstrated stay `claimed`. Any ESCAPED item fails D4 for that configuration hash.