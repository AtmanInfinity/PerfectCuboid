---
cycle: 22
title: Peschmann 2604.28072 audit and Lean 4 formalization of master-tuple reduction, face exclusion, and curve equivalences (R-039, R-040)
date: 2026-12-25
baseline_commit: "87c06a0"
agents:
  - Google Antigravity, model Orchestrator Gemini Neon, reasoning High (Peschmann audit, Lean 4 formalizations, Golden Library referee/mutation suite, docs, ledger)
status: PROVED-LEAN
ledger_ids:
  - R-039
  - R-040
open_fibers_m101_150: 45
search_log_updated: true
prior_cycles_checked: 21
---

# Cycle 22: Peschmann audit and Lean 4 formalization of fiber and face-exclusion reductions

- **Date:** 2026-12-25
- **Baseline commit:** `87c06a0` (`v0.4.0`)
- **Agent:** Google Antigravity, model Orchestrator Gemini Neon, reasoning High
- **Status:** `R-039` `PROVED-LEAN` (novelty `known`), `R-040` `PROVED-LEAN` (novelty `known`)

## 1. Headline

Perfect cuboid problem: **OPEN**.

- **Literature audit of Peschmann (`arXiv:2604.28072v1` [peschmann2026b]).** Filed
  `reports/literature/2026-12-25-peschmann-2604-28072-audit.md` and indexed it in
  `reports/literature/search-log.md`. Confirmed Theorem 2.4 and Lemma 2.5 are mathematically sound,
  documented technical gaps/errata in the preprint's Sections 4–6 and bibliography, confirmed that
  all 1,072 fibers settled by Peschmann are already re-proved in `v0.4.0` (0 / 31 overlap with
  `data/census/not_reproved_m2_100.csv`, so the 31 remaining un-reproved `m ≤ 100` fibers rest on
  [cipollini2026] alone), and recorded that `renpe/euler-brick-obstructions` carries no license
  (`license: null`, cite-only).
- **Lean 4 formalization of the fiber-census reductions (`R-039`, `R-040`).** Following the
  4-role Golden Library protocol (Cataloger → Frozen Statement → Author → Referee → Auditor,
  inspired by [jordan2026golden] and [quantumtopology2026]), formalized three self-contained Lean 4
  modules (22 theorems total, zero `sorry`, zero `native_decide`, only Lean's standard axioms
  `propext`, `Classical.choice`, `Quot.sound`):
  1. `lean/PerfectCuboid/MasterTupleReduction.lean` (`R-039`): unique-odd-edge lemma, master-tuple
     parametrization (Theorem 2.4), uniqueness, scaling Lemma 2.5, fiber-census reduction
     corollary, and Halcke `(117, 44, 240)` anti-vacuity witness.
  2. `lean/PerfectCuboid/FaceExclusion.lean` (`R-040`): exact birational map `φ : Q_AB → E_AB`
     and inverse `ψ`, non-vanishing of `x` and `y` for `t ≠ 0`, pairwise distinctness of the three
     2-torsion points, algebraic face-exclusion theorem (`face_exclusion_of_no_y_ne_zero`), trivial
     `t = 0` check, and Halcke `(44, 117, 240)` anti-vacuity witness.
  3. `lean/PerfectCuboid/CurveEquivalences.lean` (`R-040`): exact birational equivalence
     `E_3 ≅ Q_VW` (replacing the 60-fiber numerical check in `docs/math/face-exclusion.md`),
     exact 2-isogeny `E_uV ~_2 E_2b`, cuboid-to-`E_2b` 4-square map, non-squareness of the finite
     `X`-coordinates of `2·E_2b(ℚ)_tors`, and purely algebraic proof that `E_uV` always has six
     finite rational points `(±2, ±4U²)` and `(±2V/W, 0)` with negative lift discriminant `u₀² − 4 < 0`.
- **Documentation & site updates.** Updated `docs/math/face-exclusion.md`, `lean/README.md`,
  `README.md`, `site/census.md` (also fixing the `32` → `31` alt-text typo), and `site/methods.md`
  to reflect that the fiber sorting and algebraic curve reductions no longer depend on an
  unformalized preprint.

## 2. Golden Library 4-role execution summary

### 2.1 Cataloger & Frozen Statements

Target mathematical claims frozen before proof authoring:

| Pilot | Module | Frozen core theorems | Ledger |
| --- | --- | --- | --- |
| A | `lean/PerfectCuboid/MasterTupleReduction.lean` | `primitive_euler_brick_unique_odd`, `primitive_euler_brick_master_tuple`, `master_tuple_unique`, `perfect_cuboid_scale_to_primitive`, `perfect_cuboid_has_admissible_fiber`, `halcke_master_tuple_witness` | `R-039` |
| B | `lean/PerfectCuboid/FaceExclusion.lean` | `forward_on_E`, `forward_x_ne_zero`, `forward_y_ne_zero`, `inverse_left`, `inverse_right_and_on_Q`, `two_torsion_points_distinct`, `cuboid_gives_quartic_points`, `face_exclusion_of_no_y_ne_zero`, `trivial_t_zero_maps_to_y_zero`, `halcke_face_point_witness` | `R-040` |
| C | `lean/PerfectCuboid/CurveEquivalences.lean` | `e3_qvw_birational`, `euv_to_weierstrass`, `euv_dual_two_isogeny_is_e2b`, `cuboid_to_e2b_four_squares`, `e2b_doubled_torsion_not_nonzero_square`, `euv_six_finite_points_and_no_lift` | `R-040` |

