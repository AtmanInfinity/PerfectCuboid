# Results ledger

`results/ledger.json` holds one record per claim. Every record must validate against
[`schemas/result.schema.json`](../../schemas/result.schema.json) (JSON Schema 2020-12).

## Rules

- **IDs** are `R-` plus three digits, assigned in order and never reused. A withdrawn result
  keeps its ID and gets the status `GAP-FOUND` with an explanation.
- **Status** uses exactly one tag from [../program.md](../program.md#status-tags). A result never
  has a stronger tag than the results it depends on.
- **Novelty** is `known`, `reproduction`, `extension` or `new`. Anything other than `known`
  or `reproduction` needs a `scope_note` naming the literature searched, and credits prior
  work that overlaps.
- **Evidence** lists every file the result rests on, with its SHA-256 checksum.
- **produced_by** names the agents that produced the result; **checked_by** records each
  independent check: who, which method, and the outcome.
- `submitted_in` lists outside venues where the result is under review;
  `published_in` lists those where it has been accepted.

## Tools

- `python3 tools/check_ledger.py`: schema, unique IDs, files present, checksums match.
- `python3 tools/build_results_page.py`: regenerates `site/results.md`.
  The automatic checks fail if the page is out of date.
