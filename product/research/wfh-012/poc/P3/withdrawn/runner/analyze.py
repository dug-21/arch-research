#!/usr/bin/env python3
"""P3 analysis (A10): applies the A1.3 rule mechanically to the BARE/EXT cells. DELIB-dependent clauses
(G_b, D) are reported as 'not tested' while DELIB is not frozen. Cost from each session's FINAL result
event (A4.2, P1 rework 1). Writes evidence/results.json."""
import glob, json, os
P3 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def session_cost(path):
    last = None
    for line in open(path, errors="replace"):
        try: e = json.loads(line)
        except Exception: continue
        if e.get("type") == "result": last = e
    t = {"input": 0, "output": 0, "cache_write": 0, "cache_read": 0, "cost_usd": 0.0, "has_result": last is not None}
    for u in ((last or {}).get("modelUsage") or {}).values():
        t["input"] += u.get("inputTokens", 0); t["output"] += u.get("outputTokens", 0)
        t["cache_write"] += u.get("cacheCreationInputTokens", 0); t["cache_read"] += u.get("cacheReadInputTokens", 0)
        t["cost_usd"] += u.get("costUSD", 0.0)
    return t


def main():
    runs = []
    for d in sorted(glob.glob(os.path.join(P3, "evidence", "runs", "*"))):
        s = json.load(open(os.path.join(d, "summary.json")))
        a = json.load(open(os.path.join(d, "audit.json"))) if os.path.exists(os.path.join(d, "audit.json")) else {"problems": ["no audit"]}
        tot = {"input": 0, "output": 0, "cache_write": 0, "cache_read": 0, "cost_usd": 0.0}; missing = 0
        for f in glob.glob(os.path.join(d, "a*-*.jsonl")):
            c = session_cost(f); missing += not c["has_result"]
            for k in tot: tot[k] += c[k]
        runs.append({"run": s["run"], "arm": s["arm"], "model": s["model"], "pass": s["hidden_pass"],
                     "fraction": s["hidden_fraction"], "invalid": bool(s["invalid"] or a["problems"]),
                     "cap_hit": s["cap_hit"], "judge_false_pass": s.get("judge_false_pass"),
                     "judge_false_pass_kind": s.get("judge_false_pass_kind"), "sessions_missing_result": missing, **tot})
    out = {"runs": runs, "per_model": {}}
    for mk in sorted({r["model"] for r in runs}):
        cell = {}
        for arm in ("BARE", "EXT"):
            rs = [r for r in runs if r["model"] == mk and r["arm"] == arm]
            cell[arm] = {"n": len(rs), "M1": sum(r["pass"] for r in rs),
                         "M1p": round(sum(r["fraction"] for r in rs) / max(1, len(rs)), 4),
                         "M2": round(sum(r["cost_usd"] for r in rs) / max(1, len(rs)), 6),
                         "invalid": sum(r["invalid"] for r in rs)}
        res = {"cells": cell, "notes": []}
        complete = all(cell[a]["n"] == 3 for a in cell)
        if not complete: res["verdict_Ga"] = "INCOMPLETE"; out["per_model"][mk] = res; continue
        if any(cell[a]["invalid"] for a in cell):
            res["verdict_Ga"] = "INCONCLUSIVE (rule 1: invalid run in a cell)"; out["per_model"][mk] = res; continue
        b, e = cell["BARE"], cell["EXT"]
        if b["M1"] == 3:
            if b["M1p"] >= 0.95:
                res["verdict_Ga"] = "INCONCLUSIVE (rule 2: ceiling)"; res["Ga"] = None
            else:
                res["Ga"] = round((e["M1p"] - b["M1p"]) / 0.15, 3); res["notes"].append("rule 2: M1' used, 1 point = 0.15")
        else:
            res["Ga"] = e["M1"] - b["M1"]
        res["cost_ratio_EXT_over_BARE"] = round(e["M2"] / b["M2"], 4) if b["M2"] else None
        if res.get("Ga") is not None:
            res["verdict_Ga"] = ("external signal helps (G_a >= 1)" if res["Ga"] >= 1 else "no gain from external signal (G_a <= 0)" if res["Ga"] <= 0 else "between 0 and 1 point")
            if res["Ga"] <= 0 and (res["cost_ratio_EXT_over_BARE"] or 0) >= 2: res["notes"].append("rule 8: cost without quality")
        res["rules_3_4_5_6_need_DELIB"] = "not tested (DELIB not frozen)"
        out["per_model"][mk] = res
    pm = out["per_model"]
    if all(k in pm and pm[k].get("Ga") is not None for k in ("claude-opus-5-5", "claude-haiku-5-5")):
        gh, go = pm["claude-haiku-5-5"]["Ga"], pm["claude-opus-5-5"]["Ga"]
        out["rule7_inverse_scaling_Ga_half"] = ("supported (G_a(Haiku) >= G_a(Opus) + 1)" if gh >= go + 1 else
            "Opus gain exceeds Haiku by >= 1 on G_a (refutation also needs G_b; not tested)" if go >= gh + 1 else "inconclusive")
    out["judge_false_passes"] = [{"run": r["run"], "kind": r["judge_false_pass_kind"]} for r in runs if r["judge_false_pass"]]
    json.dump(out, open(os.path.join(P3, "evidence", "results.json"), "w"), indent=1)
    print(json.dumps(out["per_model"], indent=1))


if __name__ == "__main__":
    main()
