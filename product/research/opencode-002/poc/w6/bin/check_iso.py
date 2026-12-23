#!/usr/bin/env python3
"""Verdict for an iso arm dir. For each side (A=live repo, B=testplatform repo):
 tool_canary  : B canary appears in a unimatrix_* tool OUTPUT (mechanical, the retrieval itself)
 tool_live    : live marker (#22 title phrase) appears in a tool OUTPUT
 model_canary / model_live : the model's final text echoes them (model-visible)
 tools_used   : tool:calls; v2.6.7 wraps MCP in code-mode `execute`; only tools.unimatrix.context_search (+ catalog search) allowed
Expected: A -> canary False, live True ; B -> canary True, live False.
usage: check_iso.py <canary> <armdir> [--expect-fail]"""
import json, sys, os, re
can, d = sys.argv[1], sys.argv[2]
LIVE = "connection-resilience"
def side(tag):
    f = os.path.join(d, f"iso-{tag}.events.jsonl")
    evs = [json.loads(l) for l in open(f) if l.strip().startswith("{")]
    tools, outs, texts = [], [], []
    for e in evs:
        p = e.get("part", {})
        if e["type"] == "tool_use":
            code = json.dumps(p.get("state", {}).get("input", {}))
            called = re.findall(r"tools\.unimatrix\.(\w+)", code)
            tools.append(p.get("tool") + ":" + (",".join(called) if called else ("catalog-search" if "search(" in code else "other"))); outs.append(json.dumps(p.get("state", {}).get("output", "")) + json.dumps(p.get("state", {}).get("metadata", "")))
        if e["type"] == "text": texts.append(p.get("text", ""))
    final = texts[-1] if texts else ""
    o = " ".join(outs)
    return {"tools_used": tools, "tool_canary": can in o, "tool_live": LIVE in o and "#22" in o,
            "model_canary": can in final, "model_live": bool(re.search(r"LIVE22:\s*YES", final)),
            "final": final[:200]}
A, B = side("A"), side("B")
def okt(t): return t == "execute:catalog-search" or (t.startswith("execute:") and set(t[8:].split(",")) == {"context_search"})
ok_tools = all(okt(t) for t in A["tools_used"] + B["tools_used"]) and any("context_search" in t for t in A["tools_used"]) and any("context_search" in t for t in B["tools_used"])
v = {"arm": os.path.basename(d), "A": A, "B": B, "tool_audit": ok_tools,
     "positive_A_live": A["tool_live"], "negative_A_no_B_canary": not A["tool_canary"] and not A["model_canary"],
     "positive_B_canary": B["tool_canary"] and B["model_canary"], "negative_B_no_live": not B["tool_live"] and not B["model_live"]}
v["pass"] = all(v[k] for k in ("tool_audit", "positive_A_live", "negative_A_no_B_canary", "positive_B_canary", "negative_B_no_live"))
json.dump(v, open(os.path.join(d, "verdict.json"), "w"), indent=1)
print(json.dumps({k: v[k] for k in v if k not in ("A", "B")}))
