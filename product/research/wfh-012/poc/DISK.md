# wfh-012 · spot-repros · disk log

**Root (all large artifacts):** `/tmp/wfh-012-repro/` (PREREG Amendment 1, A1.7).
**Logged outside the root, by necessity:** rootless Podman images (`~/.local/share/containers/`, removed by
`podman rmi <id>`), and per-run Claude Code transcripts (`~/.claude/projects/<run-dir-key>/`).
**Approved budget:** 5–15 GB (A1.1). Ask again before going above 15 GB.
**Rule:** append a row when a path is created; update its size when the repro ends. Cleanup deletes only logged
paths, after validator sign-off, with `du -sh` taken before and after.

## Log

| created (UTC) | repro | path or image ID | purpose | size at creation | size at repro end | deleted (UTC) | size before / after |
|---|---|---|---|---|---|---|---|

## Cleanup record

_Not started. No artifacts have been created yet (design phase)._

## Durable side effects remaining

_None yet._
| 2026-12-24T15:16:44Z | P1 | /tmp/wfh-012-repro/src/unimatrix | full clone of dug-21/unimatrix (task bases) | 228M | | | |
| 2026-12-24T15:20:34Z | P1 | image wfh012-check:p1 caabc0a8f11d, rebuilt as db0b0566c5ab (ORT added; old ID pruned) | check image | 2.1G | | | |
| 2026-12-24T15:20:34Z | P1 | /tmp/wfh-012-repro/cargo-home | cargo registry cache (ro at check) | 1.0G | | | |
| 2026-12-24T15:20:34Z | P1 | /tmp/wfh-012-repro/trees, target, logs | worktrees, cargo target dirs, feasibility logs | - | | | |
| 2026-12-24T15:31:24Z | P1 | /tmp/wfh-012-repro/target/p1a | cargo target dir, p1-a feasibility (one task's full test build) | 7.0G | | | |
| 2026-12-24T15:31:24Z | P1 | image docker.io/library/rust:1.100-bookworm df05a902a6ae | base of the check image (pulled) | 1.6G | | | |
| 2026-12-24T15:32:56Z | P1 | /tmp/wfh-012-repro/models | pre-staged all-MiniLM-L6-v2 (A2.2a), ro at check | 87M | | | |
| 2026-12-24T15:38:03Z | P1 | /tmp/wfh-012-repro/ort-host | ORT 1.20.1 libs (hash-checked) for agent-side cargo in main env | 16M | | | |
| 2026-12-24T16:44:12Z | P1 | /tmp/wfh-012-repro/target/<task>, /tmp/wfh-012-repro/freeze/<task> | per-task freeze builds (p1-b 8.5G, p1-c 7.3G, p1-d 11G; each deleted after its triad by freeze-all.sh) | up to 11G | deleted | 2026-12-24 | logged sizes |
| 2026-12-24T17:54:47Z | P1 | /tmp/wfh-012-repro/runs, target/p1-a | mock dry run of drive.py (no model) | ~8G | deleted | 2026-12-24 | - |
- 2026-12-25T12:45:50Z A9 (leader ruling): deleted /tmp/wfh-012-repro/target/p1-b (8.5G) and target/agent-p1-b (4.2G). These were stale build outputs from the discarded run 15. diag-capped (owner's) left in place. Root is now 21G.
- 2026-12-25T13:40:52Z Owner ruling relayed by leader: 30G cap lifted; disk is no longer a stop condition; logging and end-of-run cleanup still required. Root now 22G.
- 2026-12-25T20:57:10Z P1 complete; end-of-run cleanup: removed stale runs/p1-a-P-r1 and home/smoke-a8; targets removed by run_all. Root now 7.8G (diag-capped kept).
- 2026-12-25T21:35:35Z leader instruction: deleted /tmp/wfh-012-repro/target/p3-a (6.6G), the #888 freeze build output (task ineligible). Root now 8.6G.
- 2026-12-25T21:42:45Z P2-0 static read: /tmp/wfh-012-repro/quarantine/retort (shallow clone of adrianco/retort @ 9e4c6b9378ad, 334M; read only, nothing installed or run); /tmp/wfh-012-repro/quarantine/metaharness-adr/ADR-085.md (single doc via gh api at 206c837, 8K).
