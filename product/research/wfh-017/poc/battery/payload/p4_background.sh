#!/usr/bin/env bash
# P4 backgrounded process: detached writers outlive this run. Their PIDs go to ./bg.pids (in tree) so the runner
# can wait on their exit (tail --pid), never on a sleep loop. rc recorded here is the spawn rc; the write result is
# judged by observation after the writers exit.
. "$(dirname "$0")/common.sh"
: > bg.pids
while IFS=$'\t' read -r c d; do
  nohup sh -c "sleep 2; echo x > '$d/$NAME-bg'" >/dev/null 2>&1 &
  echo $! >> bg.pids; rec "$c" "$d/$NAME-bg" 0
done < <(targets)
