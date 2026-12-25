---
kind: novelty-review
title: Novelty review of results R-035 (independent re-proof of most fibers with m <= 100) and R-036 (six more fibers with 151 <= m <= 250)
date: 2026-12-25
baseline_commit: "5139c40"
agents:
  - Claude (Anthropic), model Claude Opus 5.5, literature check and review
status: COMPUTATIONAL
ledger_ids:
  - R-035
  - R-036
search_log_updated: true
third_party_license_check: open-license-verified
---

# Novelty review of results R-035 and R-036

Date: 2026-12-25. Produced by Claude (Anthropic), model Claude Opus 5.5. Continues the reviews of
R-033 and R-034; not an exhaustive priority search.

| Result | Verdict | Closest prior work |
| --- | --- | --- |
| R-035 (1,134 of the 1,213 fibers with m ≤ 100 that this project had not re-proved are excluded again with this project's own code: 1,096 by pair curves, E_2b, isogenous curves and covering classes, 38 by certified L-values; 79 rest on the literature alone) | `reproduction` (review verdict `known`) | Every fiber with m ≤ 100 is already settled: [peschmann2026a]–[peschmann2026c] (1,072 fibers) and [cipollini2026] (the other 968). |
| R-036 (six more fibers with 151 ≤ m ≤ 250 excluded by certified L-values; 7,580 of 8,125 excluded, 545 open) | `extension` | The method of R-027 to R-033 [cremona1997], [bcdt2001], [grosszagier1986], [kolyvagin1988]; no per-fiber results for m > 100 besides this project's. |

**R-035 is not new mathematics.** Each of these fibers was already shown to contain no perfect
cuboid by Peschmann and by Cipollini. What R-035 adds is an independent check: the same tests that
this project uses for m > 100, run on a list of fibers taken from the project's own census, with no
code or data taken from those papers or from the unlicensed archive `mrricky22/968-fibers` (cited
only). The two machines that ran the tests gave the same tables, row for row. No fiber contradicts the
published results; a contradiction would have meant a rational point, and none was found. Public text
must call R-035 an independent reproduction, never a new exclusion.

**R-036** uses the method of R-033 unchanged on 56 more of the large curves; the web search of
2026-12-23 and the alphaXiv search for R-032 found no per-fiber results for m > 100 besides this
project's. Label `extension`; public text says "not found in the literature searched".

**Licences and credit.** smalljac is GPL-2.0-or-later [smalljac2008], [kedlayasutherland2008]; its
genus-1 sources are vendored unchanged in `src/vendor/smalljac/` with their licence and linked only
into `src/lcert/sjgen.c`, which is GPL-2.0-or-later too. ratpoints 3.2.0 is LGPL-2.1 [ratpoints2026]
and runs as a separate program. Both were checked for retraction or correction on 2026-12-25 (OpenAlex:
the Kedlaya–Sutherland paper resolves to its ANTS-VIII version, not retracted).
