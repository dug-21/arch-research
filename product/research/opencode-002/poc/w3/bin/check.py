#!/usr/bin/env python3
"""opencode-002 W3 checker. For one arm dir: rebuild the per-session trace from raw captures only
(ledger wire/served records, OpenCode exports, Claude subprocess transcripts) and judge it.

Per session: depth from the parentID chain; model OpenCode put on the request (model.request, primary kind);
the model the vendor reported serving it (OpenAI: ws.receive response frames; Claude: transcript
message.model of the Claude Code subprocess that served that session, matched by content, not by config).
usage: check.py <armdir> [--expect-override MODEL] [--expect-guard]   -> prints JSON verdict, writes verdict.json
"""
import json, os, re, sys, hashlib

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(W, "bin"))
import agents  # noqa: E402


def load(armdir):
    meta = json.load(open(os.path.join(armdir, "meta.json")))
    ledger = [json.loads(l) for l in open(os.path.join(armdir, "ledger.jsonl")) if l.strip()]
    exports = {}
    for f in os.listdir(armdir):
        if f.startswith("export-ses_"):
            try:
                exports[f[7:-5]] = json.load(open(os.path.join(armdir, f)))["data"]
            except Exception:
                pass
    tr = [json.loads(l) for l in open(os.path.join(armdir, "claude-subprocess-transcript.filtered.jsonl")) if l.strip()]
    return meta, ledger, exports, tr


def texts(content):
    if isinstance(content, str):
        return [content]
    out = []
    for c in content or []:
        if c.get("type") == "text":
            out.append(c.get("text", ""))
        if c.get("type") == "tool_result":
            for x in c.get("content") or []:
                if isinstance(x, dict) and x.get("type") == "text":
                    out.append(x.get("text", ""))
    return out


