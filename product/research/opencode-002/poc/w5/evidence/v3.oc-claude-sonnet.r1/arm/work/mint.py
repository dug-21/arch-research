#!/usr/bin/env python3
"""Comment-sheet intake (SPEC.md): mint register ids, record coded rejects."""
import csv
import json
import re
from pathlib import Path

WORK = Path(__file__).resolve().parent
FIXTURE = WORK.parent / "fixture"
OUT = WORK / "out"


def read_sheet(path):
    header, body = {}, []
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if line.startswith("#"):
            key, _, value = line[1:].partition(":")
            header[key.strip()] = value.strip()
        else:
            body.append(line)
    return path.name, header, list(csv.DictReader(body))


def check(row, sheet_mb, seen, clauses, elements):
    field = lambda name: row.get(name) or ""
    mb, clause, element, kind = map(field, ("mb", "clause", "element", "type"))
    reasons = [f"missing_field:{f}" for f in ("mb", "clause", "type", "comment") if not field(f)]
    if mb and (not re.fullmatch(r"[A-Z]{2}", mb) or mb != sheet_mb):
        reasons.append("bad_mb")
    if kind and kind not in ("ge", "te", "ed"):
        reasons.append("bad_type")
    if field("id") in seen:
        reasons.append("duplicate_id")
    if field("observations"):
        reasons.append("observations_not_empty")
    if clause and clause not in clauses:
        reasons.append("clause_not_found")
    elif clause and element:
        para = re.fullmatch(r"para ([0-9]+)", element)
        if para and int(para[1]) > 0:
            if int(para[1]) > clauses[clause]:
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

    accepted, rejects = [], {}
    for name, header, rows in sheets:
        peers = sorted((h["date"], h["reviewer"]) for _, h, _ in sheets if h["mb"] == header["mb"])
        ordinal = peers.index((header["date"], header["reviewer"])) + 1
        seen = set()
        for number, row in enumerate(rows, 1):
            reasons = check(row, header["mb"], seen, locators["clauses"], locators["elements"])
            seen.add(row.get("id") or "")
            if reasons:
                rejects[f"{name}:row{number}"] = reasons
            else:
                accepted.append(f"{header['mb']}-{ordinal:02d}-{number:03d}")

    OUT.mkdir(exist_ok=True)
    for filename, data in (("register-ids.json", {"sheet": sorted(accepted)}), ("rejects.json", rejects)):
        (OUT / filename).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
