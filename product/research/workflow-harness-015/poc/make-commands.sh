#!/usr/bin/env bash
# Build the POC's test commands, signed with YOUR key. Writes to $RUNNER_HOME/staging/
# (not the inbox): you drop them into the inbox yourself, after the runner is started.
#
#   SIGNING_KEY=~/.ssh/id_ed25519 ./make-commands.sh          # build only
#   SIGNING_KEY=~/.ssh/id_ed25519 ./make-commands.sh --drop   # build, then run the whole test:
#     drops signatures first, then commands, into the inbox of the RUNNING runner; waits for
#     the ok run to finish (REPORT/ESCALATE in runner.log); then drops the replay; prints the
#     runner's decision for every command in the batch. No copy-paste needed.
#
# Produces, per batch:
#   ok        valid signed refresh, expires in 2h          -> must run
#   unsigned  no .sig                                      -> signature_missing
#   altered   signed, then one byte of budget changed      -> signature_invalid
#   expired   validly signed, expired 1h ago               -> expired
#   stranger  signed by a throwaway key not in allowed_signers -> signature_invalid
#   replay    byte-identical copy of ok under another file name -> replay (drop AFTER ok ran)
set -euo pipefail
: "${SIGNING_KEY:?set SIGNING_KEY to your private ssh key path}"
RUNNER_HOME="${RUNNER_HOME:-$HOME/.wfh015-runner}"
NS=collective-command
st="$RUNNER_HOME/staging"; mkdir -p "$st"
b="$(date -u +%Y%m%dT%H%M%S)"

mk() { # mk <id> <expires-iso>
  jq -n --arg id "$1" --arg exp "$2" --arg at "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
    '{id:$id, verb:"direct", issued_at:$at, expires:$exp,
      objective:{kind:"refresh", subject:"arch-research",
                 goal:"Report current garage status (factory-onboard), read-only."},
      budget:{timeout_secs:900}}'
}
sign() { ssh-keygen -Y sign -f "$SIGNING_KEY" -n "$NS" -q "$1"; }

mk "cmd-$b-ok"       "$(date -u -d '+2 hours' +%Y-%m-%dT%H:%M:%SZ)" > "$st/cmd-$b-ok.json";       sign "$st/cmd-$b-ok.json"
mk "cmd-$b-unsigned" "$(date -u -d '+2 hours' +%Y-%m-%dT%H:%M:%SZ)" > "$st/cmd-$b-unsigned.json"
mk "cmd-$b-altered"  "$(date -u -d '+2 hours' +%Y-%m-%dT%H:%M:%SZ)" > "$st/cmd-$b-altered.json";  sign "$st/cmd-$b-altered.json"
sed -i 's/"timeout_secs": 900/"timeout_secs": 901/' "$st/cmd-$b-altered.json"
mk "cmd-$b-expired"  "$(date -u -d '-1 hour' +%Y-%m-%dT%H:%M:%SZ)"  > "$st/cmd-$b-expired.json";  sign "$st/cmd-$b-expired.json"
tmpk="$(mktemp -d)"; ssh-keygen -q -t ed25519 -N '' -f "$tmpk/k" -C stranger
mk "cmd-$b-stranger" "$(date -u -d '+2 hours' +%Y-%m-%dT%H:%M:%SZ)" > "$st/cmd-$b-stranger.json"
ssh-keygen -Y sign -f "$tmpk/k" -n "$NS" -q "$st/cmd-$b-stranger.json"; rm -rf "$tmpk"
cp "$st/cmd-$b-ok.json" "$st/cmd-$b-replay.json"; cp "$st/cmd-$b-ok.json.sig" "$st/cmd-$b-replay.json.sig"

grep -q 'timeout_secs": 901' "$st/cmd-$b-altered.json" || { echo "altered fixture did not alter" >&2; exit 1; }
ls -1 "$st" | grep "$b"
echo "batch=$b"
[[ "${1:-}" == "--drop" ]] || exit 0

in="$RUNNER_HOME/inbox"; lg="$RUNNER_HOME/runner.log"; wait_max="${DROP_WAIT_SECS:-1200}"
[[ -d "$in" && -f "$lg" ]] || { echo "no running runner at $RUNNER_HOME (start runner.sh first)" >&2; exit 2; }
for t in ok altered expired stranger; do mv "$st/cmd-$b-$t.json.sig" "$in/"; done   # signatures first
for t in ok unsigned altered expired stranger; do mv "$st/cmd-$b-$t.json" "$in/"; done
echo "dropped 5 commands; waiting for the ok run (up to ${wait_max}s)..."
for ((i=0; i<wait_max; i+=5)); do
  grep -qE "(REPORT|ESCALATE) cmd-$b-ok " "$lg" && break; sleep 5
done
grep -qE "(REPORT|ESCALATE) cmd-$b-ok " "$lg" || { echo "ok run did not finish in ${wait_max}s; replay not dropped" >&2; exit 1; }
mv "$st/cmd-$b-replay.json.sig" "$in/"; mv "$st/cmd-$b-replay.json" "$in/"
echo "dropped replay; waiting for all 6 final decisions (unsigned waits out the .sig grace period)..."
for ((i=0; i<300; i+=5)); do
  (( $(grep -cE "(REFUSED|REPORT|ESCALATE) cmd-$b-" "$lg") >= 6 )) && break; sleep 5
done
echo "--- runner decisions for batch $b ---"
grep "cmd-$b-" "$lg"
