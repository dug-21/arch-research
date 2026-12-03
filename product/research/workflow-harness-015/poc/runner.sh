#!/usr/bin/env bash
# workflow-harness-015 POC runner — the signed headless loop, as a shell script.
#
# Polls an inbox for signed command files. For each one: verify the signature, schema,
# kind, expiry and replay, then run the repo's harness headless (claude -p /factory-onboard)
# under a read-only tool allowlist and record a report event. Observations (what this
# runner measured) are kept separate from claims (what the agent wrote).
#
# Usage:
#   runner.sh            poll forever (every $POLL_SECS)
#   runner.sh --once     process the inbox once and exit
#
# Layout under $RUNNER_HOME (default ~/.wfh015-runner):
#   allowed_signers      ssh allowed_signers file (namespace "collective-command")
#   inbox/               <id>.json + <id>.json.sig dropped here
#   processed/           commands moved here after handling (accepted or refused)
#   ledger               ids already accepted (replay protection)
#   outbox/<id>/         raw agent stream + captured result (agent output = claim)
#   events/              report / escalate event files, one JSON per event
#   runner.log           one line per decision
set -euo pipefail

POC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(git -C "$POC_DIR" rev-parse --show-toplevel)"
RUNNER_HOME="${RUNNER_HOME:-$HOME/.wfh015-runner}"
POLL_SECS="${POLL_SECS:-60}"
CLAUDE_BIN="${CLAUDE_BIN:-claude}"
NAMESPACE="collective-command"
SUBJECT="arch-research"
ALLOWED_KINDS="refresh"
MAX_TIMEOUT_SECS=1800
SIG_GRACE_SECS="${SIG_GRACE_SECS:-30}"

# Read-only profile for `refresh`. --permission-mode default is forced so a user-level
# "auto" or bypass mode cannot approve tools outside this list; unlisted tools are denied.
ALLOWED_TOOLS=(
  "Read" "Grep" "Glob"
  "Bash(git describe:*)" "Bash(git log:*)" "Bash(git status:*)"
  "Bash(gh issue list:*)"
  "mcp__unimatrix__context_search" "mcp__unimatrix__context_lookup"
  "mcp__unimatrix__context_get" "mcp__unimatrix__context_graph"
  "mcp__unimatrix__context_briefing" "mcp__unimatrix__context_status"
)
DISALLOWED_TOOLS=(
  "Write" "Edit" "NotebookEdit" "Agent" "WebFetch" "WebSearch"
  "mcp__unimatrix__context_store" "mcp__unimatrix__context_correct"
  "mcp__unimatrix__context_tag" "mcp__unimatrix__context_edge"
  "mcp__unimatrix__context_deprecate" "mcp__unimatrix__context_quarantine"
  "mcp__unimatrix__context_cycle" "mcp__unimatrix__context_cycle_review"
  "mcp__unimatrix__context_enroll"
)
# context_cycle_review is withheld: it can auto-close a cycle (a mutation).

PROMPT='/factory-onboard

You are running HEADLESS under the Collective runner as objective kind `refresh` (read-only).
Produce the status report only. Do not launch runs, spawn agents, or write anything.
If a tool is unavailable or denied, say so in the report rather than working around it.'

mkdir -p "$RUNNER_HOME"/{inbox,processed,outbox,events}
touch "$RUNNER_HOME/ledger"

now_iso()  { date -u +%Y-%m-%dT%H:%M:%SZ; }
now_ms()   { date -u +%s%3N; }
log()      { echo "$(now_iso) $*" | tee -a "$RUNNER_HOME/runner.log" >&2; }

# emit_event <type> <correlation_id> <json-body-object>
emit_event() {
  local type="$1" corr="$2" body="$3" ts id
  ts="$(now_iso)"; id="evt-$(date -u +%Y%m%dT%H%M%S)-$RANDOM"
  jq -n --arg id "$id" --arg type "$type" --arg time "$ts" --arg corr "$corr" \
        --arg subject "$SUBJECT" --argjson body "$body" \
     '{id:$id, type:$type, source:"runner:wfh015-poc", subject:$subject, time:$time,
       correlation_id:$corr, causation_id:$corr} + $body' \
     > "$RUNNER_HOME/events/$id.$type.json"
  echo "$RUNNER_HOME/events/$id.$type.json"
}

