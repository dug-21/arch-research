#!/usr/bin/env bash
# Build the POC's test commands, signed with YOUR key. Writes to $RUNNER_HOME/staging/
# (not the inbox): you drop them into the inbox yourself, after the runner is started.
#
#   SIGNING_KEY=~/.ssh/id_ed25519 ./make-commands.sh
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
