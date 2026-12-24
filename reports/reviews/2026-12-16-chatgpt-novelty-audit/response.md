# Response to the 2026-12-16 audit by ChatGPT (OpenAI)

Reviewer: ChatGPT (OpenAI), model Luna 6, reasoning setting Extra High. The model and setting
were recorded after the review; the package itself does not state them.

The files in this folder were produced by ChatGPT (OpenAI), working as an independent agent,
against an earlier version of this repository. They are kept unchanged. This note records
how each point was checked and what changed as a result.

## What was checked here

- **Certificates.** `verify_certificates.py` was run on the included `certificates.jsonl`:
  all 52 rank-zero, torsion-four certificates verify.
- **Curve model.** The audit states that E3 is isomorphic over Q to
  Y² = X(X − (m−n)⁴)(X − (m+n)⁴). We compared minimal models for 300 random admissible fibers;
  all 300 agree.
- **Literature.** Peschmann (arXiv:2604.28072) states 1,072 proven fibers with m ≤ 100.
  His paper attributes 468 of them to an E3 certification step and 245 to a lift refinement on
  E_uV; with the 359 E3/ellrank cases these give 1,072. Cipollini (arXiv:2609.14526) states the
  remaining 968 fibers with m ≤ 100. Neither covers m > 100.

## Points raised, and what was done

| Point | Assessment | Action |
| --- | --- | --- |
| The scripts that generated the census were missing | Correct | Added `src/e3_census.py` and `src/e3_lvalues.py`; the census was rerun from the public script |
| Only 52 of the 370 descent results could be certified independently | Correct for plain 2-descent, which bounds the 2-Selmer group and cannot see past Sha[2]; PARI's `ellrank` uses stronger methods. This neither confirms nor refutes the other 318 | All 729 descent results were checked again by a different method, the L-value test (see the cycle 6 report) |
| "Matches the original paper" was imprecise | Correct: 359 is the E3/ellrank part of Peschmann's 1,072 | README and R-008 restated |
| R-009 should not be labelled "new" without a priority search | Correct | New label `extension`, with a scope note naming the literature searched |
| An open pull request was listed as "published in" | Correct | Field renamed `submitted_in` |
| Lean files repeat the same definitions | Correct | Planned (work item F-A) |
| Add automated checks | Correct | A workflow that runs `tools/check_ledger.py` on every change |
| Analytic rank tools may depend on GRH | Correct for Sage's `analytic_rank_upper_bound`, which is not used here. This program uses L(E,1) ≠ 0 ⇒ rank 0 (Gross–Zagier, Kolyvagin, modularity), which does not depend on GRH. Its numerical evaluation is not interval-certified, which the status tag states | Stated in `src/e3_lvalues.py` and the ledger |
| Prefer reproducing existing results before extending the range | Agreed | Extension beyond m = 150 is postponed |

## Running the audit scripts

The scripts expect three input files in this folder that are not copied here:
`census.json` (= `data/census/fiber_census_m101_150.json`), `excluded.csv`
(= `data/census/excluded_fibers_m101_150.csv`) and, for `controls.py` only, `prior.csv`
(Peschmann's companion dataset, `paper3/data/proven_fibers.csv` in
github.com/renpe/euler-brick-obstructions).

The reviewer's files other than the report, the response JSON and `SHA256SUMS.txt` are in `received.zip`, unchanged (packed on 2026-12-24; `tests/test_review_archives.py` checks them against `SHA256SUMS.txt`).
