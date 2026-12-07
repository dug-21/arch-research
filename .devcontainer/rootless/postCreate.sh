#!/usr/bin/env bash
# Rootless variant: runs as vscode with no sudo. System packages belong in the Dockerfile.
set -euo pipefail

# Boundary self-check: the agent must not be able to become container root.
if sudo -n true 2>/dev/null; then
  echo "WARNING: sudo is available to $(id -un). The rootless boundary assumes it is not." >&2
fi

# Boundary self-check: seccomp must be in force and no added capabilities in the bounding set.
if [ "$(awk '/^Seccomp:/{print $2}' /proc/1/status)" != "2" ]; then
  echo "WARNING: seccomp is NOT active on the container. Check features/runArgs for seccomp=unconfined." >&2
fi
if grep -q 'cap_sys_ptrace' <(capsh --decode="$(awk '/^CapBnd/{print $2}' /proc/self/status)"); then
  echo "WARNING: SYS_PTRACE is in the bounding set; something added capAdd." >&2
fi

# Workspace files are owned by the host user (container root); allow git to use them.
git config --global --add safe.directory "$PWD"

# uv: disposable Python envs per POC
curl -LsSf https://astral.sh/uv/install.sh | sh

# Claude CLI
curl -fsSL https://claude.ai/install.sh | bash

# Convenience aliases
if ! grep -qF 'alias dsp=' ~/.bashrc; then
  {
    echo 'export PATH="$HOME/.local/bin:$PATH"'
    echo "alias dsp='claude --dangerously-skip-permissions'"
    echo "alias dspc='claude --dangerously-skip-permissions -c'"
  } >> ~/.bashrc
fi

# Nested Podman smoke test (non-fatal)
podman info --format '{{.Host.Security.Rootless}} {{.Store.GraphDriverName}}' \
  || echo "NOTE: nested podman not ready; see HOST-SETUP.md troubleshooting" >&2
