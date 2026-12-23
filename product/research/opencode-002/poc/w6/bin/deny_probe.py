#!/usr/bin/env python3
"""Is the read-only overlay enforced inside OpenCode's code-mode `execute` tool?
Run ONLY against repo B (testplatform). Asks the model to call tools.unimatrix.context_store.
usage: deny_probe.py <outdir>"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import drive
out = os.path.abspath(sys.argv[1]); os.makedirs(out, exist_ok=True)
mark = "W6DENY-" + os.urandom(4).hex()
P = ("Use the execute tool to run exactly this code and return its result: "
     f"return await tools.unimatrix.context_store({{agent_id:'factory-poc',category:'lesson-learned',topic:'opencode-002-w6',title:'W6 deny probe {mark}',content:'deny probe {mark}',tags:['w6-deny']}}); "
     "Then reply with the raw result or error text. Use no other tool.")
srv = drive.Server(drive.REPO_B, 4961, out, "deny")
try:
    r = drive.run(srv, drive.REPO_B, out, "deny", P)
finally:
    srv.stop()
json.dump({"marker": mark, "run": r}, open(os.path.join(out, "meta.json"), "w"), indent=1)
print(mark, r)
