---
cycle: 21
title: 48 more fibers with m <= 100 re-proved (R-037), three more fibers with 151 <= m <= 250 (R-038), and the census in bands of 100
date: 2026-12-25
baseline_commit: "3485002"
agents:
  - Claude (Anthropic), model Claude Opus 5.5 (L-values, generator search, covering-curve QC, ledger, figures)
status: COMPUTATIONAL
ledger_ids:
  - R-037
  - R-038
open_fibers_m101_150: 45
search_log_updated: true
prior_cycles_checked: 20
---

# Cycle 21: nearly all of m ≤ 100, and the census in bands of 100

- **Date:** 2026-12-25
- **Baseline commit:** `3485002`
- **Agent:** Claude (Anthropic), model Claude Opus 5.5
- **Status:** `R-037` `COMPUTATIONAL`, novelty `reproduction`; `R-038` `COMPUTATIONAL`, novelty `extension`

## 1. Headline

Perfect cuboid problem: **OPEN**.

- **m ≤ 100 (no new exclusions).** Of the 79 fibers that `R-035` left to the literature, 48 are
  re-proved: 5 by certified L-values and 43 by covering-curve quadratic Chabauty. **2,009 of 2,040**
  fibers with m ≤ 100 are now checked by the project's own code; 31 are not yet.
- **151 ≤ m ≤ 250.** Three more fibers excluded by certified L-values (`R-038`): **7,583 of 8,125**
  excluded, 542 open.
- **The census is now kept in bands of 100** (2–100, 101–200, 201–300), the same unit as the
  literature's m ≤ 100: 101–200, 5,833 of 6,116 excluded and 283 open; 201–300, computed up to
  m = 250, 4,247 of 4,551 excluded, 304 open and 5,574 not started.

## 2. The m ≤ 100 runs (R-037)

The L-value run of `R-035` finished: of its last 8 curves, 5 certify (`E_2b` on (65, 48),
(69, 22), (74, 3), (86, 9), (97, 24)); the large sums on (49, 48), (70, 19) and (95, 26) are too
small to certify. A rank scan of the 75 fibers left found a covering curve with two rank-1 quotients
on 49 of them. Missing generators came from 4-descent on the free Magma calculator (39 of 43 curves
in 34 minutes) and, on the second machine, from ratpoints; only the points are used, each checked
and saturated in PARI. The proved run (`src/covering_qc_proved.py --candidates`) excluded 43 fibers;
the nine first found on the second machine were rerun here with identical rows, and the bad-prime
local sets of all 43 families hold with nothing outside them. The last two fibers, (83, 54) and (94, 71), ran last in a separate
process: (94, 71) is excluded (on X_pm at p = 59), (83, 54) is not. Of the 31 fibers left, 25 have no
covering curve with two quotients known to have rank 1 (on 4 of them a quotient's rank is not yet
decided), so this method cannot reach them as it stands.

## 3. Three more fibers with 151 ≤ m ≤ 250 (R-038)

Nine more of the large curves of `R-028`'s run: L(E, 1) ≠ 0 certified on (228, 109) (`E_UV`),
(249, 100) (`E_+`) and (197, 166) (`E_-`).

## 4. Tools and figures

- `tools/build_status.py` writes the status tables of every range from the inputs of its count test;
  `tools/make_site_figures.py` now draws a progress chart by band and one map per band (larger, with
  the bins not yet started in light grey).
- `tools/release_check.py` reports, before each push, whether the unreleased work holds a `new` or
  `extension` result.
- `src/modular_scan.py`: no divisibility condition mod q beyond the ten already proved in Lean, for
  every prime q ≤ 997 and prime power ≤ 150.

## 5. Checks

`tests/test_r037_counts.py` and `tests/test_r038_counts.py` reproduce the counts and lists;
`tests/test_lcert_exact_bounds.py` rechecks the new certificates with exact bounds;
`python3 tools/check_all.py` passes.

## 6. Next

The 31 fibers with m ≤ 100 not yet re-proved (other methods for the 25 the covering-curve route cannot
reach yet); quadratic Chabauty on 151 ≤ m ≤ 250; the band 251–300.
