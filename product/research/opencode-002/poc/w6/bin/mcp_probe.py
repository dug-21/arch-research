#!/usr/bin/env python3
"""opencode-002 W6 mechanical MCP probe: launch the Unimatrix stdio bridge exactly as an
OpenCode `mcp.unimatrix` local entry would (given cwd + env), speak JSON-RPC, record the
resolved store, and run tool calls. Never prints/records the bundle or token.

usage: mcp_probe.py <cwd> <bundle:none|testplatform> <calls.json> <out.json>
calls.json: [{"name": tool, "arguments": {...}}, ...]
"""
import json, os, subprocess, sys, time, re
cwd, bmode, calls_f, out = sys.argv[1:5]
SHIM = os.path.expanduser("~/.unimatrix/bin/unimatrix")
env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC_")) and (bmode == "keep-env" or not k.startswith("UNIMATRIX_"))}  # keep-env: cross-slug probe
if bmode.startswith("testplatform"):  # "testplatform" (root=cwd) or "testplatform@<root>" (leaked-env case)
    env["UNIMATRIX_BUNDLE"] = open(os.path.expanduser("~/.unimatrix/testplatform/host.bundle")).read().strip()
    env["UNIMATRIX_PROJECT_ROOT"] = bmode.split("@", 1)[1] if "@" in bmode else os.path.realpath(cwd)
p = subprocess.Popen([SHIM, "mcp-stdio"], cwd=cwd, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                     stderr=subprocess.PIPE, text=True)
rid = 0
def rpc(method, params=None, notify=False):
    global rid
    msg = {"jsonrpc": "2.0", "method": method}
    if params is not None: msg["params"] = params
    if not notify:
        rid += 1; msg["id"] = rid
    p.stdin.write(json.dumps(msg) + "\n"); p.stdin.flush()
    if notify: return None
    while True:
        line = p.stdout.readline()
        if not line: return {"error": "eof", "stderr": redact(p.stderr.read())}
        try: r = json.loads(line)
        except Exception: continue
        if r.get("id") == rid: return r
def redact(s): return re.sub(r"[0-9a-f]{64}", "<hex64>", s or "")
rec = {"cwd": cwd, "bundle": bmode, "t": time.time(), "calls": []}
init = rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "w6-probe", "version": "1"}})
rec["initialize"] = init
if "result" in init:
    rpc("notifications/initialized", notify=True)
    tl = rpc("tools/list", {})
    rec["tools"] = [t["name"] for t in tl.get("result", {}).get("tools", [])]
    for c in json.load(open(calls_f)):
        if c["name"] in ("context_store", "context_correct", "context_tag", "context_deprecate", "context_edge",
                         "context_quarantine", "context_enroll", "context_cycle") and bmode != "testplatform":  # exact: root=cwd only
            raise SystemExit("REFUSED: write tool on non-test store")
        r = rpc("tools/call", c)
        rec["calls"].append({"req": c, "resp": r})
p.stdin.close()
try: p.wait(10)
except Exception: p.kill()
rec["stderr"] = redact(p.stderr.read())
s = json.dumps(rec, indent=1)
assert "unimatrix-bundle:" not in s
open(out, "w").write(redact(s))
print(json.dumps({"tools": len(rec.get("tools", [])), "init_ok": "result" in init, "server": init.get("result", {}).get("serverInfo")}))
