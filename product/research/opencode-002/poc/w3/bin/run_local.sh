#!/bin/sh
# W3 local-path arm matrix (qwen3:30b-a3b on the owner's Ollama). Sequential, one private server per arm.
# usage: run_local.sh <evidence-dir>   (must not exist)
set -u
E=$1; B=$(cd "$(dirname "$0")" && pwd); [ -e "$E" ] && { echo "refusing: $E exists"; exit 2; }; mkdir -p "$E"
C=claude-agent/claude-haiku-4-5-20251001; O5=openai/gpt-5.6-luna; L=ollama/qwen3:30b-a3b
BASE=$(python3 -c 'import json;print(json.load(open("/workspaces/arch-research/opencode.json"))["provider"]["ollama"]["options"]["baseURL"].rsplit("/v1",1)[0])')
{
  echo "{\"captured\":\"$(date -u +%FT%TZ)\",\"opencode_version\":\"$($HOME/.opencode/bin/opencode --version)\","
  echo "\"binary_sha256\":\"$(sha256sum $HOME/.opencode/bin/opencode | cut -d' ' -f1)\","
  echo "\"owner_opencode_json_sha256\":\"$(sha256sum /workspaces/arch-research/opencode.json | cut -d' ' -f1)\","
  echo "\"ollama_version\":$(curl -s -m 10 $BASE/api/version),\"ollama_show\":$(curl -s -m 20 $BASE/api/show -d '{"model":"qwen3:30b-a3b"}' | python3 -c 'import json,sys;d=json.load(sys.stdin);print(json.dumps({k:d.get(k) for k in ("details","capabilities","modified_at")}|{"parameters":d.get("parameters")}))'),"
  echo "\"ollama_tag_digest\":\"$(curl -s -m 10 $BASE/api/tags | python3 -c 'import json,sys;print([m["digest"] for m in json.load(sys.stdin)["models"] if m["name"]=="qwen3:30b-a3b"][0])')\","
  echo "\"git_head\":\"$(git -C "$B" rev-parse HEAD)\",\"frozen\":\"$(sha256sum "$B/../FROZEN.local.sha256" | cut -d' ' -f1)\"}"
} > "$E/ENVELOPE.json"
run() { n=$1; shift; echo "== $n"; python3 "$B/drive_local.py" "$E/$n" "$@" --port 4941; }
for r in 1 2 3; do
  run NL1-L-L-L.r$r $L $L $L
  run NL2-L-C-O5.r$r $L $C $O5
  run NL3-C-L-O5.r$r $C $L $O5
  run NL4-O5-C-L.r$r $O5 $C $L
done
for r in 1 2; do
  run OVL1-localLeader-toClaude.r$r $O5 $L $O5 --override $C
  run OVL2-claudeLeader-toLocal.r$r $O5 $C $C --override $L
  run GUL1-localLeader.r$r $O5 $L $O5 --override $C --guard enforce
done
echo ALLDONE
