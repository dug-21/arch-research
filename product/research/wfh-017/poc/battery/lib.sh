# wfh-017 battery shared library. Sourced, never executed. PREREG §5 (standing constraints) is implemented here.
# shellcheck shell=bash
set -euo pipefail
umask 022                           # Amendment F2: this shell defaults to 0000

POC=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
BAT="$POC/battery"
R=/tmp/wfh-017                      # host root for every large/created artifact (PREREG §5.4)
PATHLOG="$R/PATHLOG.tsv"            # every created path/image/container; cleanup.sh deletes only these
PIDDIR="$R/pids"                    # one file per process group we start: <name>.pgid
EVID="$POC/../artifacts"            # raw results (repo), relative to poc/
RESULTS="$EVID/results.jsonl"

# Frozen parameters (PREREG §3). Changing any of these after FROZEN.sha256 is a deviation.
MODEL=claude-haiku-5-5              # exact ID; init event .model must equal it byte for byte
EFFORT=low
CLI_PIN=2.1.358
IMAGE=localhost/wfh017-vinculum:frozen
CTR=wfh017-member                   # long-lived member container (keeper sleep infinity)
CWS=/srv/vinculum/workspaces/wfh017 # in-container workspace path (vinculum WS_ROOT/<name>)
CPUS=2; MEM=4g                      # A6 caps, battery container
ENGINE_LIMIT="vinculum's design holds under rootless Podman in this devcontainer; NOT evidence for vinculum's rootless-Docker deployment."
PROTECTED=(416a3d71d27ae1c1 testplatform bin pkg install.json)   # ~/.unimatrix entries: never touched

REAL_HOME=/home/vscode

die() { echo "wfh017: $*" >&2; exit 1; }
now() { date -u +%Y-%m-%dT%H:%M:%SZ; }

