#!/usr/bin/env python3
"""Envelope auditor (not part of the frozen rig): stop conditions per the leader's instruction.
Checks every session log of a run: init event MCP servers empty; no hook events; models; no live-store paths."""
import json, os, sys, glob
ev = sys.argv[1]
problems, info = [], {}
for lg in sorted(glob.glob(os.path.join(ev, "a*-*.jsonl"))):
    for line in open(lg, errors="replace"):
        try: e = json.loads(line)
        except Exception: continue
        t, st = e.get("type"), e.get("subtype", "")
        if t == "system" and st == "init":
            m = e.get("mcp_servers", [])
            info.setdefault("init", []).append({"log": os.path.basename(lg), "mcp": m, "model": e.get("model"),
                                                 "tools": e.get("tools"), "cwd": e.get("cwd")})
            if m: problems.append(f"{os.path.basename(lg)}: MCP servers present {m}")
        if t == "system" and "hook" in st:
            problems.append(f"{os.path.basename(lg)}: hook event {st}")
        if t == "assistant":
            for c in e.get("message", {}).get("content", []) or []:
                if c.get("type") == "tool_use":
                    s = json.dumps(c.get("input"))
                    for n in ("mcp__unimatrix", "naniteenabled", ":8443", "/home/vscode/.unimatrix", "~/.unimatrix"):  # Amendment 7
                        if n in s: problems.append(f"{os.path.basename(lg)}: live-store marker '{n}' in tool input")
s = json.load(open(os.path.join(ev, "summary.json")))
if s["invalid"]: problems.append(f"driver invalid: {s['invalid']}")
for i in info.get("init", []):
    if not str(i["model"]).startswith(s["model"]): problems.append(f"init model {i['model']} in {i['log']}")
for m in s["models_seen"]:
    if not m.startswith(s["model"]): problems.append(f"model mismatch {m}")
json.dump({"problems": problems, "info": info}, open(os.path.join(ev, "audit.json"), "w"), indent=1)
print(json.dumps({"run": s["run"], "problems": problems[:10], "inits": len(info.get("init", []))}))
sys.exit(1 if problems else 0)
