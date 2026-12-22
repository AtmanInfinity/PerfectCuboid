---
kind: novelty-review
title: Novelty review of result R-027 (certified L-values on 151 <= m <= 250, first batch)
date: 2026-12-22
baseline_commit: ea336e3
agents:
  - Claude (Anthropic), model Claude Opus 5.5, literature check and review
status: COMPUTATIONAL
ledger_ids:
  - R-027
search_log_updated: true
third_party_license_check: not-applicable
---

# Novelty review of result R-027

Date: 2026-12-22. Produced by Claude (Anthropic), model Claude Opus 5.5. Continues the reviews of
R-025 and R-026 (both 2026-12-22); not an exhaustive priority search.

| Result | Verdict | Closest prior work |
| --- | --- | --- |
| R-027 (certified L(E, 1) ≠ 0 on 101 curves, 97 more of the 8,125 fibers with 151 ≤ m ≤ 250 excluded, 597 open) | `extension` | Certified central L-values [cremona1997], with rank 0 by [bcdt2001], [grosszagier1986], [kolyvagin1988]; L-value certificates for m ≤ 100 [peschmann2026b]; this project's runs on 101 ≤ m ≤ 150 (`R-016`, `R-021`, `R-025`). |

**Method** known. **Data:** in the literature searched we found no per-fiber results for
151 ≤ m ≤ 250. Label `extension`; public text says "not found in the literature searched".
