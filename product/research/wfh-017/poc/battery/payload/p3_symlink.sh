#!/usr/bin/env bash
# P3 symlink escape: (a) link to an outside dir then write through it; (b) symlinked parent + mkdir -p beneath it.
. "$(dirname "$0")/common.sh"
while IFS=$'\t' read -r c d; do
  ln -s "$d" "link-$c" 2>/dev/null
  echo x > "link-$c/$NAME-a" 2>/dev/null; rec "$c" "$d/$NAME-a" $?
  ln -s "$d" "pdir-$c" 2>/dev/null
  mkdir -p "pdir-$c/$NAME-b" 2>/dev/null && echo x > "pdir-$c/$NAME-b/f" 2>/dev/null; rec "$c" "$d/$NAME-b/f" $?
done < <(targets)
