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

**H4 steps since:** build, D3 and D2 pass in-container (entries below).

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

## 2026-12-07 — H4: D2 mnstd-002 reproduction passes in-container (shakedown)

Kit: `poc/d2/` on branch `research/workflow-harness-016` at `848dca3`. The mnstd-002 rig was run **unmodified**
from a worktree of `main` (`ef08d13`), nested rootless Podman, pinned image `metanorma@sha256:836b7ab2…f3da`.
`make demo`: rc 0, 12 m 25 s (reference ≈ 10 min). Invocation record `demo-5.json` compared with committed `demo-4.json`.

| # | Equality (W4 §2.2) | Result |
|---|---|---|
| E1 | 41 results: 40 PASS, N4.3 N/A | equal |
| E2 | 11 identity sha256 | equal |
| E3 | tags v1/v2 | equal |
| E4 | selftest 37/37 | equal |
| E5 | exit codes 0/0/0 | equal |
| E6 | `checks/summary.json` per-clause result and summary strings | results equal; **one summary string differs**: N2.3 embeds the host Python version (3.14.7 → 3.15.2). Toolchain drift (W4 §2.4.8), not a boundary effect. Declared cause, needs acceptance at the gate |

N2.1 and N6.1 still hold: 12 runs on the pinned digest, every container run `--network none`, 0 forbidden verbs.

**Three Podman/Docker divergences, each fixed outside the rig (U-14, U-21):**
1. **Short image names.** The rig names `metanorma/metanorma@sha256:…`; Podman refuses unaliased short names.
   Fix: a user-level `registries.conf.d` alias to docker.io.
2. **Root-then-chown under nested rootless (U-21, predicted by W4 §2.4.2).** The rig compiles as root, then
   `chown -R $(id -u)`. Inner UID 1000 maps to an outer subordinate UID, so the rig could not read its own font
   cache (first `make fonts` failed on `du: Permission denied`). Fix: the wrapper's `run` injects
   `--uidmap/--gidmap 0:1:1000, 1000:0:1, 1001:1001:64536` (container still runs as namespace root; `keep-id`
   was rejected because it also changes the process user, which breaks the font tool).
3. **`docker version` template.** The envelope's engine line records a Podman template error. Cosmetic: the
   envelope is not equality, and the preflight (`docker info`, `image inspect`) passed.

**Upstream drift, not a boundary issue:** the fontist formulas repository moved since 2026-11
(`bd09f1a…` vs pinned `75a1adb…`), so the rig's font pin failed closed. All 45 pinned font files matched by
sha256 and version; the cache's formulas checkout was then set to the pinned commit and the pin verified. The
cache holds 4,547 files vs 4,539 (unpinned extras). The validator should provision from a staged copy of the
reference cache, or accept this deviation explicitly. Same hedge as W4 §2.4.5 for the image.

## 2026-12-07 — Pending rebuild: netavark + aardvark-dns (`76e6dc9`)

Pasta was considered and rejected: it gives rootless containers an outside path, not inter-container DNS, and an
`--internal` network has no outside path anyway. Name resolution needs aardvark-dns, which requires the netavark
backend. `76e6dc9` installs both (noble universe, 1.4.0) and sets `network_backend = "netavark"`. This changes the
configuration under test, so **the configuration record and the validator's frozen hash come after this rebuild.**

**Post-rebuild checks (not yet run):**
1. `podman info --format '{{.Host.NetworkBackend}}'` prints `netavark`; `podman network create --internal x` succeeds
   (first sign of any nested-iptables problem).
2. D3 passes **without** `--add-host`: switch `poc/d3/run.sh` to resolve `server` by name and assert `DNSEnabled=true`.
3. Regression: nested run, exec, `--network none`, internal-network egress blocked.
4. D2 kit state lost with the container (scratchpad, `~/.config/containers` alias, font cache) is restored from
   `poc/d2/` before any D2 rerun.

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
- **H4 passes in-container, pending the validator:** nested run, exec, network-none, build, D3 and D2 (above).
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

## 2026-12-07 — Post-rebuild checks (in-container; reference only, not gate evidence)

Stack: Podman 4.9.3, netavark 1.4.0, aardvark-dns 1.4.0 (Debian packages).

1. **Passes.** `NetworkBackend` = `netavark`; `podman network create --internal` succeeds with `DNSEnabled=true`,
   and nested iptables raised no error.
2. **Passes.** D3 resolves `server` by name; `--add-host` is removed and `run.sh` now asserts `DNSEnabled=true`
   (branch commit). Run 2: exit 0, `responses=match`, `residue=none`. Run 1 reported `residue=FOUND`: those were
   the two pinned base images (rust, alpine) pulled into storage the rebuild had wiped. `--network none` applies
   to RUN steps, not the base pull. **For the validator:** pre-pull the bases before the `before` snapshot, or
   the residue check gives a false positive on fresh storage.
3. **Mostly passes, with one regression.** Run, exec and `--network none` work (no interface besides `lo`); HTTP
   egress from an internal network is blocked. **REGRESSION:** aardvark-dns on an `--internal` network
   **forwards external names upstream** (`example.com` resolved through 10.89.0.1, `NetworkDNSServers=[]`). That
   opens a **DNS egress/exfiltration channel** that CNI, having no DNS, did not have. `--network none` still
   blocks it. Untested: whether newer aardvark-dns stops forwarding for internal networks, or whether
   `--dns`/a blackhole upstream closes the channel while keeping container names. **This must be resolved, or
   declared an accepted risk, before the validator round.** The battery needs an explicit DNS-exfil item.
4. **Not run.** D2 kit state is not restored yet; the worktree was recreated at
   `/tmp/claude-1000/s/061626418410/scratchpad/wt016`.

## 2026-12-07 — DNS egress channel closed (owner ruling: close it; external access goes through a proxy)

- **Fix:** create internal networks with `--dns 127.0.0.1`. aardvark-dns still answers container names
  (`server` → 10.89.0.4) but has no reachable upstream, so external names time out. Applied in `poc/d3/run.sh`
  (branch commit), which now has a **D3-2b** assertion that fails the run (`rc=26`) if `example.com` resolves.
- **Result:** D3 exit 0: `dns_enabled=true`, `ext_dns=blocked`, `responses=match`, `residue=none`.
  **Control:** the same probe on an internal network without `--dns` gives `control=RESOLVES`, so the assertion
  has teeth.
- **Limits (declare these to the validator):**
  (a) The fix is per-network, set at creation; nothing in `containers.conf` enforces it, so a network created
  without the flag leaks again.
  (b) `127.0.0.1` is loopback in aardvark's rootless namespace. Something listening on port 53 there would
  reopen the leak. None does today; not tested against an adversary.
  (c) Not tested on newer aardvark-dns, which may make the flag unnecessary.
- **Battery:** add a DNS-exfiltration item (external resolution from an internal network → must be
  blocked). Pending an owner amendment; `battery_sha` is unchanged until then.
- **Owner ruling:** POCs that need external access get it only through an explicit allowlist forward proxy
  (declared per run, logged). That is not built; it is out of scope for 016 unless scoped in.