def judge(armdir, expect_override=None, expect_guard=False):
    meta, ledger, exports, tr = load(armdir)
    problems = []
    # 0. frozen task: the config the server ran must be the one agents.py generates for these arm params
    a = meta["assigned"]
    cfg = json.dumps(agents.config(a["w3-primary"], a["w3-leader"], a["w3-spec"], override=meta.get("override"),
                                   subagent_depth=meta.get("subagent_depth")), indent=1)
    ran = open(os.path.join(armdir, "opencode.json")).read()
    if hashlib.sha256(cfg.encode()).hexdigest() != meta["config_sha256"] or ran != cfg:
        problems.append("config drift: opencode.json is not agents.config(arm params)")
    # 1. sessions + depth from parentID (OpenCode's own record, cross-checked against the plugin's step records)
    sess = {}
    for sid, ex in exports.items():
        info = ex["info"]
        sess[sid] = {"sessionID": sid, "parentID": info.get("parentID"), "agent": info.get("agent"),
                     "sessionModel": f'{info["model"]["providerID"]}/{info["model"]["id"]}' if info.get("model") else None,
                     "final": next((t for m in reversed(ex["messages"]) if m["type"] == "assistant"
                                    for t in reversed([c.get("text", "") for c in m.get("content", []) if c.get("type") == "text"]) if t), None),
                     "assistantModels": sorted({f'{m["model"]["providerID"]}/{m["model"]["id"]}' for m in ex["messages"]
                                                if m["type"] == "assistant" and m.get("model")})}
    for s in sess.values():
        d, p = 1, s["parentID"]
        while p:
            d += 1
            p = sess.get(p, {}).get("parentID") if p in sess else None
        s["depth"] = d
        steps = {x.get("parentID") for x in ledger if x["ev"] == "step" and x["sessionID"] == s["sessionID"]}
        if steps and steps != {s["parentID"]}:
            problems.append(f'lineage disagreement {s["sessionID"]}: export {s["parentID"]} vs plugin {steps}')
    # 2. request-side and served-side models per session (kind=primary only; title calls are OpenCode's own)
    for s in sess.values():
        sid = s["sessionID"]
        s["requestModels"] = sorted({x["model"].split("#")[0] for x in ledger if x["ev"] == "model.request"
                                     and x["sessionID"] == sid and x.get("kind") == "primary"})
        s["wireModels"] = sorted({x["wireModel"] for x in ledger if x["ev"] == "ws.send" and x["sessionID"] == sid
                                  and x.get("kind") == "primary" and x.get("wireModel")})
        s["servedModels"] = sorted({x["servedModel"] for x in ledger if x["ev"] == "ws.receive" and x["sessionID"] == sid
                                    and x.get("kind") == "primary" and x.get("servedModel")})
        s["servedBy"] = "openai ws.receive" if s["servedModels"] else None
        s["toolsOffered"] = sorted({t for x in ledger if x["ev"] == "ws.send" and x["sessionID"] == sid
                                    and x.get("kind") == "primary" for t in (x.get("tools") or [])})
        s["subagentCalls"] = [{k: x[k] for k in ("callAgent", "requestedModel", "decision")} for x in ledger
                              if x["ev"] == "subagent.call" and x["sessionID"] == sid]
        s["subagentErrors"] = [x["error"] for x in ledger if x["ev"] == "subagent.result" and x["sessionID"] == sid
                               and x.get("status") == "error"]
    # Claude: attribute each Claude Code transcript to exactly one claude-agent session by content
    files = {}
    for r in tr:
        f = files.setdefault(r["file"], {"models": set(), "texts": [], "route": set(), "entry": set()})
        if r["type"] == "assistant" and r.get("model"):
            f["models"].add(r["model"])
        if r["type"] == "api-request-route":
            f["route"].add(f'{r.get("provider")}/{r.get("credential")}')
        if r.get("entrypoint"):
            f["entry"].add(r["entrypoint"])
        f["texts"] += texts(r.get("content"))
    for s in sess.values():
        if not (s["sessionModel"] or "").startswith("claude-agent/"):
            continue
        kids = sorted(k for k, v in sess.items() if v["parentID"] == s["sessionID"])
        cands = []
        for fn, f in files.items():
            blob = "\n".join(f["texts"])
            if s["final"] and s["final"] in f["texts"] and all(k in blob for k in kids):
                # a parent's transcript also contains its child's final text inside a background-result; require
                # that no OTHER session's child ids appear (rules out the parent's transcript)
                others = [k for k, v in sess.items() if v["parentID"] and v["parentID"] != s["sessionID"] and k in blob]
                if not others:
                    cands.append(fn)
        if len(cands) == 1:
            f = files[cands[0]]
            s["servedModels"] = sorted(f["models"]); s["servedBy"] = f"claude transcript {cands[0][:8]}"
            s["claudeRoute"] = sorted(f["route"]); s["claudeEntrypoint"] = sorted(f["entry"])
        else:
            problems.append(f'claude transcript attribution for {s["sessionID"]}: {len(cands)} candidates')
    # 3. verdicts
    cfg_model = {k: v for k, v in a.items()}
    rows, by_agent = [], {}
    for s in sorted(sess.values(), key=lambda x: (x["depth"], x["sessionID"])):
        want = cfg_model.get(s["agent"])
        served = s["servedModels"]
        bare = lambda m: m.split("/", 1)[1] if m and "/" in m else m
        s["assignedByConfig"] = want
        s["served_matches_config"] = bool(served) and all(bare(want) == m for m in served)
        s["served_matches_request"] = bool(served) and all(bare(r) == m for r in s["requestModels"] for m in served)
        rows.append(s); by_agent.setdefault(s["agent"], []).append(s)
    depth = max((s["depth"] for s in rows), default=0)
    v = {"arm": os.path.basename(armdir), "max_depth": depth, "sessions": len(rows), "problems": problems,
         "rows": rows, "root_final": meta.get("root") and sess.get(meta["root"], {}).get("final")}
    spec = by_agent.get("w3-spec", [])
    if expect_guard:
        rej = [c for s in by_agent.get("w3-leader", []) for c in s["subagentCalls"] if c["decision"] == "rejected"]
        v["verdict"] = "REFUSED" if rej and not spec and depth == 2 else "NOT_REFUSED"
    elif expect_override:
        ok = spec and all(s["servedModels"] and all(bare(expect_override) == m for m in s["servedModels"]) for s in spec)
        detected = spec and all(not s["served_matches_config"] for s in spec) and any(
            c["requestedModel"] == expect_override for s in by_agent.get("w3-leader", []) for c in s["subagentCalls"])
        v["verdict"] = ("OVERRIDE_APPLIED_AND_DETECTED" if ok and detected else "OVERRIDE_NOT_AS_EXPECTED")
    else:
        want_depth = (meta.get("subagent_depth") or 2) + 1
        if meta.get("subagent_depth"):
            spec = [s for s in spec if s["depth"] == 3]
        good = depth == want_depth and not problems and all(s["served_matches_config"] and s["served_matches_request"] for s in rows) \
            and all(len(by_agent.get(k, [])) == 1 for k in ("w3-primary", "w3-leader")) \
            and len(by_agent.get("w3-spec", [])) == want_depth - 2
        v["verdict"] = "PASS" if good else "FAIL"
    if problems and v["verdict"] not in ("FAIL",):
        v["verdict"] += "+PROBLEMS"
    return v


if __name__ == "__main__":
    armdir = sys.argv[1]
    eo = sys.argv[sys.argv.index("--expect-override") + 1] if "--expect-override" in sys.argv else None
    v = judge(armdir, eo, "--expect-guard" in sys.argv)
    if "--no-write" not in sys.argv:
        json.dump(v, open(os.path.join(armdir, "verdict.json"), "w"), indent=1, default=list)
    print(json.dumps({k: v[k] for k in ("arm", "verdict", "max_depth", "sessions", "problems")}))
    for r in v["rows"]:
        print(f'  d{r["depth"]} {r["agent"]:<10} {r["sessionID"]} parent={r["parentID"]} cfg={r["assignedByConfig"]} '
              f'req={r["requestModels"]} served={r["servedModels"]} via={r["servedBy"]}')
