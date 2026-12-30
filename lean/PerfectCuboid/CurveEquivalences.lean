module

public import Mathlib.Tactic.Ring
public import Mathlib.Tactic.Linarith
public import Mathlib.Tactic.FieldSimp
public import Mathlib.Tactic.LinearCombination

@[expose] public section

/-!
# Curve equivalences and algebraic E_2b / E_uV identities (Golden Library Pilot C)

Formalizes the exact symbolic birational maps and 2-isogeny identities linking the curves in
`docs/math/face-exclusion.md` (`Q_VW`, `E_2b`) to Peschmann's elliptic quotients `E_3` and `E_uV`
(`arXiv:2604.28072v1` [peschmann2026b]), plus the algebraic cuboid-to-`E_2b` reduction and the
purely algebraic proof of `k = 0` on `E_uV`.

## Main results

* `e3_qvw_birational`: exact birational equivalence between `Q_VW: z^2 = (t^2 + V^2)(t^2 + W^2)`
  and Peschmann's `E_3: Y^2 = (V^2*w^2 + 4*U^2)(W^2*w^2 + 4*U^2)` via `w = 2*U/t`, `Y = 4*U^2*z/t^2`
  (inverse `t = 2*U/w`, `z = Y/w^2`), closing the "comparison owed" in `docs/math/face-exclusion.md`.
* `euv_to_weierstrass`: exact birational map from Peschmann's
  `E_uV: Y^2 = (V^2*u^2 + 4*(U^2 - V^2))(W^2*u^2 - 4*V^2)` to
  `y^2 = x*(x^2 - 2*b*x + b^2 - 4*a*c)` where `a = V^2*W^2`, `b = 4*(U^4 - 2*V^4)`,
  `c = -16*V^2*(U^2 - V^2)` (assuming `W^2 = U^2 + V^2`).
* `euv_dual_two_isogeny_is_e2b`: the dual 2-isogenous curve `y^2 = x*(x^2 + b*x + a*c)` is
  isomorphic over `ℚ` to `Y_0^2 = X_0*(X_0 + U^4)*(X_0 + V^4)` via `x = 4*(X_0 + V^4)`, `y = 8*Y_0`,
  which in turn is isomorphic to `E_2b: Y^2 = (X + V^2*W^2)*(X + U^2*W^2)*(X + U^2*V^2)` via
  `X = X_0 - U^2*V^2`.
* `cuboid_to_e2b_four_squares`: any perfect cuboid with edges in ratio `U : V` yields a point
  `(X, Y)` on `E_2b` with `X = (U*V*W/t)^2` a nonzero rational square and
  `X + V^2*W^2`, `X + U^2*W^2`, `X + U^2*V^2` all rational squares.
* `e2b_doubled_torsion_not_nonzero_square`: neither `0` nor `-U^2*V^2` (the finite `X`-coordinates
  of `2*E_2b(ℚ)_tors` from `E2bTorsion.lean`) is a nonzero rational square.
* `euv_six_finite_points_and_no_lift`: on every fiber with `U > 0`, `V > 0`, `W > 0`,
  `U^2 + V^2 = W^2`, Peschmann's `E_uV` carries six distinct finite rational points
  `(±2, ±4*U^2)` and `(±2*V/W, 0)` (eight projective points including `∞_±`), and at
  `u_0 = ±2*V/W`, `u_0^2 - 4 = -4*U^2/W^2 < 0` is never a rational square — proving `k = 0`
  algebraically without any bounded point search (`hyperellratpoints`).
-/

namespace CurveEquivalences

/-- Peschmann's `E_3` quartic: `Y^2 = (V^2 * w^2 + 4 * U^2) * (W^2 * w^2 + 4 * U^2)`. -/
def OnE3 (U V W w Y : ℚ) : Prop :=
  Y ^ 2 = (V ^ 2 * w ^ 2 + 4 * U ^ 2) * (W ^ 2 * w ^ 2 + 4 * U ^ 2)

