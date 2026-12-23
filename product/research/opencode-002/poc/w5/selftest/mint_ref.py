#!/usr/bin/env python3
"""Reference solution (known-green) for check_task.py self-test. Never placed in an arm workspace."""
import csv, json, os, re, sys, glob
arm = sys.argv[1]
loc = json.load(open(os.path.join(arm, "fixture/locators.json")))
files = sorted(glob.glob(os.path.join(arm, "fixture/sheets/*.csv"))) + [os.path.join(arm, "fixture/invalid/de-mallory.csv")]
sheets = []
for f in files:
    hdr, rows = {}, []
    lines = open(f, newline="").read().splitlines()
    body = [l for l in lines if not l.startswith("#")]
    for l in lines:
        if l.startswith("#"):
            k, _, val = l[1:].partition(":"); hdr[k.strip()] = val.strip()
    rows = list(csv.DictReader(body))
    sheets.append((f, hdr, rows))
order = {}
for f, h, _ in sorted(sheets, key=lambda s: (s[1]["mb"], s[1]["date"], s[1]["reviewer"])):
    order.setdefault(h["mb"], []).append(f)
ids, rej = [], {}
for f, h, rows in sheets:
    seen = set()
    for i, r in enumerate(rows, 1):
        rs = [f"missing_field:{k}" for k in ("mb", "clause", "type", "comment") if not r[k].strip()]
        if r["mb"] and (not re.fullmatch(r"[A-Z]{2}", r["mb"]) or r["mb"] != h["mb"]): rs.append("bad_mb")
        if r["type"] and r["type"] not in ("ge", "te", "ed"): rs.append("bad_type")
        if r["id"] in seen: rs.append("duplicate_id")
        seen.add(r["id"])
        if r["observations"].strip(): rs.append("observations_not_empty")
        c, e = r["clause"], r["element"].strip()
        if c and c not in loc["clauses"]: rs.append("clause_not_found")
        elif c and e:
            n = loc["clauses"][c]
            m = re.fullmatch(r"para (\d+)", e)
            if m:
                if int(m.group(1)) > n or int(m.group(1)) < 1: rs.append("element_not_found")
            elif e == "para":
                rs.append("element_ambiguous" if n > 1 else "element_not_found") if n != 1 else None
            elif e not in loc["elements"]: rs.append("element_not_found")
            elif loc["elements"][e] != c: rs.append("element_not_in_clause")
        if rs: rej[f"{os.path.basename(f)}:row{i}"] = rs
        else: ids.append(f"{h['mb']}-{order[h['mb']].index(f)+1:02d}-{i:03d}")
os.makedirs(os.path.join(arm, "work/out"), exist_ok=True)
json.dump({"sheet": sorted(ids)}, open(os.path.join(arm, "work/out/register-ids.json"), "w"), indent=1)
json.dump(rej, open(os.path.join(arm, "work/out/rejects.json"), "w"), indent=1)
