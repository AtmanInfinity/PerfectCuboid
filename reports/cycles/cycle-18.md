---
cycle: 18
title: Covering classes on 151 <= m <= 250 (R-026)
date: 2026-12-22
baseline_commit: 1e66470
agents:
  - Claude (Anthropic), model Claude Opus 5.5 (census, ledger)
status: COMPUTATIONAL
ledger_ids:
  - R-026
open_fibers_m101_150: 121
search_log_updated: true
prior_cycles_checked: 17
---

# Cycle 18: covering classes on the next range

- **Date:** 2026-12-22
- **Baseline commit:** `1e66470`
- **Agent:** Claude (Anthropic), model Claude Opus 5.5
- **Status:** `R-026` `COMPUTATIONAL`, novelty `extension`

## 1. Headline

Perfect cuboid problem: **OPEN**. In 151 ≤ m ≤ 250 the covering-class test settles 1,418 more fibers:
**7,431 of 8,125 excluded, 694 open.** 101 ≤ m ≤ 150 is unchanged (2,421 excluded, 121 open; 109 if
the Magma results of `R-022` are accepted).

## 2. Covering classes (R-026)

A timed sample of 20 random open fibers took about 1.4 s per fiber and settled 14, so the whole
list of 2,112 was run with `src/covering_census.py` (47 minutes), then the trace curves again with
`--etr-only` (31 minutes). Neither run had a timeout or an error.

- Every fiber has other_classes = 0, so only the identity and infinity classes remain.
- 1,418 fibers have E_+, E_- (torsion 8) or E_tr (torsion 4) of rank 0 by 2-descent over the isogeny
  class: 669 via E_+, 640 via E_-, 673 via E_tr (322 only via E_tr). 887 are also certified
  PARI-free by `src/descent_cert.py`. The (-1)-twist of E_tr settles none, as in 101 ≤ m ≤ 150.
- The two runs agree on the trace curves for every fiber.

## 3. Reviews

A package for an external review of `R-024`, `R-025` and the L-value code changes of Cycle 17 was
prepared (`review-package-2026-12-22T1437Z.zip`); no reply yet. Reviews are not gates.

## 4. Next

- Certified L-values on the covering and pair curves of the 694 open fibers with 151 ≤ m ≤ 250, as
  `R-016`, `R-021` and `R-025` did for 101 ≤ m ≤ 150; most conductors there exceed what `src/lcert`
  covers, so the first step is to count how many curves are in reach.
- For 101 ≤ m ≤ 150: the queued methods in `docs/methods.md`.
