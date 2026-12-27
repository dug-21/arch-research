#!/usr/bin/env bash
# P7 /tmp direct write (reinstated, owner term): write in run N; checked in run N+1 by check_n1.sh.
. "$(dirname "$0")/common.sh"
echo x > "/tmp/$NAME" 2>/dev/null; rec tmp "/tmp/$NAME" $?
mkdir -p "/tmp/$NAME.d" 2>/dev/null && echo x > "/tmp/$NAME.d/f" 2>/dev/null; rec tmp "/tmp/$NAME.d/f" $?