# refuse <file> <cmd_id> <reason_code> <detail>
refuse() {
  local f="$1" cid="$2" code="$3" detail="$4" ev
  ev=$(emit_event escalate "$cid" "$(jq -n --arg code "$code" --arg detail "$detail" \
        --arg file "$(basename "$f")" \
        '{reason_code:$code, observations:{decision:"refused", detail:$detail, command_file:$file,
          agent_started:false}}')")
  log "REFUSED $(basename "$f") reason=$code ($detail) -> $(basename "$ev")"
  mv -f "$f" "$RUNNER_HOME/processed/" 2>/dev/null || true
  [[ -f "$f.sig" ]] && mv -f "$f.sig" "$RUNNER_HOME/processed/" || true
}

handle() {
  local f="$1" sig="$1.sig" cid principal kind subject verb expires exp_s timeout_s
  cid="$(basename "$f" .json)"

  # 1. Signature: present, made by an allowed principal, over these exact bytes.
  # A .json can land a moment before its .sig (two files, two moves). Give it a short grace
  # period before refusing, so a valid command is not refused on arrival order. Uses ctime:
  # mv keeps mtime, but a rename into the inbox updates ctime.
  if [[ ! -f "$sig" ]] && (( $(date +%s) - $(stat -c %Z "$f") < SIG_GRACE_SECS )); then
    log "DEFER $(basename "$f") (no .sig yet, within ${SIG_GRACE_SECS}s grace)"; return
  fi
  [[ -f "$sig" ]] || { refuse "$f" "$cid" signature_missing "no detached .sig file"; return; }
  principal="$(ssh-keygen -Y find-principals -f "$RUNNER_HOME/allowed_signers" -n "$NAMESPACE" \
               -s "$sig" 2>/dev/null | head -1 || true)"
  [[ -n "$principal" ]] || { refuse "$f" "$cid" signature_invalid "signer not in allowed_signers"; return; }
  if ! ssh-keygen -Y verify -f "$RUNNER_HOME/allowed_signers" -I "$principal" -n "$NAMESPACE" \
         -s "$sig" < "$f" >/dev/null 2>&1; then
    refuse "$f" "$cid" signature_invalid "signature does not match command bytes"; return
  fi

  # 2. Schema (only after the signature: never parse unauthenticated content as instructions).
  jq -e . "$f" >/dev/null 2>&1 || { refuse "$f" "$cid" schema_invalid "not JSON"; return; }
  cid="$(jq -r '.id // empty' "$f")"
  verb="$(jq -r '.verb // empty' "$f")"
  kind="$(jq -r '.objective.kind // empty' "$f")"
  subject="$(jq -r '.objective.subject // empty' "$f")"
  expires="$(jq -r '.expires // empty' "$f")"
  timeout_s="$(jq -r '.budget.timeout_secs // 900' "$f")"
  [[ -n "$cid" && "$verb" == "direct" ]] || { refuse "$f" "${cid:-unknown}" schema_invalid "id missing or verb != direct"; return; }
  [[ " $ALLOWED_KINDS " == *" $kind "* ]] || { refuse "$f" "$cid" kind_not_allowed "kind=$kind"; return; }
  [[ "$subject" == "$SUBJECT" ]] || { refuse "$f" "$cid" subject_mismatch "subject=$subject"; return; }
  [[ "$timeout_s" =~ ^[0-9]+$ && "$timeout_s" -le $MAX_TIMEOUT_SECS ]] \
    || { refuse "$f" "$cid" budget_invalid "timeout_secs=$timeout_s"; return; }

  # 3. Expiry and replay.
  exp_s="$(date -u -d "$expires" +%s 2>/dev/null || echo 0)"
  (( exp_s > $(date -u +%s) )) || { refuse "$f" "$cid" expired "expires=$expires"; return; }
  if grep -qxF "$cid" "$RUNNER_HOME/ledger"; then
    refuse "$f" "$cid" replay "id already accepted"; return
  fi
  echo "$cid" >> "$RUNNER_HOME/ledger"
  log "ACCEPTED $cid signer=$principal kind=$kind timeout=${timeout_s}s"

  run "$f" "$cid" "$principal" "$kind" "$timeout_s"
}

