---
kind: novelty-review
title: Novelty review of result R-034 (covering-curve quadratic Chabauty on eight more fibers with 101 <= m <= 150)
date: 2026-12-24
baseline_commit: "5139c40"
agents:
  - Claude (Anthropic), model Claude Opus 5.5, literature check and review
status: COMPUTATIONAL
ledger_ids:
  - R-034
search_log_updated: true
third_party_license_check: open-license-verified
---

# Novelty review of result R-034

Date: 2026-12-24. Produced by Claude (Anthropic), model Claude Opus 5.5. Continues the review of
R-032; not an exhaustive priority search.

| Result | Verdict | Closest prior work |
| --- | --- | --- |
| R-034 (eight more fibers with 101 ≤ m ≤ 150 excluded by covering-curve quadratic Chabauty, six of them with generators found by 4-descent and ratpoints; 2,495 of 2,542 excluded, 47 open) | `extension` | Bielliptic quadratic Chabauty [bianchi2020], [bianchipadurariu2022]; the sieve [bruinstoll2010]; 4-descent [cfoss2008], [cfoss2015] as run in Magma [bosma1997]; ratpoints [ratpoints2026]; covering curves for m ≤ 100 [cipollini2026]; this project's `R-032`. |

**Method** known: the same proved run as `R-032`; only the generators of eight quotient curves are
new, found by 4-descent and point search on two-covers. Each point is checked again on its curve and
saturated in PARI, so the Magma and ratpoints runs supply a point and nothing else. **Data:** a web
search of arXiv on the same day and the searches of 2026-12-23 found no per-fiber results for m > 100
besides this project's. Label `extension`; public text says "not found in the literature searched".

**Licences.** ratpoints 3.2.0 is LGPL-2.1 and was run as a separate program; no code from it is in
the repository. The Magma calculator was used under its free online terms; it is cited as its makers
ask [bosma1997].
