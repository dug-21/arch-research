#!/bin/sh
# Read-only negative: present the TESTPLATFORM token against the LIVE slug URL (and the reverse is not attempted:
# the live token is never moved). Only context_status is called. Token never printed (mcp_probe redacts hex64).
# usage: cross_slug_probe.sh <cwd_repo_root> <out.json>
set -eu
HERE=$(cd "$(dirname "$0")/.." && pwd)
eval "$(node -e "
const b=require(process.env.HOME+'/.unimatrix/pkg/0.12.1/lib/hook-client/bundle.js');
const d=b.decodeBundle(require('fs').readFileSync(process.env.HOME+'/.unimatrix/testplatform/host.bundle','utf8').trim());
const live=JSON.parse(require('fs').readFileSync(process.env.HOME+'/.unimatrix/416a3d71d27ae1c1/remote.json','utf8'));
console.log('export UNIMATRIX_REMOTE_MCP_URL='+live.mcp_url+' UNIMATRIX_REMOTE_TOKEN='+d.token+' UNIMATRIX_REMOTE_FINGERPRINT='+d.fp);
")"
export UNIMATRIX_PROJECT_ROOT="$1"
echo '[{"name":"context_status","arguments":{"agent_id":"factory-poc"}}]' > "$HERE/task/status_only.json"
python3 "$HERE/bin/mcp_probe.py" "$1" keep-env "$HERE/task/status_only.json" "$2"