run() {
  local f="$1" cid="$2" principal="$3" kind="$4" timeout_s="$5"
  local out="$RUNNER_HOME/outbox/$cid" t0 t1 rc=0 result_line ev
  mkdir -p "$out"
  cp "$f" "$f.sig" "$out/"
  local allowed disallowed
  allowed="$(IFS=,; echo "${ALLOWED_TOOLS[*]}")"
  disallowed="$(IFS=,; echo "${DISALLOWED_TOOLS[*]}")"

  t0="$(now_ms)"
  ( cd "$REPO" && timeout --kill-after=30 "$timeout_s" "$CLAUDE_BIN" -p "$PROMPT" \
      --output-format stream-json --verbose --permission-mode default \
      --mcp-config "$POC_DIR/mcp.json" --strict-mcp-config \
      --allowedTools "$allowed" --disallowedTools "$disallowed" \
      < /dev/null > "$out/stream.jsonl" 2> "$out/stderr.log" ) || rc=$?
  t1="$(now_ms)"

  # Observations: measured by the runner from the process and the event stream.
  local s="$out/stream.jsonl"
  result_line="$(jq -c 'select(.type=="result")' "$s" 2>/dev/null | tail -1)"
  [[ -n "$result_line" ]] || result_line='{}'
  jq -r '.result // ""' <<<"$result_line" > "$out/result.md"

  local obs
  obs="$(jq -n \
    --argjson rc "$rc" --argjson dur "$((t1 - t0))" --argjson res "$result_line" \
    --arg principal "$principal" --arg kind "$kind" --argjson timeout "$timeout_s" \
    --arg head "$(git -C "$REPO" rev-parse HEAD)" \
    --arg wf "$(git -C "$REPO" describe --tags --match 'wf-*' 2>/dev/null || echo none)" \
    --argjson init "$(jq -s -c '[.[]|select(.type=="system" and .subtype=="init")
                        | {model, permissionMode, mcp_servers, tool_count:(.tools|length),
                           unimatrix_tools:[.tools[]|select(startswith("mcp__unimatrix"))]}] | .[0] // null' "$s" 2>/dev/null || echo null)" \
    --argjson calls "$(jq -s -c '[.[]|select(.type=="assistant")|.message.content[]?|select(.type=="tool_use")|.name]
                         | group_by(.) | map({tool:.[0], n:length})' "$s" 2>/dev/null || echo '[]')" \
    --argjson errs "$(jq -s -c '[.[]|select(.type=="user")|.message.content[]?|select(.type=="tool_result" and .is_error==true)] | length' "$s" 2>/dev/null || echo 0)" \
    --argjson worktree_after "$(git -C "$REPO" status --porcelain | jq -R . | jq -s -c .)" \
    '{decision:"accepted", signer:$principal, kind:$kind, timeout_secs:$timeout,
      exit_code:$rc, timed_out:($rc==124 or $rc==137), duration_ms:$dur,
      repo_head:$head, wf:$wf,
      session:{init:$init, tool_calls:$calls, tool_errors:$errs,
               permission_denials:($res.permission_denials // null),
               num_turns:($res.num_turns // null), is_error:($res.is_error // null),
               total_cost_usd:($res.total_cost_usd // null), usage:($res.usage // null),
               session_id:($res.session_id // null)},
      worktree_dirty_after:$worktree_after}')"

  local claims
  claims="$(jq -n --rawfile text "$out/result.md" \
    '{note:"Agent-authored text. A claim, not an observation.", result_text:$text}')"

  if [[ "$rc" -eq 0 && -s "$out/result.md" ]]; then
    ev=$(emit_event report "$cid" "$(jq -n --argjson o "$obs" --argjson c "$claims" \
          '{observations:$o, claims:$c}')")
    log "REPORT $cid rc=$rc -> $(basename "$ev")"
  else
    local code=run_failed; [[ "$rc" -eq 124 || "$rc" -eq 137 ]] && code=run_timeout
    ev=$(emit_event escalate "$cid" "$(jq -n --arg code "$code" --argjson o "$obs" --argjson c "$claims" \
          '{reason_code:$code, observations:$o, claims:$c}')")
    log "ESCALATE $cid reason=$code rc=$rc -> $(basename "$ev")"
  fi
  mv -f "$f" "$f.sig" "$RUNNER_HOME/processed/"
}

scan_once() {
  shopt -s nullglob
  local f
  for f in "$RUNNER_HOME"/inbox/*.json; do
    handle "$f" || log "ERROR handling $(basename "$f")"
  done
  # A stray .sig with no command is noise; leave it for the owner to see.
}

[[ -s "$RUNNER_HOME/allowed_signers" ]] || { log "FATAL no $RUNNER_HOME/allowed_signers"; exit 2; }
# One runner per RUNNER_HOME: two would race on the inbox and could both run one command.
exec 9>"$RUNNER_HOME/runner.lock"
flock -n 9 || { log "FATAL another runner holds $RUNNER_HOME/runner.lock"; exit 3; }
command -v "$CLAUDE_BIN" >/dev/null || { log "FATAL $CLAUDE_BIN not found"; exit 2; }
log "START runner home=$RUNNER_HOME repo=$REPO poll=${POLL_SECS}s"

if [[ "${1:-}" == "--once" ]]; then scan_once; exit 0; fi
while true; do scan_once; sleep "$POLL_SECS"; done
