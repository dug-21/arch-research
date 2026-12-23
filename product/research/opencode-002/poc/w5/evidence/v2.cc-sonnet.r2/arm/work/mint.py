#!/usr/bin/env python3
"""Comment-sheet intake: mint register ids and list rejected rows (see SPEC.md)."""
import csv
import json
import re
from pathlib import Path

WORK = Path(__file__).resolve().parent
FIXTURE = WORK.parent / "fixture"


def read_sheet(path):
    lines = path.read_text(encoding="utf-8-sig").splitlines(keepends=True)
    meta, start = {}, 0
    while start < len(lines) and lines[start].startswith("#"):
        key, _, value = lines[start][1:].partition(":")
        meta[key.strip()] = value.strip()
        start += 1
    reader = csv.reader(lines[start:])
    columns = next(reader)
    rows = [dict(zip(columns, r + [""] * (len(columns) - len(r)))) for r in reader]
    return {"name": path.name, "meta": meta, "rows": rows}


def check_element(clause, element, locators):
    paragraphs = locators["clauses"][clause]
    numbered = re.fullmatch(r"para ([0-9]+)", element)
    if numbered and int(numbered[1]) > 0:
        return "element_not_found" if int(numbered[1]) > paragraphs else None
    if element == "para":
        if paragraphs > 1:
            return "element_ambiguous"
        return "element_not_found" if paragraphs == 0 else None
    if element not in locators["elements"]:
        return "element_not_found"
    if locators["elements"][element] != clause:
        return "element_not_in_clause"
    return None


def check_row(row, sheet_mb, seen_ids, locators):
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
        reason = check_element(clause, row["element"], locators)
        if reason:
            reasons.append(reason)
    return reasons


def main():
    locators = json.loads((FIXTURE / "locators.json").read_text(encoding="utf-8"))
    paths = sorted((FIXTURE / "sheets").glob("*.csv")) + [FIXTURE / "invalid" / "de-mallory.csv"]
    sheets = [read_sheet(p) for p in paths]

    ordinals, counts = {}, {}
    for s in sorted(sheets, key=lambda s: (s["meta"]["date"], s["meta"]["reviewer"])):
        mb = s["meta"]["mb"]
        counts[mb] = counts.get(mb, 0) + 1
        ordinals[s["name"]] = counts[mb]

    accepted, rejects = [], {}
    for s in sheets:
        mb, seen_ids = s["meta"]["mb"], set()
        for number, row in enumerate(s["rows"], 1):
            reasons = check_row(row, mb, seen_ids, locators)
            seen_ids.add(row["id"])
            if reasons:
                rejects[f"{s['name']}:row{number}"] = reasons
            else:
                accepted.append(f"{mb}-{ordinals[s['name']]:02d}-{number:03d}")

    out = WORK / "out"
    out.mkdir(exist_ok=True)
    for name, data in (("register-ids.json", {"sheet": sorted(accepted)}), ("rejects.json", rejects)):
        (out / name).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
