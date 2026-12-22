---
cycle: 17
title: The range 151 <= m <= 250 by five factor curves (R-023), and a partial audit of (147, 4)
date: 2026-12-21
baseline_commit: ad2c819
agents:
  - Claude (Anthropic), model Claude Opus 5.5 (census, audit, ledger)
status: COMPUTATIONAL
ledger_ids:
  - R-023
  - R-024
  - R-025
open_fibers_m101_150: 121
search_log_updated: true
prior_cycles_checked: 16
---

# Cycle 17: the next range, and a partial audit of (147, 4)

- **Date:** 2026-12-21
- **Baseline commit:** `ad2c819`
- **Agent:** Claude (Anthropic), model Claude Opus 5.5
- **Status:** `R-023`, `R-024`, `R-025` `COMPUTATIONAL`, novelty `extension`

## 1. Headline

Perfect cuboid problem: **OPEN**. New range: **5,023 of the 8,125 fibers with 151 ≤ m ≤ 250
excluded, 3,102 open** after the five factor curves, and **6,013 excluded, 2,112 open** after
isogenous curves (`R-024`). In 101 ≤ m ≤ 150, certified L-values exclude 5 more fibers (`R-025`): 2,421 excluded, 121 open; 109
if the Magma results of `R-022` are accepted.

## 2. The range 151 ≤ m ≤ 250 (R-023)

A timed sample of 60 random fibers took under a second per fiber and settled 29 by the pair
curves, so the whole range was run.

- `src/pair_census.py` on all 8,125 fibers (about 50 minutes on 2 cores, no timeouts): 3,780
  excluded by a pair curve (E_UW 1,905, E_UV 1,656, E_VW 998; a fiber can count under more than
  one).
- `src/e2_census.py` on the 4,345 left: 1,243 more excluded by E_2b.
- Together 5,023 excluded (61.8 %), against 74.8 % for the same test on 101 ≤ m ≤ 150 (`R-013`):
  the share falls as m grows, as expected.
- All 127 fibers of `R-012` are among the E_VW exclusions.
- `src/pair_census.py` gained an optional list of fibers, used for the timing sample.

The next stage, 2-descent on curves isogenous to E_UV, E_UW and E_2b for the 3,102 open fibers
(`src/isogeny_rank.py`, 9,306 curves, no timeouts), settles 990 more (`R-024`): **6,013 of 8,125
excluded, 2,112 open.**

## 3. Partial audit of (147, 4)

[2026-12-21-audit-off-repository-147-4](../literature/2026-12-21-audit-off-repository-147-4.md):
the inputs of the off-repository quadratic Chabauty argument check out (both curves have rank 1,
19 is good and ordinary, only the residue disks T = 0 and ∞ occur, odd bad primes are
multiplicative), and its saved computations reproduce. The bad-prime local heights as a set, the
coefficient bound and the boundary argument are still unchecked, so (147, 4) stays open.

## 4. Certified L-values (R-025)

The run on the open fibers of 101 ≤ m ≤ 150 finished: 119 of the 125 candidate curves were evaluated
(37 since `R-021`), and 6 need more than 10⁹ terms, beyond what the certificate covers. Six more
curves are certified, excluding 5 more fibers: (109, 30), (123, 116), (125, 102), (140, 137) and
(149, 18). Four of them were already excluded by Magma alone in `R-022`, so a second, independent
method now agrees with Magma on those four. **2,421 of 2,542 excluded, 121 open** (109 with Magma).

Three curves near 10⁹ terms were killed for lack of memory (8 GB). `src/lcert/lcert.c` now uses a
bit sieve and 32-bit coefficients, about 4 bytes per term instead of 12, and gives the same output
as before on every test input; curves needing more than 10⁹ terms are now refused before the slow
preparation. Restarts of the cloud machine stopped the runs several times; each resumed from its
saved rows.

## 5. External review of R-020 to R-023

ChatGPT (model 6 Luna, Extra High) reviewed commit `02af237`
([response](../reviews/2026-12-22T0003-chatgpt-review-r020-r023/response.md)). It found no error
in any count. It disputed two sentences, both now corrected: the 80 small L-value sums of `R-021`
do not prove analytic rank at least 2 (the test simply cannot decide them), and two of the 38
curves in `R-022` had PARI bound 0 to 4, not 0 or 2. `R-020` and `R-023` are "unclear": the checks
agree, but parts were replays of this project's own code.

A follow-up review of `R-023` (same reviewer, commit `3e73b9c`;
[response](../reviews/2026-12-22T0046-chatgpt-review-r023-magma/response.md)) reran the whole
census with its own PARI/GP code: all 28,720 curves agree with the stored tables. Magma agreed on
a 40-curve sample, controls included.

A third review by the same reviewer (commit `e4de306`;
[response](../reviews/2026-12-22T0145-chatgpt-review-r021-lvalues/response.md)) confirmed `R-021` and
the five later certificates with an independent C sum, and found two gaps in the general L-value
code (floating-point bounds for q and the tail; no underflow guard). Both are fixed, and every
stored certificate was rechecked with the exact bounds.

## 6. Next

- Record the isogenous-curve stage for 151 ≤ m ≤ 250, then L-values and the covering sieve there.
- Continue the (147, 4) audit with the unchecked items above.
