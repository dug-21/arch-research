#!/usr/bin/env python3
"""Comment-sheet intake (W5 shakedown, mnstd-002 C3 subset)."""
import csv
import io
import json
import re
from pathlib import Path

WORK = Path(__file__).resolve().parent
FIXTURE = WORK.parent / "fixture"
OUT = WORK / "out"


def read_sheet(path):
    lines = path.read_text(encoding="utf-8-sig").splitlines(keepends=True)
    header, i = {}, 0
    while i < len(lines) and lines[i].startswith("#"):
        key, _, value = lines[i][1:].partition(":")
        header[key.strip()] = value.strip()
        i += 1
    records = csv.reader(io.StringIO("".join(lines[i:])))
    columns = next(records)
    rows = [{c: (r[n] if n < len(r) else "") for n, c in enumerate(columns)} for r in records]
    return header, rows


def check(row, mb, seen, clauses, elements):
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
    sheets = [(p, *read_sheet(p)) for p in paths]

    ordinals = {}
    for mb in {h["mb"] for _, h, _ in sheets}:
        group = sorted((h["date"], h["reviewer"]) for _, h, _ in sheets if h["mb"] == mb)
        for n, (_, reviewer) in enumerate(group, 1):
            ordinals[mb, reviewer] = n

    accepted, rejected = [], {}
    for path, header, rows in sheets:
        mb, seen = header["mb"], set()
        for number, row in enumerate(rows, 1):
            reasons = check(row, mb, seen, locators["clauses"], locators["elements"])
            seen.add(row["id"])
            if reasons:
                rejected[f"{path.name}:row{number}"] = reasons
            else:
                accepted.append(f"{mb}-{ordinals[mb, header['reviewer']]:02d}-{number:03d}")

    OUT.mkdir(exist_ok=True)
    for name, data in (("register-ids.json", {"sheet": sorted(accepted)}), ("rejects.json", rejected)):
        (OUT / name).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(f"accepted={len(accepted)} rejected={len(rejected)}")


if __name__ == "__main__":
    main()
