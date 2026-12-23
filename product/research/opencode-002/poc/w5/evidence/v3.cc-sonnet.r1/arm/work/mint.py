#!/usr/bin/env python3
"""Comment-sheet intake: validate ISO comment sheets and mint register ids (see SPEC.md)."""
import csv
import json
import re
from pathlib import Path

WORK = Path(__file__).resolve().parent
FIXTURE = WORK.parent / "fixture"
OUT = WORK / "out"


def load_sheet(path):
    """Return (header dict, list of data row dicts)."""
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    header = {}
    start = 0
    while lines[start].startswith("#"):
        key, _, value = lines[start][1:].partition(":")
        header[key.strip()] = value.strip()
        start += 1
    return header, list(csv.DictReader(lines[start:], restval=""))


def element_reason(clause, element, locators):
    """Reason code for a non-empty element within a found clause, or None."""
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
    mb, clause = row["mb"], row["clause"]
    if mb and (not re.fullmatch(r"[A-Z]{2}", mb) or mb != sheet_mb):
        reasons.append("bad_mb")
    if row["type"] and row["type"] not in ("ge", "te", "ed"):
        reasons.append("bad_type")
    if row["id"] in seen_ids:
        reasons.append("duplicate_id")
    if row["observations"]:
        reasons.append("observations_not_empty")
    if clause:
        if clause not in locators["clauses"]:
            reasons.append("clause_not_found")
        elif row["element"]:
            reason = element_reason(clause, row["element"], locators)
            if reason:
                reasons.append(reason)
    return reasons


def main():
    locators = json.loads((FIXTURE / "locators.json").read_text(encoding="utf-8"))
    paths = sorted((FIXTURE / "sheets").glob("*.csv")) + [FIXTURE / "invalid" / "de-mallory.csv"]
    sheets = {path.name: load_sheet(path) for path in paths}

    accepted, rejects = [], {}
    for name, (header, rows) in sheets.items():
        mb = header["mb"]
        order = sorted((h["date"], h["reviewer"]) for h, _ in sheets.values() if h["mb"] == mb)
        ordinal = order.index((header["date"], header["reviewer"])) + 1
        seen_ids = set()
        for number, row in enumerate(rows, start=1):
            reasons = check_row(row, mb, seen_ids, locators)
            seen_ids.add(row["id"])
            if reasons:
                rejects[f"{name}:row{number}"] = reasons
            else:
                accepted.append(f"{mb}-{ordinal:02d}-{number:03d}")

    OUT.mkdir(exist_ok=True)
    for filename, data in (("register-ids.json", {"sheet": sorted(accepted)}), ("rejects.json", rejects)):
        (OUT / filename).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
