#!/usr/bin/env python3
"""opencode-002 W3 local-path checker. Wraps the FROZEN check.judge (unchanged) and adds, without loosening it:

  1. Provider block: the arm config may carry exactly the owner's Ollama provider block (sha pinned below);
     anything else in it is still config drift.
  2. Served model for HTTP providers (Ollama): the `http.receive` ledger records (model the Ollama server put in
     its response body, wire capture by w3l-http.js) are fed to judge as served records; `http.send` records as
     wire request records (wireModel + tools offered). Rows served this way are labelled "ollama http.response".
  3. Gaps from the Gate B validator:
     - unexported session: any sessionID seen in the ledger (steps, model requests, subagent child ids) that has
       no export is a problem (frozen judge would read a guard arm as REFUSED if a created child went unexported);
     - claude transcript attribution: unchanged rule (exactly one candidate), now red-tested in selftest_local;
     - guard + override arms (GA): every leader subagent call must be decision "allowed".
usage: check_local.py <armdir> [--expect-override MODEL] [--expect-guard] [--no-write]
"""
import copy, hashlib, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check  # frozen  # noqa: E402

PROVIDER_SHA = "78cdcf3cd95bd4dd4248cc5073bc868051af69ce54cc6dac35ddb2c7498b039d"  # owner opencode.json "provider", 2026-12-23
_frozen_config, _frozen_load = check.agents.config, check.load


def judge(armdir, expect_override=None, expect_guard=False):
    extra = []
    ran = json.load(open(os.path.join(armdir, "opencode.json")))
    prov = ran.get("provider")
    if prov is not None and hashlib.sha256(json.dumps(prov, sort_keys=True).encode()).hexdigest() != PROVIDER_SHA:
        extra.append("provider block is not the owner's pinned Ollama provider")

    def config(*a, **k):
        c = _frozen_config(*a, **k)
        if prov is not None:
            c["provider"] = copy.deepcopy(prov)
        return c

    def load(d):
        meta, ledger, exports, tr = _frozen_load(d)
        add = []
        for x in ledger:
            if x["ev"] == "http.receive" and x.get("status") == 200:
                for m in x.get("servedModels") or []:
                    add.append({"ev": "ws.receive", "sessionID": x["sessionID"], "kind": x.get("kind"),
                                "servedModel": m, "via": "http"})
            if x["ev"] == "http.send":
                add.append({"ev": "ws.send", "sessionID": x["sessionID"], "kind": x.get("kind"),
                            "wireModel": x.get("wireModel"), "tools": x.get("tools"), "via": "http"})
        # unexported-session check
        seen = {x["sessionID"] for x in ledger if x.get("sessionID")}
        seen |= {x["child"] for x in ledger if x.get("ev") == "subagent.result" and x.get("child")}
        for sid in sorted(seen - set(exports)):
            extra.append(f"unexported session {sid} (in ledger, no export)")
        return meta, ledger + add, exports, tr

    check.agents.config, check.load = config, load
    try:
        v = check.judge(armdir, expect_override, expect_guard)
    finally:
        check.agents.config, check.load = _frozen_config, _frozen_load
    _, ledger, _, _ = _frozen_load(armdir)
    http_served = {x["sessionID"] for x in ledger if x["ev"] == "http.receive" and x.get("servedModels")
                   and x.get("kind") == "primary"}  # post-run fix: label only (title calls mislabelled OpenAI rows)
    for r in v["rows"]:
        if r["sessionID"] in http_served and r["servedBy"] == "openai ws.receive":
            r["servedBy"] = "ollama http.response"
    meta = json.load(open(os.path.join(armdir, "meta.json")))
    if expect_override and meta.get("guard") == "enforce":
        calls = [c for r in v["rows"] if r["agent"] == "w3-leader" for c in r["subagentCalls"]]
        if not calls or any(c["decision"] != "allowed" for c in calls):
            extra.append("guard arm with override expected: leader call not 'allowed'")
    if extra:
        v["problems"] += extra
        if not v["verdict"].endswith("+PROBLEMS") and v["verdict"] != "FAIL":
            v["verdict"] = ("FAIL" if v["verdict"] == "PASS" else v["verdict"]) + "+PROBLEMS"
    return v


if __name__ == "__main__":
    armdir = sys.argv[1].rstrip("/")
    eo = sys.argv[sys.argv.index("--expect-override") + 1] if "--expect-override" in sys.argv else None
    v = judge(armdir, eo, "--expect-guard" in sys.argv)
    if "--no-write" not in sys.argv:
        json.dump(v, open(os.path.join(armdir, "verdict.json"), "w"), indent=1, default=list)
    print(json.dumps({k: v[k] for k in ("arm", "verdict", "max_depth", "sessions", "problems")}))
    for r in v["rows"]:
        print(f'  d{r["depth"]} {r["agent"]:<10} {r["sessionID"]} parent={r["parentID"]} cfg={r["assignedByConfig"]} '
              f'req={r["requestModels"]} served={r["servedModels"]} via={r["servedBy"]} tools={r["toolsOffered"]}')
