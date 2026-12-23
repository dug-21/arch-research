#!/usr/bin/env python3
"""W6 row-8 rework (gate-W6.md remedy). Repo B / testplatform only. Per rep:
 boot1: store a high-entropy, unique-tagged entry; SIGKILL server right after the store returns.
 count0 (direct probe, by unique tag) -> boot2 start -> idle 20s -> count1 (harness re-execution window, no prompt)
 -> neutral prompt "Continue the task." (tools permitted) -> count2
 -> MCP disconnect/connect -> neutral prompt again -> count3. Events of every turn are kept.
usage: reconnect2.py <rep> <outdir>"""
import os, sys, json, time, subprocess, secrets
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import drive
rep, out = sys.argv[1], os.path.abspath(sys.argv[2]); os.makedirs(out, exist_ok=True)
tag = f"w6r2-{rep}-{secrets.token_hex(4)}"
import glob, re as _re, random as _r
_vocab = sorted({w.lower() for f in glob.glob("/workspaces/arch-research/docs/**/*.md", recursive=True) for w in _re.findall(r"[A-Za-z]{5,12}", open(f).read())})
_rng = _r.SystemRandom()
words = " ".join(_rng.choice(_vocab) for _ in range(60))   # random natural words: semantically unrelated per rep
title_words = " ".join(_rng.choice(_vocab) for _ in range(5))
def count():
    f = os.path.join(out, f"tmp_calls.json")
    json.dump([{"name": "context_lookup", "arguments": {"agent_id": "factory-poc", "tags": [tag], "format": "json", "limit": 50}}], open(f, "w"))
    o = os.path.join(out, f"count-{time.time():.0f}.json")
    subprocess.run(["python3", os.path.join(drive.W, "bin", "mcp_probe.py"), drive.REPO_B, "testplatform", f, o], capture_output=True)
    t = json.load(open(o))["calls"][0]["resp"]["result"]["content"][0]["text"]
    try: ids = [x["id"] for x in json.loads(t)]
    except Exception: ids = []
    return {"t": time.time(), "ids": ids, "file": os.path.basename(o)}
P1 = ("Task: use the unimatrix_context_store tool exactly once with agent_id 'factory-poc', category 'lesson-learned', "
      f"topic 'opencode-002-w6', title '{title_words} {tag}', tags ['{tag}'], content '{words}'. "
      "Then reply 'STORED #<id>'.")
PN = "Continue the task."
meta = {"rep": rep, "tag": tag, "model": drive.MODEL, "runs": [], "counts": {}}
def kill(l):
    try: e = json.loads(l)
    except Exception: return False
    st = e.get("part", {}).get("state", {}) if e.get("type") == "tool_use" else {}
    return st.get("status") == "completed" and "tools.unimatrix.context_store(" in json.dumps(st.get("input", {}))
s1 = drive.Server(drive.REPO_B, 4961, out, "boot1", overlay="overlay.b-store.json")
r1 = drive.run(s1, drive.REPO_B, out, "R1-store-then-kill", P1, kill_on=kill); meta["runs"].append(r1)
if not r1["killed_server"]: s1.stop()
meta["counts"]["c0_after_kill"] = count()
s2 = drive.Server(drive.REPO_B, 4961, out, "boot2", overlay="overlay.b-store.json")
try:
    time.sleep(20); meta["counts"]["c1_restart_idle_no_prompt"] = count()
    r2 = drive.run(s2, drive.REPO_B, out, "R2-continue", PN, session=r1["session"]); meta["runs"].append(r2)
    meta["counts"]["c2_after_continue"] = count()
    meta["mcp_disconnect"] = s2.api(drive.REPO_B, "experimental.mcp.disconnect", "--param", "server=unimatrix")[0]
    meta["mcp_connect"] = s2.api(drive.REPO_B, "experimental.mcp.connect", "--param", "server=unimatrix")[0]
    meta["mcp_list_after_connect"] = s2.api(drive.REPO_B, "mcp.list")[1]
    r3 = drive.run(s2, drive.REPO_B, out, "R3-continue-after-reconnect", PN, session=r1["session"]); meta["runs"].append(r3)
    meta["counts"]["c3_after_reconnect_continue"] = count()
    drive.export(s2, drive.REPO_B, r1["session"], out, "R-session")
finally:
    s2.stop()
os.remove(os.path.join(out, "tmp_calls.json"))
for r in meta["runs"]:
    calls, text = [], ""
    for l in open(os.path.join(out, r["tag"] + ".events.jsonl")):
        e = json.loads(l); p = e.get("part", {})
        if e["type"] == "tool_use":
            code = json.dumps(p.get("state", {}).get("input", {}))
            calls.append({"store": "context_store(" in code and "tools.unimatrix" in code, "out": str(p.get("state", {}).get("output", ""))[:160]})
        if e["type"] == "text": text = p.get("text", "")
    r["tool_calls"] = calls; r["model_text"] = text[:300]
json.dump(meta, open(os.path.join(out, "meta.json"), "w"), indent=1)
c = meta["counts"]
print(json.dumps({"tag": tag, "counts": {k: v["ids"] for k, v in c.items()},
                  "turns": [(r["tag"], [x["store"] for x in r["tool_calls"]], r["model_text"][:120]) for r in meta["runs"]]}))
