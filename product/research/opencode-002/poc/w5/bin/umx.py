#!/usr/bin/env python3
"""Read-side MCP client for the testplatform store via the official headless bridge (unimatrix mcp-stdio).
The bundle is read from ~/.unimatrix/testplatform/host.bundle into the child env only; never printed.
usage: umx.py <tool> '<json args>' [<tool> '<json args>' ...]   (agent_id defaults to factory-poc)"""
import json, os, subprocess, sys, tempfile
root = os.environ.get("W5_UMX_ROOT") or tempfile.mkdtemp(prefix="w5umx-")
env = {"HOME": os.environ["HOME"], "PATH": "/usr/local/bin:/usr/bin:/bin",
       "UNIMATRIX_BUNDLE": open(os.path.expanduser("~/.unimatrix/testplatform/host.bundle")).read().strip(),
       "UNIMATRIX_PROJECT_ROOT": root}
calls = list(zip(sys.argv[1::2], sys.argv[2::2]))
msgs = [{"jsonrpc": "2.0", "id": 0, "method": "initialize", "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "w5-umx", "version": "0"}}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"}]
for i, (t, a) in enumerate(calls, 1):
    a = json.loads(a); a.setdefault("agent_id", "factory-poc")
    msgs.append({"jsonrpc": "2.0", "id": i, "method": "tools/call", "params": {"name": t, "arguments": a}})
p = subprocess.Popen([os.path.expanduser("~/.unimatrix/bin/unimatrix"), "mcp-stdio"], cwd=root, env=env,
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
for m in msgs:
    p.stdin.write(json.dumps(m) + "\n"); p.stdin.flush()
out = {}
while len(out) < len(calls) + 1:
    line = p.stdout.readline()
    if not line: break
    try: m = json.loads(line)
    except Exception: continue
    if "id" in m: out[m["id"]] = m
p.stdin.close(); p.terminate()
res = []
for i, (t, _) in enumerate(calls, 1):
    m = out.get(i, {})
    r = m.get("result") or {}
    txt = "\n".join(c.get("text", "") for c in r.get("content", [])) if r else json.dumps(m.get("error"))
    res.append({"tool": t, "isError": r.get("isError"), "text": txt})
print(json.dumps(res, indent=1) if os.environ.get("W5_JSON") else "\n\n".join(f"## {x['tool']}\n{x['text']}" for x in res))
