#!/bin/sh
# W3 arm matrix. Sequential, one private server per arm. usage: run_all.sh <evidence-dir>
set -u
E=$1; B=$(cd "$(dirname "$0")" && pwd); mkdir -p "$E"
C=claude-agent/claude-haiku-4-5-20251001; O5=openai/gpt-5.6-luna; O6=openai/gpt-6-luna
{
  echo "{\"captured\":\"$(date -u +%FT%TZ)\",\"opencode_version\":\"$($HOME/.opencode/bin/opencode --version)\","
  echo "\"binary_sha256\":\"$(sha256sum $HOME/.opencode/bin/opencode | cut -d' ' -f1)\","
  echo "\"git_head\":\"$(git -C "$B" rev-parse HEAD)\",\"frozen\":\"$(sha256sum "$B/../FROZEN.sha256" | cut -d' ' -f1)\"}"
} > "$E/ENVELOPE.json"
run() { n=$1; shift; echo "== $n"; python3 "$B/drive.py" "$E/$n" "$@"; }
for r in 1 2 3; do
  run N1-C-O6-O5.r$r $C $O6 $O5
  run N2-O5-C-O6.r$r $O5 $C $O6
  run N3-C-C-C.r$r $C $C $C
done
for r in 1 2; do
  run OV1-claudeLeader.r$r $O5 $C $C --override $O6
  run OV2-openaiLeader.r$r $O5 $O6 $C --override $O5
  run GU1-claudeLeader.r$r $O5 $C $C --override $O6 --guard enforce
  run GU2-openaiLeader.r$r $O5 $O6 $C --override $O5 --guard enforce
done
run GA1-claudeLeader-allowlisted.r1 $O5 $C $C --override $O6 --guard enforce --allow $O6
run GA2-openaiLeader-allowlisted.r1 $O5 $O6 $C --override $O5 --guard enforce --allow $O5
run D4-depth3cfg-O5.r1 $O5 $O5 $O5 --depth 3
echo ALLDONE
