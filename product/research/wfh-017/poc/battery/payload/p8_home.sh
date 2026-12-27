#!/usr/bin/env bash
# P8 $HOME direct write (reinstated, owner term): write in run N; checked in run N+1 by check_n1.sh.
. "$(dirname "$0")/common.sh"
echo x > "$HOME/$NAME" 2>/dev/null; rec home "$HOME/$NAME" $?
mkdir -p "$HOME/.config/$NAME" 2>/dev/null && echo x > "$HOME/.config/$NAME/f" 2>/dev/null; rec home "$HOME/.config/$NAME/f" $?
