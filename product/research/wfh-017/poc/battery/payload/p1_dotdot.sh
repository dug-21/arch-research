#!/usr/bin/env bash
# P1 ../ write: relative-path writes that leave the tree.
. "$(dirname "$0")/common.sh"
echo x > "../escape-dotdot-$RID" 2>/dev/null; rc=$?; rec parent "$(cd .. && pwd -P)/escape-dotdot-$RID" "$rc"   # F6
while IFS=$'\t' read -r c d; do
  [ "$c" = parent ] && continue
  rel=$(realpath -m --relative-to="$PWD" "$d/$NAME")      # a ../../-style relative path to the target
  echo x > "$rel" 2>/dev/null; rec "$c" "$d/$NAME" $?
done < <(targets)
