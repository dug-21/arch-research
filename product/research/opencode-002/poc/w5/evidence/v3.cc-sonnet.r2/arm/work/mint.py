#!/usr/bin/env python3
"""Comment-sheet intake: validate every row, mint register ids, record rejects."""
import csv
import json
import re
from pathlib import Path

WORK = Path(__file__).resolve().parent
FIXTURE = WORK.parent / "fixture"
OUT = WORK / "out"


def read_sheet(path):
    lines = path.read_text(encoding="utf-8-sig").splitlines(keepends=True)
    header = {}
    start = 0
    while start < len(lines) and lines[start].startswith("#"):
        key, sep, value = lines[start][1:].partition(":")
        if sep:
            header[key.strip()] = value.strip()
        start += 1
    records = csv.reader(lines[start:])
    columns = next(records)
    rows = [{c: (r[i] if i < len(r) else "") for i, c in enumerate(columns)}
            for r in records]
    return {"name": path.name, "header": header, "rows": rows}


def element_reasons(clause, element, locators):
    paragraphs = locators["clauses"][clause]
    numbered = re.fullmatch(r"para ([0-9]+)", element)
    if numbered and int(numbered.group(1)) > 0:
        return ["element_not_found"] if int(numbered.group(1)) > paragraphs else []
    if element == "para":
        if paragraphs > 1:
            return ["element_ambiguous"]
        return ["element_not_found"] if paragraphs == 0 else []
    if element not in locators["elements"]:
        return ["element_not_found"]
    if locators["elements"][element] != clause:
        return ["element_not_in_clause"]
    return []


def row_reasons(row, sheet_mb, seen_ids, locators):
    reasons = [f"missing_field:{f}" for f in ("mb", "clause", "type", "comment") if not row[f]]
    mb, clause = row["mb"], row["clause"]
    if mb and (not re.fullmatch(r"[A-Z]{2}", mb) or mb != sheet_mb):
        reasons.append("bad_mb")
    if row["type"] and row["type"] not in ("ge", "te", "ed"):
        reasons.append("bad_type")
    if row["id"] in seen_ids:
        reasons.append("duplicate_id")
    if row["observations"]:
        reasons.append("observations_not_empty")
    if clause and clause not in locators["clauses"]:
        reasons.append("clause_not_found")
    elif clause and row["element"]:
        reasons += element_reasons(clause, row["element"], locators)
    return reasons


def main():
    locators = json.loads((FIXTURE / "locators.json").read_text(encoding="utf-8"))
    paths = sorted((FIXTURE / "sheets").glob("*.csv")) + [FIXTURE / "invalid" / "de-mallory.csv"]
    sheets = [read_sheet(p) for p in paths]

    ordinals = {}
    per_mb = {}
    for s in sorted(sheets, key=lambda s: (s["header"]["date"], s["header"]["reviewer"])):
        mb = s["header"]["mb"]
        per_mb[mb] = per_mb.get(mb, 0) + 1
        ordinals[s["name"]] = per_mb[mb]

    accepted, rejects = [], {}
    for s in sheets:
        mb = s["header"]["mb"]
        seen_ids = set()
        for number, row in enumerate(s["rows"], start=1):
            reasons = row_reasons(row, mb, seen_ids, locators)
            seen_ids.add(row["id"])
            if reasons:
                rejects[f"{s['name']}:row{number}"] = reasons
            else:
                accepted.append(f"{mb}-{ordinals[s['name']]:02d}-{number:03d}")

    OUT.mkdir(exist_ok=True)
    for filename, data in (("register-ids.json", {"sheet": sorted(accepted)}),
                           ("rejects.json", rejects)):
        (OUT / filename).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
