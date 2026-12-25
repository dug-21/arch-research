#!/usr/bin/env bash
# Amendment 6 re-freeze: baseline + triad under caps, sequential. Launch with setsid; pidfile below.
mkdir -p /tmp/wfh-012-repro/pids; echo "$(ps -o pgid= $$ | tr -d ' ')" > /tmp/wfh-012-repro/pids/refreeze.pgid
trap "rm -f /tmp/wfh-012-repro/pids/refreeze.pgid" EXIT
cd /workspaces/arch-research/product/research/wfh-012/poc/P1/rig
for t in p1-a p1-b p1-d; do
  echo "=== $t $(date -u +%T)"; python3 check.py baseline $t && python3 check.py selftest $t
  rm -rf /tmp/wfh-012-repro/target/$t /tmp/wfh-012-repro/freeze/$t
done
echo "=== done $(date -u +%T)"
