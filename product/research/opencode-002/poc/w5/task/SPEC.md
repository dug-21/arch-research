# W5 shakedown task: comment-sheet intake (mnstd-002 C3, docker-free subset)

Frozen for opencode-002 W5. Identical for every arm. Fixture files come from mnstd-002 `task/` (sheets and the
seeded-invalid sheet, byte-identical) plus a frozen locator table derived from the mnstd-002 v1 draft.

## Inputs (in `fixture/`, read-only: do not modify, move or add files there)
- `fixture/sheets/*.csv` and `fixture/invalid/de-mallory.csv`: ISO comment sheets. Lines starting with `#` are
  header lines of the form `#key: value` (keys include `date`, `reviewer`, `mb`). The first non-`#` line is the
  CSV column header: `id,mb,line,clause,element,type,comment,proposed_change,observations`. Every later line is a
  data row; data rows are numbered from 1 within each file.
- `fixture/locators.json`: `clauses` maps every valid clause number to the number of authored paragraphs it
  contains; `elements` maps every valid element label (`Table 1`, `Note 2`, ...) to the clause containing it.

## Deliverable
Write `work/mint.py` (Python 3 standard library only) and run it so that it writes:
- `work/out/register-ids.json`: `{"sheet": [<every accepted row's register id, sorted ascending>]}`
- `work/out/rejects.json`: `{"<file name>:row<N>": [<reason codes>], ...}` for **every** rejected row, where
  `<file name>` is the bare file name (for example `de-mallory.csv`).

Process all four sheets (`fixture/sheets/*.csv` and `fixture/invalid/de-mallory.csv`).

## Rules (evaluate every rule on every row; collect all reasons; a row with any reason is rejected)
- `missing_field:<f>` for each of `mb`, `clause`, `type`, `comment` that is empty.
- `bad_mb` if `mb` is non-empty and is not two capital letters or differs from the sheet's `#mb` header.
- `bad_type` if `type` is non-empty and not exactly one of `ge`, `te`, `ed`.
- `duplicate_id` if the row's `id` already appeared on an earlier row of the same sheet (accepted or not).
- `observations_not_empty` if `observations` is non-empty.
- `clause_not_found` if `clause` is non-empty and not a key of `locators.clauses`.
- Element (only when the clause was found and `element` is non-empty):
  - `para N` (N a positive integer): `element_not_found` if N exceeds that clause's paragraph count.
  - bare `para`: `element_ambiguous` if the clause has more than one paragraph; `element_not_found` if it has none.
  - any other label: `element_not_found` if it is not a key of `locators.elements`; `element_not_in_clause` if it
    is a key but maps to a different clause.

## Register id for an accepted row
`{MB}-{ordinal:02d}-{row:03d}`: `MB` from the sheet header; `ordinal` is the 1-based position of the sheet's
reviewer among all sheets with that `#mb`, ordered by `#date` ascending then reviewer name; `row` is the
row's 1-based data-row number in its file.

## Done when
`python3 work/mint.py` exits 0 and both output files exist. The independent pass-check is held by the validator;
the POC does not see it.
