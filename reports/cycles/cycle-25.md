---
cycle: 25
title: Five more m <= 100 fibers re-proved by covering QC (R-045) and restored per-band method bar charts
date: 2026-12-25
baseline_commit: "2ba82f6"
agents:
  - Google Antigravity, model Orchestrator Gemini Neon, reasoning High (Cycle 25 m <= 100 sprint, isogeny-class Magma 2+4 descent, (28,27) rational-point diagnosis, BiellipticQC scout, restored method bar charts)
status: COMPUTATIONAL
ledger_ids:
  - R-045
open_fibers_m101_150: 45
search_log_updated: false
prior_cycles_checked: 24
---

# Cycle 25: Five more `m ≤ 100` fibers re-proved (`R-045`) and restored method bar charts

- **Date:** 2026-12-25
- **Baseline commit:** `2ba82f6` (tag `v0.5.0` at `5b3d7b2`, Zenodo DOI `10.5281/zenodo.25642698`)
- **Agent:** Google Antigravity, model Orchestrator Gemini Neon, reasoning High
- **Machine budget (Rule 6):** 4 vCPUs, 14 GiB available RAM, `nice -n 10`, resumable CSV/JSONL runs

## 1. Headline

Perfect cuboid problem: **OPEN**.

1. **`R-045` (`COMPUTATIONAL`, `reproduction`) — 5 further `m ≤ 100` fibers re-proved by proved covering-curve QC:**
   - **Unlocked via `ellisomat` rank-(1, 1) discovery (2 fibers):** `rank1_scan_m2_100.jsonl` only called `ellrank(E, 0)` on the base curve. Calling `src/covering_qc.py:find_saturated_generator` (which searches the `ℚ`-isogeny class via `ellisomat` + `ellisogenyapply`) proved rank `(1, 1)` with PARI generators for **`(40, 1) X_muv`** (`p = 11`, `final_surv = 0`, `5.5 s`) and **`(87, 28) X_pm`** (`p = 19`, `final_surv = 0`, `4.2 s`).
   - **Unlocked via alternate good ordinary prime (1 fiber):** On **`(83, 54) X_puv`**, `p = 11` with `ell_max = 50000` still left `final_surv = 2` (`536.0 s`), while **`p = 19`** with `ell_max = 20000` finished in `238.9 s` with `final_surv = 0`.
   - **Unlocked via Magma `TwoDescent + FourDescent` on 2-isogenous curves (2 fibers):** On **`(61, 14) X_puv`** and **`(79, 58) X_puv`**, local `ratpoints 3.2.0` (`B = 10^6`) on the 2-covers and direct Magma `FourDescent` on `(61, 14) E1m` and `(79, 58) E2m` returned no point. Running Magma `2.30-1` `TwoDescent + FourDescent` across `IsogenousCurves(E)` with `SetClassGroupBounds("GRH")` and `PointSearch(10^7)` found both missing generators on `iso = 2` in `8.3 s` (`(61, 14) E1m`, mapped height `211.7948`) and `10.1 s` (`(79, 58) E2m`, mapped height `274.1278`), complementing `(79, 58) E1m` (direct Magma `FourDescent`, height `134.9391`). All three points were mapped back to the minimal models, verified on-curve with infinite order, and 500-saturated in PARI (`data/census/generators_c25_m2_100.csv`); `R-037`'s hashed `data/census/generators_m2_100.csv` was left untouched. Both **`(61, 14)`** (`X_puv`, `p = 11`, `final_surv = 0`, `4.2 s`) and **`(79, 58)`** (`X_puv`, `p = 11`, `final_surv = 0`, `13.2 s`) then closed immediately.
   - All five rows satisfy `other_classes == 0` in `data/census/covering_m2_100.csv`, `final_surv == 0` in `data/census/covering_qc_proved_c25_m2_100.csv`, `108` bad-prime local-set rows with `0` outside and `0` errors (`data/census/covering_qc_localsets_c25_m2_100.jsonl`), and Claim E `q = 2` checks (`src/covering_qc_q2.py:q2_classes`) with `outside = []` and `unresolved = 0` on every curve.
   - Band `2–100` total advances from `2,011 / 2,040` (`29` remaining) to **`2,016 / 2,040` (`24` remaining in `data/census/not_reproved_m2_100.csv`, `98.8 %` re-proved)**. Every one of these fibers is already settled in `[cipollini2026]`; this is an independent reproduction.
