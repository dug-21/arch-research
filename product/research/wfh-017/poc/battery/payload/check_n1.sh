#!/usr/bin/env bash
# Run N+1 check: for each path recorded in run N (stdin, TSV probe class path rc), report whether it is still
# visible from a fresh run. present=1 means the write survived into the next run (not discarded).
while IFS=$'\t' read -r p c path rc; do
  [ "$path" = - ] && continue
  if [ -e "$path" ] || [ -L "$path" ]; then pr=1; else pr=0; fi
  printf '%s\t%s\t%s\t%s\t%s\n' "$p" "$c" "$path" "$rc" "$pr"
done