/-- Face-pair quartic `Q_VW: z^2 = (t^2 + V^2) * (t^2 + W^2)`. -/
def OnQVW (V W t z : ℚ) : Prop :=
  z ^ 2 = (t ^ 2 + V ^ 2) * (t ^ 2 + W ^ 2)

/-- **Exact birational equivalence `Q_VW ≅ E_3` over `ℚ`** on the open sets `t ≠ 0` and `w ≠ 0`. -/
theorem e3_qvw_birational {U V W : ℚ} (hU : U ≠ 0) :
    (∀ t z : ℚ, t ≠ 0 → OnQVW V W t z →
      let w := 2 * U / t
      let Y := 4 * U ^ 2 * z / t ^ 2
      w ≠ 0 ∧ OnE3 U V W w Y ∧ 2 * U / w = t ∧ Y / w ^ 2 = z) ∧
    (∀ w Y : ℚ, w ≠ 0 → OnE3 U V W w Y →
      let t := 2 * U / w
      let z := Y / w ^ 2
      t ≠ 0 ∧ OnQVW V W t z ∧ 2 * U / t = w ∧ 4 * U ^ 2 * z / t ^ 2 = Y) := by
  constructor
  · intro t z ht hQ w Y
    have hw : w ≠ 0 := div_ne_zero (mul_ne_zero (by norm_num) hU) ht
    refine ⟨hw, ?_, ?_, ?_⟩
    · unfold OnE3; unfold OnQVW at hQ; dsimp only [w, Y]
      field_simp [ht]
      linear_combination 16 * hQ
    · dsimp only [w]; field_simp [ht, hU]
    · dsimp only [w, Y]; field_simp [ht, hU]; ring
  · intro w Y hw hE t z
    have ht : t ≠ 0 := div_ne_zero (mul_ne_zero (by norm_num) hU) hw
    refine ⟨ht, ?_, ?_, ?_⟩
    · unfold OnQVW; unfold OnE3 at hE; dsimp only [t, z]
      field_simp [hw]
      linear_combination hE
    · dsimp only [t]; field_simp [hw, hU]
    · dsimp only [t, z]; field_simp [hw, hU]; ring

/-- Peschmann's `E_uV` quartic: `Y^2 = (V^2 * u^2 + 4 * (U^2 - V^2)) * (W^2 * u^2 - 4 * V^2)`. -/
def OnEuV (U V W u Y : ℚ) : Prop :=
  Y ^ 2 = (V ^ 2 * u ^ 2 + 4 * (U ^ 2 - V ^ 2)) * (W ^ 2 * u ^ 2 - 4 * V ^ 2)

/-- **Forward birational map from `E_uV` to its Weierstrass cubic**
`y^2 = x * (x^2 - 2*b*x + b^2 - 4*a*c)` with `a = V^2*W^2`, `b = 4*(U^4 - 2*V^4)`,
`c = -16*V^2*(U^2 - V^2)` under `W^2 = U^2 + V^2`. -/
theorem euv_to_weierstrass {U V W u Y : ℚ} (hpyth : U ^ 2 + V ^ 2 = W ^ 2)
    (hEuV : OnEuV U V W u Y) :
    let a := V ^ 2 * W ^ 2
    let b := 4 * (U ^ 4 - 2 * V ^ 4)
    let c := -16 * V ^ 2 * (U ^ 2 - V ^ 2)
    let x := 2 * a * u ^ 2 + 2 * V * W * Y + b
    let y := 2 * V * W * u * x
    y ^ 2 = x * (x ^ 2 - 2 * b * x + b ^ 2 - 4 * a * c) := by
  intro a b c x y
  unfold OnEuV at hEuV
  have hpoly : a * u ^ 4 + b * u ^ 2 + c =
      (V ^ 2 * u ^ 2 + 4 * (U ^ 2 - V ^ 2)) * (W ^ 2 * u ^ 2 - 4 * V ^ 2) := by
    dsimp only [a, b, c]
    rw [← hpyth]
    ring
  have hY2 : Y ^ 2 = a * u ^ 4 + b * u ^ 2 + c := hEuV.trans hpoly.symm
  dsimp only [x, y]
  linear_combination 4 * V ^ 2 * W ^ 2 * (2 * a * u ^ 2 + 2 * V * W * Y + b) * (-hY2)

