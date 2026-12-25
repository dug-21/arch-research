#!/usr/bin/env python3
"""P1 analysis: applies the PREREG §P1 rule as amended (A3.3, A4.2) mechanically. Writes results.json + prints."""
import glob, json, os, statistics as st

P1 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNS = os.path.join(P1, "evidence", "runs")
TASKS = ["p1-a", "p1-b", "p1-d"]


def session_usage(path):
    """Authoritative per-session totals from the final result event (A4.2)."""
    out = {"input": 0, "output": 0, "cache_write": 0, "cache_read": 0, "cost_usd": 0.0, "result_events": 0, "cost_basis": set()}
    if not os.path.exists(path): return out
    last = None
    for line in open(path, errors="replace"):
        try: e = json.loads(line)
        except Exception: continue
        if e.get("type") != "result": continue
        out["result_events"] += 1
        last = e  # rework 1: A4.2 uses the session's FINAL result event only (later events are cumulative)
    if last is not None:
        for m, u in (last.get("modelUsage") or {}).items():
            out["input"] += u.get("inputTokens", 0); out["output"] += u.get("outputTokens", 0)
            out["cache_write"] += u.get("cacheCreationInputTokens", 0); out["cache_read"] += u.get("cacheReadInputTokens", 0)
            out["cost_usd"] += u.get("costUSD", 0.0); out["cost_basis"].add(u.get("costBasis"))
    return out


def run_record(d):
    s = json.load(open(os.path.join(d, "summary.json")))
    tot = {"input": 0, "output": 0, "cache_write": 0, "cache_read": 0, "cost_usd": 0.0}
    missing_result = 0; bases = set()
    for f in sorted(glob.glob(os.path.join(d, "a*-agent.jsonl")) + glob.glob(os.path.join(d, "a*-judge.jsonl"))):
        u = session_usage(f)
        if u["result_events"] == 0: missing_result += 1
        bases |= u["cost_basis"]
        for k in tot: tot[k] += u[k]
    audit = json.load(open(os.path.join(d, "audit.json"))) if os.path.exists(os.path.join(d, "audit.json")) else {"problems": ["no audit"]}
    invalid = bool(s["invalid"]) or bool(audit["problems"])
    return {"run": s["run"], "task": s["task"], "arm": s["arm"], "rep": s["rep"], "attempts": s["attempts"],
            "hidden_pass": s["hidden_pass"], "pristine_pass": s["pristine_pass"], "cap_hit": s["cap_hit"], "caps": s["caps"],
            "stop": s["stop"]["reason"], "judge_false_pass": s["judge_false_pass"], "repeat_failures": s["repeat_failures"],
            "invalid": invalid, "invalid_reasons": s["invalid"] + audit["problems"], "sessions_missing_result": missing_result,
            "cost_basis": sorted(b for b in bases if b), "wall_secs": s["wall_secs"], **tot,
            "tokens_total": tot["input"] + tot["output"] + tot["cache_write"] + tot["cache_read"]}


def main():
    recs = [run_record(d) for d in sorted(glob.glob(os.path.join(RUNS, "p1-*"))) if os.path.exists(os.path.join(d, "summary.json"))]
    n = len(recs); inv = [r for r in recs if r["invalid"]]
    valid = [r for r in recs if not r["invalid"]]
    M1 = {a: sum(r["hidden_pass"] for r in valid if r["arm"] == a) for a in "PF"}
    M2 = {a: st.mean([r["cost_usd"] for r in valid if r["arm"] == a]) if any(r["arm"] == a for r in valid) else None for a in "PF"}
    per_task = {}
    for t in TASKS:
        c = {a: [r["cost_usd"] for r in valid if r["task"] == t and r["arm"] == a] for a in "PF"}
        retries = any(r["attempts"] > 1 for r in valid if r["task"] == t)
        mp, mf = (st.mean(c["P"]) if c["P"] else None), (st.mean(c["F"]) if c["F"] else None)
        per_task[t] = {"mean_cost_P": mp, "mean_cost_F": mf, "ratio_F_over_P": (mf / mp) if mp and mf is not None else None,
                       "F_cheaper": (mf < mp) if (mp is not None and mf is not None) else None, "needed_retry": retries,
                       "pass_P": sum(r["hidden_pass"] for r in valid if r["task"] == t and r["arm"] == "P"),
                       "pass_F": sum(r["hidden_pass"] for r in valid if r["task"] == t and r["arm"] == "F"),
                       "n_P": len(c["P"]), "n_F": len(c["F"])}
    ratio = (M2["F"] / M2["P"]) if M2["P"] and M2["F"] is not None else None
    tasks_retry = sum(per_task[t]["needed_retry"] for t in TASKS)
    f_cheaper = sum(bool(per_task[t]["F_cheaper"]) for t in TASKS)
    # A3.3, in order
    reasons = []
    if tasks_retry < 2: reasons.append(f"only {tasks_retry} of 3 tasks needed >1 attempt")
    if n and len(inv) / n > 0.20: reasons.append(f"{len(inv)}/{n} runs invalid (>20%)")
    if ratio is not None and abs(M1["F"] - M1["P"]) <= 1 and 0.67 <= ratio <= 1.5:
        reasons.append(f"|M1 diff| <= 1 and cost ratio {ratio:.3f} in [0.67, 1.5]")
    if reasons: verdict = "INCONCLUSIVE (pre-condition)"
    elif M1["F"] >= M1["P"] and ratio is not None and ratio <= 0.5 and f_cheaper == 3:
        mag = 1 / ratio
        verdict = "SUPPORTS S02 (directional); " + ("consistent with published ~20x magnitude" if mag >= 20 else f"direction supported, magnitude ({mag:.1f}x) refutes ~20x")
    elif M1["F"] < M1["P"] - 1 or (ratio is not None and ratio >= 1.0):
        verdict = "REFUTES S02"
    else:
        verdict = "INCONCLUSIVE"
    out = {"n_runs": n, "n_invalid": len(inv), "M1_out_of": {a: sum(1 for r in valid if r["arm"] == a) for a in "PF"},
           "M1": M1, "M2_mean_cost_usd": M2, "cost_ratio_F_over_P": ratio, "tasks_needing_retry": tasks_retry,
           "tasks_F_cheaper": f_cheaper, "per_task": per_task, "inconclusive_reasons": reasons, "verdict": verdict,
           "runs": recs}
    # rework 1: judge false-pass = judge said pass on some attempt AND the scored outcome failed; kind = hidden | pristine
    jfp = []
    for d in sorted(glob.glob(os.path.join(P1, "evidence", "runs", "*"))):
        s = json.load(open(os.path.join(d, "summary.json")))
        if any(x.get("judge", {}).get("verdict") == "pass" for x in s.get("attempt_log", [])) and not s["hidden_pass"]:
            jfp.append({"run": s["run"], "kind": "pristine" if not s["pristine_pass"] else "hidden"})
    out["judge_false_passes"] = jfp
    json.dump(out, open(os.path.join(P1, "evidence", "results.json"), "w"), indent=1)
    print(json.dumps({k: out[k] for k in out if k != "runs"}, indent=1))


if __name__ == "__main__":
    main()
