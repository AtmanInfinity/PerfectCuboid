# Response to the independent review started 2026-12-17 23:49 (UTC−05:00)

Reviewer, as declared in `review-response.json`: ChatGPT (OpenAI), Codex agent in ChatGPT Work
Mode; model 6 Luna (version 6); reasoning setting Extra high; tools: file reading, shell and
Python, GCC, SymPy, PARI/GP 2.19.1 via cypari2, pytest, jsonschema, web search, GitHub source
inspection. Reviewed commit e7b671874f1371de0e5a7af0ac01a5e43c5dfc9c. The reviewer read all files.

The returned files are kept unchanged (checksums in `SHA256SUMS.txt`). The review package that was
sent (its `input/` folder: prompt, request, schemas, repository snapshot) is not repeated here;
the snapshot's SHA-256 was
39a775997197eceaf7c90cf6765fd7068f64ce98189b46414a22bad964b046eb. The returned ZIP's SHA-256 was
b6a70f4faba5fc17c1a13868995c3de81b59c3128c63c41658bcfd393889f913. `independent_sum.c` and the
other scripts are the reviewer's; they are kept here as part of the record and are not used by
this project's code.

## Verdicts

| Result | Verdict | What was done here |
| --- | --- | --- |
| R-010, R-011 | confirmed | Verdict recorded. All 1,150 E3 sums recomputed with the new proved bounds (below): all certify again. |
| R-012 to R-015 | confirmed | Verdicts recorded. |
| R-016 | disputed | Agreed; corrected (below). |

## R-016: 23 candidate curves had not been tested

The reviewer is right. The statement said the candidate E_UW curves were tested, but 23 of them
had been left out of the run because PARI's numerical L-value was zero to working precision. A
numerical zero is not a proof of anything, so leaving them out without saying so made the statement
wrong.

- The selection is now a script in the repository, `src/triage_open.py`, which keeps such curves
  (marked "L~0 numeric") instead of dropping them.
- The 23 curves were run with the certified sum (`data/lvalues/jobs/r016_uw_untested.csv`); none
  certifies, in agreement with the reviewer's independent sums. They are now rows of
  `data/lvalues/lcert_m101_150.csv`.
- The statement now lists exactly what was run (257 curves: 146 E_UW, 49 E_UV, 62 E_VW), what
  certified (123 E_UW, 10 E_UV), and what was not tried (77 E_UV). The 125 exclusions and the
  counts (2,119 excluded, 423 undecided) are unchanged; `src/fiber_status.py` reproduces them.

## The rounding bound was not proved

Also right. The old program allowed 10⁻¹² Σ|terms| for rounding, which was far larger than the real
error but was not a proved bound, and it used the C library's `expl`, whose accuracy is not
guaranteed. The new program (`src/lcert/`):

- takes q_d = ⌊q·2⁶³⌋/2⁶³ ≤ q, computed by PARI at 80 digits, and builds the powers by
  multiplication only, with no library calls in the sum;
- refuses to run unless long double has a 64-bit significand, rounding is to nearest,
  1/8 ≤ q_d < 1 and B ≤ 10⁹;
- bounds the tail with q_h = (Qd + 1)/2⁶³ > q, evaluated by PARI and rounded up to an exact
  fraction;
- uses a rounding bound of 32 (B + 2) u Σ|terms|, where the written proof in
  `docs/math/certified-l-values.md` gives 18 (B + 2) u Σ|terms|.

The reviewer's own sum program follows the same plan (exact dyadic q, repeated multiplication, a
bound proportional to (B + 2) u Σ|terms|); the code here was written separately.

Every certified row was recomputed with the new program: 1,150 E3 curves and 234 pair curves. The
same curves certify as before, the sums agree with the old ones to within 9·10⁻¹³ where the
number of terms is the same, and the smallest margin |S| − tail − rounding among certified rows
is 0.0042 (E3, fiber (142, 141)).

## Tail bounds above 10⁻³

Correct. `src/lcert_census.py` first tries a short sum with tail bound at most 1 and keeps it when
it already certifies; a larger valid bound is still a valid bound. The method note now says so,
and every row records its own number of terms and bounds.

## Isogeny rows of R-015

The reviewer confirmed all positive rows and a sample of the rest, and noted that the full set of
negative rows was not reconstructed. No change was needed; the input lists for that run are a
known reproducibility gap, listed in `docs/reproduce.md`.

## PARI p-adic height

The reviewer reproduced the model dependence described in
`docs/notes/software/pari-ellpadicheight-model.md`. That note is unchanged except for citations.

## Process changes made after this review

- Review packages and returned reviews are named with date and time (`docs/conventions/reviews.md`).
- Reviewers, like this project's own text, must cite every source to the standard in
  `docs/conventions/writing.md` ("Citing sources"); the response schema now has a `sources` list.
  This review predates that rule and is kept as returned.
- `docs/reproduce.md` gives the commands that rebuild the counts, with software versions.

The reviewer's files other than the report, the response JSON and `SHA256SUMS.txt` are in `received.zip`, unchanged (packed on 2026-12-24; `tests/test_review_archives.py` checks them against `SHA256SUMS.txt`).
