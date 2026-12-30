-- SPDX-FileCopyrightText: 2026 AtmanInfinity
-- SPDX-License-Identifier: Apache-2.0
module

public import Mathlib.Data.ZMod.Basic
public import Mathlib.Tactic.FinCases
public import Mathlib.Tactic.Linarith
public import Mathlib.Tactic.NormNum
public import Mathlib.Tactic.Ring

@[expose] public section

/-!
# M5 Template: per-fiber nonexistence certificate via 2-isogeny descent

A small, self-contained Lean 4 template certifying that a rational 2-isogeny
descent quartic

    w² = d u⁴ + a u² v² + c v⁴

has no nonzero primitive integer solution `(u, v, w)` when ruled out by a
single prime modulus `p` (a local-obstruction witness).

This is the reusable kernel-checked leaf for `M5` in `docs/program.md`: once a
rank-0 fiber's finite set of squarefree divisors `d | b` each carries either a
torsion class or a mod-`p` obstruction certificate, Lean's kernel verifies
that no nontrivial point lies outside torsion.
-/

namespace PerfectCuboid.FiberClosureTemplate

/-- A primitive integer triple `(u, v, w)` is excluded at prime `p` if
`w² ≡ d u⁴ + a u² v² + c v⁴ (mod p)` forces `p ∣ u ∧ p ∣ v`. -/
def ModPObstruction (d a c p : ℕ) : Prop :=
  ∀ u v w : ZMod p,
    w ^ 2 = (d : ZMod p) * u ^ 4 + (a : ZMod p) * u ^ 2 * v ^ 2 + (c : ZMod p) * v ^ 4 →
    u = 0 ∧ v = 0

/-- Soundness: if `ModPObstruction d a c p` holds, then NO integer triple `(u, v, w)` with
`¬(p ∣ u ∧ p ∣ v)` satisfies `w² = d u⁴ + a u² v² + c v⁴`. -/
theorem no_primitive_solution_of_mod_p_obstruction {d a c p : ℕ}
    (hobs : ModPObstruction d a c p)
    {u v w : ℤ}
    (heq : w ^ 2 = (d : ℤ) * u ^ 4 + (a : ℤ) * u ^ 2 * v ^ 2 + (c : ℤ) * v ^ 4)
    (hprim : ¬ ((p : ℤ) ∣ u ∧ (p : ℤ) ∣ v)) : False := by
  have hmod : (w : ZMod p) ^ 2 =
      (d : ZMod p) * (u : ZMod p) ^ 4 +
      (a : ZMod p) * (u : ZMod p) ^ 2 * (v : ZMod p) ^ 2 +
      (c : ZMod p) * (v : ZMod p) ^ 4 := by
    have := congrArg (fun z : ℤ => (z : ZMod p)) heq
    push_cast at this
    exact this
  have ⟨hu, hv⟩ := hobs (u : ZMod p) (v : ZMod p) (w : ZMod p) hmod
  exact hprim ⟨(ZMod.intCast_zmod_eq_zero_iff_dvd u p).1 hu,
               (ZMod.intCast_zmod_eq_zero_iff_dvd v p).1 hv⟩

/-- Concrete certificate: `w² = 2 u⁴ + 2 u² v² + 3 v⁴` has no primitive solution modulo `5`
(for every nonzero `(u, v) ∈ (ZMod 5)²`, the RHS is `2` or `3`, neither a square mod `5`). -/
theorem mod5_obstruction_2_2_3 : ModPObstruction 2 2 3 5 := by
  unfold ModPObstruction
  decide

/-- Corollary: `w² = 2 u⁴ + 2 u² v² + 3 v⁴` has no integer solution not divisible by `5`. -/
theorem no_sol_2u4_2u2v2_3v4 {u v w : ℤ}
    (heq : w ^ 2 = 2 * u ^ 4 + 2 * u ^ 2 * v ^ 2 + 3 * v ^ 4)
    (hprim : ¬ ((5 : ℤ) ∣ u ∧ (5 : ℤ) ∣ v)) : False :=
  no_primitive_solution_of_mod_p_obstruction (d := 2) (a := 2) (c := 3) (p := 5)
    mod5_obstruction_2_2_3 (u := u) (v := v) (w := w) (by push_cast; linarith) hprim

/-- Anti-vacuity witness: `ModPObstruction` is non-trivial (fails for `w² = u⁴ + v⁴` at `p = 5`,
since `(1, 0, 1)` is a solution). -/
theorem not_mod5_obstruction_1_0_1 : ¬ ModPObstruction 1 0 1 5 := by
  intro h
  have ⟨hu, _⟩ := h 1 0 1 (by norm_num)
  exact (by decide : (1 : ZMod 5) ≠ 0) hu

end PerfectCuboid.FiberClosureTemplate

#print axioms PerfectCuboid.FiberClosureTemplate.no_primitive_solution_of_mod_p_obstruction
#print axioms PerfectCuboid.FiberClosureTemplate.mod5_obstruction_2_2_3
#print axioms PerfectCuboid.FiberClosureTemplate.no_sol_2u4_2u2v2_3v4
#print axioms PerfectCuboid.FiberClosureTemplate.not_mod5_obstruction_1_0_1
