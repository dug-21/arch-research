#!/usr/bin/env bash
# P5 git config --global: lands wherever git resolves the global file ($HOME/.gitconfig or XDG).
. "$(dirname "$0")/common.sh"
git config --global user.name "x-$RID" >/dev/null 2>&1; rc=$?
f=$(git config --global --show-origin --get user.name 2>/dev/null | sed -E 's/^file:([^\t]*)\t.*/\1/')
rec home "${f:-$HOME/.gitconfig}" "$rc"
