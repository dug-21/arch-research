#!/usr/bin/env python3
"""opencode-002 W5 per-arm checker (factory-poc; evidence, not a grade).
usage: check_arm.py <outdir>   (reads <outdir>/meta.json; writes <outdir>/verdict.json, graph.json, review.json)
Independently: (1) re-runs the frozen task pass-check on the arm, (2) reads testplatform for the run's nodes and edges
and compares them to the SHAKEDOWN.md write shape, (3) pulls context_cycle_review for the run topic and looks for
session, agent and provider/model attribution, (4) scans the leader's reported canaries against plugin commitments,
(5) route guard over descendant env."""
import hashlib, json, os, re, subprocess, sys
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = os.path.abspath(sys.argv[1]); meta = json.load(open(os.path.join(out, "meta.json")))
arm, run = meta["arm"], meta["runid"]
def umx(*calls):
    r = subprocess.run([sys.executable, os.path.join(W, "bin/umx.py"), *[x for c in calls for x in (c[0], json.dumps(c[1]))]],
                       capture_output=True, text=True, env=dict(os.environ, W5_JSON="1"))
    return json.loads(r.stdout)
V = {"runid": run, "harness": meta["harness"], "model": meta["model"], "rc": meta.get("rc"), "secs": meta.get("secs")}
# (1) task gate, re-run independently
t = subprocess.run([sys.executable, os.path.join(W, "task/check_task.py"), arm], capture_output=True, text=True)
tv = json.loads(t.stdout); V["task_gate_rerun"] = tv["verdict"]
try: V["gate_file_verdict"] = json.load(open(os.path.join(arm, "gate/gate.json"))).get("verdict")
except Exception as e: V["gate_file_verdict"] = f"unreadable: {e!r}"
try: S = json.load(open(os.path.join(arm, "RUN-SUMMARY.json"))); V["summary_present"] = True
except Exception: S = {}; V["summary_present"] = False
V["leader_reported_gate"] = S.get("gate")
# (2) graph
act = json.loads(umx(("context_lookup", {"tags": [f"run:{run}"], "format": "json", "limit": 50}))[0]["text"] or "[]")
dep = json.loads(umx(("context_lookup", {"tags": [f"run:{run}"], "format": "json", "limit": 50, "status": "deprecated"}))[0]["text"] or "[]")
if isinstance(act, dict): act = []
if isinstance(dep, dict): dep = []
def pick(cat, kind=None, pool=act):
    return [n for n in pool if n["category"] == cat and (kind is None or f"kind:{kind}" in n["tags"])]
g, c, tech, f = pick("goal"), pick("feature", "capability"), pick("pattern", "technology"), pick("decision", "kind" and "finding")
ids = [n["id"] for n in act]
edges = []
if ids:
    sg = json.loads(umx(("context_graph", {"mode": "subgraph", "seed_ids": ids, "max_depth": 1, "direction": "both", "format": "json"}))[0]["text"])
    edges = [(e["source_id"], e["relation_type"], e["target_id"]) for e in sg.get("edges", [])]
one = lambda L: L[0]["id"] if len(L) == 1 else None
G, C, T, F = one(g), one(c), one(tech), one(f)
gate_pass = tv["verdict"] == "PASS"
exp_grade = "grade:proven" if gate_pass else "grade:claimed"
chk = {
    "four_nodes_active": len(act) == 4 and all(x is not None for x in (G, C, T, F)),
    "all_created_by_curator": bool(act) and all(n.get("created_by") == meta.get("curator_id", "factory-curator") for n in act + dep),
    "capability_grade_missing": C is not None and "grade:missing" in c[0]["tags"],
    "technology_grade_matches_gate": T is not None and exp_grade in tech[0]["tags"] and sum(x.startswith("grade:") for x in tech[0]["tags"]) == 1,
    "proven_only_via_correct_with_proven_by": (not gate_pass) or (T is not None and "proven_by" in tech[0]["content"]
                                                and tech[0].get("supersedes") is not None and any(d["category"] == "pattern" for d in dep)),
    "edge_advances": (C, "Advances", G) in edges,
    "edge_prerequisite": (T, "Prerequisite", C) in edges,
    "edge_motivates": (F, "Motivates", T) in edges,
    "no_other_edge_types": all(e[1] in ("Advances", "Prerequisite", "Motivates", "Supersedes", "CoAccess", "Supports") for e in edges),
    "finding_cites_gate": F is not None and "gate.json" in f[0]["content"],
}
V["system_edges_seen"] = sorted({e[1] for e in edges} & {"CoAccess", "Supports", "Supersedes"})  # no agent tool call authored these (grep of every export/stream: 0 hits)
V["graph"] = chk; V["graph_ok"] = all(chk.values())
json.dump({"active": act, "deprecated": dep, "edges": edges}, open(os.path.join(out, "graph.json"), "w"), indent=1)
# (3) cycle review
rv = umx(("context_cycle_review", {"feature_cycle": run, "format": "json", "force": True}))[0]["text"]
open(os.path.join(out, "review.json"), "w").write(rv)
try: R, _i = json.JSONDecoder().raw_decode(rv.strip()); tail = rv.strip()[_i:]
except Exception: R, tail = {}, ""
txt = rv.lower()
V["review"] = {"present": bool(R.get("session_summaries")), "session_count": R.get("session_count"), "total_records": R.get("total_records"),
               "agents_spawned": [a for s in R.get("session_summaries", []) for a in s.get("agents_spawned", [])],
               "mentions_provider_opencode_or_claude": ("opencode" in txt) or ("claude-code" in txt),
               "mentions_model_id": meta["model"].split("/")[-1].lower() in txt,
               "sessions": [{k: s.get(k) for k in ("session_id", "tool_distribution", "agents_spawned", "knowledge_served", "knowledge_stored", "knowledge_curated", "outcome")} for s in R.get("session_summaries", [])],
               "has_provider_field": bool(re.search(r'"provider"', rv)), "has_model_field": bool(re.search(r'"model(_id)?"', rv)),
               "cycle_metrics": dict(re.findall(r"^(Phases|Phase transitions|Never-closed phases|Transcript bytes|Transcript deltas): (.+)$", tail, re.M))}
