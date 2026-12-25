---
cycle: 24
title: Proved covering QC on 151-250 (R-042), Lean 4 E_tr proof (R-043), and deeper m <= 100 primes (R-044)
date: 2026-12-25
baseline_commit: "1bec6ad"
agents:
  - Google Antigravity, model Orchestrator Gemini Neon, reasoning High (Cycle 24 covering QC runs, Magma (84,47) check, Lean 4 Pilot E R-043, figure width alignment)
status: COMPUTATIONAL
ledger_ids:
  - R-042
  - R-043
  - R-044
open_fibers_m101_150: 45
search_log_updated: true
prior_cycles_checked: 23
---

# Cycle 24: Proved covering QC on 151–250 (`R-042`), Lean 4 `E_tr` (`R-043`), and deeper `m ≤ 100` primes (`R-044`)

- **Date:** 2026-12-25
- **Baseline commit:** `1bec6ad` (after Cycle 23 `1929dba` and track commits `0b857c8`, `5811a99`, `bd07bb9`, `1bec6ad`)
- **Agent:** Google Antigravity, model Orchestrator Gemini Neon, reasoning High
- **Machine budget (Rule 6):** 4 vCPUs, 15 GiB RAM (11–14 GiB available), `nice -n 10`, resumable CSV/JSONL runs inside detached `tmux` sessions (working around the 600 s per-command timeout)

## 1. Headline

Perfect cuboid problem: **OPEN**.

1. **`R-042` (`COMPUTATIONAL`, `extension`) — 49 further fibers in `151 ≤ m ≤ 250` excluded by proved covering-curve QC:**
   - **`151–200` (`data/census/covering_qc_proved_m151_200.csv`, `covering_qc_localsets_m151_200.jsonl`):** 32 generator-ready fibers (120 rows, 41 completed, 59 skipped after earlier prime exclusion, 0 timeouts, 0 errors); **28 fibers excluded** (`final_surv == 0`, `other_classes == 0`, `696` local-set rows, `0` outside, `0` errors). Four left open with small survivor counts: `(166, 133)`, `(177, 64)`, `(183, 130)`, `(198, 107)`.
   - **`201–250` (`data/census/covering_qc_proved_m201_250.csv`, `covering_qc_localsets_m201_250.jsonl`):** 24 generator-ready fibers (96 rows, 37 completed, 54 skipped, 1 timeout on `(202, 121) p=67`, 0 errors); **21 fibers (22 specs) excluded** (`final_surv == 0`, `other_classes == 0`, `572` local-set rows, `0` outside, `0` errors). Three left open: `(202, 121)`, `(240, 169)`, `(242, 39)`.
   - Combined `151 ≤ m ≤ 250`: **`7,632` of `8,125` excluded, `493` open** (`210` in `151–200`, `283` in `201–250`).
   - Updated band totals: `101–200`: **`5,861 / 6,116` (`255` open)**; `201–250`: **`4,268 / 4,551` (`283` open)**; `101–250`: **`10,129 / 10,667` (`538` open)**.
2. **`R-043` (`PROVED-LEAN`, `known`) — Golden Library Lean 4 Pilot E (`lean/PerfectCuboid/TraceCurve.lean`):**
   - Formalizes Section 4.2 of `docs/math/covering-exclusions.md` (**14 public theorems**, zero `sorry`, zero `native_decide`, only `[propext, Classical.choice, Quot.sound]`), reusing `CoveringExclusions.Qi`: `etr_k_gt_two`, `etr_quartic_factorization`, `etr_wtr_to_alpha_beta`, `etr_beta_quartic`, `etr_mordell_map`, `etr_twisted_weierstrass_equiv`, `etr_twist_scaling_invariance`, `etr_anti_trace_twist`, `etr_case1_O`, `etr_case2_neg8`, `etr_case3_pos8k`, `etr_case4_neg8k`, `etr_case4_square_condition`, and `etr_witness_345`.
   - `tests/test_golden_library_pilots.py` expanded to 14 tests with exact PARI minimal-model/twist verification of `E_tr` and `E_tr^{(-1)}`, Mutation 7 (catching the untwisted `R-017`–`R-019` model), and 5-file static Lean auditor check.
3. **`R-044` (`COMPUTATIONAL`, `reproduction`) — 2 further `m ≤ 100` fibers re-proved by deeper primes:**
   - Ran 4th–6th good ordinary primes (`data/census/jobs/covering_qc_c24_m2_100_deeper.csv`) on the 4 generator-ready open fibers `(28, 27)`, `(64, 49)`, `(67, 66)`, `(83, 54)`.
   - Excluded **`(64, 49)`** (`X_puv`, `p = 59`, `final_surv = 0`, 205.5 s) and **`(67, 66)`** (`X_muv`, `p = 107`, `final_surv = 0`, 600.2 s); bad-prime local sets verified (`48` rows, `0` outside, `0` errors).
   - `(28, 27)` (`p = 67, 83` left `final_surv = 4`; `p = 107` timeout) and `(83, 54)` (`p = 59` left `final_surv = 44`; `p = 67, 107` timeout) remain open.
   - `m ≤ 100` re-proof total: **`2,011 / 2,040` (`29` remaining in `data/census/not_reproved_m2_100.csv`)**.
   - Also ran Magma 4-descent via `src/magma_descent.py` on `(84, 47) uv` (`data/census/magma_descent_c24_m2_100.csv`, Magma `2.30-1`, 14.71 s: `bounds = 2 2 2`, `rank_bound = 2`); combined with `lcert_r035_batch1_m2_100.csv` (`uv` and `e_minus` both `certified = False`), `(84, 47)` remains inconclusive.
4. **Figure alignment & future targets:**
   - Fixed `draw_map_m100` legend wrapping in `tools/make_site_figures.py` so `site/assets/img/fibers-map-m2-100.svg` matches the triangle/axes width of `fibers-map-m101-200.svg` and `fibers-map-m201-300.svg` (`664.1 pt / 76.3%` vs. `653.5 pt / 75.1%`, up from `524.9 pt / 60.3%`).
   - Added separate future research targets (*Semiprimes*; *"vibe proving" and "vibe mathing"*) to `docs/program.md`.

## 2. Verification & Checks

- `lake build` in `lean/`: 4,225 jobs OK; all 14 theorems in `TraceCurve.lean` depend only on `[propext, Classical.choice, Quot.sound]`.
- `tests/test_golden_library_pilots.py`: 14 passed.
- `tests/test_r042_counts.py`, `tests/test_r044_counts.py`, `tests/test_r037_counts.py`, `tests/test_r038_counts.py` validate all snapshots, exclusions, `other_classes == 0`, and bad-prime local sets.
- `python3 tools/check_all.py`: all 12 checks passed (`pytest`: 467 passed, 2 skipped); `python3 tools/release_check.py`: `release milestone (R-042 labelled new or extension)`.

## 3. Next

- Race Magma 4-descent and `ratpoints 3.2.0` on the remaining 139 (`151–200`) and 185 (`201–250`) rank-1 covering-QC candidates from Cycle 23's scans.
- Continue the 48 remaining large L-value curves in `data/lvalues/jobs/lcert_c18_large_jobs_m151_250.csv`.
- Independent review of `R-037`–`R-044`.
