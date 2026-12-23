---
kind: novelty-review
title: Novelty review of result R-032 (covering-curve quadratic Chabauty with proved root counts, 101 <= m <= 150)
date: 2026-12-23
baseline_commit: 3d7f191
agents:
  - Claude (Anthropic), model Claude Opus 5.5, literature check and review
status: COMPUTATIONAL
ledger_ids:
  - R-032
search_log_updated: true
third_party_license_check: not-applicable
---

# Novelty review of result R-032

Date: 2026-12-23. Produced by Claude (Anthropic), model Claude Opus 5.5. Built on the review of
`R-019` ([2026-12-19-novelty-review-r019.md](2026-12-19-novelty-review-r019.md)) and the
[reconciliation of the same day](2026-12-23-novelty-reconciliation.md); not an exhaustive priority
search. Sources are cited by key from [`references.bib`](references.bib).

| Result | Verdict | Closest prior work |
| --- | --- | --- |
| R-032 (59 fibers with 101 ≤ m ≤ 150 excluded by bielliptic quadratic Chabauty on a covering curve, with proved root counts and a Mordell–Weil sieve; 2,487 of 2,542 excluded, 55 open) | `extension` | Bielliptic quadratic Chabauty [bianchi2020], [bianchipadurariu2022]; Mordell–Weil sieve [bruinstoll2010]; covering curves and per-fiber results for m ≤ 100 [cipollini2026], [peschmann2026b]; this project's withdrawn `R-019`. |

**Method** known: the steps are those of the cited works; what is this project's own is the choice of
2-torsion translates on the three covering curves and the proved root counts written for them
(`docs/math/covering-qc-root-counts.md`). **Data:** an alphaXiv search on 2026-12-23 (perfect cuboid,
quadratic Chabauty, bielliptic; newest first) found again the Peschmann and Cipollini papers, the
Asiryan preprints and [bianchipadurariu2022], and one item new to the record, [finnerty2026]
(quadratic Chabauty experiments on bielliptic modular curves in the LMFDB), which is context for the
method and treats no cuboid fiber. No per-fiber results for m > 100 were found besides this
project's. Label `extension`; public text says "not found in the literature searched".
