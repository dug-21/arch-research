#!/bin/sh
# Start a private OpenCode v2.6.7 server for W2 with a scrubbed env (W4 route guard:
# no ANTHROPIC_*, CLAUDE_CONFIG_DIR, or parent CLAUDE_CODE_* reaches the Claude subprocess).
# usage: serve.sh <on|off> <port> <rundir>
set -eu
MODE=$1; PORT=$2; RUN=$3
HERE=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p "$RUN"
BOOT=$(date +%s%N)
echo "$BOOT" >> "$RUN/boots"
cd "$HERE/project"
exec env -i HOME="$HOME" USER="${USER:-vscode}" LANG=C.UTF-8 TERM=dumb \
  PATH="$HOME/.opencode/bin:/usr/local/bin:/usr/bin:/bin:$HOME/.local/bin" \
  UMX_W2_MODE="$MODE" UMX_W2_LEDGER="$RUN/ledger.jsonl" UMX_W2_BOOT="$BOOT" \
  "$HOME/.opencode/bin/opencode" serve --hostname 127.0.0.1 --port "$PORT" --log-level debug --print-logs
