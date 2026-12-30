/-
SPDX-FileCopyrightText: 2026 AtmanInfinity
SPDX-License-Identifier: Apache-2.0
-/
module

public import Mathlib.Tactic.Ring
public import Mathlib.Tactic.NormNum
public import Mathlib.Tactic.Linarith

@[expose] public section

/-! # Opposite-edge certificate identities

Algebraic identities supporting the opposite-edge projection `c : d : g = H : K : L`
(`H^2 + K^2 = L^2`) and the elliptic K3 surface `Y^2 = X (X + 1) (X + t^4)`, as
recorded in `reports/literature/2026-12-26-opposite-edge-certificates.md` (`R-046`).

Proves:
- `factor`: factorization `(z + (l - k)^2)(z + (l + k)^2) = z^2 + (4 k^2 + 2 h^2) z + h^4`
  whenever `h^2 + k^2 = l^2`.
- `opposite_identity`: the degree-2 map from the opposite-edge face quartic
  `y^2 = 4 s^2 + h^2 (1 + s^2)^2` to the cubic `Y^2 = X (X^2 + (4 + 2 h^2) X + h^4)`
  via `X = h^2 s^2`, `Y = h^2 s y`.
- `family_identity`: for `z^2 = t^2 - t + 1`, `(t, t (t + 1) z)` lies on
  `Y^2 = X (X + 1) (X + t^4)`.
- `generator_32`, `generator_15`: exact curve-membership checks for the two reported
  rank-1 generators on `32:255:257` and `15:8:17`.

This module formalizes polynomial identities and point substitutions only; Selmer
descent, rank bounds, torsion bounds, and saturation are checked computationally.
-/

namespace OppositeEdgeCertificates

theorem factor (h k l z : ℚ) (ht : h ^ 2 + k ^ 2 = l ^ 2) :
    (z + (l - k) ^ 2) * (z + (l + k) ^ 2) =
      z ^ 2 + (4 * k ^ 2 + 2 * h ^ 2) * z + h ^ 4 := by
  have hh : h ^ 2 = l ^ 2 - k ^ 2 := by linarith
  rw [show h ^ 4 = (h ^ 2) ^ 2 by ring, hh]
  ring

theorem opposite_identity (h s y : ℚ) :
    (h ^ 2 * s * y) ^ 2 - (h ^ 2 * s ^ 2) * ((h ^ 2 * s ^ 2) ^ 2 +
      (4 + 2 * h ^ 2) * (h ^ 2 * s ^ 2) + h ^ 4) =
      h ^ 4 * s ^ 2 * (y ^ 2 - (4 * s ^ 2 + h ^ 2 * (1 + s ^ 2) ^ 2)) := by
  ring

theorem family_identity (t z : ℚ) (ht : z ^ 2 = t ^ 2 - t + 1) :
    (t * (t + 1) * z) ^ 2 = t * (t + 1) * (t + t ^ 4) := by
  calc
    (t * (t + 1) * z) ^ 2 = t ^ 2 * (t + 1) ^ 2 * z ^ 2 := by ring
    _ = t ^ 2 * (t + 1) ^ 2 * (t ^ 2 - t + 1) := by rw [ht]
    _ = t * (t + 1) * (t + t ^ 4) := by ring

theorem generator_32 :
    ((-6765584384 : ℚ) / 6859) ^ 2 =
      (692224 / 361) * ((692224 / 361) ^ 2 + 262148 * (692224 / 361) + 1048576) := by
  norm_num

theorem generator_15 :
    (4590 : ℚ) ^ 2 = (-540) * ((-540) ^ 2 + 706 * (-540) + 50625) := by
  norm_num

#print axioms factor
#print axioms opposite_identity
#print axioms family_identity
#print axioms generator_32
#print axioms generator_15

end OppositeEdgeCertificates
