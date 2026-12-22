---
kind: novelty-review
title: Novelty review of results R-021 and R-022 (certified L-values and higher descent on the open fibers)
date: 2026-12-21
baseline_commit: 0ccbced
agents:
  - Claude (Anthropic), model Claude Opus 5.5, literature check and review
status: CONDITIONAL
ledger_ids:
  - R-021
  - R-022
search_log_updated: true
third_party_license_check: unlicensed-cite-only-no-import
---

# Novelty review of results R-021 and R-022

Date: 2026-12-21. Produced by Claude (Anthropic), model Claude Opus 5.5. Selective review built on
the searches logged on 2026-12-18, 2026-12-19 and 2026-12-21 in [`search-log.md`](search-log.md),
including [the literature update of 2026-12-21](2026-12-21-literature-update-methods.md). Not an
exhaustive priority search.

| Result | Verdict | Closest prior work |
| --- | --- | --- |
| R-021 (certified L(E, 1) ≠ 0 on E_- for (109, 84) and on E_UV for (144, 137)) | `extension` | Certified central L-values [cremona1997], [bcdt2001], [grosszagier1986], [kolyvagin1988]; the same use for fibers with m ≤ 100 [peschmann2026b], [cipollini2026]. |
| R-022 (rank bound 0 from higher 2-power isogeny descent on 19 curves, 18 fibers; conditional on Magma) | `extension` | Higher descents on curves with a rational 2-torsion point [fisher2015], implemented in Magma [bosma1997]; used by Cipollini for fibers with m ≤ 100 [cipollini2026]. |

**Methods** are known. **Data:** in the literature searched we found no per-fiber results for
101 ≤ m ≤ 150 by anyone else, so both results keep the label `extension`. Cipollini's package
[cipollinipkg2026] has no licence and is cited only; nothing was imported from it.
