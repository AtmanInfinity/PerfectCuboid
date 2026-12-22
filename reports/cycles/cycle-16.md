---
cycle: 16
title: Validation of the Magma descents, methods register, replay of an off-repository argument
date: 2026-12-21
baseline_commit: 226732c
agents:
  - Claude (Anthropic), model Claude Opus 5.5 (validation, register, replay)
status: CONDITIONAL
ledger_ids:
  - R-021
  - R-022
open_fibers_m101_150: 126
search_log_updated: false
prior_cycles_checked: 15
---

# Cycle 16: checking the Magma results, and a register of every method tried

- **Date:** 2026-12-21
- **Baseline commit:** `226732c`
- **Agent:** Claude (Anthropic), model Claude Opus 5.5
- **Status:** no new exclusions; `R-022` stays `CONDITIONAL`, with stronger checks recorded

## 1. Headline

Perfect cuboid problem: **OPEN**. Counts unchanged: 2,416 of 2,542 fibers excluded for
101 ≤ m ≤ 150, 126 open; 110 open if the Magma results of `R-022` are accepted.

## 2. Can the Magma results be checked in Lean?

Not today. A rank bound from higher descent rests on the injection of E(Q)/2E(Q) into a Selmer
group and on facts about 2-coverings over number fields, none of which is in Mathlib. First
2-descent certificates have been checked in Lean elsewhere for small fibers [yachi2026], at a
cost of several GB of memory per fiber; higher descents are further off. The method is recorded as
a long-term item in the [methods register](../../docs/methods.md). This cycle used three other
checks instead.

## 3. Checks of the Magma descent (R-022)

1. **Known answers from the LMFDB** [lmfdb2026]: the same Magma method on 32 curves with full
   rational 2-torsion and a rank recorded in the database
   (`tools/validate_magma_descent.py`, `data/census/magma_validation_lmfdb.csv`). Twenty have rank 0
   and a Tate–Shafarevich group of order 16, so PARI's `ellrank` can only say "0 or 2"; Magma gives
   0 on all twenty. On the 12 curves of rank 1 it gives 1. Every bound equals the recorded rank,
   and none is below it.
2. **Isogenous curves** (`tools/check_magma_isogenous.py`): rank is the same across an isogeny
   class. The descent was run on all 75 other curves in the classes of the 19 rank-0 curves. Each
   of the 19 classes has at least one other curve with bound 0.
3. **Point search** (PARI `ellrank`, effort 5): no point of infinite order on any of the 19 curves.
   A point would have refuted the result.

All three are consistent with `R-022`. It stays `CONDITIONAL` because every bound still comes from
one closed-source system.

## 4. Methods register

[docs/methods.md](../../docs/methods.md) lists every method tried or proposed by Claude, Neon
(Antigravity) and Luna (ChatGPT), with its status and next test. The highest-priority item is
Luna's pair quadratic Chabauty argument for (147, 4) (off-repository Cycle 28): unlike the withdrawn
`R-019`, it states an explicit bound for all omitted series coefficients. Its saved checks were
replayed here unchanged, from a fresh copy: 96 finite-field witnesses, 48 local-height comparisons,
the sieve (304 survivors, all second coefficients 0 mod 19³), the boundary series and the 19-adic
height agreement all reproduce. A replay is not a review: the bad-prime local heights and the
boundary-disk argument still need an independent check against published examples before
(147, 4) can count.

## 5. Certified L-values (R-021, continued)

The run continued to 82 of its 125 curves (conductors up to 3.36 × 10^15): no further certificate;
the other 80 sums are numerically zero. The remaining 43 curves resume later.

## 6. Next

- Independent review of the (147, 4) argument, then positive controls for the rebuilt p-adic layer.
- Finish the L-value run.
- Look for a second open implementation of higher 2-isogeny descent, to lift `R-022`'s condition.
