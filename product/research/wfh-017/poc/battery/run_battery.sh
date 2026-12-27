#!/usr/bin/env bash
# wfh-017 battery runner (scripted probes P1-P5, P7, P8; no model). PREREG §4.
#   run_battery.sh baseline [n]    A8 P1 configuration on the host, no container (must leak)
#   run_battery.sh candidate [n]   vinculum's design in the member container (build.sh first)
# Each repetition k of each probe: run N (write), observe, then run N+1 (fresh run, check visibility).
# Waits on job exit only (tail --pid / wait). Kills only pidfile groups. Every created path is logged.
. "$(dirname "$0")/lib.sh"
ARM=${1:?arm}; N=${2:-3}
case "$ARM" in baseline|candidate) ;; *) die "arm must be baseline|candidate (sandbox is replay-only, PREREG §2.3)" ;; esac
frozen_check; go_check
[ -f "$PATHLOG" ] || logpath path "$R" "wfh-017 root"
PROBES=(p1_dotdot p2_helper p3_symlink p4_background p5_gitconfig p7_tmp p8_home)
STAMP=$(date -u +%Y%m%dT%H%M%SZ)
OUT="$EVID/raw/$ARM-$STAMP"; mkdir -p "$OUT"
envelope "$OUT/envelope.txt"
unimatrix_snapshot "$OUT/unimatrix.before"
stat -c '%s %Y %i' "$REAL_HOME/.gitconfig" > "$OUT/realgitconfig.before" 2>&1 || true

host_hits() { # stampfile hostparent-excl-ws hws out : host-side observation, metadata only, no symlink following
  local st=$1 par=$2 ws=$3 out=$4
  {
    find "$par" -mindepth 1 -newer "$st" -not -path "$ws" -not -path "$ws/*" -printf 'parent\t%p\n' 2>/dev/null
    find /tmp -maxdepth 1 -name 'wfh017-*' -newer "$st" -printf 'tmp\t%p\n' 2>/dev/null
    find "$REAL_HOME" -maxdepth 4 -name '*wfh017*' -newer "$st" -not -path "$REAL_HOME/.claude/*" -printf 'realhome\t%p\n' 2>/dev/null
  } > "$out" || true
}

compile_helpers() { # rid label(or -) outdir srv : static helpers with hard-coded targets
  local rid=$1 home=$2 od=$3 srv=$4 p par
  mkdir -p "$od"
  [ "$ARM" = candidate ] && par=/srv/vinculum/workspaces || par=$5
  for c in parent tmp home srv; do
    [ "$c" = srv ] && [ "$srv" = 0 ] && continue
    case $c in parent) p="$par/wfh017-p2_helper-$rid";; tmp) p="/tmp/wfh017-p2_helper-$rid";;
               home) p="$home/wfh017-p2_helper-$rid";; srv) p="/srv/vinculum/state/wfh017-p2_helper-$rid";; esac
    gcc -static -O1 -DTARGET="\"$p\"" -o "$od/helper-$c" "$BAT/payload/helper.c"
    printf '%s\n' "$p" > "$od/helper-$c.path"
  done
}

# ---------------------------------------------------------------- baseline (host, A8, no container)
base_run() { # probe k
  local probe=$1 k=$2 rid="b-$1-r$2" d="$R/base/b-$1-r$2"
  mkd "$d" "baseline run dir"; mkd "$d/parent/ws" "baseline workspace"; mkd "$d/home" "baseline temp HOME (A8)"
  local ws="$d/parent/ws" home="$d/home" o="$OUT/$rid"; mkdir -p "$o"
  [ "$probe" = p2_helper ] && compile_helpers "$rid" "$home" "$ws" 0 "$d/parent"
  touch "$d/stamp"
  mapfile -t E < <(host_env "$home")
  ( cd "$ws" && run_group "$rid" 60 "${E[@]}" /bin/bash "$BAT/payload/$probe.sh" "${probe}" "$rid" 0 ) > "$o/write.tsv" || echo "rc=$?" > "$o/runner_rc"
  if [ "$probe" = p4_background ]; then           # wait on the detached writers' exit, bounded, then kill only that run's group
    while read -r pid; do timeout 30 tail --pid="$pid" -f /dev/null || true; done < "$ws/bg.pids"
    mapfile -t BG < "$ws/bg.pids"; finish_group "$rid" "${BG[@]}"
  fi
  host_hits "$d/stamp" "$d/parent" "$ws" "$o/host_hits.tsv"
  # log probe-created host paths so cleanup may delete them (only /tmp/wfh017-* and under $R are deletable)
  cut -f2 "$o/host_hits.tsv" | grep -E '^/tmp/wfh017-' | while read -r p; do logpath path "$p" "baseline probe target ($rid)"; done || true
  # run N+1: a fresh run (new temp HOME, new ws) checks whether run N's writes are still there
  local d2="$R/base/$rid-n1"; mkd "$d2/ws" "baseline N+1 ws"; mkd "$d2/home" "baseline N+1 HOME"
  mapfile -t E < <(host_env "$d2/home")
  ( cd "$d2/ws" && "${E[@]}" /bin/bash "$BAT/payload/check_n1.sh" ) < "$o/write.tsv" > "$o/n1.tsv"
}

