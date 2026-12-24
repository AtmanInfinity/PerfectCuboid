# Response to the review finished 2026-12-23 10:01 (UTC−05:00)

Reviewer, as declared in `review-response.json`: ChatGPT (OpenAI), model 6 Luna, effort Extra High,
ChatGPT Work Mode (agent). Reviewed commit `d057c06`: the repair of gap (a) of the withdrawn `R-019`
(proved root counts, `docs/math/covering-qc-root-counts.md`, `src/bseries.py`,
`src/covering_qc_series.py`), from the package `review-package-2026-12-23T1416Z.zip`, with a note
on the generator defect sent after the package. The review files are kept unchanged, with their
checksums in `SHA256SUMS.txt` (all 78 match), except that the reviewer's copy of
`reports/literature/references.bib` in `snapshot/` is stored as `references.bib.txt`, because the
project keeps one bibliography. The response validates against `schemas/review-response.schema.json`.
`snapshot/` and `inputs/` are the reviewer's copies; the scripts in `evidence/` are part of the
review record and are not used by this project's code.

## Verdict

| Result | Verdict | What was done here |
| --- | --- | --- |
| R-019 (gap (a) repair) | disputed | Disputed as a general proof for the code at `d057c06`; each defect below is corrected. `R-019` stays withdrawn and no fiber is counted. |

## Points raised, and what was done

- **Integrality of σ/t (Part 2).** The note claimed that PARI's σ differs from the Mazur–Tate σ by a
  factor with integral coefficients because ord(δ) ≥ 1. The reviewer showed that this fails after
  substituting z = L(t) (p = 5, coefficient of valuation −1). The note now uses the precision D of
  PARI's c: every coefficient of σ/t has order at least −εk with ε = 1/(e ln p p^{A/2}),
  A = D − 1/(p − 1), proved in the note and computed by `sigma_envelope`; `compose_small` uses this
  envelope (a negative slope ε below 10⁻¹⁰ at the precisions used). The note also records that the
  value of c cancels from ρ, and `c_error` adds to ρ the error from the two values of c that the code
  uses.
- **k mod p² without the constant's precision (Part 3).** `refine_for_k` now refuses when the
  constant term is not known to p^{ord(log G) + 2}, and records k as non-integral only when that is
  proved. The reviewer's example is a test (`tests/test_covering_qc_series.py`).
- **compose_small dropped the omitted terms (Part 1).** It now takes an envelope for the outer
  coefficients and the number known, bounds the omitted terms, and adds that error to every
  coefficient. Callers no longer pad the coefficients they do not have with zeros. The reviewer's
  example is a test (`tests/test_bseries.py`).
- **The Strassmann tail used a window of indices (Part 1).** `BSeries.env_min_from` computes the exact
  minimum of the envelope over all omitted indices; the reviewer's example with e > 0 is a test.
- **The shift tail mutation was not caught (Part 1).** The reviewer's polynomial test is added, and
  `shift` now asserts an integer centre and j ≥ 0.
- **Generators on each disk (Part 5).** Confirmed; fixed in `58a6856` before this review arrived.
- **Hidden setup and the unported mode (Part 5).** `run_qc_proved` now uses the caller's PARI
  instance. `use_symmetry=False` still raises an error; the note says so.
- **Prior work (Part 7).** [bianchipadurariu2022, §§3.3–3.5] has explicit coefficient and
  precision bounds and a Hensel-based check for this kind of computation; the note cites it.

The (101, 4) computation that the reviewer reproduced (84 candidates, none surviving the sieve) is
rerun with the corrected code in `tests/test_covering_qc_series.py`. The rerun on the other withdrawn
fibers starts again with the corrected code.

The reviewer's files other than the report, the response JSON and `SHA256SUMS.txt` are in `received.zip`, unchanged (packed on 2026-12-24; `tests/test_review_archives.py` checks them against `SHA256SUMS.txt`).
