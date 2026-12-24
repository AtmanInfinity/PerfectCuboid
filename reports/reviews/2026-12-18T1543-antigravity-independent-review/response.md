# Response to the independent review started 2026-12-18 15:43 (UTC−08:00)

Reviewer, as declared in `review-response.json`: Google Antigravity, remote agent (Turbo mode);
model Gemini Neon High (version not shown); reasoning setting High (Turbo mode); tools: file
reading, shell and Python 3.13.18, GCC 13.3.0, Lean 4.37.0 + Mathlib commit `863b4fa`, PARI/GP
2.19.1 via cypari2 2.2.9, SymPy 1.14.0, mpmath 1.4.1, jsonschema 4.26.0, frictionless 5.21.0,
pytest 9.2.0, ruff 0.17.8, web search/browsing, GitHub API (`gh`). Reviewed commit
`2102b8f8428cf36ceb9b8d6072f41c8557f46856` across all 16 ledger results (`R-001` through `R-016`).
The reviewer opened and verified every evidence file (`read_all_files: true`).

`review-response.json` validates against `schemas/review-response.schema.json` (JSON Schema
2020-12, including format checks and source-key cross-references). All review files are kept
unchanged with checksums in `SHA256SUMS.txt`; the reviewer's scripts (`enum_bricks.c`,
`independent_lcert.c`, `check_*.py`) are part of the review record and are not used by this
project's code.

## Verdicts

| Result | Verdict | What was done here |
| --- | --- | --- |
| R-001 to R-006 | confirmed | Verdicts recorded in `results/ledger.json` (full Lean 4.37.0 kernel build checked). |
| R-007 | confirmed | Verdict recorded (independent C enumeration of all 416 primitive Euler bricks matched). |
| R-008 to R-014 | confirmed | Verdicts recorded (symbolic derivations, PARI 2-descent, exact certificates, and all 1,150 hardware directed-interval `E3` L-value enclosures confirmed). |
| R-015 | disputed | Verdict recorded; follow-up correction tracked below. |
| R-016 | confirmed | Verdict recorded (all 133 certified pair-curve L-values, 97 non-certifying sums, and full 548-fiber triage pool confirmed; resolves the prior review's `R-016` dispute). |

## R-015: 121 of the 640 undecided fibers were omitted from the isogeny 2-descent table

The reviewer's finding is right. `R-015`'s statement says that isogeny 2-descent was run on each
of the 640 fibers left undecided by `R-013`, whereas `data/census/isogeny_rank_m101_150.csv`
contains 1,557 rows covering only 519 fibers and omits 121 fibers (all of which had numerical
`L(E_UW, 1) != 0` in `data/lvalues/pair_lvalues_numeric_m101_150.csv` and were later certified in
`R-016`).

- All 95 positive rows (92 fibers) recorded in `data/census/isogeny_rank_m101_150.csv` are
  confirmed valid.
- Running the exact `R-015` test on the 121 omitted fibers yields 88 additional rank-zero fiber
  exclusions (99 positive rows: 76 `E_UW`, 22 `E_UV`, 1 `E_2b`), so the complete 640-fiber test
  actually excludes 180 fibers (`2,082` settled, `460` open before `R-016`).
- Because all 121 omitted fibers are contained in `R-016`'s 125 certified fibers, the combined
  totals (`2,119` settled, `423` undecided) are unchanged.
- This commit files the review unchanged and records the verdicts in `results/ledger.json`
  (`R-015` marked `"disputed (see response.md)"`). Updating `R-015`'s statement or publishing a
  complete 640-fiber isogeny-rank table will be handled in a separate `fix` commit per
  `docs/conventions/data.md` and `docs/conventions/commits.md`.

## Minor technical notes

- **`src/lcert/__init__.py` CSV `float64` serialization:** `certify()` checks
  `|S| > tail_bound + round_bound` in exact `Fraction` arithmetic (so every certification decision
  is exact), but returns `float(S)` (53-bit double), which on 1 small-`B` row (`(5, 4)`, `B = 18`
  in `e3_lcert_m2_150.csv`) differs from the 64-bit `long double` sum by `1.92e-16 > round_bound =
  1.25e-16`. Storing full-precision strings or including `float64` rounding in `round_bound` is a
  good future improvement.
- **`src/lcert/lcert.c` bad-prime guard:** Checking `|a_p| <= 1` explicitly for `p | N` (in
  addition to Hasse's bound) is a straightforward defensive improvement.
- **Citation of `arXiv:2401.06784`:** Author initials in `results/ledger.json` and
  `reports/literature/references.bib` currently read `J. Gibbs, D. Helm`; the arXiv record gives
  `Philip Gibbs, Louie Helm`. Noted for a follow-up `docs` / `fix` commit.

The reviewer's files other than the report, the response JSON and `SHA256SUMS.txt` are in `received.zip`, unchanged (packed on 2026-12-24; `tests/test_review_archives.py` checks them against `SHA256SUMS.txt`).
