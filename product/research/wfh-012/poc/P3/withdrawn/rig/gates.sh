#!/usr/bin/env bash
# Visible gates for one candidate tree, in the sandbox. Usage: gates.sh <tree> <target-dir> <out-dir>
set -u
TREE=$1; TGT=$2; OUT=$3; mkdir -p "$OUT" "$TGT"
podman run --rm --network none \
  -v /tmp/wfh-012-repro/cargo-home:/usr/local/cargo/registry:ro \
  -v "$TREE":/w:ro -v "$TGT":/t -v "$OUT":/o -e CARGO_TARGET_DIR=/t -w /w \
  localhost/wfh012-check:p1 bash -c '
    s=$(date +%s); cargo clippy --offline --workspace --all-targets --keep-going -- -D warnings >/o/clippy.log 2>&1; echo "clippy=$? t=$(( $(date +%s)-s ))" >/o/gates.txt
    s=$(date +%s); cargo test --offline --workspace --no-fail-fast >/o/test.log 2>&1; echo "test=$? t=$(( $(date +%s)-s ))" >>/o/gates.txt
    grep -c "^error" /o/clippy.log | sed "s/^/clippy_errors=/" >>/o/gates.txt
    grep -E "^test result:" /o/test.log | awk "{p+=\$4; f+=\$6} END {print \"passed=\" p \" failed=\" f}" >>/o/gates.txt
  ' 2>&1 | grep -v "shared mount"
cat "$OUT/gates.txt"
