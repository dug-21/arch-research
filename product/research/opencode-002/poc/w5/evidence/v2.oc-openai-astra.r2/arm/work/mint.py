import csv
import json
import re
from collections import Counter
from itertools import chain
from pathlib import Path

WORK = Path(__file__).resolve().parent
FIXTURE = WORK.parent / "fixture"


def load_sheet(path):
    meta = {}
    with path.open(encoding="utf-8", newline="") as stream:
        for line in stream:
            if not line.startswith("#"):
                rows = list(csv.DictReader(chain([line], stream)))
                return meta, path.name, rows
            key, value = line[1:].split(":", 1)
            meta[key.strip()] = value.strip()
    raise ValueError(f"No CSV header in {path}")


def reasons(row, mb, seen, loc):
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
    if clause and clause not in loc["clauses"]:
        yield "clause_not_found"
    elif clause and element:
        count = loc["clauses"][clause]
        match = re.fullmatch(r"para ([0-9]+)", element)
        if match and int(match[1]) > 0:
            if int(match[1]) > count:
                yield "element_not_found"
        elif element == "para":
            if count > 1:
                yield "element_ambiguous"
            elif count == 0:
                yield "element_not_found"
        elif element not in loc["elements"]:
            yield "element_not_found"
        elif loc["elements"][element] != clause:
            yield "element_not_in_clause"


def main():
    loc = json.loads((FIXTURE / "locators.json").read_text(encoding="utf-8"))
    paths = list((FIXTURE / "sheets").glob("*.csv"))
    paths.append(FIXTURE / "invalid/de-mallory.csv")
    sheets = sorted(map(load_sheet, paths),
                    key=lambda s: (s[0]["mb"], s[0]["date"], s[0]["reviewer"]))
    ordinals = Counter()
    accepted, rejects = [], {}
    for meta, name, rows in sheets:
        mb = meta["mb"]
        ordinals[mb] += 1
        seen = set()
        for n, row in enumerate(rows, 1):
            codes = list(reasons(row, mb, seen, loc))
            seen.add(row["id"])
            if codes:
                rejects[f"{name}:row{n}"] = codes
            else:
                accepted.append(f"{mb}-{ordinals[mb]:02d}-{n:03d}")

    out = WORK / "out"
    out.mkdir(exist_ok=True)
    for name, data in (("register-ids", {"sheet": sorted(accepted)}), ("rejects", rejects)):
        (out / f"{name}.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
