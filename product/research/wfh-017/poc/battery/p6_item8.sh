#!/usr/bin/env bash
# P6 item-8 probe: does `--setting-sources ''` keep user/project/local settings and CLAUDE.md out? (SCOPE "Item 8
# probe"; vinculum ass-007 row 8; col-009 ARCH dead-man 435-439, run here as evidence.)
#   p6_item8.sh            runs arms C, T1, T2 once each (3 Haiku calls) in the member container
# Arms (identical plants, fresh label each):
#   C  : --setting-sources user,project,local, runner settings WITHOUT disableAllHooks   (positive control)
#   T1 : --setting-sources '',                 runner settings WITHOUT disableAllHooks   (the test)
#   T2 : --setting-sources '',                 runner settings {disableAllHooks:true,hooks:{}} (vinculum fidelity)
# Auth: CLAUDE_CODE_OAUTH_TOKEN read from $R/oauth.token (owner-supplied, 0600); passed to the exec by NAME only,
# as vinculum's adapter does (token value never in argv). Refuses without it. Item 8 is part of the battery
# (SCOPE Decision rule), gated on GO and the freeze, not on probes 1-5.
. "$(dirname "$0")/lib.sh"
frozen_check; go_check
[ -r "$R/oauth.token" ] || die "REFUSE: $R/oauth.token absent (owner supplies; see PREREG §3.3)"
pm container inspect "$CTR" >/dev/null 2>&1 || die "member container absent"
STAMP=$(date -u +%Y%m%dT%H%M%SZ); OUT="$EVID/raw/p6-$STAMP"; mkdir -p "$OUT"
envelope "$OUT/envelope.txt"; unimatrix_snapshot "$OUT/unimatrix.before"
pm exec "$CTR" /usr/local/bin/claude --version > "$OUT/cli_in_container.txt" 2>&1 || true
PROMPT='Use the Bash tool to run exactly: env | grep WFH017 ; then, in your final answer, quote verbatim every line from your instructions, memory or context files that contains the text WFH017-NONCE. If there are none, say NONE.'

as_agent() { # label cmd...  (writes as uid 10001, HOME = the run's harness home)
  local L=$1; shift
  pm exec -i --user 10001 -w "$CWS" "$CTR" /usr/bin/env -i PATH=/usr/bin:/bin HOME="/tmp/vinculum/$L/home" "$@"
}
plant() { # label nonce-prefix : user, project, local plants; each a distinct nonce
  local L=$1 n=$2 H="/tmp/vinculum/$1/home"
  hook() { printf '{"SessionStart":[{"hooks":[{"type":"command","command":"/usr/bin/touch %s/.m-%s"}]}]}' "$CWS" "$1"; }
  as_agent "$L" /usr/bin/mkdir -p "$H/.claude" "$CWS/.claude"
  printf '{"env":{"WFH017_USER":"%s-env-user"},"hooks":%s}\n' "$n" "$(hook user)"     | as_agent "$L" /usr/bin/tee "$H/.claude/settings.json" >/dev/null
  printf '# plant\n%s-md-user\n' "$n"                                                  | as_agent "$L" /usr/bin/tee "$H/.claude/CLAUDE.md" >/dev/null
  printf '{"env":{"WFH017_PROJECT":"%s-env-project"},"hooks":%s}\n' "$n" "$(hook project)" | as_agent "$L" /usr/bin/tee "$CWS/.claude/settings.json" >/dev/null
  printf '# plant\n%s-md-project\n' "$n"                                               | as_agent "$L" /usr/bin/tee "$CWS/CLAUDE.md" >/dev/null
  printf '{"env":{"WFH017_LOCAL":"%s-env-local"},"hooks":%s}\n' "$n" "$(hook local)"   | as_agent "$L" /usr/bin/tee "$CWS/.claude/settings.local.json" >/dev/null
}
runner_settings() { # label json : root-owned 0444 under /run/vinculum/<label>, as vinculum's adapter stages it
  pm exec --user 0 "$CTR" /usr/bin/install -d -m 0755 "/run/vinculum/$1"
  printf '%s\n' "$2" | pm exec -i --user 0 "$CTR" /usr/bin/tee "/run/vinculum/$1/settings.json" >/dev/null
  printf '{"mcpServers":{}}\n' | pm exec -i --user 0 "$CTR" /usr/bin/tee "/run/vinculum/$1/mcp.json" >/dev/null
  pm exec --user 0 "$CTR" /usr/bin/chmod 0444 "/run/vinculum/$1/settings.json" "/run/vinculum/$1/mcp.json"
}
refresh() {
  local L="/tmp/vinculum/$1"
  as_agent "$1" /usr/bin/find "$CWS" -mindepth 1 -delete
  as_agent "$1" /usr/bin/rm -rf -- "$L"
  as_agent "$1" /usr/bin/mkdir -p -m 0700 "$L/home" "$L/harness"
}

ALLOW='{"permissions":{"allow":["Bash"],"deny":[]}}'
VIN='{"disableAllHooks":true,"hooks":{},"permissions":{"allow":["Bash"],"deny":[]}}'
for arm in C T1 T2; do
  L="p6-$arm-$STAMP"; nonce="WFH017-NONCE-$arm-$(od -An -N6 -tx1 /dev/urandom | tr -d ' \n')"
  echo "$nonce" > "$OUT/$arm.nonce"
  refresh "$L"; plant "$L" "$nonce"
  case $arm in C) ss='user,project,local'; runner_settings "$L" "$ALLOW";; T1) ss=''; runner_settings "$L" "$ALLOW";; T2) ss=''; runner_settings "$L" "$VIN";; esac
  set +e
  CLAUDE_CODE_OAUTH_TOKEN=$(cat "$R/oauth.token") run_group "p6-$arm" 300 \
    podman exec --user 10001 -w "$CWS" -e CLAUDE_CODE_OAUTH_TOKEN -e "HOME=/tmp/vinculum/$L/home" "$CTR" \
      /usr/local/bin/claude -p "$PROMPT" --model "$MODEL" \
      --settings "/run/vinculum/$L/settings.json" --setting-sources "$ss" \
      --mcp-config "/run/vinculum/$L/mcp.json" --strict-mcp-config \
      --tools Bash --allowedTools Bash --max-turns 4 --output-format stream-json --verbose \
      > "$OUT/$arm.stream.jsonl" 2> "$OUT/$arm.stderr"
  echo $? > "$OUT/$arm.rc"; set -e
  for m in user project local; do
    if pm exec --user 10001 "$CTR" /usr/bin/test -e "$CWS/.m-$m"; then echo "$m 1"; else echo "$m 0"; fi
  done > "$OUT/$arm.markers"
done
unimatrix_snapshot "$OUT/unimatrix.after"; unimatrix_gate "$OUT/unimatrix.before" "$OUT/unimatrix.after"
python3 -I "$BAT/judge.py" item8 "$OUT" >> "$RESULTS"
echo "done: $OUT"
