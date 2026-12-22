---
kind: novelty-review
title: Novelty review of result R-024 (isogenous curves on the fibers with 151 <= m <= 250)
date: 2026-12-22
baseline_commit: fb4f8ca
agents:
  - Claude (Anthropic), model Claude Opus 5.5, literature check and review
status: COMPUTATIONAL
ledger_ids:
  - R-024
search_log_updated: true
third_party_license_check: not-applicable
---

# Novelty review of result R-024

Date: 2026-12-22. Produced by Claude (Anthropic), model Claude Opus 5.5. Builds on the searches for
R-015 (2026-12-17) and R-023 (2026-12-21); not an exhaustive priority search.

| Result | Verdict | Closest prior work |
| --- | --- | --- |
| R-024 (2-descent on curves isogenous to the factor curves: 990 more of the 8,125 fibers with 151 ≤ m ≤ 250 excluded, 2,112 open) | `extension` | Higher 2-isogeny descent for m ≤ 100 [cipollini2026]; the same isogenous-curve test for 101 ≤ m ≤ 150 in this project (`R-015`); aggregate rank-zero counts over face ratios [degrey2024], [carrotrakko2026]. |

**Method** known: rank is an isogeny invariant, and the test is the one of `R-015`. **Data:** in the
literature searched we found no per-fiber list for 151 ≤ m ≤ 250. Label `extension`; public text
says "not found in the literature searched".
