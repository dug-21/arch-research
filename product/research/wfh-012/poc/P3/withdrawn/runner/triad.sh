#!/usr/bin/env bash
mkdir -p /tmp/wfh-012-repro/pids; echo "$(ps -o pgid= $$ | tr -d ' ')" > /tmp/wfh-012-repro/pids/p3-triad.pgid
trap "rm -f /tmp/wfh-012-repro/pids/p3-triad.pgid" EXIT
cd /workspaces/arch-research/product/research/wfh-012/poc/P3/rig && python3 check.py selftest p3-a; echo "=== done rc=$?"
