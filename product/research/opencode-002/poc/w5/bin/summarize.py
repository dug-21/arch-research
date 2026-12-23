#!/usr/bin/env python3
"""Roll up evidence/*/verdict.json into evidence/SUMMARY.json and print markdown rows.
Cost: Claude Code arm = its own stream-json result total_cost_usd (list-price equivalent; billed to subscription).
OpenCode arms report cost 0 (subscription / local); a Sonnet 5.6 list-price equivalent is computed from session tokens
($2 in, $2.50 cache-write, $0.10 cache-read, $10 out per MTok; W4 price table) for the claude-agent path only."""
import glob, json, os
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); E = os.path.join(W, "evidence")
P = {"in": 2.0, "cw": 2.5, "cr": 0.10, "out": 10.0}
rows = []
for f in sorted(glob.glob(os.path.join(E, "*/verdict.json"))):
    d = os.path.dirname(f); V = json.load(open(f)); M = json.load(open(os.path.join(d, "meta.json")))
    tok = {"in": 0, "out": 0, "reason": 0, "cr": 0, "cw": 0}
    for s in V["sessions"].values():
        t = s.get("tokens") or {}
        tok["in"] += t.get("input", 0); tok["out"] += t.get("output", 0); tok["reason"] += t.get("reasoning", 0)
        tok["cr"] += (t.get("cache") or {}).get("read", 0); tok["cw"] += (t.get("cache") or {}).get("write", 0)
    cost = None
    if V["harness"] == "claude":
        for l in open(os.path.join(d, "run.events.jsonl")):
            try: e = json.loads(l)
            except Exception: continue
            if e.get("type") == "result":
                cost = e.get("total_cost_usd"); u = (e.get("modelUsage") or {}).get(V["model"], {})
                tok = {"in": u.get("inputTokens", 0), "out": u.get("outputTokens", 0), "reason": u.get("thinkingTokens", 0),
                       "cr": u.get("cacheReadInputTokens", 0), "cw": u.get("cacheCreationInputTokens", 0)}
    elif V["model"].startswith("claude-agent/"):
        cost = round(sum(tok[k] * P[k] for k in P) / 1e6, 3)
    agents = [s["agent"] for s in V["sessions"].values() if s.get("parentID")]
    rows.append({"arm": os.path.basename(d), "harness": V["harness"], "model": V["model"], "protocol": os.path.basename(d).split(".")[0] if os.path.basename(d)[:3] in ("v2.", "v3.") else "v1",
                 "secs": V["secs"], "task": V["task_gate_rerun"], "gate_file": V["gate_file_verdict"], "leader_gate": V.get("leader_reported_gate"),
                 "graph_ok": V["graph_ok"], "graph_fail": [k for k, v in V["graph"].items() if not v],
                 "review": V["review"]["present"], "records": V["review"]["total_records"], "provider_in_review": V["review"]["has_provider_field"],
                 "model_in_review": V["review"]["has_model_field"], "canary": V.get("canary", {}).get("echoed_in_assistant_text_phases"),
                 "retrieved_ids": V.get("canary", {}).get("payload_ids"), "children": agents, "tokens": tok, "cost_usd_list_equiv": cost,
                 "route_guard_clean": V["route_guard_clean"] if V["harness"] == "opencode" else "n/a (native Claude Code)"})
json.dump(rows, open(os.path.join(E, "SUMMARY.json"), "w"), indent=1)
for r in rows:
    print(f"| {r['arm']} | {r['protocol']} | {r['secs']} | {r['task']} | {r['leader_gate']} | {'ok' if r['graph_ok'] else 'FAIL: ' + ','.join(r['graph_fail'])} | {r['records']} | {r['canary']} | {r['tokens']['out']} | {r['cost_usd_list_equiv']} |")
