# Response to the review finished 2026-12-22 23:17 (UTC−05:00)

Reviewer, as declared in `review-response.json`: ChatGPT (OpenAI), model 6 Luna, effort Extra High,
ChatGPT Work Mode (agent). Reviewed commit `4078237` (results `R-028` and `R-029`, the a_p counter's
congruence modulo 8, the two-process sum and the hashed build), from the package
`review-package-2026-12-23T0319Z.zip`. The review files are kept unchanged, with their checksums in
`SHA256SUMS.txt`; the response validates against `schemas/review-response.schema.json`. The
reviewer's scripts in `evidence/` are part of the review record and are not used by this
project's code.

## Verdicts

| Result | Verdict | What was done here |
| --- | --- | --- |
| R-028 | disputed | Counts and certificates supported (10 of the 20 resummed independently; all 22 margins survive larger allowances). Disputed only for a wrong sentence in the statement, now corrected. |
| R-029 | confirmed | Both certificates resummed independently; the counts 2,423 / 119 and 109 with Magma reproduced; the two fibers no longer depend on Magma. |

## Point raised, and the correction

The statement of `R-028` said the batch held "the first two" of the 142 large curves. It held the
first and the third. The run log (`data/lvalues/lcert_c18_large_m151_250.csv.log.jsonl`,
2026-12-22T22:58Z) shows that the second, E₊ on (161, 120), stopped after 0.8 s with a permission
error on a build file, before its sum began, during the build mix-up recorded in
`reports/cycles/cycle-18.md`. A failed job writes no row, so it is run again later. The statement now
says this. The counts are unchanged.

## Other remarks taken up

- The hashed build protects a running census against later edits, not against someone who sets
  the `LCERT_BINARY_*` variables or rewrites the temporary binaries; this is now how the code's
  docstring is read, and no stronger claim is made.
- The two-process split that the reviewer tested has since been replaced by counting in chunks
  kept on disk (checkpoints); `tests/test_lcert.py` checks that one chunk, six chunks, two counting
  processes and a resumed run give the same sum.
- For the Lean checker, the reviewer notes what a proved a_p check does not cover (the prime list,
  bad primes, the coefficient recurrence, the sum and its bounds). `docs/math/ap-certificates.md`
  states the same scope.

The reviewer's files other than the report, the response JSON and `SHA256SUMS.txt` are in `received.zip`, unchanged (packed on 2026-12-24; `tests/test_review_archives.py` checks them against `SHA256SUMS.txt`).
