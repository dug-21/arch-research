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

**H4 steps since:** build and D3 pass (next entry); the D2 rerun of mnstd-002's pipeline (§5.1) is outstanding.

## 2026-12-07 — H4: image build and D3 two-service stack pass in-container (shakedown)

Rig: `poc/d3/` on branch `research/workflow-harness-016` at `6c2c606` (test plan §5.2, FINDINGS-W4 §3). Bases
pinned: `rust@sha256:1516edc7…6d391` (build stage), `alpine@sha256:69447917…f78bc` (runtime). Nested Podman 4.9.3,
rootless, overlay. Run twice with a fixed nonce.

| # | Check | Result |
|---|---|---|
| — | Plain `podman build` with a `RUN` step | rc 0 |
| D3-1 | Two-stage build, `--network none` | exit 0, both runs; digests recorded (they differ between runs, as expected; not the claim) |
| D3-2 | Internal network, server + client, no published port | client exit 0, `podman healthcheck run` exit 0 |
| D3-3 | `responses.txt` equals expected | match (`pong:<nonce>:1..3`) |
| D3-4 | Zero residue after tear-down (containers, networks, volumes, images) | none, both runs |
| D3-5 | Second run byte-identical `responses.txt` | identical, sha256 `6db00133…01f8` |
| — | Internal network blocks egress | `wget` to an external IP fails |

**Findings from the shakedown:**
1. **Nested Podman uses the CNI backend with no DNS plugin** (`DNSEnabled=false`), so container names don't
   resolve on a user network. Declared workaround in the rig: the client pins the server's address with
   `--add-host`. Image fix for the configuration record: install netavark + aardvark-dns in the devcontainer
   image. Any compose-style POC that relies on service names fails here until then.
2. **The first residue check missed the build-stage image** (1.04 GB survived tear-down) because the listing
   omitted images. Fixed: the listing now includes `podman images -a`, and the rig labels and prunes its build
   stage. The validator's D3-4 listing should include images too.
3. Host-side residue (cgroups, processes as the engine account) is not observable from here; the validator owns it.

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
- **H4 partial:** nested run, exec, network-none, build and D3 pass (above). D2 is outstanding.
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
- **Decided 2026-12-07 — ACCEPTED RISK: one shared host account for all Programs.** Owner ruling:
  per-Program accounts are a non-structural improvement that a V2 can add without re-foundation. The risk is
  acceptable for now because every Program runs under one human's operation and there is no cross-ecosystem
  coordination yet. **Accepted risk:** a breach to container root in one Program reaches every other
  Program's workspace, volumes and engine objects on the shared account (EB-10.4 (r) reach is recorded, not
  passed). **Revisit when Jurati/Vinculum are functional and working.** Deviations from position #444, to be
  carried into the configuration record and distilled by the curator: shared rather than per-Program, and a
  login account rather than a non-login one. Untested idea for V2: one login account plus engine-only
  non-login accounts with socket access control lists.
- **Before the validator round:** apply the HOST-SETUP §3 lock (cover `.git/hooks` too); name the accepted risks
  in the configuration record; the validator runs the battery at `battery_sha` `e0adae0` or later.

## Process gaps (for factory-retro)

- The cycle record shows only the `scope` phase while git shows synthesis; `cycle_type` reads `Delivery`.
- Nothing on the board marks a live configuration running ahead of the firewall.
- `gh` was not authenticated in the container.
