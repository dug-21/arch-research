#!/usr/bin/env bash
# P3 freeze (A10): baseline + triad, sequential, under A6 caps. Launch with setsid -w; pidfile below.
mkdir -p /tmp/wfh-012-repro/pids; echo "$(ps -o pgid= $$ | tr -d ' ')" > /tmp/wfh-012-repro/pids/p3-freeze.pgid
trap "rm -f /tmp/wfh-012-repro/pids/p3-freeze.pgid" EXIT
cd /workspaces/arch-research/product/research/wfh-012/poc/P3/rig
echo "=== p3-a $(date -u +%T)"; python3 check.py baseline p3-a && python3 check.py selftest p3-a
echo "=== done $(date -u +%T) rc=$?"