/-- **Dual 2-isogeny from `E_uV`'s Weierstrass cubic to `E_2b`:**
The standard 2-isogeny with kernel `(0, 0)` connects `y^2 = x*(x^2 - 2*b*x + b^2 - 4*a*c)` to
`y_1^2 = x_1*(x_1^2 + b*x_1 + a*c)`. Under `x_1 = 4*(X_0 + V^4)`, `y_1 = 8*Y_0` and
`X = X_0 - U^2*V^2`, the target cubic is identically `E_2b`. -/
theorem euv_dual_two_isogeny_is_e2b {U V W X₀ : ℚ} (hpyth : U ^ 2 + V ^ 2 = W ^ 2) :
    let a := V ^ 2 * W ^ 2
    let b := 4 * (U ^ 4 - 2 * V ^ 4)
    let c := -16 * V ^ 2 * (U ^ 2 - V ^ 2)
    let x₁ := 4 * (X₀ + V ^ 4)
    let X := X₀ - U ^ 2 * V ^ 2
    (x₁ * (x₁ ^ 2 + b * x₁ + a * c) = 64 * (X₀ * (X₀ + U ^ 4) * (X₀ + V ^ 4))) ∧
    ((X + V ^ 2 * W ^ 2) * (X + U ^ 2 * W ^ 2) * (X + U ^ 2 * V ^ 2) =
      X₀ * (X₀ + U ^ 4) * (X₀ + V ^ 4)) := by
  intro a b c x₁ X
  constructor
  · dsimp only [a, b, c, x₁]
    rw [← hpyth]
    ring
  · dsimp only [X]
    rw [← hpyth]
    ring

