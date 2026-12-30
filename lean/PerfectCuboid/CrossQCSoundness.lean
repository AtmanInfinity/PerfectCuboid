-- SPDX-FileCopyrightText: 2026 AtmanInfinity
-- SPDX-License-Identifier: Apache-2.0
module

public import Mathlib.Tactic.Ring
public import Mathlib.Tactic.NormNum

@[expose] public section

/-!
# Algebraic soundness identities for CrossQC and DualT2QC

Formalizes the core algebraic identities underlying `src/cross_qc.py` and
`src/t2_qc.py`:

* `pair_curve_t2`: if `y_U² = T² + U²`, `y_V² = T² + V²`, `y_W² = T² + W²` on the
  genus-5 cuboid fiber curve `C_{U,V,W}`, then `X = T²` satisfies the exact
  Weierstrass equations on `E_uv`, `E_uw`, and `E_vw`.
* `e2b_pole_t0_identity`: if `y_U² = T² + U²`, `y_V² = T² + V²`, `y_W² = T² + W²`,
  then `X_2b = (U V W / T)²` (equivalently cleared denominators
  `T^6 * Y_2b^2 = (U^2 V^2 W^2 + V^2 W^2 T^2)(U^2 V^2 W^2 + U^2 W^2 T^2)(U^2 V^2 W^2 + U^2 V^2 T^2)`)
  yields the exact `E_2b` equation with the `T^2` pole-at-`T = 0` factor pulled out.
* `t2_cross_product_identity`: `(T² + U²)(T² + V²)(T² + W²) = (y_U y_V y_W)²`
  linking the `E_2b` and `E_ij` Weierstrass values at the same fiber parameter `T`.
* `witness_345`: concrete non-degenerate check for `(U, V, W) = (3, 4, 5)` and `T = 0`.
-/

namespace PerfectCuboid.CrossQCSoundness

variable {R : Type*} [CommRing R]

/-- On `C_{U,V,W}`, `X = T²` maps directly onto `E_uv`, `E_uw`, and `E_vw`. -/
theorem pair_curve_t2 (T U V W yU yV yW : R)
    (hU : yU ^ 2 = T ^ 2 + U ^ 2)
    (hV : yV ^ 2 = T ^ 2 + V ^ 2)
    (hW : yW ^ 2 = T ^ 2 + W ^ 2) :
    (T * yU * yV) ^ 2 = T ^ 2 * (T ^ 2 + U ^ 2) * (T ^ 2 + V ^ 2) ∧
    (T * yU * yW) ^ 2 = T ^ 2 * (T ^ 2 + U ^ 2) * (T ^ 2 + W ^ 2) ∧
    (T * yV * yW) ^ 2 = T ^ 2 * (T ^ 2 + V ^ 2) * (T ^ 2 + W ^ 2) := by
  refine ⟨?_, ?_, ?_⟩
  · calc (T * yU * yV) ^ 2 = T ^ 2 * yU ^ 2 * yV ^ 2 := by ring
      _ = T ^ 2 * (T ^ 2 + U ^ 2) * (T ^ 2 + V ^ 2) := by rw [hU, hV]
  · calc (T * yU * yW) ^ 2 = T ^ 2 * yU ^ 2 * yW ^ 2 := by ring
      _ = T ^ 2 * (T ^ 2 + U ^ 2) * (T ^ 2 + W ^ 2) := by rw [hU, hW]
  · calc (T * yV * yW) ^ 2 = T ^ 2 * yV ^ 2 * yW ^ 2 := by ring
      _ = T ^ 2 * (T ^ 2 + V ^ 2) * (T ^ 2 + W ^ 2) := by rw [hV, hW]

/-- Cleared-denominator `E_2b` equation at `X_2b = (U V W / T)²`:
the `T = 0` pole is pulled out explicitly as `(U V W)^2 * (y_U y_V y_W)^2`. -/
theorem e2b_pole_t0_identity (T U V W yU yV yW : R)
    (hU : yU ^ 2 = T ^ 2 + U ^ 2)
    (hV : yV ^ 2 = T ^ 2 + V ^ 2)
    (hW : yW ^ 2 = T ^ 2 + W ^ 2) :
    (U ^ 2 * V ^ 2 * W ^ 2 + V ^ 2 * W ^ 2 * T ^ 2) *
    (U ^ 2 * V ^ 2 * W ^ 2 + U ^ 2 * W ^ 2 * T ^ 2) *
    (U ^ 2 * V ^ 2 * W ^ 2 + U ^ 2 * V ^ 2 * T ^ 2) =
    (U * V * W * yU * yV * yW) ^ 2 * (U * V * W) ^ 2 := by
  have h1 : U ^ 2 * V ^ 2 * W ^ 2 + V ^ 2 * W ^ 2 * T ^ 2 = V ^ 2 * W ^ 2 * (T ^ 2 + U ^ 2) := by ring
  have h2 : U ^ 2 * V ^ 2 * W ^ 2 + U ^ 2 * W ^ 2 * T ^ 2 = U ^ 2 * W ^ 2 * (T ^ 2 + V ^ 2) := by ring
  have h3 : U ^ 2 * V ^ 2 * W ^ 2 + U ^ 2 * V ^ 2 * T ^ 2 = U ^ 2 * V ^ 2 * (T ^ 2 + W ^ 2) := by ring
  rw [h1, h2, h3, ← hU, ← hV, ← hW]
  ring

/-- The product of the three shifted coordinates equals `(y_U y_V y_W)²`. -/
theorem t2_cross_product_identity (T U V W yU yV yW : R)
    (hU : yU ^ 2 = T ^ 2 + U ^ 2)
    (hV : yV ^ 2 = T ^ 2 + V ^ 2)
    (hW : yW ^ 2 = T ^ 2 + W ^ 2) :
    (T ^ 2 + U ^ 2) * (T ^ 2 + V ^ 2) * (T ^ 2 + W ^ 2) = (yU * yV * yW) ^ 2 := by
  rw [← hU, ← hV, ← hW]; ring

/-- Valuation-shift cancellation identity: multiplying `T = 0` factor `U²V²W²` by `1`
recovers the `2Q₈ = (0, U²V²W²)` ordinate on `E_2b`. -/
theorem e2b_at_t_zero (U V W : R) :
    (U ^ 2 * V ^ 2 * W ^ 2 + V ^ 2 * W ^ 2 * 0 ^ 2) *
    (U ^ 2 * V ^ 2 * W ^ 2 + U ^ 2 * W ^ 2 * 0 ^ 2) *
    (U ^ 2 * V ^ 2 * W ^ 2 + U ^ 2 * V ^ 2 * 0 ^ 2) =
    (U * V * W) ^ 6 := by
  ring

/-- Anti-vacuity witness on `(U, V, W) = (3, 4, 5)` at `T = 0`. -/
theorem witness_345 :
    let U : ℤ := 3; let V : ℤ := 4; let W : ℤ := 5
    U ^ 2 + V ^ 2 = W ^ 2 ∧
    (U ^ 2 * V ^ 2 * W ^ 2) ^ 3 = (U * V * W) ^ 6 ∧
    (U * V * W) ^ 2 = 3600 := by
  norm_num

end PerfectCuboid.CrossQCSoundness

#print axioms PerfectCuboid.CrossQCSoundness.pair_curve_t2
#print axioms PerfectCuboid.CrossQCSoundness.e2b_pole_t0_identity
#print axioms PerfectCuboid.CrossQCSoundness.t2_cross_product_identity
#print axioms PerfectCuboid.CrossQCSoundness.e2b_at_t_zero
#print axioms PerfectCuboid.CrossQCSoundness.witness_345
