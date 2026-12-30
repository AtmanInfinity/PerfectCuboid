-- SPDX-FileCopyrightText: 2026 AtmanInfinity
-- SPDX-License-Identifier: Apache-2.0
module

public import Mathlib.Data.ZMod.Basic
public import Mathlib.Tactic.FieldSimp
public import Mathlib.Tactic.Linarith
public import Mathlib.Tactic.Ring
public import Mathlib.Tactic.NormNum

@[expose] public section

/-!
# Fisher 2-isogeny descent certificate soundness

Kernel-checked algebraic identities and local-obstruction soundness supporting
`src/fisher_two_power_descent.py`:

- The 2-isogeny homogeneous space `H_d : w² = d u⁴ + a u² v² + c v⁴` (with `b = d * c`).
- The dual-isogeny curve coefficients `a' = -2 * a`, `b' = a² - 4 * b`.
- Soundness of the rational 2-isogeny map `φ(x, y) = (y²/x², y*(b - x²)/x²)` on
  `E : y² = x³ + a x² + b x`.
- Soundness of local obstruction exclusion on `H_d` modulo a prime `p`.
- Concrete anti-vacuity witness checked by `decide`.
-/

namespace PerfectCuboid.FisherDescentCert

/-- Homogeneous space `H_d : w² = d u⁴ + a u² v² + c v⁴` for `b = d * c`. -/
def OnHomSpace (a d c : ℤ) (u v w : ℤ) : Prop :=
  w ^ 2 = d * u ^ 4 + a * u ^ 2 * v ^ 2 + c * v ^ 4

/-- Point `(x, y)` on `E : y² = x³ + a x² + b x`. -/
def OnCurve (a b x y : ℚ) : Prop :=
  y ^ 2 = x ^ 3 + a * x ^ 2 + b * x

/-- Dual curve coefficients for the 2-isogeny `φ : E → E'`. -/
def dualA (a : ℚ) : ℚ := -2 * a
def dualB (a b : ℚ) : ℚ := a ^ 2 - 4 * b

/-- The 2-isogeny map `φ : E → E'` sends every affine point with `x ≠ 0` to `E'`. -/
theorem phi_maps_to_dual {a b x y : ℚ} (hE : OnCurve a b x y) (hx : x ≠ 0) :
    OnCurve (dualA a) (dualB a b) (y ^ 2 / x ^ 2) (y * (b - x ^ 2) / x ^ 2) := by
  unfold OnCurve dualA dualB at *
  field_simp [hx]
  have hy2 : y ^ 2 = x * (x ^ 2 + a * x + b) := by linarith
  rw [hy2]
  ring

/-- A class `d` has a local obstruction modulo `p` if `w² ≡ d u⁴ + a u² v² + c v⁴`
forces `u ≡ v ≡ 0 (mod p)`. -/
def LocalObstructed (a d c p : ℕ) : Prop :=
  ∀ u v w : ZMod p,
    w ^ 2 = (d : ZMod p) * u ^ 4 + (a : ZMod p) * u ^ 2 * v ^ 2 + (c : ZMod p) * v ^ 4 →
    u = 0 ∧ v = 0

/-- Soundness: a mod-`p` obstruction excludes every primitive integer solution on `H_d`. -/
theorem hom_space_excluded_by_mod_p {a d c p : ℕ}
    (hobs : LocalObstructed a d c p)
    {u v w : ℤ}
    (hsol : OnHomSpace a d c u v w)
    (hprim : ¬((p : ℤ) ∣ u ∧ (p : ℤ) ∣ v)) : False := by
  have hmod :
      ((w : ZMod p) ^ 2) =
        (d : ZMod p) * (u : ZMod p) ^ 4 +
        (a : ZMod p) * (u : ZMod p) ^ 2 * (v : ZMod p) ^ 2 +
        (c : ZMod p) * (v : ZMod p) ^ 4 := by
    have := congrArg (fun z : ℤ => (z : ZMod p)) hsol
    push_cast at this
    exact this
  have ⟨hu0, hv0⟩ := hobs (u : ZMod p) (v : ZMod p) (w : ZMod p) hmod
  exact hprim ⟨(ZMod.intCast_zmod_eq_zero_iff_dvd u p).mp hu0,
               (ZMod.intCast_zmod_eq_zero_iff_dvd v p).mp hv0⟩

/-- Anti-vacuity witness: `(a, d, c) = (2, 2, 3)` is locally obstructed modulo `p = 5`. -/
theorem local_obstructed_2_2_3_mod5 : LocalObstructed 2 2 3 5 := by
  unfold LocalObstructed
  decide

end PerfectCuboid.FisherDescentCert
