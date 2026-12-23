#!/usr/bin/env python3
"""W6 enrollment of repo C onto a RUNNING shared server (no restart), then repeat attempt, then
check repo C sees the testplatform canary, not live; and repo A stays usable on the same server.
usage: enroll.py <rep> <outdir>"""
import os, sys, json, time, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import drive
rep, out = sys.argv[1], os.path.abspath(sys.argv[2]); os.makedirs(out, exist_ok=True)
C = drive.S + f"/w6-repo-c-{rep}"
subprocess.run(["rm", "-rf", C]); os.makedirs(C)
subprocess.run(["git", "init", "-q", C], check=True)
os.makedirs(drive.NEUTRAL, exist_ok=True)
meta = {"rep": rep, "repo_c": C, "steps": []}
srv = drive.Server(drive.NEUTRAL, 4963, out, "shared")
try:
    meta["pre_B"] = drive.run(srv, drive.REPO_B, out, "iso-B", drive.P_ISO)          # server warm with B
    t = time.time()
    subprocess.run([os.path.join(drive.W, "bin", "enroll_c.sh"), C, os.path.join(drive.W, "task", "repo-b.opencode.json"), drive.REPO_B], check=True)
    meta["steps"].append({"step": "write opencode.json (enroll_c.sh)", "secs": round(time.time() - t, 3)})
    meta["C_first"] = drive.run(srv, C, out, "iso-C", drive.P_ISO)                      # no server restart
    meta["bridges_after_C"] = drive.bridge_envs(srv.p.pid)
    t = time.time()
    subprocess.run([os.path.join(drive.W, "bin", "enroll_c.sh"), C, os.path.join(drive.W, "task", "repo-b.opencode.json"), drive.REPO_B], check=True)
    meta["steps"].append({"step": "repeat enrollment (idempotence)", "secs": round(time.time() - t, 3)})
    meta["C_repeat"] = drive.run(srv, C, out, "iso-C2", drive.P_ISO)
    meta["A_after"] = drive.run(srv, drive.REPO_A, out, "iso-A", drive.P_ISO)          # A still usable, still live
    meta["bridges_end"] = drive.bridge_envs(srv.p.pid)
finally:
    srv.stop()
meta["opencode_json_c"] = open(os.path.join(C, "opencode.json")).read()
json.dump(meta, open(os.path.join(out, "meta.json"), "w"), indent=1)
