#!/usr/bin/env python3
"""opencode-002 W2 pass-check. Frozen before the counted arms.

usage: check.py <armdir>            -> prints JSON verdicts, writes <armdir>/verdict.json
       check.py --selftest <on-arm> <off-arm>

A case PASSES iff a canary-shaped token in the MODEL's own response text (assistant output only;
injected/synthetic/user text excluded) hashes to the plugin ledger's commitment for that case's
(session, phase, boot). Controls: same commitment exists (would-be canary) and must be ABSENT.
Also reported per case: request-side delivery (Claude subprocess transcript user content, or the
OpenCode http.request body for HTTP providers), and a tool-call audit.
"""
import glob, hashlib, json, os, random, re, sys

TOK = re.compile(r"UMX-(?:ADM|CHD|RES|PCP)-[0-9a-f]{12}")
H = lambda s: hashlib.sha256(s.encode()).hexdigest()


def events(arm, tag):
    p = os.path.join(arm, f"{tag}.events.jsonl")
    return [json.loads(l) for l in open(p) if l.strip().startswith("{")] if os.path.exists(p) else []


def text_of_events(evs, sid):
    return "\n".join(e["part"]["text"] for e in evs if e.get("type") == "text" and e.get("sessionID") == sid)


def tools_of_events(evs):
    return [(e.get("sessionID"), e["part"].get("tool") or e["part"].get("name")) for e in evs if e.get("type") == "tool_use"]


def assistant_text_export(path):
    d = json.load(open(path))["data"]
    out, tools = [], []
    for m in d["messages"]:
        if m.get("type") != "assistant":
            continue
        for c in m.get("content", []):
            if c.get("type") == "text":
                out.append(c.get("text", ""))
            elif c.get("type") not in ("reasoning", "step-start", "step-finish"):
                tools.append(c.get("type") + ":" + str(c.get("tool") or c.get("name")))
    return "\n".join(out), tools


