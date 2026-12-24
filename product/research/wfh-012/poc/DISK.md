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
