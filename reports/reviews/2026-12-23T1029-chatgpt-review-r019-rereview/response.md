# Response to the review finished 2026-12-23 10:57 (UTC−05:00)

Reviewer, as declared in `review-response.json`: ChatGPT (OpenAI), model 6 Luna, effort Extra High,
ChatGPT Work Mode (agent). Reviewed commit `b885938`: the corrections to both repairs of the
withdrawn `R-019` (the local height sets and the proved root counts), from the package
`review-package-2026-12-23T1522Z.zip`. The review files are kept unchanged, with their checksums in
`SHA256SUMS.txt` (all 72 match), except that the reviewer's copy of
`reports/literature/references.bib` in `snapshot/` is stored as `references.bib.txt`, because the
project keeps one bibliography. The response validates against `schemas/review-response.schema.json`.
`snapshot/` and `input/` are the reviewer's copies; the scripts in `evidence/` are part of the review
record and are not used by this project's code.

## Verdict

| Result | Verdict | What was done here |
| --- | --- | --- |
| R-019 (both repairs, corrected) | disputed | Lemma B, Claim D, the σ bound and the cancellation of c confirmed; disputed for the defects below, each corrected. `R-019` stays withdrawn and no fiber is counted. |

## Points raised, and what was done

- **`run_qc_proved` failed from a fresh start.** The lines that take the caller's PARI instance were
  inside the docstring. This was found here too and fixed in `8185904`, after the reviewed commit.
  The pipeline test now clears the module's PARI instance before the call, and checks that every
  disk is built with the caller's generators (replacing them by `None` no longer passes).
- **σ/t computed to too few terms and padded.** With 4N + 20 terms and padding to NT,
  `compose_small` treated padded coefficients as known; the reviewer showed an overstated precision
  for N = 4 (not at the settings used). σ is now computed to NT + 4 terms, and a test checks the NT − 1
  coefficients used against a construction 56 terms longer.
- **`refine_for_k` did not check the precision of log G.** It now checks the quotient's own
  precision, which covers both; the reviewer's example is a test.
- **`tail_check` accepted two equal values out of three.** It now requires all three values past
  the last breakpoint to agree, as the note says. The rerun on the 59 fibers again finds 4,466 tails,
  all constant inside the range.
- **The rounding in `sigma_envelope` used floating point.** It now bounds e ln p p^{A/2} from below in
  exact arithmetic (e ≥ 2, ln p ≥ 2(p − 1)/(p + 1), p^{A/2} ≥ p^{⌊A⌋ div 2}).
- **The prior-work note** ([bianchipadurariu2022, §§3.3–3.5]) is already cited in the root-counts note.

Also done since the reviewed commit, from this project's own check: the disk functions stop if
p ≤ 3, if a disk does not use the caller's generators, or if PARI's c on the short and minimal
models is inconsistent; the Weierstrass step divides by T² only when e = 0; the minimum in
`compose_small` is computed exactly (`66a5eaa` and the commit after it).

The reviewer's files other than the report, the response JSON and `SHA256SUMS.txt` are in `received.zip`, unchanged (packed on 2026-12-24; `tests/test_review_archives.py` checks them against `SHA256SUMS.txt`).
