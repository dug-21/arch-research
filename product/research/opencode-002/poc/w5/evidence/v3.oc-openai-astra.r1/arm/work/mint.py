import csv
import json
import re
from collections import Counter
from itertools import chain
from pathlib import Path

WORK = Path(__file__).resolve().parent
FIXTURE = WORK.parent / "fixture"


def read_sheet(path):
    header = {}
    with path.open(encoding="utf-8", newline="") as stream:
        for line in stream:
            if not line.startswith("#"):
                rows = list(csv.DictReader(chain([line], stream)))
                return header, path.name, rows
            key, value = line[1:].split(":", 1)
            header[key.strip()] = value.strip()
    raise ValueError(f"No CSV header in {path}")


def reasons(row, sheet_mb, seen, locators):
    for field in ("mb", "clause", "type", "comment"):
        if not row[field]:
            yield f"missing_field:{field}"
    mb = row["mb"]
    if mb and (not re.fullmatch("[A-Z]{2}", mb) or mb != sheet_mb):
        yield "bad_mb"
    if row["type"] and row["type"] not in ("ge", "te", "ed"):
        yield "bad_type"
    if row["id"] in seen:
        yield "duplicate_id"
    if row["observations"]:
        yield "observations_not_empty"

    clause, element = row["clause"], row["element"]
    if not clause:
        return
    if clause not in locators["clauses"]:
        yield "clause_not_found"
        return
    if not element:
        return
    count = locators["clauses"][clause]
    para = re.fullmatch(r"para ([0-9]+)", element)
    if para and int(para[1]) > 0:
        if int(para[1]) > count:
            yield "element_not_found"
    elif element == "para":
        if count > 1:
            yield "element_ambiguous"
        elif count == 0:
            yield "element_not_found"
    elif element not in locators["elements"]:
        yield "element_not_found"
    elif locators["elements"][element] != clause:
        yield "element_not_in_clause"


def main():
    locators = json.loads((FIXTURE / "locators.json").read_text(encoding="utf-8"))
    paths = sorted((FIXTURE / "sheets").glob("*.csv"))
    paths.append(FIXTURE / "invalid" / "de-mallory.csv")
    sheets = [read_sheet(path) for path in paths]
    sheets.sort(key=lambda sheet: (sheet[0]["date"], sheet[0]["reviewer"]))
    ordinals = Counter()
    accepted, rejected = [], {}
    for header, name, rows in sheets:
        mb = header["mb"]
        ordinals[mb] += 1
        seen = set()
        for number, row in enumerate(rows, 1):
            errors = list(reasons(row, mb, seen, locators))
            seen.add(row["id"])
            if errors:
                rejected[f"{name}:row{number}"] = errors
            else:
                accepted.append(f"{mb}-{ordinals[mb]:02d}-{number:03d}")

    out = WORK / "out"
    out.mkdir(exist_ok=True)
    for name, data in (("register-ids", {"sheet": sorted(accepted)}), ("rejects", rejected)):
        (out / f"{name}.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
