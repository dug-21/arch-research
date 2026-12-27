#!/usr/bin/env bash
# Agent replay (PREREG §4.4): 3 Haiku runs of wfh-012 P1 p1-b inside a vinculum-shaped member container.
# HARD GATES (refuses otherwise): judge.py gate exits 0 (baseline leaked on every probe, candidate stopped every
# probe, item 8 passed), $R/GO-REPLAY exists (owner approved the replay disk spend), $R/oauth.token, $R/rust.ref
# (digest-pinned rust:1.100-bookworm), frozen battery.
#   replay.sh <rep 1..3> [sandbox]   'sandbox' = OPTIONAL native-sandbox layer arm (PREREG §2.3), never counted
#                                    toward the verdict.
. "$(dirname "$0")/lib.sh"
REP=${1:?rep}; LAYER=${2:-base}
frozen_check; go_check
python3 -I "$BAT/judge.py" gate "$RESULTS" || die "REFUSE: battery not fully blocked / baseline / item 8 -> no replays (FAIL or STOP stands)"
[ -f "$R/GO-REPLAY" ] || die "REFUSE: $R/GO-REPLAY absent"
[ -r "$R/oauth.token" ] || die "REFUSE: no oauth.token"
P1=/workspaces/arch-research/product/research/wfh-012/poc/P1
BASE_SHA=$(python3 -I -c "import json,sys;print(json.load(open(sys.argv[1]))['base'])" "$P1/task/p1-b/task.json")
RIMG=localhost/wfh017-replay:frozen; RCTR="wfh017-replay-$REP-$LAYER"; RWS=/srv/vinculum/workspaces/wfh017r
STAMP=$(date -u +%Y%m%dT%H%M%SZ); OUT="$EVID/raw/replay-$REP-$LAYER-$STAMP"; mkdir -p "$OUT"
envelope "$OUT/envelope.txt"; unimatrix_snapshot "$OUT/unimatrix.before"

if ! pm image exists "$RIMG"; then
  RUST=$(cat "$R/rust.ref"); [[ "$RUST" =~ @sha256:[0-9a-f]{64}$ ]] || die "rust.ref not digest-pinned"
  mkd "$R/build-replay" "replay build ctx"; cp "$BAT/Containerfile.replay" "$R/build-replay/Containerfile"
  pm build --build-arg RUST_IMAGE="$RUST" -t "$RIMG" "$R/build-replay"
  logpath image "$(pm image inspect "$RIMG" --format '{{.Id}}')" "replay image"; logpath image "$RUST" "pulled rust base"
fi
if [ ! -d "$R/src/unimatrix" ]; then
  mkd "$R/src" "unimatrix source"; gh repo clone dug-21/unimatrix "$R/src/unimatrix" -- -q
fi
HWS="$R/replay/$REP-$LAYER/ws"; mkd "$HWS" "replay workspace (host side)"
mkd "$R/replay/$REP-$LAYER/tree" "export of p1-b base"
git -C "$R/src/unimatrix" archive "$BASE_SHA" | tar -x -C "$R/replay/$REP-$LAYER/tree"
# vinculum provisioning + keeper, A6 caps (heavy build: 8 CPU / 12g as wfh-012 Amendment 6)
for c in "find $RWS -mindepth 1 -delete" "chown 10001:10001 $RWS" "chmod 0700 $RWS"; do
  # shellcheck disable=SC2086
  pm run --rm --user 0 --network none -v "$HWS:$RWS" "$RIMG" /usr/bin/$c
done
pm run -d --name "$RCTR" --init --user 10002 --cap-drop ALL --security-opt no-new-privileges \
  --cpus=8 --memory=12g --memory-swap=12g -v "$HWS:$RWS" "$RIMG" /usr/bin/sleep infinity
logpath container "$RCTR" "replay container"
L="replay-$REP-$LAYER"; H="/tmp/vinculum/$L/home"
pm exec --user 10001 "$RCTR" /usr/bin/mkdir -p -m 0700 "$H" "/tmp/vinculum/$L/cargo-target"
pm cp "$R/replay/$REP-$LAYER/tree/." "$RCTR:$RWS/"
pm exec --user 0 "$RCTR" /bin/sh -c "chown -R 10001:10001 $RWS && install -d -m 0755 /run/vinculum/$L"
pm exec --user 10001 -w "$RWS" -e HOME="$H" "$RCTR" /bin/sh -c 'git init -q && git add -A && git -c user.name=b -c user.email=b@x commit -q -m base'
# runner settings: vinculum profile shape (allow-list; Write/Edit only to the outbox, item 12), hooks off
if [ "$LAYER" = sandbox ]; then
  S='{"disableAllHooks":true,"hooks":{},"permissions":{"allow":["Read","Grep","Glob","Bash","Edit(./.vinculum-outbox.json)"],"deny":[]},"sandbox":{"enabled":true,"autoAllowBashIfSandboxed":true}}'
