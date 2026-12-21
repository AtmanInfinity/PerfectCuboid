---
kind: novelty-review
title: Novelty review of result R-020 (corrected covering-class exclusions on 101 <= m <= 150)
date: 2026-12-21
baseline_commit: f2ca276
agents:
  - Claude (Anthropic), model Claude Opus 5.5, literature check and review
status: COMPUTATIONAL
ledger_ids:
  - R-020
search_log_updated: true
third_party_license_check: unlicensed-cite-only-no-import
---

# Novelty review of result R-020

Date: 2026-12-21. Produced by Claude (Anthropic), model Claude Opus 5.5. A selective review that
builds on the searches already logged for `R-017` to `R-019` in [`search-log.md`](search-log.md)
(2026-12-18 and 2026-12-19), plus two new web searches on 2026-12-21. It is not an exhaustive
priority search.

## Summary

| Result | Verdict | Closest prior work |
| --- | --- | --- |
| R-020 (295 fibers with `101 <= m <= 150` excluded by the covering-class sieve with corrected trace curves and certified L-values; 2,414 of 2,542 settled, 128 open) | `extension` | Diagonal genus-5 coverings [stoll2019]; the same covering method and certified central L-values applied to all fibers with `m <= 100` [cipollini2026], [cipollinipkg2026]; the fibers with `m <= 100` settled by elliptic quotients [peschmann2026b]; L-value certification [cremona1997], [bcdt2001], [grosszagier1986], [kolyvagin1988]. |

## Method and data

- **Method (`known`).** The covering curves `E_+`, `E_-` and the `Q(i)`-trace curve follow
  [stoll2019] and [cipollini2026] (Sec. 2). The correction made here, the `sqfree(2UV)` quadratic
  twist in the rational model of the trace curve, is a step in that derivation, not a new method.
  The anti-trace step (the `(-1)`-twist of the trace curve, docs/math/covering-exclusions.md,
  Sec. 4.2) is a standard use of the eigenspaces of complex conjugation on `E(Q(i))`
  [silverman2009]; in this census it settles no fiber.
- **Data (`extension`).** In the literature searched we did not find per-fiber covering-class
  exclusions for `101 <= m <= 150`. [cipollini2026] stops at `m <= 100`, and [peschmann2026b] names
  `max(m, n) > 100` as not addressed.

## Searches on 2026-12-21

1. Web search "perfect cuboid fibers m > 100 covering curves elliptic rank exclusion 2026": found
   [peschmann2026b] (arXiv:2604.28072), Peschmann's 2026 papers arXiv:2604.09328 and
   arXiv:2605.00573, and Asiryan, arXiv:2610.10643; none gives per-fiber results beyond `m <= 100`.
2. Web search "Cipollini perfect cuboid 968 fibers arXiv 2609.14526": the abstract of
   [cipollini2026] confirms the range `m <= 100`.

The package [cipollinipkg2026] has no licence. It is cited only; no code, data or proof text was
imported.

## Verdict

`R-020` keeps the label `extension`: known methods, applied to a range where we found no published
per-fiber results. Public text says "not found in the literature searched", never "first".