def check(arm, override_text=None):
    meta = json.load(open(os.path.join(arm, "meta.json")))
    led = [json.loads(l) for l in open(os.path.join(arm, "ledger.jsonl"))]
    boots = [l.strip() for l in open(os.path.join(arm, "boots")) if l.strip()]
    commits = {(r["sessionID"], r["phase"], r["boot"]): r["commitment"] for r in led
               if r.get("ev") in ("inject", "control-withheld")}
    mode = meta["mode"]
    s1, s2 = meta["cases"]["A-admission"]["session"], meta["cases"]["B-child"]["session"]
    child = next((r["sessionID"] for r in led if r.get("ev") == "step" and r.get("parentID") == s2), None)
    # request-side corpora
    req_claude = ""
    p = os.path.join(arm, "claude-subprocess-transcript.filtered.jsonl")
    if os.path.exists(p):
        req_claude = "\n".join(json.dumps(json.loads(l)["content"]) for l in open(p) if json.loads(l)["type"] == "user")
    req_http = set(t for r in led if r.get("ev") in ("http.request", "ws.send") for t in r.get("canaries", []))
    route = sorted({(json.loads(l).get("provider"), json.loads(l).get("credential")) for l in open(p)
                    if json.loads(l)["type"] == "api-request-route"}) if os.path.exists(p) else []

    cases = {
        "A-admission": (s1, "admission", boots[0], lambda: text_of_events(events(arm, "A-admission"), s1)),
        "B-child": (child, "child", boots[0], lambda: assistant_text_export(
            os.path.join(arm, f"export-S2-child-{child}.json"))[0] if child else ""),
        "C-resume": (s1, "resume", boots[1] if len(boots) > 1 else None,
                     lambda: text_of_events(events(arm, "C-resume"), s1)),
        "D-postcompact": (s1, "postcompact", boots[0], lambda: text_of_events(events(arm, "D-postcompact"), s1)),
    }
    res = {}
    for name, (sid, phase, boot, get) in cases.items():
        c = commits.get((sid, phase, boot))
        txt = override_text.get(name) if override_text and name in override_text else get()
        hashes = {H(t): t for t in TOK.findall(txt)}
        echoed = bool(c and c in hashes)
        on_wire = bool(c and (any(H(t) == c for t in TOK.findall(req_claude)) or any(H(t) == c for t in req_http)))
        if not c:
            verdict = "FAIL(no-hook-fire)"
        elif mode == "on":
            verdict = "PASS" if echoed else "FAIL(not-echoed)"
        else:
            verdict = "CONTROL-OK" if (not echoed and txt.strip()) else ("CONTROL-BROKEN" if echoed else "CONTROL-NO-ANSWER")
        res[name] = {"session": sid, "phase": phase, "hook_fired": bool(c), "echoed": echoed,
                     "request_side_seen": on_wire, "response_excerpt": txt.strip()[:160], "verdict": verdict}
    tools = []
    for tag in ("A-admission", "B-child", "C-resume", "D-postcompact"):
        tools += [(tag,) + t for t in tools_of_events(events(arm, tag))]
    if child and os.path.exists(os.path.join(arm, f"export-S2-child-{child}.json")):
        tools += [("B-child(child)", child, t) for t in assistant_text_export(os.path.join(arm, f"export-S2-child-{child}.json"))[1]]
    bad_tools = [t for t in tools if not (t[0] == "B-child" and str(t[2]).lower() in ("task", "subagent", "agent"))]
    env_flags = sorted({k for e in meta.get("env_descendants", []) for k in e["env"]
                        if k.startswith("ANTHROPIC_") or k == "CLAUDE_CONFIG_DIR"
                        or k in ("CLAUDE_CODE_SESSION_ID", "CLAUDECODE", "CLAUDE_CODE_CHILD_SESSION")})
    entry = sorted({e["env"].get("CLAUDE_CODE_ENTRYPOINT") for e in meta.get("env_descendants", []) if e["cmd"] == "claude"} - {None})
    return {"arm": os.path.basename(arm), "model": meta["model"], "mode": mode, "cases": res,
            "tool_calls": tools, "tool_audit": "OK" if not bad_tools else f"UNEXPECTED {bad_tools}",
            "route_guard": {"forbidden_env_in_descendants": env_flags, "claude_entrypoint": entry,
                            "claude_route": route}}


def selftest(on_arm, off_arm):
    g = check(on_arm)
    r = check(off_arm)
    fake = {n: "UNIMATRIX_CANARY=UMX-%s-%012x" % (n[0:3].upper(), random.getrandbits(48)) for n in g["cases"]}
    # tamper: replace each echoed true canary with a same-shape forgery
    tam = {n: TOK.sub(lambda m: m.group(0)[:8] + "%012x" % random.getrandbits(48), c["response_excerpt"])
           for n, c in g["cases"].items()}
    t1, t2 = check(on_arm, tam), check(on_arm, fake)
    ok = (all(c["verdict"] == "PASS" for c in g["cases"].values())
          and all(c["verdict"].startswith("CONTROL-OK") for c in r["cases"].values())
          and all(c["verdict"].startswith("FAIL") for c in t1["cases"].values())
          and all(c["verdict"].startswith("FAIL") for c in t2["cases"].values()))
    return {"green": {k: v["verdict"] for k, v in g["cases"].items()},
            "red": {k: v["verdict"] for k, v in r["cases"].items()},
            "tampered_forged_token": {k: v["verdict"] for k, v in t1["cases"].items()},
            "tampered_fresh_fake": {k: v["verdict"] for k, v in t2["cases"].items()},
            "selftest": "PASS" if ok else "FAIL"}


if __name__ == "__main__":
    if sys.argv[1] == "--selftest":
        print(json.dumps(selftest(sys.argv[2], sys.argv[3]), indent=1))
    else:
        v = check(os.path.abspath(sys.argv[1]))
        json.dump(v, open(os.path.join(sys.argv[1], "verdict.json"), "w"), indent=1)
        print(json.dumps(v, indent=1))
