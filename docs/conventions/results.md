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

## Novelty gate

**One bibliography, one search log.** Sources are entered once in
`reports/literature/references.bib` (BibTeX) and cited by key; every search is logged in
`reports/literature/search-log.md` before a new one is run, so no search is repeated blindly.

**Search first, then label.** Before work on a new statement goes further than a quick check,
and before any record is labelled `new` or `extension`, search for the mathematical object
itself, not only for its use in the cuboid problem: the curve or family in its standard forms
(for example y² = x(x + a⁴)(x + b⁴) as well as the form used here), its torsion, rank or
parametrization, in the classical literature (Kubert, Ono, Silverman–Tate, LMFDB, Cremona
tables) as well as recent preprints and repositories. Until that search is done, a new record
is labelled `known` with the scope note "novelty not yet reviewed".

No result labelled `extension` or `new` may be published anywhere (this repository, the
website, a release, a paper, formal-conjectures or any other venue) until a novelty literature
review has cleared it:

1. Search the literature for the statement and close variants: arXiv, journals, MathSciNet or
   zbMATH where reachable, GitHub, and the specific earlier projects named in `docs/program.md`.
2. Write the review in `reports/literature/` (date, searches made, sources found, verdict).
3. Record it in the result's `novelty_review` field (path, date, verdict), and lower the
   `novelty` label if the review finds earlier work.
4. `python3 tools/check_novelty_gate.py` must pass. The automatic checks run it on every push.

A review is a search, not proof of priority: public text says "not found in the literature
searched", never "first".

## Tools

- `python3 tools/check_ledger.py`: schema, unique IDs, files present, checksums match.
- `python3 tools/update_checksums.py FILE...`: refresh checksums after a deliberate, re-checked change.
- `python3 tools/build_results_page.py`: regenerates `site/results.md`.
  The automatic checks fail if the page is out of date.
