---
cycle: 23
title: Budget-aware Rule 6 scaling, 151-250 rank-1 scans, m <= 100 triage, and Lean 4 covering-exclusions proof (R-041)
date: 2026-12-25
baseline_commit: "0861c80"
agents:
  - Google Antigravity, model Orchestrator Gemini Neon, reasoning High (Rule 6 & program/methods refresh, parallel 151-250 rank-1 scans, m <= 100 triage, Lean 4 Pilot D R-041)
status: PROVED-LEAN
ledger_ids:
  - R-041
open_fibers_m101_150: 45
search_log_updated: false
prior_cycles_checked: 22
---

# Cycle 23: Resource scaling, 151–250 rank-1 scans, m ≤ 100 triage, and Lean 4 covering-exclusion proof (R-041)

- **Date:** 2026-12-25
- **Baseline commit:** `0861c80`
- **Agent:** Google Antigravity, model Orchestrator Gemini Neon, reasoning High
- **Status:** `R-041` `PROVED-LEAN` (novelty `known`)

## 1. Headline

Perfect cuboid problem: **OPEN**.

- **Governance & work-queue alignment (owner-authorized):**
  - Rewrote Rule 6 of `AGENTS.md` to scale worker concurrency dynamically to fit each machine's
    measured CPU and RAM budget (`min(cpu_budget, floor(avail_ram / worker_ram))`), supporting
    hosts from 2-core cloud VMs up to 64+ core workstations/servers.
  - Kept `docs/program.md` and `docs/methods.md` strictly separate; promoted the `Open work` table
    in `docs/program.md` into the single canonical tactical work queue (`W1`–`W3`, `M3`, `M4`,
    `F-A`) and refreshed stale rows in `docs/methods.md` (`covering_qc_proved.py` now marked
    `in use` for `R-032`/`R-034`/`R-037`).
- **Parallel 151–250 rank-1 scans (`data/census/jobs/rank1_scan_m151_200.jsonl`, `rank1_scan_m201_250.jsonl`):**
  - **151–200 (238 open fibers):** scanned in 78.6 s on Core 1; **171** fibers (71.8%) have ≥ 2
    rank-1 covering quotients (**32** already have both `ellrank` generators ready for
    `covering_qc_proved.py`; **59** need 1 generator; **80** need 2).
  - **201–250 (304 open fibers):** scanned in 101.8 s on Core 2; **209** fibers (68.8%) have ≥ 2
    rank-1 covering quotients (**24** already have both `ellrank` generators ready for
    `covering_qc_proved.py`; **79** need 1 generator; **106** need 2).
- **31-fiber triage on `data/census/not_reproved_m2_100.csv`:**
  - **Group A (6 fibers with two rank-1 covering quotients):** `(28, 27)`, `(64, 49)`, `(67, 66)`,
    `(83, 54)` already have both generators (ran 3 primes in `R-037`, ready for deeper primes);
    `(61, 14)` and `(79, 58)` each lack one large-height generator (compiled `ratpoints 3.2.0`
    locally and raced Magma 4-descent + `ratpoints H ≤ 10^6`).
  - **Group B (4 undecided ranks → 3 remaining):** PARI `ellrank(E, 2)` resolved `(67, 20)` to
    rank `(2, 2)`, leaving `(40, 1)` (`N = 5.555 × 10^9`, root number `-1`), `(84, 47)` (`rootno = +1`,
    rank `(0, 2)` — candidate for certified `L(E, 1) ≠ 0` or higher descent), and `(87, 28)`
    (`rootno = -1`, rank `(1, 3)`).
  - **Group C (22 fibers):** no covering curve can have two rank-1 quotients; closing them requires
    proved pair QC (`docs/methods.md`) or higher descent.
- **Golden Library Lean 4 Pilot D (`R-041`, `lean/PerfectCuboid/CoveringExclusions.lean`):**
  - Formalized Sections 3 and 4.1 of `docs/math/covering-exclusions.md` (7 theorems, zero `sorry`,
    zero `native_decide`, only `[propext, Classical.choice, Quot.sound]`): self-contained Gaussian
    rationals `Qi` (`CommRing`), exact `S^2` identity via three factored lemmas
    (`infinity_class_gaussian_identity`), non-degeneracy of `μ = (y_W + T)/(U + iV)`
    (`infinity_mu_not_degenerate`), uniform infinity-class exclusion (`infinity_class_excluded`),
    the Section 4.1 `R^2` cross-cover identity (`cross_cover_R_sq_identity`), rational covering
    map `E_± → C_±` (`epm_to_cpm_map`), visible 7-point torsion degeneracy
    (`epm_visible_torsion_degenerate`), and `(3, 4, 5)` witness (`minimal_fiber_epm_witness`).

## 2. Verification & Checks

- `lake build` in `lean/`: Build completed successfully (4,223 jobs); standalone
  `lake env lean PerfectCuboid/CoveringExclusions.lean` verified only standard axioms
  `[propext, Classical.choice, Quot.sound]` on all 7 theorems.
- `tests/test_golden_library_pilots.py`: expanded to 12 tests (adding Pilot D `E_± → C_±`
  verification across 4 fibers, Planted-Mistake Mutation 6 dropping `V > 0`, and static Lean
  auditor coverage of all four modules); 12 passed in 0.57 s.
- `python3 tools/check_all.py`: all checks and tests passed.

## 3. Next

- Run `src/covering_qc_proved.py --candidates` on the **32 ready `151–200`** and **24 ready
  `201–250`** fibers, then race Magma 4-descent + `ratpoints 3.2.0` on the remaining 139 (`151–200`)
  and 185 (`201–250`) covering-QC candidates.
- Test deeper good ordinary primes on `(28, 27)`, `(64, 49)`, `(67, 66)`, `(83, 54)` and
  prototype proved pair QC for the 22 non-covering-QC fibers of `not_reproved_m2_100.csv`.
- Independent review of `R-039`, `R-040`, and `R-041`.