### 2.2 Referee readback, cross-model checks, and planted-mistake tests

Implemented in `tests/test_golden_library_pilots.py` (10 pytest checks, all passing in 0.55 s):

1. **Exhaustive brick check (Pilot A):** Verified the unique-odd-edge and master-tuple formulas on
   all 416 primitive Euler bricks in `data/bricks/euler_bricks_primitive_oddedge_lt_1e6.csv`,
   including Halcke's brick `(117, 44, 240)` → `(a, b, m, n) = (11, 2, 8, 5)`.
2. **Exact PARI minimal-model equivalence (Pilots B & C):** Across 6 fibers (`(2,1)`, `(3,2)`,
   `(4,1)`, `(5,2)`, `(7,4)`, `(11,2)`) × 3 pairs (`uv`, `uw`, `vw`), confirmed that
   `FaceExclusion.OnWeierstrass` (`y² = x(x − (A + B)²)(x − (A − B)²)`) has the exact same
   PARI `ellminimalmodel` `[a1, a2, a3, a4, a6]` as `src/fiber_curves.py:pair_curve` (matching the
   exact quadratic twist, not merely the `j`-invariant), that `E_3` matches `pair_curve(..., "vw")`,
   and that PARI's `ellisomat` confirms a degree-2 `ℚ`-isogeny from `E_uV` to `E_2b`.
3. **Planted-mistake (mutation) checks:**
   - *Wrong quadratic twist:* `y² = x(x + (A + B)²)(x + (A − B)²)` on `(5, 2)` `uw` shares the
     exact same `j`-invariant (`55254534707337841/144875390625`) yet differs in `ellminimalmodel`,
     proving our cross-model check catches sign/twist bugs.
   - *Dropped `A ≠ B`:* on `A = B = 3`, `(t, z) = (4, 25)` lies on `Q_{3,3}` with `phiX = 0`,
     confirming `A ≠ B` is non-vacuous in `forward_x_ne_zero`.
   - *Trivial `t = 0` point:* `(0, ±AB)` maps to `((A ∓ B)², 0)` with `y = 0`, confirming the
     `y ≠ 0` guard rejects trivial points.
   - *Swapped pair on `(5, 2)`:* `E_uw` has rank 0 while `E_uv` and `E_vw` have rank ≥ 1,
     confirming pair mis-indexing flips the exclusion verdict.
   - *Non-primitive brick `2 · (117, 44, 240)`:* `gcd = 2` has zero odd edges, confirming the
     primitivity hypothesis of `primitive_euler_brick_unique_odd` is essential.

### 2.3 Auditor axiom report and trust boundary

All 22 theorems compiled under Lean 4.37.0 with Mathlib commit `863b4fa6ef1ceaa4cc239a10006b71955bb73dcd`
(`lake build` and standalone `lake env lean` on each file):

- **Axioms:** `halcke_master_tuple_witness` uses `[propext]`; all other 21 theorems use only
  `[propext, Classical.choice, Quot.sound]`. Zero `sorry`, `admit`, `axiom`, or `native_decide`
  (verified statically by `test_lean_pilots_auditor_hygiene`).
- **Trust boundary:**
  - *Inside the Lean kernel:* primitive scaling, unique-odd-edge parity, Euclid master-tuple
    parametrization and uniqueness, fiber-census reduction, exact birational maps `Q_AB ↔ E_AB`
    and `Q_VW ↔ E_3`, exact 2-isogeny `E_uV ~_2 E_2b`, cuboid-to-`E_2b` 4-square condition,
    non-squareness of `2·E_2b(ℚ)_tors` finite `X`-coordinates, and six-point / no-lift proof on `E_uV`.
  - *Outside the Lean kernel:* per-fiber Mordell–Weil rank and torsion certifications (PARI
    2-descent, certified `L(E, 1) ≠ 0` + modularity [bcdt2001] + Gross–Zagier [grosszagier1986] +
    Kolyvagin [kolyvagin1988], Mazur's torsion theorem [mazur1977], covering-class 2-Selmer
    computations, and quadratic Chabauty [bianchi2020]).

## 3. Checks

- `lake build` in `lean/`: Build completed successfully (4,221 jobs); standalone `lake env lean`
  passed on all three new files.
- `ruff check tests/test_golden_library_pilots.py` and `pytest -v tests/test_golden_library_pilots.py`:
  10 passed in 0.55 s.
- `python3 tools/check_all.py`: all repository checks and full test suite passed.
- Note: both `R-039` and `R-040` carry `checked_by` marked `consistent (not an independent review)`
  pending independent review by a second agent (e.g. Claude or ChatGPT).

## 4. Next

- Independent review of `R-039` and `R-040` by a second AI agent.
- Continue the remaining 31 `m ≤ 100` fibers (all from [cipollini2026]) and `151 ≤ m ≤ 300`
  census work.
- Candidate next Golden Library formalization: `docs/math/covering-exclusions.md` (uniform
  exclusion of the infinity covering class via `E_0(ℚ(i))` and `other_classes = 0` gluing).
