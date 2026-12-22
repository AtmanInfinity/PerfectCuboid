---
kind: novelty-review
title: Novelty review of result R-023 (five factor curves on the fibers with 151 <= m <= 250)
date: 2026-12-21
baseline_commit: ad2c819
agents:
  - Claude (Anthropic), model Claude Opus 5.5, literature check and review
status: COMPUTATIONAL
ledger_ids:
  - R-023
search_log_updated: true
third_party_license_check: not-applicable
---

# Novelty review of result R-023

Date: 2026-12-21. Produced by Claude (Anthropic), model Claude Opus 5.5. Builds on the searches for
R-012 to R-014 (2026-12-17) and on [the literature update of 2026-12-21](2026-12-21-literature-update-methods.md);
not an exhaustive priority search.

| Result | Verdict | Closest prior work |
| --- | --- | --- |
| R-023 (2-descent on the five factor curves: 5,023 of the 8,125 fibers with 151 ≤ m ≤ 250 excluded, 3,102 open) | `extension` | The same curves and test for m ≤ 100 [drew2apps2026], [peschmann2026b]; aggregate rank-zero counts over face ratios with p ≤ 1000 [degrey2024] and p ≤ 200 [carrotrakko2026]; this project's E3 certificates on 127 of these fibers (R-012). |

**Method** known (2-descent with the torsion argument of
[face-exclusion](../../docs/math/face-exclusion.md)). **Data:** the earlier work reports aggregate
counts over face ratios, not a per-fiber table for this range; in the literature searched we found
no per-fiber list for 151 ≤ m ≤ 250. Label `extension`; public text says "not found in the
literature searched".
