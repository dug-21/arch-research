import csv
import json
import re
from collections import Counter
from itertools import chain
from pathlib import Path

WORK = Path(__file__).resolve().parent
FIXTURE = WORK.parent / "fixture"


def sheet(path):
    headers = {}
    with path.open(encoding="utf-8", newline="") as stream:
        for line in stream:
            if not line.startswith("#"):
                break
            key, value = line[1:].split(":", 1)
            headers[key] = value.strip()
        rows = list(csv.DictReader(chain([line], stream)))
    return headers["mb"], headers["date"], headers["reviewer"], path.name, rows


def reasons(row, mb, seen, clauses, elements):
    for field in ("mb", "clause", "type", "comment"):
        if not row[field]:
            yield f"missing_field:{field}"
    if row["mb"] and (row["mb"] != mb or not re.fullmatch("[A-Z]{2}", row["mb"])):
        yield "bad_mb"
    if row["type"] and row["type"] not in ("ge", "te", "ed"):
        yield "bad_type"
    if row["id"] in seen:
        yield "duplicate_id"
    if row["observations"]:
        yield "observations_not_empty"

    clause, element = row["clause"], row["element"]
    if clause and clause not in clauses:
        yield "clause_not_found"
    if clause not in clauses or not element:
        return
    count = clauses[clause]
    paragraph = re.fullmatch(r"para ([1-9][0-9]*)", element)
    if paragraph:
        if int(paragraph[1]) > count:
            yield "element_not_found"
    elif element == "para":
        if count > 1:
            yield "element_ambiguous"
        elif count == 0:
            yield "element_not_found"
    elif element not in elements:
        yield "element_not_found"
    elif elements[element] != clause:
        yield "element_not_in_clause"


def main():
    loc = json.loads((FIXTURE / "locators.json").read_text(encoding="utf-8"))
    paths = list((FIXTURE / "sheets").glob("*.csv"))
    paths.append(FIXTURE / "invalid/de-mallory.csv")
    ordinals = Counter()
    accepted, rejected = [], {}
    for mb, date, reviewer, name, rows in sorted(map(sheet, paths)):
        ordinals[mb] += 1
        seen = set()
        for number, row in enumerate(rows, 1):
            errors = list(reasons(row, mb, seen, loc["clauses"], loc["elements"]))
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
