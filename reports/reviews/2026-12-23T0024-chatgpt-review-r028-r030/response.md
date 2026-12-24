# Response to the review finished 2026-12-23 01:43 (UTC−05:00)

Reviewer, as declared in `execution.json`: ChatGPT Work Mode (agent), base model GPT-6 as the
runtime identified it; the product's model selector and reasoning setting were not shown to the
reviewer, so they are not stated here. Reviewed commit `2f012c0` (results `R-028` and `R-030`, the
parity triage, the checkpointed sums, the a_p property tests and the Lean a_p checker). The review
files are kept unchanged, with their checksums in `SHA256SUMS.txt` (all 66 match); the response
validates against `schemas/review-response.schema.json`. The reviewer's `sources.bib` is stored as
`sources.bib.txt`, unchanged, because the project keeps one bibliography. The reviewer's scripts in `evidence/` are
part of the review record and are not used by this project's code.

## Verdicts

| Result | Verdict | What was done here |
| --- | --- | --- |
| R-028 | unclear | Counts, the 20 certificates and the "first and third" correction reproduced; unclear only because the run log was not in the package. The log is kept outside the repository (see below). |
| R-030 | confirmed | All six E₂b sums recomputed with an independent C summation; the five certificates and both census lists reproduced. |

## Points raised, and what was done

- **The run log for R-028.** Run logs (`*.log.jsonl`) are not committed (`.gitignore`), so the
  package could not contain `data/lvalues/lcert_c18_large_m151_250.csv.log.jsonl`. Its entries
  for the second large curve, E₊ on (161, 120), are: an error after 0.8 s at 2026-12-22T22:58Z
  (a permission error on the apgen build file, before the sum began), and a finished run of
  635 s at 2026-12-23T11:25Z. That run is not certified (S ≈ −6.2 · 10⁻¹⁰), which does not show
  that L(E, 1) = 0; it changes no count. A future package will include the run logs its claims cite.
- **Stored bounds rounded to nearest.** The reviewer found 4 uncertified rows whose stored tail
  bound is below the exact one. Rechecking every row of `data/lvalues/lcert*.csv` here found 438 of
  1,329 such rows (161 of them certified), each one unit in the last place low: they were summed
  before commit `ebe76c3` (2026-12-22), which made stored bounds round upward. The certificates do
  not rest on the stored bounds: `tests/test_lcert_exact_bounds.py` rechecks every certified row
  against the exact tail bound from `lcert.bounds`, and now also adds one unit in the last place to
  the stored rounding bound. `docs/math/certified-l-values.md` no longer says that every stored
  bound was rounded upward; it says since when.
- **Cached a_p chunks were not checked.** The reviewer changed one cached a_p within the Hasse bound
  and the sum changed with no error. A finished chunk now has its SHA-256 written beside it, and a
  chunk is reused only if its bytes still match; otherwise it is removed and counted again. The
  cache folder is created private to the user, and a folder owned by someone else is not used.
  `tests/test_lcert.py` now repeats the reviewer's change and a chunk with no record, and checks
  that both are counted again and the sum is unchanged. This guards against truncated, corrupted or
  stray files, not against someone who rewrites a chunk and its record together.
- **The property tests are necessary, not sufficient.** Agreed. The docstring of
  `tests/test_apgen_properties.py` now says so, and names what pins the values: the comparison with
  PARI's `ellap` on every prime up to 200,000 and on windows of large primes in `tests/test_apgen.py`,
  which the reviewer's sign-flip mutant fails.
- **Parity triage.** Cycle 18 §3c said that no rank-0 argument "of any kind" can close the eight
  fibers whose curves all have root number −1. The p-parity theorem shows only that certified
  L-values and finite descents cannot; the sentence now says that, and that p-parity alone does not
  rule out other rank-0 arguments.
- **The Lean a_p checker.** The reviewer notes that its theorems cover accepted witnesses only, not
  the C program, the cache or the long sums. `docs/math/ap-certificates.md` states the same scope.

The reviewer's files other than the report, the response JSON and `SHA256SUMS.txt` are in `received.zip`, unchanged (packed on 2026-12-24; `tests/test_review_archives.py` checks them against `SHA256SUMS.txt`).