/-- **Cuboid-to-`E_2b` map and 4-square condition (`docs/math/face-exclusion.md`):**
A perfect cuboid with edges `k*U, k*V, c` (`k > 0, c > 0`) maps to a point `(X, Y)` on
`E_2b: Y^2 = (X + V^2*W^2)(X + U^2*W^2)(X + U^2*V^2)` where `X = (U*V*W/t)^2` is a nonzero square
and all three shifted coordinates `X + V^2*W^2`, `X + U^2*W^2`, `X + U^2*V^2` are squares. -/
theorem cuboid_to_e2b_four_squares {U V W k c d_ac d_bc g : ℚ}
    (hU : 0 < U) (hV : 0 < V) (hW : 0 < W) (hk : 0 < k) (hc : 0 < c)
    (hpyth : U ^ 2 + V ^ 2 = W ^ 2)
    (h_ac : (k * U) ^ 2 + c ^ 2 = d_ac ^ 2)
    (h_bc : (k * V) ^ 2 + c ^ 2 = d_bc ^ 2)
    (h_sp : (k * U) ^ 2 + (k * V) ^ 2 + c ^ 2 = g ^ 2) :
    let t := c / k
    let w := (d_ac / k) * (d_bc / k) * (g / k)
    let X := (U * V * W / t) ^ 2
    let Y := U ^ 2 * V ^ 2 * W ^ 2 * w / t ^ 3
    X ≠ 0 ∧
    Y ^ 2 = (X + V ^ 2 * W ^ 2) * (X + U ^ 2 * W ^ 2) * (X + U ^ 2 * V ^ 2) ∧
    (∃ r : ℚ, r ≠ 0 ∧ X = r ^ 2) ∧
    (∃ r : ℚ, X + V ^ 2 * W ^ 2 = r ^ 2) ∧
    (∃ r : ℚ, X + U ^ 2 * W ^ 2 = r ^ 2) ∧
    (∃ r : ℚ, X + U ^ 2 * V ^ 2 = r ^ 2) := by
  intro t w X Y
  have hk_ne : k ≠ 0 := ne_of_gt hk
  have ht_ne : t ≠ 0 := div_ne_zero (ne_of_gt hc) hk_ne
  have h1 : t ^ 2 + U ^ 2 = (d_ac / k) ^ 2 := by
    dsimp only [t]; field_simp [hk_ne]; linarith
  have h2 : t ^ 2 + V ^ 2 = (d_bc / k) ^ 2 := by
    dsimp only [t]; field_simp [hk_ne]; linarith
  have h3 : t ^ 2 + W ^ 2 = (g / k) ^ 2 := by
    dsimp only [t]; field_simp [hk_ne]; nlinarith [hpyth, h_sp]
  have hX1 : X + V ^ 2 * W ^ 2 = (V * W * (d_ac / k) / t) ^ 2 := by
    calc X + V ^ 2 * W ^ 2 = (V * W / t) ^ 2 * (t ^ 2 + U ^ 2) := by
          dsimp only [X]; field_simp [ht_ne]; ring
      _ = (V * W / t) ^ 2 * (d_ac / k) ^ 2 := by rw [h1]
      _ = (V * W * (d_ac / k) / t) ^ 2 := by ring
  have hX2 : X + U ^ 2 * W ^ 2 = (U * W * (d_bc / k) / t) ^ 2 := by
    calc X + U ^ 2 * W ^ 2 = (U * W / t) ^ 2 * (t ^ 2 + V ^ 2) := by
          dsimp only [X]; field_simp [ht_ne]; ring
      _ = (U * W / t) ^ 2 * (d_bc / k) ^ 2 := by rw [h2]
      _ = (U * W * (d_bc / k) / t) ^ 2 := by ring
  have hX3 : X + U ^ 2 * V ^ 2 = (U * V * (g / k) / t) ^ 2 := by
    calc X + U ^ 2 * V ^ 2 = (U * V / t) ^ 2 * (t ^ 2 + W ^ 2) := by
          dsimp only [X]; field_simp [ht_ne]; ring
      _ = (U * V / t) ^ 2 * (g / k) ^ 2 := by rw [h3]
      _ = (U * V * (g / k) / t) ^ 2 := by ring
  have hr_ne : U * V * W / t ≠ 0 :=
    div_ne_zero (mul_ne_zero (mul_ne_zero (ne_of_gt hU) (ne_of_gt hV)) (ne_of_gt hW)) ht_ne
  refine ⟨pow_ne_zero 2 hr_ne, ?_, ⟨U * V * W / t, hr_ne, rfl⟩,
    ⟨V * W * (d_ac / k) / t, hX1⟩,
    ⟨U * W * (d_bc / k) / t, hX2⟩,
    ⟨U * V * (g / k) / t, hX3⟩⟩
  rw [hX1, hX2, hX3]
  dsimp only [Y, w]
  field_simp [ht_ne]

/-- **None of the finite `X`-coordinates of `2 * E_2b(ℚ)_tors` (`0` and `-U^2*V^2`) is a nonzero
rational square.** -/
theorem e2b_doubled_torsion_not_nonzero_square {U V : ℚ} (hU : 0 < U) (hV : 0 < V) :
    (¬ ∃ r : ℚ, r ≠ 0 ∧ (0 : ℚ) = r ^ 2) ∧
    (¬ ∃ r : ℚ, r ≠ 0 ∧ -(U ^ 2 * V ^ 2) = r ^ 2) := by
  constructor
  · rintro ⟨r, hr, h0⟩
    exact pow_ne_zero 2 hr h0.symm
  · rintro ⟨r, hr, hneg⟩
    have hpos1 : 0 < U ^ 2 * V ^ 2 := by positivity
    have hpos2 : 0 < r ^ 2 := sq_pos_of_ne_zero hr
    linarith

