---
kind: novelty-review
title: Novelty review of result R-030 (certified L-values on E_2b, 101 <= m <= 150)
date: 2026-12-23
baseline_commit: "4078237"
agents:
  - Claude (Anthropic), model Claude Opus 5.5, literature check and review
status: COMPUTATIONAL
ledger_ids:
  - R-030
search_log_updated: true
third_party_license_check: not-applicable
---

# Novelty review of result R-030

Date: 2026-12-23. Produced by Claude (Anthropic), model Claude Opus 5.5. Continues the reviews of
R-028 and R-029 (2026-12-22); not an exhaustive priority search.

| Result | Verdict | Closest prior work |
| --- | --- | --- |
| R-030 (certified L(E_2b, 1) ≠ 0 on fibers with 101 ≤ m ≤ 150; counts in the ledger entry) | `extension` | E_2b is de Grey, Gibbs and Helm's curve EF2, whose rank 0 excludes the fiber [degrey2024]; certified central L-values [cremona1997] with rank 0 by [bcdt2001], [grosszagier1986], [kolyvagin1988]; L-values used for rank 0 on other cuboid fiber curves for m ≤ 100 [peschmann2026b], [cipollini2026]. |

**Method** known. **Data:** the web search of 2026-12-23 (perfect cuboid, EF2, rank zero, L-value)
found again [degrey2024], [peschmann2026b] and [cipollini2026], and no per-fiber results for
101 ≤ m ≤ 150 besides this project's. Label `extension`; public text says "not found in the
literature searched".

The parity theorem used for the triage of the open fibers [dokchitser2010, Theorem 1.4] is a known
theorem; the triage itself (docs/math/parity-triage.md) is a ranking of work, not a result.
