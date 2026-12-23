#!/usr/bin/env python3
"""Comment-sheet intake: validate rows and mint register ids (see SPEC.md)."""
import csv
import io
import json
import re
from pathlib import Path

WORK = Path(__file__).resolve().parent
FIXTURE = WORK.parent / "fixture"
OUT = WORK / "out"


def read_sheet(path):
    """Return (header dict, list of row dicts) for one comment sheet."""
    with open(path, encoding="utf-8-sig", newline="") as f:
        lines = f.readlines()
    header = {}
    start = 0
    while start < len(lines) and lines[start].startswith("#"):
        key, _, value = lines[start][1:].partition(":")
        header[key.strip()] = value.strip()
        start += 1
    records = csv.reader(io.StringIO("".join(lines[start:]), newline=""))
    columns = next(records)
    rows = []
    for record in records:
        record += [""] * (len(columns) - len(record))
        rows.append(dict(zip(columns, record)))
    return header, rows


def check_element(clause, element, locators):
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
    if locators["elements"][element] != clause:
        return "element_not_in_clause"
    return None


def check_row(row, sheet_mb, seen_ids, locators):
    reasons = [f"missing_field:{f}" for f in ("mb", "clause", "type", "comment") if not row[f]]
    mb, clause, kind, element = row["mb"], row["clause"], row["type"], row["element"]
    if mb and (not re.fullmatch(r"[A-Z]{2}", mb) or mb != sheet_mb):
        reasons.append("bad_mb")
    if kind and kind not in ("ge", "te", "ed"):
        reasons.append("bad_type")
    if row["id"] in seen_ids:
        reasons.append("duplicate_id")
    if row["observations"]:
        reasons.append("observations_not_empty")
    if clause and clause not in locators["clauses"]:
        reasons.append("clause_not_found")
    elif clause and element:
        reason = check_element(clause, element, locators)
        if reason:
            reasons.append(reason)
    return reasons


def main():
    locators = json.loads((FIXTURE / "locators.json").read_text(encoding="utf-8"))
    paths = sorted((FIXTURE / "sheets").glob("*.csv")) + [FIXTURE / "invalid" / "de-mallory.csv"]
    sheets = [(path.name, *read_sheet(path)) for path in paths]

    ordinals = {}
    per_mb = {}
    for name, header, _ in sorted(sheets, key=lambda s: (s[1]["date"], s[1]["reviewer"])):
        per_mb[header["mb"]] = per_mb.get(header["mb"], 0) + 1
        ordinals[name] = per_mb[header["mb"]]

    accepted, rejects = [], {}
    for name, header, rows in sheets:
        seen_ids = set()
        for number, row in enumerate(rows, start=1):
            reasons = check_row(row, header["mb"], seen_ids, locators)
            seen_ids.add(row["id"])
            if reasons:
                rejects[f"{name}:row{number}"] = reasons
            else:
                accepted.append(f"{header['mb']}-{ordinals[name]:02d}-{number:03d}")

    OUT.mkdir(exist_ok=True)
    for filename, data in (("register-ids.json", {"sheet": sorted(accepted)}), ("rejects.json", rejects)):
        (OUT / filename).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