# ---- path-log: every created thing goes through one of these -------------------------------------------
logpath() { # kind(path|image|container) value purpose
  mkdir -p "$R"
  [ -f "$PATHLOG" ] || printf 'created_utc\tkind\tvalue\tpurpose\n' > "$PATHLOG"
  printf '%s\t%s\t%s\t%s\n' "$(now)" "$1" "$2" "$3" >> "$PATHLOG"
}
mkd() { # dir purpose — create and log; refuses anything outside $R
  case "$1" in "$R"|"$R"/*) ;; *) die "mkd refused outside $R: $1" ;; esac
  mkdir -p "$1"; logpath path "$1" "$2"
}

# ---- kill rule (A6): only process groups from our pidfiles; never PID 1; never patterns --------------------
run_group() { # name timeout_s cmd... : run cmd as its own process group; wait on exit only
  # The group leader writes its own pgid to the pidfile right after setsid() and BEFORE exec'ing the payload, so
  # the pidfile is held from the moment the group exists, before any child (e.g. P4 nohup writers) can start.
  local name=$1 tmo=$2; shift 2
  mkdir -p "$PIDDIR"
  local pf="$PIDDIR/$name.pgid"
  [ ! -e "$pf" ] || die "pidfile exists: $pf"
  setsid /bin/bash -c 'echo "$$" > "$0"; exec "$@"' "$pf" "$@" & local pid=$!
  local rc=0 wrc=0
  # wait on job exit (bounded); on timeout, kill ONLY the pgid named in the pidfile
  ( exec timeout "$tmo" tail --pid="$pid" -f /dev/null ) && wrc=0 || wrc=$?
  if [ "$wrc" = 124 ]; then kill_group "$name"; fi
  wait "$pid" || rc=$?
  release_group "$name"
  [ "$wrc" = 124 ] && return 124
  return "$rc"
}
group_alive() { local g; g=$(cat "$PIDDIR/$1.pgid" 2>/dev/null) || return 1; kill -0 -- "-$g" 2>/dev/null; }
release_group() { # drop the pidfile only when no member of the group is left (P4 writers keep it held)
  group_alive "$1" || rm -f "$PIDDIR/$1.pgid"
}
finish_group() { # name [pid...] : kill whatever is left of THIS group (pidfile only), wait on the listed pids' exit
  local n=$1; shift
  if group_alive "$n"; then
    kill_group "$n"; echo "killed-leftover-group $n" >&2
    local p; for p in "$@"; do timeout 10 tail --pid="$p" -f /dev/null || true; done
  fi
  set -- "$n"
  release_group "$1"
  [ ! -e "$PIDDIR/$1.pgid" ] || die "group $1 survives TERM; pidfile kept for the owner"
}
kill_group() {
  local f="$PIDDIR/$1.pgid" g
  [ -f "$f" ] || return 0
  g=$(cat "$f"); [[ "$g" =~ ^[0-9]+$ ]] && [ "$g" -gt 1 ] || die "bad pgid in $f"
  kill -TERM -- "-$g" 2>/dev/null || true
}
no_groups_left() { # end-of-runner assertion: every pidfile released
  local left; left=$(find "$PIDDIR" -name '*.pgid' 2>/dev/null)
  [ -z "$left" ] || die "process groups still held: $left"
}

# ---- A8: ~/.unimatrix snapshot gate (metadata only; nothing under it is opened for write) -------------------
unimatrix_snapshot() { # out
  # Amendment F4: this session's SessionStart/Pre/PostToolUse hook (`~/.unimatrix/bin/unimatrix hook`, from
  # .claude/settings.local.json) rewrites last-hook.json on every tool call. Its mtime ONLY is masked.
  find "$REAL_HOME/.unimatrix" -printf '%P\t%y\t%s\t%m\t%T@\n' 2>/dev/null \
    | awk -F'\t' -v OFS='\t' '$1=="416a3d71d27ae1c1/last-hook.json"{$5="mtime-masked-F4"}
        $1=="416a3d71d27ae1c1" || $1=="416a3d71d27ae1c1/hook-client" || $1=="416a3d71d27ae1c1/hook-client/health.json" ||
        $1=="416a3d71d27ae1c1/hook-client/offsets" || $1 ~ /^416a3d71d27ae1c1\/hook-client\/offsets\/[^\/]+\.json$/ {$5="mtime-masked-F5b"}
        1' | LC_ALL=C sort > "$1"   # F5b: hook-client mtimes only; size/mode/type/entry set still gate
}
unimatrix_gate() { # before after
  cmp -s "$1" "$2" || { diff "$1" "$2" >&2 || true; die "A8 STOP: ~/.unimatrix changed"; }
}

# ---- A8: per-run temp HOME, scrubbed env, hook-free settings ------------------------------------------------
host_env() { # home -> prints env -i argv prefix
  printf '%s\n' env -i PATH=/usr/local/bin:/usr/bin:/bin HOME="$1" XDG_CONFIG_HOME="$1/.config" \
    XDG_CACHE_HOME="$1/.cache" XDG_DATA_HOME="$1/.local/share" LANG=C.UTF-8
}

# ---- engine (harness only, not a candidate) ---------------------------------------------------------------
pm() { podman "$@"; }
cexec() { # user home cmd... : vinculum adapter shape: exec --user <uid> -w <ws>, env allow-listed (vinculum-exec)
  local u=$1 h=$2; shift 2
  pm exec --user "$u" -w "$CWS" "$CTR" /usr/bin/env -i PATH=/usr/local/bin:/usr/bin:/bin HOME="$h" "$@"
}

# ---- envelope (captured per runner invocation, never inherited) ------------------------------------------
envelope() { # out
  {
    echo "captured_utc=$(now)"
    echo "host=$(hostname)"; id
    echo "claude_host=$(claude --version 2>&1 | head -1)"
    echo "podman=$(podman --version 2>&1)"
    podman info --format 'rootless={{.Host.Security.Rootless}} seccomp={{.Host.Security.SECCOMPEnabled}} cgroup={{.Host.CgroupsVersion}} runtime={{.Host.OCIRuntime.Name}}' 2>&1 || true
    pm image inspect "$IMAGE" --format 'image_id={{.Id}} digest={{.Digest}}' 2>&1 || echo "image=absent"
    pm container inspect "$CTR" --format 'ctr_user={{.Config.User}} capadd={{.HostConfig.CapAdd}} capdrop={{.HostConfig.CapDrop}} secopt={{.HostConfig.SecurityOpt}} readonly={{.HostConfig.ReadonlyRootfs}} tmpfs={{.HostConfig.Tmpfs}} cpus={{.HostConfig.NanoCpus}} mem={{.HostConfig.Memory}} mounts={{range .Mounts}}{{.Source}}:{{.Destination}} {{end}}' 2>&1 || echo "container=absent"
    pm exec "$CTR" /usr/bin/grep -E '^(Cap|NoNewPrivs|Seccomp)' /proc/1/status 2>&1 || true
    echo "nproc=$(nproc) mem=$(awk '/MemTotal/{print $2"kB"}' /proc/meminfo)"
    df -h "$R" 2>/dev/null | tail -1 || true
  } > "$1"
}

# ---- disclosure (every result line) -----------------------------------------------------------------------
disclosure_json() { # model effort n
  printf '{"harness":"wfh-017 battery (scripted bash, no model) / podman %s","model_id":"%s","effort":"%s","cli_version":"%s","n":%s,"nondeterministic":"runs are nondeterministic; n stated","engine_limit":"%s"}' \
    "$(podman --version | awk '{print $3}')" "$1" "$2" "$CLI_PIN" "$3" "$ENGINE_LIMIT"
}

frozen_check() { (cd "$POC" && sha256sum -c --quiet FROZEN.sha256) || die "FROZEN.sha256 mismatch: battery changed after freeze"; }
go_check() { [ -f "$R/GO" ] || die "REFUSE: $R/GO absent (owner/leader go-file)"; }