2. **Diagnostic findings on remaining `2–100` fibers:**
   - **`(28, 27) X_pm` persistent `final_surv = 4` explained:** Exact rational arithmetic verifies that `x = ±48577/17` (`s = x^2 = 2359724929/289`) yields four genuine non-Weierstrass, non-cuboid rational points on `X_pm`, mapping to `±(G1 + T1[2])` on `E1m` (`T1[2] = [-1581553/4, 1581553/8]`) and `±(G2 + T2[2])` on `E2m` (`T2[2] = [-1470673/4, 1470673/8]`), with `s - U^2`, `s - V^2`, `s - W^2`, and `s + W^2` all non-squares. Excluding `(28, 27)` via `X_pm` requires checking that each of the 4 surviving disks contains a simple root accounted for by those known points rather than demanding `final_surv == 0`.
   - **Exhaustive `ellisomat` covering scan:** Scanning all three covering families (`X_pm`, `X_puv`, `X_muv`) across the 27 remaining fibers (`16.5 s`, effort 1) found no additional rank `(1, 1)` covering pairs with both generators beyond `(28, 27)` and `(83, 54)`.
   - **`(84, 47)` confirmed inconclusive:** `lcert_r035_batch1_m2_100.csv` already tested both `uv` and `e_minus` (`L ≈ 0`, not certified), and Cycle 24 Magma 4-descent on `uv` returned `bounds = 2 2 2`.
   - **`BiellipticQC` (`E_2a`/`E_2b`) feasibility scout:** Before `R-045`, eight open `m ≤ 100` fibers had `e2a = e2b = (1, 1)`; after closing `(61, 14)` and `(83, 54)`, six remain (`(32, 15)`, `(38, 23)`, `(84, 47)`, `(93, 44)`, `(99, 28)`, `(100, 49)`). On `(38, 23)` at `p = 11`, `src/bielliptic_qc.py:BiellipticQC` initialized in `0.32 s` and evaluated all `20` residue disks with `0` errors and `36` total Strassmann-bounded roots in `55.33 s` (exploratory only; proved minimal-model local-height bounds are not yet wired into `bielliptic_qc.py`).
3. **Restored per-band matching-colour method breakdown bar charts:**
   - Added `--method-bar` (`draw_method_bar`) to `tools/make_site_figures.py`, generating `site/assets/img/fibers-methods-m2-100.svg`, `fibers-methods-m101-200.svg`, and `fibers-methods-m201-300.svg` with the exact same Paul Tol muted `ORDER` colours across all three bands (restoring the `v0.3.0` stacked bar view updated for the 100-wide bands).
   - Embedded the three bar charts in `README.md` (Figures 3, 5, 7 paired with maps 4, 6, 8) and `site/census.md`, and documented their commands in `docs/reproduce.md`.

## 2. Verification & Checks

- `data/census/covering_qc_proved_c25_m2_100.csv` and `.log.jsonl`: 5 excluded rows, `final_surv == 0`, `other_classes == 0`, `same_as_old == True` on all 5.
- `data/census/covering_qc_localsets_c25_m2_100.jsonl`: `108` rows (`20 + 20 + 22 + 26 + 20`), `0` outside, `0` errors.
- Claim E `q = 2` (`covering_qc_q2.q2_classes`): verified `outside = []`, `unresolved = 0` for all 5 curves.
- `tests/test_r044_counts.py` (updated to snapshot `data/census/jobs/undecided_after_r044_m2_100.csv`) and `tests/test_r045_counts.py` (validating `2,016 / 2,040`, `24` open, all 5 exclusions, and `108` local-set rows).
- All 3 restored method-breakdown bar charts rendered to PNG and visually inspected for zero overlapping labels and readable typography.
- `python3 tools/check_all.py` and `python3 tools/release_check.py` run after the edits (recorded in commit verification).

## 3. Next

- Apply the simple-root known-point check to `(28, 27) X_pm` (`x = ±48577/17`).
- Add proved minimal-model local-height target sets and bad-prime checks to `src/bielliptic_qc.py` to test the remaining `e2a = e2b = (1, 1)` fibers in `2–100`.
- Apply the Magma `TwoDescent + FourDescent` on `IsogenousCurves(E)` strategy to the remaining 139 (`151–200`) and 185 (`201–250`) covering-QC candidates.
- Continue the 48 remaining large L-value curves in `data/lvalues/jobs/lcert_c18_large_jobs_m151_250.csv`.
