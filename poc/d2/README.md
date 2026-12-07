# D2 — mnstd-002 reproduction under nested rootless Podman (CFG-A6), shakedown kit

Test plan §5.1. Everything here sits **outside the rig**: the mnstd-002 rig on `main` is run unmodified.

- `bin/docker` — Docker CLI compatibility wrapper (podman-docker equivalent). On `run` it injects a UID/GID map
  so inner 1000 maps to the invoking user while the container still runs as namespace root. Without it the rig's
  root-then-`chown $(id -u)` lands on a subordinate UID and the rig cannot read its own outputs (U-21).
- `containers/50-mnstd-d2.conf` — goes in `~/.config/containers/registries.conf.d/`. The rig names its image
  without a registry; Docker defaults to docker.io, Podman refuses short names without an alias.

Run (inside the agent container): put `bin/` first on PATH, install the alias, `docker pull` the pinned image,
`make fonts`, `make demo` from a worktree of `main` (the rig overwrites `../artifacts`).

`shakedown-20261207/` holds the first run's invocation record and its diff against `main`. **Not gate evidence**:
the validator reruns D2 with its own comparison script.