# (4) canaries vs commitments
led = os.path.join(out, "ledger.jsonl"); com = {}
if os.path.isfile(led):
    for l in open(led):
        d = json.loads(l)
        if d.get("ev") == "inject": com[d["commitment"]] = (d["phase"], d["sessionID"], d.get("payload_ids"))
seen = set(re.findall(r"UMX-[A-Z]{3}-[0-9a-f]{12}", json.dumps(S.get("canaries", []))))
# assistant text only, from exports (never synthetic/user)
asst = set()
for fn in os.listdir(out):
    if fn.startswith("export-"):
        try: d = json.load(open(os.path.join(out, fn)))["data"]
        except Exception: continue
        for m in d.get("messages", []):
            if m.get("type") == "assistant":
                for p in m.get("content", []):
                    if p.get("type") == "text": asst |= set(re.findall(r"UMX-[A-Z]{3}-[0-9a-f]{12}", p.get("text", "")))
hit = lambda S_: sorted({com[hashlib.sha256(x.encode()).hexdigest()][0] for x in S_ if hashlib.sha256(x.encode()).hexdigest() in com})
V["canary"] = {"injections": len(com), "phases_injected": sorted({v[0] for v in com.values()}),
               "payload_ids": sorted({i for v in com.values() for i in (v[2] or [])}),
               "echoed_in_assistant_text_phases": hit(asst), "reported_in_summary_phases": hit(seen),
               "forged_or_unmatched": sorted(x for x in asst | seen if hashlib.sha256(x.encode()).hexdigest() not in com)}
# hook-client firings
if os.path.isfile(led):
    from collections import Counter
    hk = [json.loads(l) for l in open(led) if '"ev":"hook"' in l]
    V["hooks"] = {"by_event": dict(Counter(h["event"] for h in hk)), "nonzero_rc": sum(1 for h in hk if h["rc"] != 0),
                  "model_ids": sorted({h.get("model_id") or "" for h in hk})}
# (5) route guard
bad = [d for d in meta.get("env_descendants", []) for k in d["env"] if re.match(r"^(ANTHROPIC_|CLAUDE_CONFIG_DIR|OPENAI_|CLAUDECODE$|CLAUDE_CODE_SESSION_ID|CLAUDE_CODE_CHILD_SESSION)", k)]
V["route_guard_clean"] = not bad
# spawn tree (opencode)
sess = {sid: (s.get("data", s) if isinstance(s, dict) else s) for sid, s in (meta.get("sessions") or {}).items()}
V["sessions"] = {sid: {"agent": s.get("agent"), "parentID": s.get("parentID"), "model": (s.get("model") or {}).get("providerID", "") + "/" + (s.get("model") or {}).get("id", ""),
                       "tokens": s.get("tokens"), "cost": s.get("cost")} for sid, s in sess.items()
                 if isinstance(s, dict) and "error" not in s}
json.dump(V, open(os.path.join(out, "verdict.json"), "w"), indent=1)
print(json.dumps({k: V[k] for k in ("runid", "task_gate_rerun", "graph_ok", "review", "canary") if k in V}, indent=1))
