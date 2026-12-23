---
kind: novelty-review
title: Novelty review of result R-029 (certified L-values on the six largest test curves, 101 <= m <= 150)
date: 2026-12-22
baseline_commit: 9f11dc5
agents:
  - Claude (Anthropic), model Claude Opus 5.5, literature check and review
status: COMPUTATIONAL
ledger_ids:
  - R-029
search_log_updated: true
third_party_license_check: not-applicable
---

# Novelty review of result R-029

Date: 2026-12-22. Produced by Claude (Anthropic), model Claude Opus 5.5. Continues the review of
R-025 (same day); not an exhaustive priority search.

| Result | Verdict | Closest prior work |
| --- | --- | --- |
| R-029 (certified L(E, 1) ≠ 0 on E₋ of (127, 106) and E₊ of (149, 142); 2,423 of 2,542 fibers with 101 ≤ m ≤ 150 excluded, 119 open, 109 with Magma) | `extension` | Certified central L-values [cremona1997], with rank 0 by [bcdt2001], [grosszagier1986], [kolyvagin1988]; per-fiber results for m ≤ 100 [peschmann2026b], [cipollini2026]; this project's Magma descents on the same two fibers (`R-022`). |

**Method** known. **Data:** the web search of 2026-12-22 for R-028 found no per-fiber results for
101 ≤ m ≤ 150 besides this project's. Label `extension`; public text says "not found in the
literature searched". The two fibers were excluded before only conditionally (Magma, `R-022`); the
two methods agree on them.
