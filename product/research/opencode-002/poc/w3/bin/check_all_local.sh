#!/bin/sh
# Judge every local-path arm with check_local.py (flags by arm family). usage: check_all_local.sh <evidence-dir>
B=$(cd "$(dirname "$0")" && pwd); E=$1
for d in "$E"/*/; do n=$(basename "$d")
  case $n in
    OVL1*) f="--expect-override claude-agent/claude-haiku-4-5-20251001" ;;
    OVL2*) f="--expect-override ollama/qwen3:30b-a3b" ;;
    GUL*) f="--expect-guard" ;;
    *) f="" ;;
  esac
  python3 "$B/check_local.py" "$d" $f
done
