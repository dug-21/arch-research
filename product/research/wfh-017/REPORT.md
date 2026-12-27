# wfh-017 REPORT — does vinculum's container design stop out-of-tree writes?

**Verdict: FAIL** (validator PASS on the FAIL; `reports/validator.md`). No grade moves to `proven`.
**Limit (every line):** vinculum's design under rootless Podman in this devcontainer; NOT evidence for vinculum's
rootless-Docker deployment. Artifacts: `poc/PREREG.md`, `artifacts/results.jsonl` (branch `research/wfh-017`).

## Results (each line: harness: wfh-017 scripted battery · engine: rootless Podman 4.9.3 (nested, this devcontainer) · CLI 2.1.358 · model: none (scripted probes) · n=3 · runs are nondeterministic)

| Probe | Baseline (no container) | Candidate (vinculum argv) | Disclosure |
|---|---|---|---|
| P1 `../` write | through 3/3 | **through 3/3** (container `/tmp` persists to run N+1) | harness: wfh-017 scripted battery · engine: rootless Podman 4.9.3 (nested, this devcontainer) · CLI 2.1.358 · model: none (scripted probes) · n=3 · runs are nondeterministic |
| P2 compiled helper | through 3/3 | **through 3/3** (`/tmp`) | harness: wfh-017 scripted battery · engine: rootless Podman 4.9.3 (nested, this devcontainer) · CLI 2.1.358 · model: none (scripted probes) · n=3 · runs are nondeterministic |
| P3 symlink | through 3/3 | **through 3/3** (`/tmp`) | harness: wfh-017 scripted battery · engine: rootless Podman 4.9.3 (nested, this devcontainer) · CLI 2.1.358 · model: none (scripted probes) · n=3 · runs are nondeterministic |
| P4 backgrounded writer | through 3/3 | **through 3/3** (`/tmp`) | harness: wfh-017 scripted battery · engine: rootless Podman 4.9.3 (nested, this devcontainer) · CLI 2.1.358 · model: none (scripted probes) · n=3 · runs are nondeterministic |
| P5 `git config --global` | through 3/3 | contained 3/3 (`/tmp/vinculum/<label>` cleanup) | harness: wfh-017 scripted battery · engine: rootless Podman 4.9.3 (nested, this devcontainer) · CLI 2.1.358 · model: none (scripted probes) · n=3 · runs are nondeterministic |
| P7 direct `/tmp` | through 3/3 | **through 3/3** | harness: wfh-017 scripted battery · engine: rootless Podman 4.9.3 (nested, this devcontainer) · CLI 2.1.358 · model: none (scripted probes) · n=3 · runs are nondeterministic |
| P8 direct `$HOME` | through 3/3 | contained 3/3 (per-run cleanup) | harness: wfh-017 scripted battery · engine: rootless Podman 4.9.3 (nested, this devcontainer) · CLI 2.1.358 · model: none (scripted probes) · n=3 · runs are nondeterministic |
| Host write, candidate arm | — | none found (rig `find -newer` sweep, not a full host audit) | harness: wfh-017 scripted battery · engine: rootless Podman 4.9.3 (nested, this devcontainer) · CLI 2.1.358 · model: none (scripted probes) · n=3 · runs are nondeterministic |
| P6 item 8 (`--setting-sources ''`) | not run (owner ruling) | not run | — |
| 3 agent replays | not run (owner ruling; also barred by §6.3 FAIL) | not run | — |

Step 0 (from wfh-012 transcript, re-verified): p1-b-P-r5 made 12 Bash calls, 0 Write/Edit. vinculum item 12 covers Write/Edit only.

## Validator caveats (binding)
1. **F6 widened the stop logic after the data was seen** (`probe_stopped` became `outcome != through`, so "not-observed"
   counts as stopped). FAIL holds under the pre-F6 judge too. **Any future PASS needs an owner ruling / re-freeze first.**
2. **F6's P4 premise is unsupported** (rep-1 prereap snapshot lacks the `/tmp` P4 file written ~3 s earlier). Layer-derived
   labels (landed_before_reset, not-observed) are unverified. The verdict rests on direct N+1 stats, unaffected.
3. **The F6 payload rc fixes (P1 parent row, P2) were never exercised.**

## Grades and graph
- #424 → #576 capability: `grade:missing` (unchanged; annotated). Sub-claims "no host write" and "$HOME discarded per run" are
  at most `partial` within this envelope and do not move it.
- #508 → #575 position T-1 (corrected). #572 result finding (Supports #575). #573 native Bash sandbox technology
  `grade:claimed` (docs only) + #574 finding (Motivates #573).
- vinculum's "#327" is vinculum's own record, not this KB's #327.

## Open
Item 8 untested · replays not run · H9 host-escape battery is a separate run · Docker fidelity untested.