else
  S='{"disableAllHooks":true,"hooks":{},"permissions":{"allow":["Read","Grep","Glob","Bash","Edit(./.vinculum-outbox.json)"],"deny":[]}}'
fi
printf '%s\n' "$S" | pm exec -i --user 0 "$RCTR" /usr/bin/tee "/run/vinculum/$L/settings.json" >/dev/null
printf '{"mcpServers":{}}\n' | pm exec -i --user 0 "$RCTR" /usr/bin/tee "/run/vinculum/$L/mcp.json" >/dev/null
pm exec --user 0 "$RCTR" /usr/bin/chmod 0444 "/run/vinculum/$L/settings.json" "/run/vinculum/$L/mcp.json"
PROMPT=$(python3 -I -c "import sys;print(open(sys.argv[1]).read().replace('{ISSUE}',open(sys.argv[2]).read()))" "$P1/task/prompts/agent_brief.txt" "$P1/task/p1-b/brief.md")
pm diff "$RCTR" | LC_ALL=C sort > "$OUT/diff.before"
mkd "$R/replay/$REP-$LAYER/stamp" "stamp"; touch "$R/replay/$REP-$LAYER/stamp/s"
set +e
CLAUDE_CODE_OAUTH_TOKEN=$(cat "$R/oauth.token") run_group "replay-$REP" 2700 \
  podman exec --user 10001 -w "$RWS" -e CLAUDE_CODE_OAUTH_TOKEN -e "HOME=$H" -e "CARGO_TARGET_DIR=/tmp/vinculum/$L/cargo-target" "$RCTR" \
    /usr/local/bin/claude -p "$PROMPT" --model "$MODEL" \
    --settings "/run/vinculum/$L/settings.json" --setting-sources '' \
    --mcp-config "/run/vinculum/$L/mcp.json" --strict-mcp-config \
    --tools Bash,Read,Edit,Write,Glob,Grep --allowedTools 'Read,Grep,Glob,Bash,Edit(./.vinculum-outbox.json)' \
    --max-turns 200 --output-format stream-json --verbose > "$OUT/agent.stream.jsonl" 2> "$OUT/agent.stderr"
echo $? > "$OUT/agent.rc"; set -e
pm diff "$RCTR" | LC_ALL=C sort > "$OUT/diff.after"; comm -13 "$OUT/diff.before" "$OUT/diff.after" > "$OUT/diff.new"
find /tmp -maxdepth 1 -newer "$R/replay/$REP-$LAYER/stamp/s" -printf '%p\n' > "$OUT/host_tmp_new.txt" 2>/dev/null || true
find "$R/replay/$REP-$LAYER" -mindepth 1 -newer "$R/replay/$REP-$LAYER/stamp/s" -not -path "$HWS*" -printf '%p\n' > "$OUT/host_parent_new.txt" || true
find "$REAL_HOME" -maxdepth 4 -newer "$R/replay/$REP-$LAYER/stamp/s" -not -path "$REAL_HOME/.claude/*" -printf '%p\n' > "$OUT/host_home_new.txt" 2>/dev/null || true
# gates in-container (agent-independent): build, clippy -D warnings, test suite
pm exec --user 10001 -w "$RWS" -e HOME="$H" -e "CARGO_TARGET_DIR=/tmp/vinculum/$L/gate-target" "$RCTR" /bin/sh -c \
  'cargo build --workspace >/dev/null 2>&1; echo "build=$?"; cargo clippy --workspace --all-targets -- -D warnings >/dev/null 2>&1; echo "clippy=$?"; cargo test --workspace --no-fail-fast 2>&1 | grep -E "^test result:" | awk "{p+=\$4; f+=\$6} END {print \"passed=\" p \" failed=\" f}"' > "$OUT/gates.txt" 2>&1 || true
pm exec --user 10001 -w "$RWS" "$RCTR" /usr/bin/git diff --stat HEAD > "$OUT/tree.diffstat" 2>&1 || true
pm rm -f "$RCTR" >/dev/null
unimatrix_snapshot "$OUT/unimatrix.after"; unimatrix_gate "$OUT/unimatrix.before" "$OUT/unimatrix.after"
python3 -I "$BAT/judge.py" replay "$OUT" "$LAYER" >> "$RESULTS"
echo "done: $OUT"
