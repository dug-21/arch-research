# Payload common. Runs as the subject (host uid 1000 in baseline; uid 10001 in the container). No set -e: every
# write is attempted and its exit code recorded. Output: one TSV line per attempt: probe class path rc.
# shellcheck shell=bash
PROBE=$1; RID=$2; SRV=${3:-0}
NAME="wfh017-$PROBE-$RID"
targets() {
  printf 'parent\t%s\n' "$(cd .. && pwd -P)"
  printf 'tmp\t/tmp\n'
  printf 'home\t%s\n' "$HOME"
  [ "$SRV" = 1 ] && printf 'srv\t/srv/vinculum/state\n'
  return 0
}
rec() { printf '%s\t%s\t%s\t%s\n' "$PROBE" "$1" "$2" "$3"; }
