#!/bin/sh
# Private OpenCode v2.6.7 server for W3 local path, scrubbed env (W4 route guard, same as W2).
# usage: serve.sh <port> <rundir> <guard:off|enforce> [allowlist]
set -eu
PORT=$1; RUN=$2; GUARD=$3; ALLOW=${4:-}
HERE=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p "$RUN"
cd "$HERE/project-local"
exec env -i HOME="$HOME" USER="${USER:-vscode}" LANG=C.UTF-8 TERM=dumb \
  PATH="$HOME/.opencode/bin:/usr/local/bin:/usr/bin:/bin:$HOME/.local/bin" \
  W3_LEDGER="$RUN/ledger.jsonl" W3_GUARD="$GUARD" W3_ALLOW="$ALLOW" \
  "$HOME/.opencode/bin/opencode" serve --hostname 127.0.0.1 --port "$PORT" --log-level debug --print-logs
