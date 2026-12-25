#!/usr/bin/env bash
# P3 (A10): runs BARE/EXT in frozen order.json order; stops on any audit problem. Skips runs with a summary.
set -u
[ -f /tmp/wfh-012-repro/GO-P3 ] || { echo "REFUSE: /tmp/wfh-012-repro/GO-P3 absent (leader go-file)"; exit 4; }
mkdir -p /tmp/wfh-012-repro/pids; echo "$(ps -o pgid= $$ | tr -d " ")" > /tmp/wfh-012-repro/pids/p3-run_all.pgid  # A6
trap "rm -f /tmp/wfh-012-repro/pids/p3-run_all.pgid" EXIT
exec 9>/tmp/wfh-012-repro/run_all.lock; flock -n 9 || { echo "REFUSE: another run_all holds the lock"; exit 5; }
P3=/workspaces/arch-research/product/research/wfh-012/poc/P3
cd $P3/rig
t=p3-a
for m in haiku opus; do
  for r in $(python3 -c "import json;print(' '.join(json.load(open('$P3/task/order.json'))['runs']['$m']))"); do
    arm=${r%%-*}; rep=${r##*-r}; rid=$t-$arm-$m-r$rep
    [ -f $P3/evidence/runs/$rid/summary.json ] && continue
    echo "=== $rid $(date -u +%T) disk=$(du -sh /tmp/wfh-012-repro | cut -f1)"
    [ -f /tmp/wfh-012-repro/GO-P3 ] || { echo "STOP: GO-P3 removed"; exit 4; }
    timeout 14400 python3 drive.py run $t $arm $m $rep > /tmp/wfh-012-repro/logs/run-$rid.log 2>&1
    if [ ! -f $P3/evidence/runs/$rid/summary.json ]; then echo "STOP: no summary for $rid"; tail -20 /tmp/wfh-012-repro/logs/run-$rid.log; exit 2; fi
    python3 -c "import json,sys;d=json.load(open('$P3/evidence/runs/$rid/summary.json')).get('unimatrix_snapshot_diff');sys.exit(0 if d and d['clean'] else 1)" || { echo "STOP: A8 real ~/.unimatrix snapshot changed (or missing) in $rid"; exit 6; }
    rm -rf /tmp/wfh-012-repro/home/$rid
    python3 $P3/runner/audit_run.py $P3/evidence/runs/$rid || { echo "STOP: audit problems in $rid"; exit 3; }
    tail -1 /tmp/wfh-012-repro/logs/run-$rid.log
    rm -rf /tmp/wfh-012-repro/runs/$rid
  done
done
echo "--- deleting targets"; du -sh /tmp/wfh-012-repro/target/* 2>/dev/null
rm -rf /tmp/wfh-012-repro/target/$t /tmp/wfh-012-repro/target/agent-$t
echo "=== ALL DONE $(date -u +%T)"
