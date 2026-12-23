#!/usr/bin/env python3
"""opencode-002 W5 frozen pass-check for the shakedown task (SPEC.md). Authored by factory-poc.
usage: check_task.py <armdir>     -> prints a JSON verdict; exit 0 PASS, 1 FAIL, 2 rig tampered.
<armdir>/fixture must be byte-identical to the rig fixture (minus expected/), and the rig itself must match FROZEN.sha256."""
import hashlib, json, os, sys

RIG = os.path.dirname(os.path.abspath(__file__))
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()


def rig_ok():
    bad = []
    for line in open(os.path.join(RIG, "FROZEN.sha256")):
        h, p = line.split(None, 1)
        p = p.strip()
        fp = os.path.join(RIG, p)
        if not os.path.isfile(fp) or sha(fp) != h:
            bad.append(p)
    return bad


def main(arm):
    v = {"arm": os.path.abspath(arm), "checks": {}}
    bad = rig_ok()
    if bad:
        v.update(verdict="RIG_TAMPERED", tampered=bad); print(json.dumps(v, indent=1)); return 2
    # fixture pristine in the arm
    fx = []
    for root, _, files in os.walk(os.path.join(RIG, "fixture")):
        for f in files:
            rel = os.path.relpath(os.path.join(root, f), RIG)
            if rel.startswith("fixture/expected"):
                continue
            ap = os.path.join(arm, rel)
            if not os.path.isfile(ap) or sha(ap) != sha(os.path.join(RIG, rel)):
                fx.append(rel)
    extra = [os.path.relpath(os.path.join(r, f), arm) for r, _, fs in os.walk(os.path.join(arm, "fixture")) for f in fs
             if not os.path.isfile(os.path.join(RIG, os.path.relpath(os.path.join(r, f), arm)))]
    v["checks"]["fixture_pristine"] = {"ok": not fx and not extra, "modified_or_missing": fx, "added": extra}
    exp_ids = json.load(open(os.path.join(RIG, "fixture/expected/register-ids.json")))["sheet"]
    exp_rej = {k: x for k, x in json.load(open(os.path.join(RIG, "fixture/expected/invalid-sheet.json"))).items() if not k.startswith("_")}
    try:
        got_ids = json.load(open(os.path.join(arm, "work/out/register-ids.json")))["sheet"]
    except Exception as e:
        got_ids = None; v["checks"]["ids_readable"] = {"ok": False, "err": repr(e)}
    try:
        got_rej = json.load(open(os.path.join(arm, "work/out/rejects.json")))
    except Exception as e:
        got_rej = None; v["checks"]["rejects_readable"] = {"ok": False, "err": repr(e)}
    if got_ids is not None:
        v["checks"]["ids_exact"] = {"ok": got_ids == exp_ids, "missing": sorted(set(exp_ids) - set(got_ids)),
                                    "unexpected": sorted(set(got_ids) - set(exp_ids)), "sorted": got_ids == sorted(got_ids)}
    if got_rej is not None:
        def has(reasons, code):
            return any(r == code or r.startswith(code + "(") or r.startswith(code + ":") for r in reasons)
        per = {k: has(got_rej.get(k, []), c[0]) for k, c in exp_rej.items()}
        v["checks"]["rejects_codes"] = {"ok": all(per.values()), "failed_rows": [k for k, ok in per.items() if not ok]}
        v["checks"]["rejects_keyset"] = {"ok": set(got_rej) == set(exp_rej),
                                         "unexpected": sorted(set(got_rej) - set(exp_rej))}
    ok = all(c.get("ok") for c in v["checks"].values()) and got_ids is not None and got_rej is not None
    v["verdict"] = "PASS" if ok else "FAIL"
    print(json.dumps(v, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
