#!/usr/bin/env python3
"""Comment-sheet intake: mint register ids for accepted rows, list reasons for rejected ones."""
import csv
import json
import re
import sys
from pathlib import Path

WORK = Path(__file__).resolve().parent
FIXTURE = WORK.parent / "fixture"
OUT = WORK / "out"


def read_sheet(path):
    lines = path.read_text(encoding="utf-8-sig").splitlines(keepends=True)
    meta = {}
    start = 0
    while start < len(lines) and lines[start].startswith("#"):
        key, sep, value = lines[start][1:].partition(":")
        if sep:
            meta[key.strip()] = value.strip()
        start += 1
    reader = csv.reader(lines[start:])
    columns = next(reader)
    rows = [{c: (cells[i] if i < len(cells) else "") for i, c in enumerate(columns)}
            for cells in reader]
    return meta, rows


def element_reason(clause, element, locators):
    paragraphs = locators["clauses"][clause]
    numbered = re.fullmatch(r"para ([0-9]+)", element)
    if numbered and int(numbered.group(1)) > 0:
        return "element_not_found" if int(numbered.group(1)) > paragraphs else None
    if element == "para":
        if paragraphs > 1:
            return "element_ambiguous"
        return "element_not_found" if paragraphs == 0 else None
    if element not in locators["elements"]:
        return "element_not_found"
    return "element_not_in_clause" if locators["elements"][element] != clause else None


def check_row(row, sheet_mb, seen_ids, locators):
    reasons = [f"missing_field:{f}" for f in ("mb", "clause", "type", "comment") if not row[f]]
    if row["mb"] and (not re.fullmatch(r"[A-Z]{2}", row["mb"]) or row["mb"] != sheet_mb):
        reasons.append("bad_mb")
    if row["type"] and row["type"] not in ("ge", "te", "ed"):
        reasons.append("bad_type")
    if row["id"] in seen_ids:
        reasons.append("duplicate_id")
    if row["observations"]:
        reasons.append("observations_not_empty")
    clause = row["clause"]
    if clause and clause not in locators["clauses"]:
        reasons.append("clause_not_found")
    elif clause and row["element"]:
        reason = element_reason(clause, row["element"], locators)
        if reason:
            reasons.append(reason)
    return reasons


def main():
    locators = json.loads((FIXTURE / "locators.json").read_text(encoding="utf-8"))
    paths = sorted((FIXTURE / "sheets").glob("*.csv")) + [FIXTURE / "invalid" / "de-mallory.csv"]
    sheets = [(path, *read_sheet(path)) for path in paths]

    ordinals = {}
    counts = {}
    for path, meta, _ in sorted(sheets, key=lambda s: (s[1]["date"], s[1]["reviewer"])):
        counts[meta["mb"]] = counts.get(meta["mb"], 0) + 1
        ordinals[path] = counts[meta["mb"]]

    accepted, rejects = [], {}
    for path, meta, rows in sheets:
        seen_ids = set()
        for number, row in enumerate(rows, start=1):
            reasons = check_row(row, meta["mb"], seen_ids, locators)
            seen_ids.add(row["id"])
            if reasons:
                rejects[f"{path.name}:row{number}"] = reasons
            else:
                accepted.append(f"{meta['mb']}-{ordinals[path]:02d}-{number:03d}")

    OUT.mkdir(exist_ok=True)
    for name, data in (("register-ids.json", {"sheet": sorted(accepted)}), ("rejects.json", rejects)):
        (OUT / name).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
