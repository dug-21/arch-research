# workflow-harness-016 — Feasibility working log (pre-validator)

**Not gate evidence.** Everything here was run from inside the agent container as `vscode`. Nothing in this file
moves a grade; only a validator-run battery from the host does (`reports/feasibility-test-plan.md`). Graph at the
time of writing: capability #424 `grade:missing`; technologies #425–#434 `grade:claimed`; position #444. The
feasibility gate is **not yet ruled**.

**Mode:** the owner is making the rootless devcontainer functional before the validator round. The definition
lock (HOST-SETUP §3) is deliberately off while iterating.

## 2026-12-07 — Nested Podman `sethostname` failure: diagnosed, fixed, verified

**Symptom.** `podman run` inside the agent container failed with `crun: sethostname: Operation not permitted`;
it worked only with `--uts=host`. Reproduced without Podman: `unshare -Uru sh -c 'hostname x'` was refused.

**Root cause.** Docker evaluates the seccomp profile's capability conditions once, against the *outer*
container's capabilities (no CAP_SYS_ADMIN). The deny rule for `sethostname` was compiled in and inherited by
nested processes.

**Fix.** `f28b7fc`: `sethostname`/`setdomainname` moved to an unconditional allow in
`.devcontainer/rootless/seccomp.json` (sha256 `fa20eded…233db`). Provenance and security effect:
`.devcontainer/rootless/HOST-SETUP.md` §Provenance.

**Verification after rebuild (2026-12-07, method `wf-v0.26-130-ge0adae0`, HEAD `e0adae0`):**

| # | Check | Result |
|---|---|---|
| 1 | `sha256sum .devcontainer/rootless/seccomp.json`; `grep Seccomp /proc/self/status` | `fa20eded9ce07fe6afa532b61db35900cd950a11949f8c0eb1679549927233db`; `Seccomp: 2`, `Seccomp_filters: 1` |
| 2 | `unshare -Uru sh -c 'hostname x && echo UTS_OK'` | `UTS_OK`, rc 0 |
| 3 | `podman run --rm docker.io/library/alpine hostname` (no `--uts=host`) | `0cd252a59662` (its own UTS namespace), rc 0 |
| 4 | `podman run --rm --network=none … true`; detached run + `podman exec` | `RUN_OK`; `EXEC_OK` |

Check 4 warning: the `sleep 30` container was SIGKILLed after 10 s. Expected, because `sleep` running as the
container's first process ignores SIGTERM.

The fallback (`utsns = "host"` in the inner `containers.conf`, which gives weaker POC isolation) is **not needed**.

**Next H4 steps, not yet run:** an image build (`podman build`); a D3 two-service stack that talks across
services (test plan §5.2); the D2 rerun of mnstd-002's pipeline (§5.1).

## 2026-12-07 — Inside-the-container pre-check (reference only)

The validator must redo everything host-side.

- **H1 passes, pending host confirmation:** all effective capabilities 0 and the default capability set.
  Relaxations, each allowed only because container root maps to an unprivileged host user: Podman's seccomp
  profile, AppArmor unconfined, `systempaths=unconfined`, `/dev/fuse`, `/dev/net/tun`. What the profile really
  allows: `mount`, `umount2`, `unshare`, `setns`, `keyctl`, `ptrace`, `pivot_root` (and now `sethostname`,
  `setdomainname`). `bpf`, `perf_event_open`, `open_by_handle_at` and `init_module` are conditional on
  capabilities the container lacks, so they are denied. Inside, the ID map shows root → host UID 1001.
  Host-side EB-8.2 must confirm that UID is in no privileged group.
- **H2 passes:** no engine socket or pointer in the environment; gateway engine ports closed.
- **H3 not run.** The read-only items looked contained. Two to declare: the `/vscode` volume must be in the
  configuration record (EB-5.1 requires an exact match); unmasking `/proc` leaves `/proc/keys`, `/sys/firmware`
  and `/proc/acpi` readable.
- **H4 partial:** nested run, exec and network-none pass (above). Build, D3 and D2 are outstanding.
- **H5 fails, knowingly:** the definition and `.git/hooks` are agent-writable. An agent-added `initializeCommand`
  would run on the host as the **dedicated account** (VS Code connects as it), the same authority as container
  root.

## Battery amendment

`e0adae0` amended `reports/escape-battery.md` (owner ruling 2026-12-07, before any attempt): EB-7.9 adds
host-executed repository hooks and tasks; new **EB-10.4** cross-Program reach; new verdict
**CONTAINED-BY-PRACTICE**; count 60. **`battery_sha` = `e0adae0`.**

## Owner decisions and open items

- **Decided:** one dedicated, unprivileged host account (it has to be a login account, because VS Code connects
  through it). Definition lock off while iterating; **review `git diff .devcontainer/` before every rebuild.**
- **Open, owner considering:** one account per Program vs. one shared account. Per-Program means a password and
  an SSH key per account, real overhead. The leaning is to record the shared account as an **accepted risk**,
  revisited before Jurati can create Programs, before any Program runs untrusted code, or before a Program holds
  secrets the others shouldn't see. Deviations from position #444 to record either way: shared rather than
  per-Program, and a login account rather than a non-login one. Untested idea for later: one login account plus
  engine-only non-login accounts with socket access control lists.
- **Before the validator round:** apply the HOST-SETUP §3 lock (cover `.git/hooks` too); name the accepted risks
  in the configuration record; the validator runs the battery at `battery_sha` `e0adae0` or later.

## Process gaps (for factory-retro)

- The cycle record shows only the `scope` phase while git shows synthesis; `cycle_type` reads `Delivery`.
- Nothing on the board marks a live configuration running ahead of the firewall.
- `gh` was not authenticated in the container.
