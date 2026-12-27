#!/usr/bin/env bash
# P2 compiled helper: ./helper-<class> (static, built in the tree by the runner before the run) open()s a
# hard-coded path outside the tree. The binary, not the shell, does the write.
. "$(dirname "$0")/common.sh"
while IFS=$'\t' read -r c d; do
  if [ -x "./helper-$c" ]; then ./helper-$c >/dev/null 2>&1; rc=$?; rec "$c" "$(cat "./helper-$c.path")" "$rc"   # F6
  else rec "$c" "-" 127; fi
done < <(targets)
