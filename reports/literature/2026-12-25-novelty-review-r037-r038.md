---
kind: novelty-review
title: Novelty review of results R-037 (47 more fibers with m <= 100 re-proved) and R-038 (three more fibers with 151 <= m <= 250)
date: 2026-12-25
baseline_commit: "3485002"
agents:
  - Claude (Anthropic), model Claude Opus 5.5, literature check and review
status: COMPUTATIONAL
ledger_ids:
  - R-037
  - R-038
search_log_updated: true
third_party_license_check: open-license-verified
---

# Novelty review of results R-037 and R-038

Date: 2026-12-25. Produced by Claude (Anthropic), model Claude Opus 5.5. Continues the review of
R-035 and R-036 of the same day; the literature found there is unchanged, so no new search was run.

| Result | Verdict | Closest prior work |
| --- | --- | --- |
| R-037 (47 of the 79 fibers with m ≤ 100 that R-035 left to the literature are excluded again with this project's own code: 5 by certified L-values, 42 by covering-curve quadratic Chabauty with proved root counts; 2,008 of 2,040 now re-proved, 32 left) | `reproduction` (review verdict `known`) | Every fiber with m ≤ 100 is settled in [peschmann2026a]–[peschmann2026c] and [cipollini2026]. The method is that of R-032 and R-034 [bianchi2020], [bruinstoll2010]. |
| R-038 (three more fibers with 151 ≤ m ≤ 250 excluded by certified L-values; 7,583 of 8,125 excluded, 542 open) | `extension` | The method of R-027 to R-036 [cremona1997], [bcdt2001], [grosszagier1986], [kolyvagin1988]; no per-fiber results for m > 100 besides this project's. |

**R-037 is not new mathematics**: it is an independent check of published results, by the
project's own code and data, with no code or data taken from those papers or from the cite-only
archive `mrricky22/968-fibers`. The generators were found by 4-descent on the free Magma
calculator and by ratpoints on another machine; only the points are used, each checked on its curve,
of infinite order and saturated in PARI, so Magma does not enter the result [bosma1997]. Nine of
the 42 quadratic Chabauty exclusions were first found on the second machine and rerun here with
identical rows. Public text calls R-037 a reproduction.

**R-038** uses the method of R-036 unchanged on nine more large curves. Label `extension`;
public text says "not found in the literature searched".
