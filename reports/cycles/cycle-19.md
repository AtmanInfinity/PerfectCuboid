---
cycle: 19
title: Generators from other routes for covering-curve quadratic Chabauty on 101 <= m <= 150 (R-034)
date: 2026-12-24
baseline_commit: 5139c40
agents:
  - Claude (Anthropic), model Claude Opus 5.5 (generator search, census, ledger)
status: COMPUTATIONAL
ledger_ids:
  - R-034
open_fibers_m101_150: 45
search_log_updated: true
prior_cycles_checked: 18
---

# Cycle 19: generators the first search missed

- **Date:** 2026-12-24
- **Baseline commit:** `5139c40`
- **Agent:** Claude (Anthropic), model Claude Opus 5.5
- **Status:** `R-034` `COMPUTATIONAL`, novelty `extension`

## 1. Headline

Perfect cuboid problem: **OPEN**. In 101 ≤ m ≤ 150 ten more fibers are excluded, (104, 3),
(104, 23), (106, 3), (107, 84), (108, 89), (113, 24), (127, 46), (129, 128), (133, 118) and (139, 88):
**2,497 of 2,542 excluded, 45 open** (41 if the Magma results of `R-022` are accepted). Over
101 ≤ m ≤ 250: 10,071 of 10,667 excluded, 596 open.

## 2. Why these were stuck

Covering-curve quadratic Chabauty (`R-032`) needs both quotient curves of a family to have rank 1
and a saturated generator on each. Of the 55 fibers left by `R-032`, the earlier runs had marked 52
`no_rank1_pair`: in those runs no family had two rank-1 quotients with a generator found. A rescan
of those 52 (rank bounds and points from PARI's `ellrank` at effort 1) found 20 with a family whose
two quotients both have rank exactly 1. On (106, 3) and (133, 118) `ellrank` now finds both
generators; on the other 18 it finds none on one or both curves, because the generators are too
large for its search. The other 32 have no such family. The last 3 of the 55, (128, 115), (129, 128) and (139, 88), had old
runs that ended with sieve survivors or a timeout; the search found generators that open further
families or primes on all three.

## 3. Generator search

The routes are raced by one resumable program, `src/generator_search.py`: Magma in a background
thread (no local CPU), ratpoints in the main process, each skipping curves the other has solved.
Several routes were first run side by side on each curve without a point, keeping the first to return one:

1. 4-descent and point search (`FourDescent`, `PointSearch` up to 10⁶ and 10⁷) on the free Magma
   calculator, version 2.30-1, one call at a time with each seed recorded [cfoss2008], [cfoss2015],
   [bosma1997]. The map to the curve is `AssociatedEllipticCurve` followed by `IsIsomorphic`. Where
   the first runs stopped at the class-group step ("unconditional proof is infeasible"), the rerun
   bounds class groups under GRH (`SetClassGroupBounds("GRH")`); only the point is used and it is
   checked in PARI, so GRH does not enter any result.
2. ratpoints 3.2.0 [ratpoints2026] on every two-cover (PARI `ell2cover`) of the curve and of each
   curve isogenous to it (`ellisomat`), heights up to 10⁶, 10⁷ and 3 · 10⁷, mapped back by
   `ellisogenyapply`.
3. PARI `ellrank` at rising effort, mwrank, and Heegner points (`ellheegner`).

Results, in `data/census/generators_m101_150.csv` (height in brackets):

- Magma: (104, 3) (111.1), (107, 84) (105.8), one curve of (127, 46) (149.6); with GRH class
  groups, (104, 23) (89.1), (108, 89) (56.9) and both curves of (113, 24) (45.6, 82.6).
- ratpoints, on a two-cover of the 2-isogenous curve: the other curve of (127, 46) (133.9).
- mwrank: the third curve of (127, 46), whose point `ellrank` also finds.
- Points on one of the two curves only, so far: (103, 2), (106, 17), (109, 38), (131, 96) and
  (142, 25). Neither curve yet: (127, 34), (127, 66), and on the needed curve (124, 73), (137, 30),
  (138, 1), (138, 113) and (140, 37). ratpoints is still running on these.

`ellrank` at higher effort, mwrank and `ellheegner` (still running after 15 minutes on a curve that
4-descent solved in 18 seconds) found nothing the other two did not, and were slower.

## 4. The proved run (R-034)

`src/covering_qc_proved.py` has a new option `--generators CSV`. For a curve where its own search
finds no generator it takes the point from the file, checks that it is on the curve and has infinite
order, and saturates it with `ellsaturation` up to 500. Nothing else is taken from Magma or
ratpoints. Without the option the program is unchanged (`tests/test_covering_qc_proved.py`).

With the settings of the exploratory runs (`data/census/jobs/covering_qc_r034_m101_150.csv`: p = 11,
precision 14, 18 terms, sieve to 5,000), the run with proved root counts and Theorem 2.1′ target sets
leaves no sieve survivor on any of the ten (`data/census/covering_qc_proved_r034_m101_150.csv`):

| Fiber | Family | Candidates | Survivors |
| --- | --- | --- | --- |
| (104, 3) | X_muv | 920 | 0 |
| (104, 23) | X_puv | 252 | 0 |
| (106, 3) | X_pm | 1,408 | 0 |
| (107, 84) | X_puv | 1,744 | 0 |
| (108, 89) | X_pm | 1,504 | 0 |
| (113, 24) | X_pm | 2,576 | 0 |
| (127, 46) | X_pm | 600 | 0 |
| (129, 128) | X_muv (p = 11) | 1,904 | 0 |
| (133, 118) | X_pm | 592 | 0 |
| (139, 88) | X_puv (p = 59) | 2,192 | 0 |

The last two rows come from `src/covering_qc_proved.py --candidates` on the job rows that
`src/generator_search.py` wrote (`data/census/covering_qc_proved_r034b_m101_150.csv`, which also keeps
the primes that left survivors: 4 and 8 on (139, 88) at p = 19 and 43). Each covering census row has
other_classes = 0, so the ten fibers are excluded. The first five
rows were run twice with identical rows (seconds aside), and the bad-prime local sets and tail checks
(`src/covering_qc_localsets.py`) were rerun on all ten families: nothing outside the claimed sets,
and every tail constant. (127, 46) was the last of the eight fibers with no attached curve of root
number +1 (`docs/math/parity-triage.md`); exploratory runs also excluded it in X_puv (p = 19) and
X_muv (p = 11).

## 5. Checks

- `tests/test_r034_counts.py`: the counts 2,497 / 45 and 41, the open lists, the ten new rows,
  other_classes = 0, and each stored generator on its curve with infinite order and its height.
- `tests/test_r032_counts.py` now compares with the lists kept in
  `data/census/jobs/undecided_after_r032_*`, byte-identical to the open lists before this cycle.
- Novelty: `reports/literature/2026-12-24-novelty-review-r034.md` (`extension`).

## 6. Next

- The fibers in §3 still short of a generator: keep the searches running; rerun the proved
  program when a point appears.
- The 32 open fibers with no family of two rank-1 quotients need another method; (128, 115) still
  leaves survivors at p = 11, 19 and 43; a longer sieve is being tried.
- The certified L-value run on the largest curves of 151 ≤ m ≤ 250 continues.
- An outside review of `R-034` (not blocking).
