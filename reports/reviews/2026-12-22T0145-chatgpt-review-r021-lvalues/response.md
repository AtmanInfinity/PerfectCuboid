# Response to the review finished 2026-12-22 01:45 (UTC−05:00)

Reviewer, as declared in `review-response.json`: ChatGPT (OpenAI), model 6 Luna, effort Extra High,
ChatGPT Work Mode (agent). Reviewed commit `e4de306` (result `R-021` and five further certificates
found since), from the package `review-package-2026-12-22T0553Z.zip`. The review files are kept
unchanged, with their checksums in `SHA256SUMS.txt`, except that the repository snapshot
`inputs/repository-e4de306.zip` is not stored again and the reviewer's `references.bib` is stored as
`references.bib.txt`, because the project keeps one bibliography. The reviewer's scripts in
`evidence/` are part of the review record and are not used by this project's code.

## Verdict

| Result | Verdict | What was done here |
| --- | --- | --- |
| R-021 | confirmed | The counts reproduce (all 896 invariant records match standalone PARI/GP 2.19.1). For all seven curves an independent C sum with its own sieve agrees with the stored sums to within 3 × 10⁻¹⁵, and the resulting enclosures of L(E, 1) are bounded away from 0. As a check, L(E, 1)/Ω lands on k/t² (t the torsion order) within the error on every curve. PARI's own `ellL1` did not finish within 300 s on any of them; no value is taken from a timeout. |

## Gaps found in the code, now fixed

The reviewer found two gaps in `src/lcert` that the seven checked curves happen to avoid but that
the general guarantee did not cover:

1. `Qd = ⌊q·2⁶³⌋` and the tail bound were computed with PARI at 80 digits plus a margin, which is not
   a proved enclosure. They are now computed with exact rational arithmetic only (Machin's formula
   for π, an integer square root, a Taylor polynomial with Lagrange remainder for e^{−x}, and a
   fixed-point power rounded up at every step). Every certified row stored in `data/lvalues/` was
   checked again with the exact tail bound, and all still certify (`tests/test_lcert_exact_bounds.py`).
2. The rounding argument assumed that no power or term underflows. The C program now refuses to
   print a sum unless q_d^B ≥ 2⁶⁴ · LDBL_MIN, which keeps every power and term normal.

See `docs/math/certified-l-values.md`, "Exact bounds for Qd and T" and "History".

The reviewer's files other than the report, the response JSON and `SHA256SUMS.txt` are in `received.zip`, unchanged (packed on 2026-12-24; `tests/test_review_archives.py` checks them against `SHA256SUMS.txt`).
