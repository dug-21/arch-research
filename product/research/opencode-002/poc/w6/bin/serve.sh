#!/bin/sh
# Private OpenCode v2.6.7 server for W6, scrubbed env (W2/W4 route guard), read-only overlay.
# usage: serve.sh <server_cwd> <port>   (cwd = the repo for per-repo topology; any dir for shared)
set -eu
CWD=$1; PORT=$2
HERE=$(cd "$(dirname "$0")/.." && pwd)
cd "$CWD"
exec env -i W6_DUMMY=1 HOME="$HOME" USER="${USER:-vscode}" LANG=C.UTF-8 TERM=dumb \
  PATH="$HOME/.opencode/bin:/usr/local/bin:/usr/bin:/bin:$HOME/.local/bin" \
  OPENCODE_CONFIG="$HERE/task/${W6_OVERLAY:-overlay.readonly.json}" \
  "$HOME/.opencode/bin/opencode" serve --hostname 127.0.0.1 --port "$PORT" --log-level debug --print-logs
