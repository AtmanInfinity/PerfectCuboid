---
cycle: 14
title: Corrected trace curve and withdrawal of R-017 to R-019 (295 exclusions in 101 <= m <= 150, R-020)
date: 2026-12-21
baseline_commit: f2ca276
agents:
  - Claude (Anthropic), model Claude Opus 5.5 (formal review, corrected census, ledger)
  - Google Antigravity, model Gemini Neon High, reasoning High (covering sieve and code, from earlier cycles)
status: COMPUTATIONAL
ledger_ids:
  - R-017
  - R-018
  - R-019
  - R-020
open_fibers_m101_150: 128
search_log_updated: true
prior_cycles_checked: 13
---

# Cycle 14: corrected trace curve, withdrawal of R-017 to R-019, and R-020

- **Date:** 2026-12-21
- **Baseline commit:** `f2ca276`
- **Agents:** Claude (Anthropic), model Claude Opus 5.5; earlier work by Google Antigravity, model
  Gemini Neon High, reasoning High
- **Status:** `COMPUTATIONAL` (`R-020`, novelty `extension`); `R-017`, `R-018`, `R-019` set to
  `GAP-FOUND`

## 1. Headline

Perfect cuboid problem: **OPEN**. For `101 <= m <= 150`, 2,414 of the 2,542 fibers are excluded and
128 are open. These are the same totals that `R-017` published, reached on a partly different set of
fibers. The 2,520 / 22 published in `R-019` is withdrawn.

## 2. What was wrong

Two reviews of the package at commit `7b5cb6d` found the errors (filed in `reports/reviews/`):
`2026-12-20T0006-chatgpt-review-r017-r019` and `2026-12-21T1626-claude-formal-review-r017-r019`.

1. **Trace curve.** The code built
   `E_tr : Y^2 = X(X - (U-V)^2)(X + (U+V)^2)`. The curve in the proof
   ([covering-exclusions](../../docs/math/covering-exclusions.md), Sec. 4.2) is
   `Y^2 = X(X + d(U-V)^2)(X - d(U+V)^2)` with `d = sqfree(2UV)`. The two curves are quadratic twists
   of each other, so they can have different ranks. Every exclusion and L-value on the coded `E_tr`
   is therefore unsupported.
2. **Quadratic Chabauty.** The root finder in `src/covering_qc.py`, `src/t2_qc.py` and
   `src/cross_qc.py` checks only the last three computed coefficients of each p-adic series. That
   does not bound the rest of the series, so the number of p-adic roots is not proved complete.
   Separately, the closed-form local height set fails at `q = 17` on fiber `(107, 84)`, `T = 975`:
   `E_UV` has reduction type `I_4` there and the point reduces to the singular point.

The covering-class sieve itself (`other_classes = 0` on all 423 fibers) and the `E_+`, `E_-`
results passed every check in the formal review.

## 3. What was done

- Reran `src/covering_census.py --etr-only` (corrected in `f2ca276`) on all 423 fibers:
  `data/census/covering_etr_m101_150.csv`. `E_tr` has rank 0 with torsion 4 on 153 fibers. The
  `(-1)`-twist of `E_tr`, added in `f2ca276`, has rank 0 on none. The 131 rows Neon computed in
  `f2ca276` agree with these on every rank flag; that partial file is removed as superseded.
- Kept the three certified L-values on `E_+` and `E_-` that are on the correct curves:
  `(136, 135)`, `(101, 92)`, `(145, 48)`. `src/fiber_status.py` ignores the `E_tr` rows of the old
  L-value files by default.
- Counted with `src/fiber_status.py` (commands in [reproduce](../../docs/reproduce.md)): 2,414
  settled, 128 open. The open list is `data/census/open_fibers_m101_150.csv`; it is identical to the
  list in the formal review.
- Set `R-017`, `R-018`, `R-019` to `GAP-FOUND` with explanations, and recorded the valid
  exclusions as `R-020`.
- Marked all quadratic Chabauty code and data as exploratory. No count uses them.

## 4. R-020 in numbers

| Test on the 423 fibers open after `R-016` | Fibers |
| --- | --- |
| Rank 0 by 2-descent on `E_+` (torsion 8) | 139 |
| Rank 0 by 2-descent on `E_-` (torsion 8) | 117 |
| Rank 0 by 2-descent on `E_tr` (torsion 4) | 153 |
| Excluded by 2-descent (any of the three) | 292 |
| Excluded only by a certified L-value | 3 |
| **Excluded in total** | **295** |
| Open | 128 |

A fiber can be excluded by more than one curve, so the first three rows overlap. Of the 292, 178 also
have a PARI-free certificate from `src/descent_cert.py`.

## 5. Novelty

[2026-12-21-novelty-review-r020](../literature/2026-12-21-novelty-review-r020.md): methods known
[stoll2019], [cipollini2026]; no per-fiber covering exclusions found for `101 <= m <= 150` in the
literature searched. Label `extension`.

## 6. Next

- Certified L-values on the corrected `E_tr` for the open fibers with root number `+1`.
- A proof of completeness for the p-adic root counts, or a different root count (for example a
  Newton-polygon bound on the whole series), before any quadratic Chabauty result is counted.
- An independent review of `R-020`.
