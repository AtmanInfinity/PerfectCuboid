---
cycle: 15
title: Verification gates, open-fiber invariants, certified L-values and higher descent (R-021, R-022)
date: 2026-12-21
baseline_commit: 0ccbced
agents:
  - Claude (Anthropic), model Claude Opus 5.5 (gates, computations, ledger)
status: CONDITIONAL
ledger_ids:
  - R-021
  - R-022
open_fibers_m101_150: 126
search_log_updated: true
prior_cycles_checked: 14
---

# Cycle 15: verification gates, open-fiber invariants, L-values and higher descent

- **Date:** 2026-12-21
- **Baseline commit:** `0ccbced`
- **Agent:** Claude (Anthropic), model Claude Opus 5.5
- **Status:** `R-021` `COMPUTATIONAL`; `R-022` `CONDITIONAL` (on Magma); novelty `extension` for both

## 1. Headline

Perfect cuboid problem: **OPEN**. For 101 ≤ m ≤ 150: **2,416 of 2,542 fibers excluded, 126 open**
(unconditional). If the Magma computations of `R-022` are correct: 2,432 excluded, 110 open.

## 2. Verification gates (before any new count)

- **Code = math** (`tests/test_curve_models.py`): every curve the code builds is compared, on 40
  fibers, with the formula in `docs/math/` or in [cipollini2026] by reduced minimal models, which
  agree exactly when the curves are isomorphic over Q. All agree. The check found two slips in the
  notes, not in the code: the names E_UV, E_UW, E_VW stand for two different (2-isogenous) curves in
  [face-exclusion](../../docs/math/face-exclusion.md) and
  [covering-exclusions](../../docs/math/covering-exclusions.md), and the latter called E_B
  "2-isogenous" to E_2b when it is isomorphic. Both notes are corrected; no count changes.
- **Known answers** (`tests/test_known_answers.py`): the stored tables give Peschmann's 359 and
  468 for m ≤ 100 [peschmann2026b], and 12 sampled fibers are recomputed live.
- The gates are written into [code.md](../../docs/conventions/code.md) and a reviewer checklist into
  [reviews.md](../../docs/conventions/reviews.md).

## 3. What the open fibers look like

`src/open_invariants.py` computed conductor, root number, torsion and 2-descent rank bounds over
the isogeny class for 7 curves (E_UV, E_UW, E_VW, E_+, E_-, E_tr, E_tr^(−1)) on each of the 128
fibers open after `R-020`: `data/census/open_invariants_m101_150.csv`. Every curve has the torsion
its argument needs. A further point search (PARI `ellrank`, effort 3) on the 91 curves still at
"rank 0 or 2" found two independent points on 53 of them (`open_rank_effort3_m101_150.csv`).
After it, on **91 of the 128 fibers every one of the 7 curves has positive rank**: no rank-zero
method can settle those, and they need p-adic methods (next cycle). The other 37 fibers had 38
curves left at "rank 0 or 2".

## 4. Certified L-values (R-021)

125 curves had root number +1, the required torsion, a conductor below 2^64 and no earlier L-value
run (`data/lvalues/jobs/lcert_c15_open_jobs.csv`, smallest conductor first). The trace curves
all have conductors above 2^64 and are out of reach. The first 79 (conductors up to 2.51 × 10^15)
were evaluated; the run was then stopped to be resumed next cycle. Two are certified non-zero:
E_- on (109, 84) and E_UV on (144, 137). The other 77 sums are numerically zero, so those curves
have even analytic rank at least 2.

## 5. Higher descent (R-022, conditional)

The free Magma calculator (V2.30-1, https://magma-maths.org/calc/) ran
`TwoPowerIsogenyDescentRankBound` [fisher2015], [bosma1997] from each rational 2-torsion point on
the 38 curves and on 3 controls (`src/magma_descent.py`; inputs and replies in
`data/census/magma_descent_m101_150.jsonl`).

- 19 curves get rank bound 0, on 18 fibers: (106, 17), (109, 30), (109, 84), (113, 24), (117, 20),
  (123, 116), (124, 41), (125, 102), (127, 106), (128, 17), (131, 96), (137, 132), (138, 1),
  (144, 137), (145, 24), (149, 18), (149, 68), (149, 142).
- Controls: two curves with two independent points get bound 2; E_+ on (136, 135), of rank 0 by a
  certified L-value, gets bound 0. On (109, 84) and (144, 137) the Magma bound and the certified
  L-value of `R-021` agree.
- Magma is closed source and no other system here runs this descent, so `R-022` is `CONDITIONAL`.
  Two of the 13 fibers singled out in the off-repository cycles, (113, 24) and (149, 18), are among
  the 16 new fibers.

## 6. Literature

[2026-12-21-literature-update-methods](../literature/2026-12-21-literature-update-methods.md) and
[2026-12-21-novelty-review-r021-r022](../literature/2026-12-21-novelty-review-r021-r022.md). A citation
error was corrected: the Mordell–Weil sieve is [bruinstoll2010], not [bruinstoll2009].

## 7. Next

- Resume the L-value run on the remaining 46 curves (`src/lcert_census.py`, resumable).
- Look for a second, independent check of the `R-022` descents (for example on the 2-isogenous
  curves, or an open implementation), so that the conditional status can be lifted.
- For the 91 fibers where every curve has positive rank: rebuild the p-adic layer under the
  completeness gate of [code.md](../../docs/conventions/code.md), starting from positive controls.
- An independent review of `R-020` to `R-022`.