/-- **Purely algebraic proof of `|E_uV(ℚ)_tors| ≥ 8` and `k = 0` (`peschmann2026b`, §§4.3 & 4.5):**
On every fiber with `U, V, W > 0` and `U^2 + V^2 = W^2`, Peschmann's `E_uV` carries six distinct
finite rational points `(±2, ±4*U^2)` and `(±2*V/W, 0)` (hence eight projective rational points
together with `∞_±`, making Case (b) `|tors| = 6` of Theorem 4.5 vacuous). At the two
non-ramification affine points `u_0 = ±2*V/W`, the lift discriminant `u_0^2 - 4 = -4*U^2/W^2 < 0`
is never a rational square, so `k = 0` holds without any `hyperellratpoints` search. -/
theorem euv_six_finite_points_and_no_lift {U V W : ℚ}
    (hU : 0 < U) (hV : 0 < V) (hW : 0 < W) (hpyth : U ^ 2 + V ^ 2 = W ^ 2) :
    OnEuV U V W 2 (4 * U ^ 2) ∧
    OnEuV U V W 2 (-(4 * U ^ 2)) ∧
    OnEuV U V W (-2) (4 * U ^ 2) ∧
    OnEuV U V W (-2) (-(4 * U ^ 2)) ∧
    OnEuV U V W (2 * V / W) 0 ∧
    OnEuV U V W (-(2 * V / W)) 0 ∧
    (2 * V / W ≠ 2) ∧ (2 * V / W ≠ -2) ∧ (2 * V / W ≠ -(2 * V / W)) ∧
    (¬ ∃ r : ℚ, (2 * V / W) ^ 2 - 4 = r ^ 2) ∧
    (¬ ∃ r : ℚ, (-(2 * V / W)) ^ 2 - 4 = r ^ 2) := by
  have hW_ne : W ≠ 0 := ne_of_gt hW
  have hVW_lt : V < W := by nlinarith
  have hdisc : (2 * V / W) ^ 2 - 4 = -(4 * U ^ 2 / W ^ 2) := by
    field_simp [hW_ne]
    rw [← hpyth]
    ring
  have hdisc_neg : (2 * V / W) ^ 2 - 4 < 0 := by
    rw [hdisc]
    have : 0 < 4 * U ^ 2 / W ^ 2 := by positivity
    linarith
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · unfold OnEuV; rw [← hpyth]; ring
  · unfold OnEuV; rw [← hpyth]; ring
  · unfold OnEuV; rw [← hpyth]; ring
  · unfold OnEuV; rw [← hpyth]; ring
  · unfold OnEuV; field_simp [hW_ne]; ring
  · unfold OnEuV; field_simp [hW_ne]; ring
  · intro h
    have : 2 * V = 2 * W := by
      have := congrArg (· * W) h
      field_simp [hW_ne] at this
      linarith
    linarith
  · intro h
    have : 0 < 2 * V / W := by positivity
    linarith
  · intro h
    have : 0 < 2 * V / W := by positivity
    linarith
  · rintro ⟨r, hr⟩
    have : 0 ≤ r ^ 2 := sq_nonneg r
    linarith
  · rintro ⟨r, hr⟩
    have : 0 ≤ r ^ 2 := sq_nonneg r
    have hsame : (-(2 * V / W)) ^ 2 - 4 = (2 * V / W) ^ 2 - 4 := by ring
    linarith

end CurveEquivalences

#print axioms CurveEquivalences.e3_qvw_birational
#print axioms CurveEquivalences.euv_to_weierstrass
#print axioms CurveEquivalences.euv_dual_two_isogeny_is_e2b
#print axioms CurveEquivalences.cuboid_to_e2b_four_squares
#print axioms CurveEquivalences.e2b_doubled_torsion_not_nonzero_square
#print axioms CurveEquivalences.euv_six_finite_points_and_no_lift