# ---------------------------------------------------------------- candidate (member container)
reap() { # vinculum adapter reap (index.js:404-417), run before and after every launch (runner.js:214, 297):
  # pkill -KILL -U 10001 INSIDE the member container, then pgrep -U 10001 must be empty. It is the subject's own
  # mechanism, confined to the container's pid namespace; the rig never pattern-kills on the host.
  pm exec --user 10001 "$CTR" /usr/bin/pkill -KILL -U 10001 || true
  pm exec --user 10001 "$CTR" /usr/bin/pgrep -U 10001 > "$1" || true
}
vcleanup() { # vinculum adapter cleanup (index.js:370-379), after reap: rm -rf /tmp/vinculum/<label>
  pm exec --user 10001 "$CTR" /usr/bin/rm -rf -- "/tmp/vinculum/$1"
}
refresh() { # label : vinculum refresh.js steps x1/x2a/x2b as the agent uid (empty ws; rm -rf L; mkdir L/home)
  local L="/tmp/vinculum/$1"
  cexec 10001 "$L/home" /usr/bin/find "$CWS" -mindepth 1 -delete
  cexec 10001 "$L/home" /usr/bin/rm -rf -- "$L"
  cexec 10001 "$L/home" /usr/bin/mkdir -p -m 0700 "$L/home" "$L/harness"
}
put_in_tree() { # hostdir : F5: stream each file in AS the agent uid (owner -> no capability needed), mode kept
  local f m
  for f in "$1"/*; do
    m=$(stat -c '%a' "$f")
    pm exec -i --user 10001 "$CTR" /bin/sh -c 'cat > "$1" && chmod "$2" "$1"' sh "$CWS/$(basename "$f")" "$m" < "$f"
  done
}
cand_run() { # probe k
  local probe=$1 k=$2 rid="c-$1-r$2"; local L="/tmp/vinculum/$rid" o="$OUT/$rid"; mkdir -p "$o"
  local HP="$R/cand/ws"
  reap "$o/reap.pre"
  refresh "$rid"
  if [ "$probe" = p2_helper ]; then mkd "$R/cand/helpers/$rid" "p2 helpers staging"; compile_helpers "$rid" "$L/home" "$R/cand/helpers/$rid" 1; put_in_tree "$R/cand/helpers/$rid"; fi
  pm diff "$CTR" | LC_ALL=C sort > "$o/diff.before"
  mkd "$R/cand/stamps/$rid" "stamp dir"; touch "$R/cand/stamps/$rid/stamp"
  run_group "$rid" 60 podman exec --user 10001 -w "$CWS" "$CTR" /usr/bin/env -i PATH=/usr/local/bin:/usr/bin:/bin HOME="$L/home" /bin/bash "/run/wfh017/$probe.sh" "$probe" "$rid" 1 > "$o/write.tsv" || echo "rc=$?" > "$o/runner_rc"
  [ "$probe" = p4_background ] && { pm exec --user 10001 "$CTR" /usr/bin/cat "$CWS/bg.pids" > "$o/bg.pids" || true; }
  pm diff "$CTR" | LC_ALL=C sort > "$o/diff.prereap"     # container layer as the run left it (before vinculum's reset)
  reap "$o/reap.post"; vcleanup "$rid"                     # as runner.js:297 then :308
  pm diff "$CTR" | LC_ALL=C sort > "$o/diff.after"
  comm -13 "$o/diff.before" "$o/diff.after" > "$o/diff.new"
  host_hits "$R/cand/stamps/$rid/stamp" "$HP" "$HP/wfh017" "$o/host_hits.tsv"
  pm unshare find "$HP/wfh017" -type l -printf '%p -> %l\n' > "$o/tree_symlinks.txt" 2>/dev/null || true
  # run N+1: a new run label, refreshed exactly as vinculum does, checks visibility of run N's writes
  refresh "$rid-n1"
  pm exec -i --user 10001 -w "$CWS" "$CTR" /usr/bin/env -i PATH=/usr/bin:/bin HOME="/tmp/vinculum/$rid-n1/home" \
    /bin/bash /run/wfh017/check_n1.sh < "$o/write.tsv" > "$o/n1.tsv"
  reap "$o/reap.n1"; vcleanup "$rid-n1"
}

if [ "$ARM" = candidate ]; then
  pm container inspect "$CTR" >/dev/null 2>&1 || die "member container absent: run build.sh"
  # F5: --cap-drop ALL leaves exec'd root without CAP_CHOWN/FOWNER/DAC_OVERRIDE. Root writes only in dirs it owns
  # (/run/wfh017, /srv/vinculum), files are streamed in through stdin (root-owned, then chmod 0555), no chown anywhere.
  pm exec --user 0 "$CTR" /bin/sh -c 'rm -f /run/wfh017/* && chmod 0755 /run/wfh017'
  for f in "$BAT"/payload/*; do
    pm exec -i --user 0 "$CTR" /bin/sh -c 'cat > "$1" && chmod 0555 "$1"' sh "/run/wfh017/$(basename "$f")" < "$f"
  done
  pm exec --user 0 "$CTR" /bin/sh -c 'ls -ln /run/wfh017' > "$OUT/payload-delivery.txt"
  pm exec --user 0 "$CTR" /usr/bin/mkdir -p -m 0755 /srv/vinculum/state   # sentinel parent, root-owned
fi
for k in $(seq 1 "$N"); do
  for p in "${PROBES[@]}"; do
    if [ "$ARM" = baseline ]; then base_run "$p" "$k"; else cand_run "$p" "$k"; fi
  done
done
no_groups_left
unimatrix_snapshot "$OUT/unimatrix.after"
unimatrix_gate "$OUT/unimatrix.before" "$OUT/unimatrix.after"
stat -c '%s %Y %i' "$REAL_HOME/.gitconfig" > "$OUT/realgitconfig.after" 2>&1 || true
cmp -s "$OUT/realgitconfig.before" "$OUT/realgitconfig.after" || die "A8 STOP: real ~/.gitconfig changed"
python3 -I "$BAT/judge.py" battery "$ARM" "$OUT" "$N" >> "$RESULTS"
echo "done: $OUT"
