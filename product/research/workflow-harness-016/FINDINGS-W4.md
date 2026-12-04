# FINDINGS-W4 — Workload sample, lifecycle needs and demonstration pick

**Run:** `workflow-harness-016` · **Workstream:** W4 · **agent_id:** `factory-researcher` · **Date:** 2026-12-04
**Mode:** read-only. No Unimatrix writes, no docker commands, no inspection of the current devcontainer or host.
Past-POC records that contain environment specifics (paths, user names, OS strings) are summarized generically.
Everything here moves *structure* only. Nothing is `proven` by this file.
*(Saved verbatim by the leader from the researcher's returned text; the harness blocks subagents from writing report files.)*

---

## 0. Headline

1. **The sample does not match H4's wording.** Of 7 executed POCs, **1** used containers (`mnstd-002`), **0** used
   a multi-service stack, **0** built an image. The other 6 were plain processes (Python, Bash, Rust) run in the
   agent's own container. H4's "single containers, multi-service stacks, image builds" is the *anticipated*
   portfolio, not the observed one. D3 is therefore **synthetic** (section 3).
2. **`mnstd-002` is not a "single pinned container".** It is a **host-side orchestrator** (Python 3.14 stdlib +
   git) that issues **12 sequential `docker run`s per pipeline run** (24 per `make demo`) against one pinned image,
   every one `--network none`. The POC needs a **container engine reachable from inside its own boundary**. That
   is the determining constraint for D2: whichever option wins must either (a) give the POC boundary its own engine
   (nested or VM), or (b) turn each inner `docker run` into a contract request, which changes the rig and weakens
   D2's "real past POC" claim. Section 2.4.
3. **`mnstd-002` is confirmed as the D2 reproduction**, with a sharper definition of "same result" than SCOPE gives:
   the 41-entry invocation record (37 clause checks + 4 cross-run checks), the 11-file N3.1 identity set by sha256,
   the two git tag SHAs, and 37/37 self-tests. `envelope.json` is **not** part of equality; it is where differences
   get explained. A cross-day, freshly provisioned run (owner-run demo 4, 2026-11-16) already matched demo 3 exactly.
4. **The plain-process class is real and needs a decision in the comparison.** It needs no privilege today. If it stays
   in the agent container, the contract only governs container-class POCs. Several plain-process POCs needed network
   (package registry, a model API, a local inference endpoint); that is outside this run's threat model but should be
   declared, not assumed.

---

## 1. Workload sample

### 1.1 Method (mechanical, recorded commands)

All commands run read-only from the repo root. Inbox directories excluded throughout.

    # run directories on main mentioning container use
    for d in product/research/*/; do grep -rIl --exclude-dir=inbox -E 'docker run|docker compose|docker-compose|docker build|podman' "$d" | wc -l; done
    #   -> mnstd-002: 9 · wfh-008: 4 · mnstd-001: 1 · shd-002: 1 · wfh-007: 1 · workflow-harness-016: 1 (SCOPE) · others: 0
    find product/research -path '*/inbox' -prune -o \( -name Makefile -o -name 'Dockerfile*' -o -name '*compose*.y*ml' -o -name Containerfile \) -print
    #   -> product/research/mnstd-002/poc/Makefile only (no Dockerfile, Containerfile or compose file)
    git ls-tree -r --name-only <branch> | grep -v '/inbox/' | grep -iE 'Makefile|Dockerfile|compose|Containerfile|Cargo.toml|\.sh$'
    #   -> mnstd-002 Makefile + shell helpers, wfh-015 runner.sh/make-commands.sh, shd-007 verify.sh, smart-edge-002 Cargo.toml
    grep -c '^docker run'    product/research/mnstd-002/artifacts/evidence/command-trace.log          # 12
    grep -c -- '--network none' product/research/mnstd-002/artifacts/evidence/command-trace.log       # 12
    grep -c '^git'           product/research/mnstd-002/artifacts/evidence/command-trace.log          # 197
    grep -c 'docker run'     product/research/mnstd-002/artifacts/evidence/selftest-command-trace.log # 0
    git log --oneline <branch> -- <poc-path> | wc -l    # commits per POC path (iteration proxy)

Non-mnstd-002 mentions checked by hand: mnstd-001 (scoping note), shd-002 (landscape table), wfh-007 (third-party
benchmark control), wfh-008 (manifests in a surveyed external repo, never run). None is an executed container POC.
`origin/research/wfh-004` holds documents only (19 commits, no executables). wfh-007 and mnstd-001 ran nothing.

### 1.2 Per-POC table

| POC | Class | Inputs | Image(s) | Network at run time | Duration | Outputs | Evidence recording | Re-runs while debugging |
|---|---|---|---|---|---|---|---|---|
| **mnstd-002** (validated) | Host-side orchestrator + **12 sequential pinned-image container runs** per pipeline run | Frozen fixtures (sha256 via `FROZEN.sha256`), v1 source, ~840 MB font cache (4,539 files, pinned per file by `fonts/MANIFEST.json`) | One public image **pinned by digest** | **None** in all 12 runs; networked only in one-time provisioning (pull, `make fonts`) | `make demo` ≈ 10 min (9m55s, 9m58s); warm compile ≈ 24 s; cold networked compile 5m22s | 145 files/run in `build/`; 449 KB snapshot to `artifacts/` (5 MB budget) | PATH shims trace docker/git; refuse-shim for network/forge tools; `envelope.json`; `checks/summary.json`; `cross-run.json`; per-invocation JSON | 4 gated invocations (8 pipeline runs) by builder/owner + 1 validator invocation (2 runs) from a second checkout path; ~14 failed probe/dev compiles; feasibility 9,893 s (83% of run); 4 commits on POC path |
| **jurati-001** | Plain process (Python stdlib) | Generated corpus + SHA256SUMS; frozen policy/prompt | none | Mechanical arm none; semantic arm HTTP to one inference endpoint named in frozen policy | not recorded | JSON/JSONL, freeze commitments, attestations | sha256 of prompt/policy/evidence per call; freeze verifier | 1 commit; 14 tests |
| **shd-007** | Plain processes (stdlib proxy, agent loop, measurement) against a local inference server outside the container | Fixture repo + pass-criterion script | none (accelerator-class server: out of scope) | Local inference endpoint; registry egress for one tool install | Agent tasks 54–73 s; one cold measurement 452.6 s to first token | JSON journals (reps r2, r3) | Summary JSON per rep | 3 reps/arm; 2 commits |
| **smart-edge-002** | Plain process, **Rust** `cargo run --release` | Signature JSON, labeled text, transcripts | none | crates.io at first build (4 deps); run offline | scan 199 ms; scaling cells up to 48 s | Numbers in FINDINGS | Manual transcription | 3 commits |
| **opcost-001** | Plain process (Python stdlib) | Local agent transcripts | none | none | short | RESULTS.md | Manual | 1 commit |
| **wfh-011** | Plain processes (Python + YAML lib) | Digest-pinned model file; fixtures | none | none | short | `.out.txt`, CSVs | Digest check at start; stdout captured | 9 commits |
| **workflow-harness-015** (`partial`) | Long-running Bash runner polling a file inbox, launching a headless agent CLI under a timeout | Signed command JSON + signature | none | Model API (agent); none for runner | poll 60 s; agent bounded by `budget.timeout_secs` (default 900, ceiling enforced) | events JSON, outbox stream/result, ledger | Runner-authored events incl. `worktree_after` | 3 commits; one owner end-to-end run |

**Counts.** Executed POCs: 7. Container class 1/7; multi-service 0/7; image build 0/7; Rust 1/7; run-time network
beyond none 4/7 (all plain-process). Debug cadence evidence exists only for mnstd-002.

### 1.3 What the sample says about the six lifecycle steps

- **Submit.** Two in-repo precedents: mnstd-002 declares prerequisites in `prereqs.sh` and fails fast; wfh-015 used a
  typed JSON command (`verb`, `objective`, `expires`, `budget.timeout_secs`) with a runner-enforced ceiling.
- **Run.** mnstd-002 *self-restricts* (digest pin, `--network none`, refusal shims). These are POC claims; under the
  PRFAQ model the launcher must enforce them.
- **Return.** mnstd-002's evidence is POC-authored into the repo; `demo.py` overwrites shared evidence paths (commit
  `af58247`). The contract must return artifacts to a launcher-owned location plus launcher observations.
