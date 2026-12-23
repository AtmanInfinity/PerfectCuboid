---
kind: novelty-review
title: Novelty review of result R-033 (certified L-values on 151 <= m <= 250, fourth batch)
date: 2026-12-23
baseline_commit: "ca1717a"
agents:
  - Claude (Anthropic), model Claude Opus 5.5, literature check and review
status: COMPUTATIONAL
ledger_ids:
  - R-033
search_log_updated: true
third_party_license_check: not-applicable
---

# Novelty review of result R-033

Date: 2026-12-23. Produced by Claude (Anthropic), model Claude Opus 5.5. Continues the reviews of
R-031 and R-032; not an exhaustive priority search.

| Result | Verdict | Closest prior work |
| --- | --- | --- |
| R-033 (certified L(E, 1) ≠ 0 on 4 more curves, 4 more of the 8,125 fibers with 151 ≤ m ≤ 250 excluded, 551 open) | `extension` | Certified central L-values [cremona1997], with rank 0 by [bcdt2001], [grosszagier1986], [kolyvagin1988]; per-fiber results for m ≤ 100 [peschmann2026b], [cipollini2026]; this project's earlier batches (`R-027`, `R-028`, `R-031`). |

**Method** known. **Data:** the alphaXiv search of the same day (perfect cuboid, quadratic Chabauty,
bielliptic; newest first; see the review of `R-032`) and the web search for `R-031` found no per-fiber
results for m > 100 besides this project's. Label `extension`; public text says "not found in the
literature searched".
