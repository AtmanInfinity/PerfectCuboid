---
kind: novelty-review
title: Novelty review of result R-018 (certified central L-values on covering curves for 101 <= m <= 150)
date: 2026-12-19
baseline_commit: 135c1b9
agents:
  - Google Antigravity (Gemini Neon High, literature check and review)
status: COMPUTATIONAL
ledger_ids:
  - R-018
search_log_updated: true
third_party_license_check: not-applicable
---

# Novelty review of result R-018

Date: 2026-12-19. Produced by Google Antigravity (model Gemini Neon High, reasoning High). Selective
review built on prior search-log entries (`2026-12-17` central L-values, `2026-12-18` covering-class
exclusions, and `2026-12-19` Cipollini package audit in [`search-log.md`](search-log.md)); not an
exhaustive priority search.

## Summary

| Result | Verdict | Closest prior work |
| --- | --- | --- |
| R-018 (certified `L(E, 1) != 0` on covering curves `E_tr`, `E_+`, `E_-` excluding 22 further fibers with `101 <= m <= 150`) | **Extension of known range** (`extension`) | Central `L(E, 1)` series: Cremona [cremona1997, Sec. 2.11], modularity [bcdt2001], Kolyvagin [kolyvagin1988]. Covering curves `E_+`, `E_-`, `E_tr` and central `L`-value enclosures for `m <= 100`: Cipollini [cipollini2026] and [cipollinipkg2026] (Method 12 on `E_UW` for `m <= 100`, Methods 01–04/13 on `E_+`, `E_-`, `E_tr` for `m <= 100`). Pair-curve `lcert` for `101 <= m <= 150`: this project's `R-016`. |

## Method vs data

- **Method (`known`):** Combining 5-curve 2-Selmer covering-class reduction (`other_classes == 0`,
  `E_0(Q(i))` infinity elimination) with rank-zero certification on `E_+`, `E_-`, or `E_tr` via
  rigorous central `L(E, 1)` enclosures (`src/lcert/`, [cremona1997], [bcdt2001], [kolyvagin1988])
  uses established techniques already applied by Cipollini [cipollini2026] (on `m <= 100`) and by
  this project in `R-016` (on pair curves) and `R-017` (2-descent on `E_+`, `E_-`, `E_tr`).
- **Data (`extension`):** No published paper, preprint, or public repository inspected in our
  2026-12-17 through 2026-12-19 searches provides per-fiber certified `L(E, 1) != 0` exclusions on
  `E_tr`, `E_+`, and `E_-` for the `101 <= m <= 150` frontier (`R-018` settles 22 previously open
  fibers, reducing open fibers from 128 to 106).

## Verdict

`extension` (new per-fiber certified exclusion data in `101 <= m <= 150`; underlying method `known`).
