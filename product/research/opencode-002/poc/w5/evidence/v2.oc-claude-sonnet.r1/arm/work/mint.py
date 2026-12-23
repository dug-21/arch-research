#!/usr/bin/env python3
"""Comment-sheet intake: mint register ids for accepted rows, list reasons for rejected ones."""
import csv
import json
import re
from pathlib import Path

WORK = Path(__file__).resolve().parent
FIXTURE = WORK.parent / "fixture"
OUT = WORK / "out"


def read_sheet(path):
    header, body = {}, []
    for line in path.read_text(encoding="utf-8-sig").splitlines(keepends=True):
        if line.startswith("#"):
            key, _, value = line[1:].partition(":")
            header[key.strip()] = value.strip()
        else:
            body.append(line)
    return {"name": path.name, "header": header, "rows": list(csv.DictReader(body))}


def check(row, mb, seen, locators):
    reasons = [f"missing_field:{f}" for f in ("mb", "clause", "type", "comment") if not row[f]]
    if row["mb"] and (not re.fullmatch(r"[A-Z]{2}", row["mb"]) or row["mb"] != mb):
        reasons.append("bad_mb")
    if row["type"] and row["type"] not in ("ge", "te", "ed"):
        reasons.append("bad_type")
    if row["id"] in seen:
        reasons.append("duplicate_id")
    if row["observations"]:
        reasons.append("observations_not_empty")

    clause, element = row["clause"], row["element"]
    clauses, elements = locators["clauses"], locators["elements"]
    if clause and clause not in clauses:
        reasons.append("clause_not_found")
    elif clause and element:
        para = re.fullmatch(r"para ([1-9][0-9]*)", element)
        if para:
            if int(para.group(1)) > clauses[clause]:
                reasons.append("element_not_found")
        elif element == "para":
            if clauses[clause] > 1:
                reasons.append("element_ambiguous")
            elif clauses[clause] == 0:
                reasons.append("element_not_found")
        elif element not in elements:
            reasons.append("element_not_found")
        elif elements[element] != clause:
            reasons.append("element_not_in_clause")
    return reasons


def main():
    locators = json.loads((FIXTURE / "locators.json").read_text(encoding="utf-8"))
    paths = sorted((FIXTURE / "sheets").glob("*.csv")) + [FIXTURE / "invalid" / "de-mallory.csv"]
    sheets = [read_sheet(p) for p in paths]

    by_mb = {}
    for s in sorted(sheets, key=lambda s: (s["header"]["date"], s["header"]["reviewer"])):
        group = by_mb.setdefault(s["header"]["mb"], [])
        group.append(s["name"])

    accepted, rejects = [], {}
    for s in sheets:
        mb = s["header"]["mb"]
        ordinal = by_mb[mb].index(s["name"]) + 1
        seen = set()
        for n, row in enumerate(s["rows"], start=1):
            reasons = check(row, mb, seen, locators)
            seen.add(row["id"])
            if reasons:
                rejects[f"{s['name']}:row{n}"] = reasons
            else:
                accepted.append(f"{mb}-{ordinal:02d}-{n:03d}")

    OUT.mkdir(exist_ok=True)
    for name, data in (("register-ids.json", {"sheet": sorted(accepted)}), ("rejects.json", rejects)):
        (OUT / name).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
