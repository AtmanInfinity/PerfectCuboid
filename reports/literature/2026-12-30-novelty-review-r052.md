---
kind: novelty-review
title: Novelty review of R-052 (56 cycle-30 closures from the joined branch)
date: "2026-12-30"
baseline_commit: "b31fb75"
agents:
  - Claude (Anthropic), model Claude Opus 5.5 (claude-opus-5-5), reasoning setting not shown in its interface; reconciliation session of 2026-12-30
status: COMPUTATIONAL
ledger_ids:
  - R-052
search_log_updated: true
third_party_license_check: not-applicable
---

# Novelty review of R-052

Date: 2026-12-30 (cycle 30, provisional, interim). Continues
[the review of R-049 to R-051](2026-12-30-novelty-review-r049-r051.md), written the same day.

| Result | Verdict | Closest prior work |
| --- | --- | --- |
| R-052: 56 fibers with 151 ≤ m ≤ 300 excluded by proved covering-curve QC (53) and proved cross QC (3), with generators first found through the Magma calculator and checked in PARI | `extension` | Methods [bianchi2020], [bruinstoll2010] and the project's R-032, R-034 and R-048; no per-fiber exclusions with m > 100 other than this project's were found. |

## Searches (2026-12-30)

- OpenAlex, works published in 2026 and sorted newest first, five wordings ("perfect cuboid";
  "Euler brick" with elliptic, Chabauty, fiber or fibre; "perfect Euler brick"; "rational cuboid" with
  elliptic, descent or Chabauty; perfect box or perfect cuboid with census, fiber, fibre or master
  tuple): 87 works, the newest 15 read by title and the one new to the project's record by its
  abstract. Nothing new since the review of R-049 to R-051: Ercan (2026-12-28) and Sun (2026-12-27)
  were already noted there; the other recent hits are general essays, Zenodo notes without fiber
  results, or this project's own record.

## Verdict

The 56 exclusions were not found in the literature searched: `extension`, with no priority claimed.
The methods are those of R-049 and R-048; what is new is only which fibers they reach, because
generators of the quotient curves were found by 4-descent through the Magma calculator
[bosma1997]. Each point is checked on its curve, shown to have infinite order and saturated in
PARI before use, so no step of the exclusion depends on Magma or on GRH.
