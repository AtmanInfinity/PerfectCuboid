---
cycle: 20
title: Independent re-proof of most fibers with m <= 100 (R-035) and six more fibers with 151 <= m <= 250 (R-036)
date: 2026-12-25
baseline_commit: 5139c40
agents:
  - Claude (Anthropic), model Claude Opus 5.5 (census runs, certified L-values, ledger)
status: COMPUTATIONAL
ledger_ids:
  - R-035
  - R-036
open_fibers_m101_150: 45
search_log_updated: true
prior_cycles_checked: 19
---

# Cycle 20: the m ≤ 100 fibers with this project's own tests

- **Date:** 2026-12-25
- **Baseline commit:** `5139c40`
- **Agent:** Claude (Anthropic), model Claude Opus 5.5
- **Status:** `R-035` `COMPUTATIONAL`, novelty `reproduction`; `R-036` `COMPUTATIONAL`, novelty `extension`

## 1. Headline

Perfect cuboid problem: **OPEN**.

- **m ≤ 100 (no new exclusions).** Every one of the 2,040 fibers was already settled in the literature
  [peschmann2026a]–[peschmann2026c], [cipollini2026]. Before this cycle the project had re-proved 827
  of them (`R-008`, `R-010`). The tests used for m > 100 now re-prove 1,134 more: **1,961 of 2,040
  re-proved here**, 79 resting on the literature alone (`data/census/not_reproved_m2_100.csv`).
- **151 ≤ m ≤ 250.** Six more fibers are excluded by certified L-values, (213, 68), (217, 120),
  (222, 203), (238, 211), (239, 20) and (244, 189): **7,580 of 8,125 excluded, 545 open.**
- Over 101 ≤ m ≤ 250: 10,077 of 10,667 excluded, 590 open (101 ≤ m ≤ 150 unchanged at 2,497 / 45).

## 2. The m ≤ 100 run (R-035)

The 1,213 fibers that the E3 tests of `R-008` and `R-010` do not settle
(`data/census/jobs/undecided_after_e3_m2_100.csv`) went through the stages used for 151 ≤ m ≤ 250
(`R-023`, `R-024`, `R-026`), with the same programs and settings:

1. Pair curves E_UV, E_UW, E_VW, 2-descent over the isogeny class (`src/pair_census.py`):
   `data/census/pair_census_m2_100.csv`.
2. E_2b (`src/e2_census.py`): `data/census/e2_census_m2_100.csv`.
3. Isogenous curves (`src/isogeny_rank.py`): `data/census/isogeny_rank_m2_100.csv`. After these three
   stages 862 fibers are settled and 351 remain.
4. Covering classes and the trace curves (`src/covering_census.py`, with and without `--etr-only`):
   `data/census/covering_m2_100.csv`, `data/census/covering_etr_m2_100.csv`. Every one of the 351 has
   other_classes = 0; 234 more are settled.

By first test (from `src/fiber_status.py`): E_2b 406, pair curves 311 (E_UV 168, E_UW 143), their
isogenous curves 141, E_2b isogenous curve 4, covering curves 234 (E_- 126, E_+ 60, E_tr 48), so
1,096 in all, 117 left.

**Certified L-values on the 117.** For each of the 117, every attached curve with the torsion the
argument needs, root number +1 and at most 4 · 10⁹ terms was put on a job list
(`data/lvalues/jobs/lcert_r035_jobs_m2_100.csv`: 214 curves on 102 fibers; 15 fibers have no such
curve, 620 curves have root number −1 and 102 need more terms). The run, cheapest first and
skipping a fiber once one curve is certified, has evaluated 182 curves so far
(`data/lvalues/lcert_r035_batch1_m2_100.csv`): **L(E, 1) ≠ 0 is certified on 39 curves of 38 fibers**
(17 E_2b, 12 E_UW, 3 E_UV, 4 E₋, 3 E₊), so those fibers have no perfect cuboid
(`docs/math/certified-l-values.md`; for covering curves with other_classes = 0,
`docs/math/covering-exclusions.md`). The other 143 sums are too small to certify, which does not show
that L(E, 1) = 0. The 8 largest curves are still running; they will be recorded as a second batch.

**Cross-check.** The first four stages were run twice, on two machines, by the same programs: the
project's cloud workspace and a second Linux machine (6 cores) that runs the project's sandboxed
compute service. Sorted row by row, the two sets of tables are identical (SHA-256 of each sorted
table compared). The L-value batch was run on the second machine only; every row is rechecked with
exact bounds by `tests/test_lcert_exact_bounds.py`. No fiber contradicts the published results.

**What this is not.** These fibers were all settled before. `R-035` is an independent reproduction
with the project's own code on a fiber list from its own census; no code or data was taken from
[peschmann2026a]–[peschmann2026c], [cipollini2026] or the unlicensed archive `mrricky22/968-fibers`.

## 3. Six more fibers with 151 ≤ m ≤ 250 (R-036)

The certified L-value run on the curves of 151 ≤ m ≤ 250 that need more than 10⁹ terms
(`data/lvalues/jobs/lcert_c18_large_jobs_m151_250.csv`) has evaluated 56 more of them since
`R-033` (`data/lvalues/lcert_c18_batch5_m151_250.csv`; from 1.5 · 10⁸ on, a_p counted by smalljac
through `src/lcert/sjgen.c`, byte-identical to `src/lcert/apgen.c`). L(E, 1) ≠ 0 is certified on six
(3 E_UV, 2 E₋, 1 E₊): (213, 68), (217, 120), (222, 203), (238, 211), (239, 20) and (244, 189) are
excluded. The previous open list is kept as `data/census/jobs/undecided_after_r033_m151_250.csv`.
55 large curves remain.

## 4. Tools

- smalljac's genus-1 code [smalljac2008], [kedlayasutherland2008] (GPL-2.0-or-later, vendored
  unchanged) counts a_p for large primes 2–3 times faster than apgen; on the second machine it was
  built from the same psage commit, and its output was compared byte for byte with apgen on three
  windows (near 1.5 · 10⁸, 10⁹ and 4 · 10⁹) before use.
- ratpoints 3.2.0 [ratpoints2026] was also built there in its AVX2 mode, for the point searches to come.

## 5. Checks

- `tests/test_r035_counts.py`: the m ≤ 100 counts (1,961 re-proved, 79 not), the lists, the method
  counts, and the certified rows of the batch.
- `tests/test_r036_counts.py`: 7,580 / 545, the open list, the six new fibers and the batch rows;
  `tests/test_r033_counts.py` now reads the list kept in `data/census/jobs/`.
- Novelty: `reports/literature/2026-12-25-novelty-review-r035-r036.md` (`reproduction`, `extension`).

## 6. Next

- Finish the 8 large curves of the m ≤ 100 run (second batch), then the 79 fibers by the methods used
  on the hardest fibers above 100.
- Move the remaining 55 large curves of 151 ≤ m ≤ 250 to the 6-core machine.
- An outside review of `R-034` to `R-036` (not blocking).
