#!/usr/bin/env python3
"""Comment-sheet intake: validate rows and mint register ids (stdlib only)."""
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
    header = {}
    start = 0
    while start < len(lines) and lines[start].startswith("#"):
        key, _, value = lines[start][1:].partition(":")
        header[key.strip()] = value.strip()
        start += 1
    rows = list(csv.DictReader(io.StringIO("".join(lines[start:]), newline=""), restval=""))
    return header, rows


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
    if row["mb"] and (not re.fullmatch(r"[A-Z]{2}", row["mb"]) or row["mb"] != sheet_mb):
        reasons.append("bad_mb")
    if row["type"] and row["type"] not in ("ge", "te", "ed"):
        reasons.append("bad_type")
    if row["id"] in seen_ids:
        reasons.append("duplicate_id")
    if row["observations"]:
        reasons.append("observations_not_empty")
    if row["clause"]:
        if row["clause"] not in locators["clauses"]:
            reasons.append("clause_not_found")
        elif row["element"]:
            reasons += element_reasons(row["clause"], row["element"], locators)
    return reasons


def main():
    locators = json.loads((FIXTURE / "locators.json").read_text(encoding="utf-8"))
    paths = sorted((FIXTURE / "sheets").glob("*.csv")) + [FIXTURE / "invalid" / "de-mallory.csv"]
    sheets = [(path, *read_sheet(path)) for path in paths]

    ordinals, counts = {}, {}
    for path, header, _ in sorted(sheets, key=lambda s: (s[1]["mb"], s[1]["date"], s[1]["reviewer"])):
        counts[header["mb"]] = counts.get(header["mb"], 0) + 1
        ordinals[path] = counts[header["mb"]]

    accepted, rejects = [], {}
    for path, header, rows in sheets:
        seen_ids = set()
        for number, row in enumerate(rows, 1):
            reasons = row_reasons(row, header["mb"], seen_ids, locators)
            seen_ids.add(row["id"])
            if reasons:
                rejects[f"{path.name}:row{number}"] = reasons
            else:
                accepted.append(f"{header['mb']}-{ordinals[path]:02d}-{number:03d}")

    OUT.mkdir(exist_ok=True)
    for name, data in (("register-ids.json", {"sheet": sorted(accepted)}), ("rejects.json", rejects)):
        (OUT / name).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(f"accepted={len(accepted)} rejected={len(rejects)}")


if __name__ == "__main__":
    main()