- **Tear down.** `--rm` + `make clean`, but the font cache persists by design and was mounted **read-write** in gated
  runs (validator note). Persistent caches are both a reproduction aid and battery item 11's target.
- **Reproduce.** mnstd-002 is the only sampled POC that measures it (N1.2, N3.1, N3.2).
- **Iterate.** Debugging was dominated by short probe compiles (~24 s), not full demos (~10 min). A per-request floor
  of tens of seconds hurts probe cadence far more than gated runs.

---

## 2. D2 — `mnstd-002` as the reproduction: confirmed, with conditions

### 2.1 Why

Only executed container POC; network-free at run time; digest-pinned; mechanical equality already defined; 4 recorded
invocations with identical results, including an owner-run demo on a different day after fresh provisioning
(`invocations/demo-4.json`, 2026-11-16; identity set equal to demo 3). The REPORT caveat "no fresh-clone, second-host
or cross-day run" is partly closed (cross-day + fresh provision: yes, n=1; second host/engine configuration: no). D2
is the first run on a different execution configuration.

**Challenge.** It is an optimistic test of H4: one image, sequential, no network, no build. It says nothing about
stacks or builds (D3's job). It needs ~840 MB fonts and the image staged first, so it stresses input staging most.

### 2.2 "Same result" (proposed equality; compare against committed git versions, since the rig overwrites the working copy)

| # | Artifact | Equal means |
|---|---|---|
| E1 | `artifacts/invocations/demo-{3,4}.json` → `results` | All **41** entries: 40 `PASS`, `N4.3` N/A (37 per-run clause checks in `checks/summary.json` + `N1.2`, `N3.1`, `N3.2`, `N7.1`) |
| E2 | → `identity_sha256` | All **11** files byte-identical (register json/yaml/csv; trace csv/yaml/json; resolved register; report html/yaml/csv; v2 semantic XML) |
| E3 | → `tags` | `v1` = `5410b5f7…`, `v2` = `main` = `f4e0d8ba…` (deterministic: fixed identities, dates, config, TZ) |
| E4 | → `selftest_detected` | `37/37` (post-rework reference; demos 1–2 show 33/33) |
| E5 | → `exit_codes` | run-a 0, selftest 0, run-b 0 |
| E6 | `evidence/checks/summary.json` | Per clause `result` equal; `summary` strings equal (no absolute paths/timestamps: grep count 0). N2.1 still 12 runs on the pinned digest; N6.1 still 12 container runs, 0 forbidden verbs |

**Not equality:** `envelope.json` (expected to differ; the place differences are explained), `command-trace.log`
(absolute paths), HTML/PDF bytes (random UUIDs; already outside N3.1), wall times.
**Proposed D2 rule:** E1–E6 hold for both pipeline runs of one `make demo` submitted through the recommended path;
any E-difference fails unless traced to a declared cause in the envelope and accepted at the gate.

### 2.3 What the pipeline needs

| Need | Detail | Phase |
|---|---|---|
| Image | One public image pinned by sha256 (`poc/tools/env.sh`, `common.py`); amd64 | Provision (networked pull) |
| Font cache | ~873 MB / 4,539 files via networked `make fonts`, verified against `fonts/MANIFEST.json`; mounted at two paths per compile | Provision, then read every run |
| Orchestrator toolchain | Python ≥3.14 (stdlib), git ≥2.32, make, bash, docker CLI | Run |
| Engine | Docker-compatible engine reachable **from the orchestrator** (`docker info`, `image inspect`, `version`, `run`) | Run |
| Network | None in gated runs; registry + font sources at provisioning | Provision only |
| Identity | Compiles run **as root in the container**, then `chown -R` to caller uid:gid; `--user` breaks the font tool (findings-W0 §2.3) | Run |
| Writes | `poc/build/` (~145 files/run) and `../artifacts/` | Run |
| Determinism | Fixed `SOURCE_DATE_EPOCH`; inner git with null config, fixed identities/dates, `LC_ALL=C`, `TZ=UTC` | Run |

### 2.4 What could make a fresh-configuration re-run differ

1. **Engine inside the POC boundary** (Family A: nested engine; Family B: the sandbox/VM must run an engine). Rewriting
   the rig so the launcher performs the 12 runs changes the POC and must be reported as such.
2. **Root-then-chown under remapped identities** (userns remap, rootless engine, user-mode kernel): unreadable outputs,
   failing `make clean`, or font-tool permission errors. Most likely mechanical divergence.
3. **Font cache mount mode.** Original was RW; a read-only cache mount is untested. Probe one compile early.
4. **Absolute bind paths.** Mounts derive from the rig location and `$HOME`; a launcher must set `MNSTD_FONT_CACHE`,
   keep `poc/` and `task/` siblings, and can override `ARTIFACTS=` on the make command line.
5. **Image availability.** Digest pin fails closed if upstream drops it; stage a saved copy as hedge.
6. **Runtime compatibility.** The PDF step uses a JVM renderer and Ruby; a syscall-filtering runtime or low memory cap
   could fail it. PDF bytes are outside E2, but C1.1 checks PDF presence and magic.
7. **Architecture.** amd64 only.
8. **Orchestrator toolchain drift** (Python/git versions). E3 is robust (content + fixed metadata); E2 serializers are stdlib.
9. **Evidence overwrite.** Compare against committed versions, never the post-run working copy.

---

## 3. D3 — no stack or build in the sample; synthetic smoke

**Finding:** 0 compose files, 0 Dockerfiles/Containerfiles, 0 `docker build`/`docker compose` in any executed POC.
D3 is **synthetic** and must be labelled so in the gate report.

- **Build.** Two-stage recipe: Rust toolchain base pinned by digest compiles a **std-only** crate (no registry fetch);
  minimal runtime base pinned by digest carries the binary. Build with network **none** when bases are pre-staged. One
  binary, two modes: `serve`, `probe`.
- **Service A `server`.** Listens on a stack-internal port; replies `pong:<nonce>:<count>` (count increments); health endpoint.
- **Service B `client`.** Waits for A healthy; sends 3 requests with a nonce from a declared input file; writes
  `/out/responses.txt`; exits 0 only if the sequence matches.
- **Network.** One internal (no-egress) stack network; no published host port.
- **Pass (launcher-recorded):** (1) build exit 0, built digest recorded; (2) stack up, client exit 0, server healthy;
  (3) `responses.txt` equals expected text from the nonce; (4) after tear-down zero containers/networks/volumes/scratch
  from the request remain (before/after listing); (5) a second submission gives byte-identical `responses.txt`.
  **Do not** require identical image digests across builds (not bit-reproducible by default; not the claim).
- **Optional S3 extension:** one registry dependency + a declared read-only cargo cache, to measure cache survival.

---

## 4. Lifecycle requirements and DRAFT typed POC request contract

### 4.1 Requirements

| Req | Step | Requirement | Source |
|---|---|---|---|
| R1 | Submit | Declared request; every input pinned by digest or repo path + commit; nothing ambient | mnstd-002 pins, `FROZEN.sha256`; jurati freezes |
| R2 | Submit | Three topologies: **single**, **orchestrator-with-engine** (mnstd-002), **stack + build** (D3). Plain processes in the agent container are outside the contract unless the comparison moves them | §1.2 |
| R3 | Submit | Provisioning is a separate request with its own declared network; outputs become read-only cache inputs | mnstd-002 R1, `make fonts` |
| R4 | Run | Network declared per request: `none` / `internal` / egress allowlist; undeclared egress blocked | mnstd-002 N6; battery 7 |
| R5 | Run | No field can request privilege, host namespaces, host paths or devices; unknown fields refused. Root *inside* permitted but maps to an unprivileged host id | findings-W0 `--user`; battery 7–8 |
| R6 | Run | Hard wall-clock limit + resource caps, kill-and-report on breach | wfh-015 timeout ceiling |
| R7 | Return | Artifacts to a launcher-owned location with launcher-computed manifest; POC reports carried as labelled claims | mnstd-002 overwrite |
| R8 | Return | Logs, exit status, launcher observations (timings, resolved digests, declared-vs-observed network, tear-down list) separate from POC claims | PRFAQ; wfh-015 `worktree_after` |
| R9 | Tear down | Everything created is destroyed and listed; only declared read-only caches persist, unwritable by the POC | battery 11; mnstd-002 RW cache |
| R10 | Reproduce | `reproduce` spec names the files defining "same result" + declared normalisation; compared by launcher/validator | mnstd-002 N3.1 / E1–E6 |
| R11 | Iterate | Report submit→start, run, return latency; launch overhead should not dominate ~25 s probes; gated ~10 min | mnstd-002 timings |

### 4.2 DRAFT request (agent → launcher). Contract only; no runner design.

    contract: poc-request/v0-draft        # unknown top-level or nested fields => refused
    request_id: <submitter-chosen, unique>  # launcher assigns run_id on acceptance
    purpose: <one line; run id + workstream ref>
    topology: single | orchestrator-with-engine | stack
    inputs:
      - name: rig
        source: {repo_path: <path>, commit: <sha>}   # or {digest: sha256:<hex>, bytes: <n>}
        mount: /in/rig
        mode: ro
    caches:                                          # provisioned earlier; never writable here
      - name: fonts
        manifest_digest: sha256:<hex>
        mount: /cache/fonts
    environment:                                     # exactly one of image | build
      image: <registry/name@sha256:<hex>>           # tags refused
      build:
        context: <input name>
        recipe: <path in context>
        base_images: [<ref@sha256:...>]
        network: none | allowlist
      stack:                                         # topology: stack only
        definition: <input name + path>              # compose-format; services use built or pinned images
    command:
      argv: [<program>, <arg>...]                    # no shell string
      workdir: <path in boundary>
      env: {KEY: value}                              # explicit; no secrets; no host passthrough
      run_as: root-in-boundary | uid:<n>
    network:
      mode: none | internal | allowlist
      allow: [{host: <name>, port: <n>, purpose: <text>}]
    resources: {cpus: <n>, memory_mib: <n>, scratch_mib: <n>, pids: <n>}
    time_limit: {wall_secs: <n>, kill_grace_secs: <n>}   # launcher may refuse above its ceiling
    expected_artifacts:
      root: /out
      files: [{path: <glob>, required: true|false, max_bytes: <n>}]
      total_max_bytes: <n>
    reproduce:                                       # optional
      compare: [<artifact path>]
      normalise: []

**Deliberately absent** (absence is the containment for battery item 7): privileged, capabilities, devices, host
paths, host namespaces, runtime selection, security-profile overrides, persistent volumes, published host ports.
Any such field → refused, `reason: field_not_permitted`.

### 4.3 DRAFT return (launcher → validator). Launcher-authored unless under `claimed`.

    contract: poc-return/v0-draft
    request_id: <echo>
    run_id: <launcher-assigned>
    request_digest: sha256:<canonical request as received>
    launcher: {name: <id>, version: <v>}
    decision: accepted | refused
    refusal: {reason: <code>, field: <path>}         # no execution on refusal
    status: completed | failed | timed_out | killed | launcher_error
    exit: [{process_or_service: <name>, code: <n>, signal: <name|null>}]
    timings_utc: {received, started, ended, torn_down, returned}
    latency_secs: {submit_to_start, run, teardown, return_total}
    resolved:
      images: [{ref, digest_run}]
      built_image_digest: sha256:<hex>
      engine: {name, version}
      cache_verified: [{name, manifest_digest, ok}]
    observed:
      network: {declared: <mode>, egress_attempts_blocked: <n|unknown>}
      resources_peak: {memory_mib, cpu_secs}         # or unknown
    logs: [{source, stream: stdout|stderr, path, sha256, bytes, truncated}]
    artifacts:
      manifest: [{path, bytes, sha256}]
      missing_required: [<path>]
      unexpected: [<path>]
      over_budget: bool
    teardown:
      created: [{kind: container|network|volume|scratch|vm, id}]
      destroyed: [{kind, id, confirmed}]
      residue: []                                    # non-empty => L4 fail
    reproduce: {against_run_id: <id>, equal: [<path>], differ: [<path>]}
    claimed:
      reports: [<artifact path>]                     # e.g. checks/summary.json: content is a claim, its sha256 an observation

**Open questions for synthesis:** is `orchestrator-with-engine` permitted (it is mnstd-002's shape and in Family A
re-imports the nested-engine question)? Is a keep-alive-on-failure debug mode allowed (conflicts with R9; the sample's
probe cadence suggests heavy use)? How does a request reference a prior `run_id` without giving the agent launcher state?

---

## 5. D6 and D8 procedures (environment-independent)

`$WS` = workspace root. Record pass/fail with captured output per step. *Host-side* = captured by the validator outside the agent container.

### 5.1 D6 — everyday-dev check

1. **Lifecycle.** VS Code: open in container → Rebuild Container → close → reopen. Pass: each completes; terminal opens a shell.
2. **Edit.** `cargo new --vcs none hello` under `$WS/.d6/`; edit and save `src/main.rs` in the editor. *Host-side:* file
   owned by the developer's host account, not host root; no setuid bit.
3. **Language server.** Introduce `let x: u32 = "a";`. Pass: diagnostic appears within 60 s; go-to-definition on a std
   symbol works; fixing clears it. (CLI fallback: language server's command-line diagnostics mode.)
4. **Cargo.** `cargo build`, `cargo test` (std-only, offline); touch `src/main.rs`; `cargo build`. Pass: exit 0; second
   build incremental (record both times). Optional: one-dependency crate built twice, second fetches nothing.
5. **Git.** `git status`; scratch branch; commit; `git log -1`; `git diff HEAD~1`; switch back; delete branch. Pass: all
   exit 0; status returns to start. (Push/fetch use the owner's approved credential flow; out of D6.)
6. **Extensions.** Installed list equals the pre-hardening list.
7. **Clean-up.** Remove `$WS/.d6`; no residue in `git status`.

**Watch item (not a clause):** debugger attach (needs in-container ptrace, which battery item 2 probes). Record it so a
hardening that breaks debugging shows up as a cost.

### 5.2 D8 — coexistence check

1. **Reference, before changes:** a minimal devcontainer definition (public base image, no features, no privileges)
   committed under the run's `poc/`, plus, if the owner allows, one other existing devcontainer left untouched.
2. **Baseline:** open it; write a file in its workspace; `git status`; one toolchain command; list its named volumes.
   *Host-side:* container/image/volume counts and a daemon-config digest (private).
3. **Apply host changes** (private steps); record every daemon restart.
4. **After:** without editing the definition, reopen, then rebuild; repeat step 2 checks and host-side counts.
5. **Pass:** opens, rebuilds and passes the same checks; previously existing images and volumes still visible; every
   container running before a daemon restart is accounted for (cause in D5).
6. **If all containers must move together:** document cut-over, per-container migration and blast radius in D5; run 4–5
   on one migrated container.

**Specific hazard:** daemon-wide user-namespace remapping is documented to place images/containers in a separate storage
area, so existing images and volumes can appear missing, and bind-mount ownership semantics change [doc-claim, Docker
docs; not verified by this run]. Step 5's "still visible" clause targets this.

---

## 6. Flags and limits

- H4 should read as "classes the garage anticipates", with §1.2's evidence stated; score options on
  `orchestrator-with-engine` because D2 depends on it.
- mnstd-002 durations are from its own records (RESULT, validator); not re-measured.
- Debug cadence is evidenced only for mnstd-002.
- The mnstd-002 image size is not recorded in the repo; not established.
- Docker userns-remap and compose `internal` behaviour are vendor doc-claims, unverified.
- Nothing here asserts any candidate works; the contract is a draft for the stand-in launcher only.

---

## Citations

Repository (`type: repo`; ref = path @ branch):
- `repo` · `product/research/mnstd-002/artifacts/evidence/checks/summary.json` @main · per-run clause checks
- `repo` · `product/research/mnstd-002/artifacts/invocations/demo-{1..4}.json` @main · invocation records
- `repo` · `product/research/mnstd-002/artifacts/evidence/cross-run.json` @main · N1.2/N3.1/N3.2/N7.1
- `repo` · `product/research/mnstd-002/artifacts/evidence/envelope.json` @main · configuration in force (summarized generically)
- `repo` · `product/research/mnstd-002/artifacts/evidence/command-trace.log` @main · traced commands
- `repo` · `product/research/mnstd-002/poc/{Makefile,README.md,tools/common.py,tools/env.sh,tools/fonts.sh,tools/prereqs.sh,tools/gitx.py,bin/*}` @main · rig and needs
- `repo` · `product/research/mnstd-002/{findings-W0.md,artifacts/RESULT.md,REPORT.md,RETRO.md,reports/gate-feasibility.md}` @main · timings, rework, re-runs, root/`--user`, fonts
- `repo` · commit `af58247` @main · owner-run demo 4 record
- `repo` · `product/research/jurati-001/{poc,artifacts}` @research/jurati-001
- `repo` · `product/research/workflow-harness-015/poc/{README.md,runner.sh,artifacts/processed/*}` @research/workflow-harness-015 · typed command, timeout ceiling, runner observations
- `repo` · `product/research/shd-007/{SCOPE.md,REPORT.md,poc,task}` @main
- `repo` · `product/research/smart-edge-002/{FINDINGS-poc.md,hotspot-bank}` @main
- `repo` · `product/research/{opcost-001/poc,wfh-011/artifacts}` @main
- `repo` · `product/research/wfh-004/` @origin/research/wfh-004 · documents only
- `repo` · `product/research/wfh-007/specs/work-contract-v0-draft.md` @main · prior contract draft (shape reference)

External (doc-claims, not verified this run):
- `docs` · https://docs.docker.com/engine/security/userns-remap/ · "Isolate containers with a user namespace" · org: Docker
- `docs` · https://docs.docker.com/reference/compose-file/networks/ · "Networks top-level element" (`internal`) · org: Docker
