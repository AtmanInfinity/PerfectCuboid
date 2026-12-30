module

public import Mathlib.Tactic.Ring
public import Mathlib.Tactic.Linarith
public import Mathlib.Tactic.FieldSimp
public import Mathlib.Tactic.LinearCombination

@[expose] public section

/-!
# Algebraic face-exclusion reduction (Golden Library Pilot B)

Formalizes the algebraic core of `docs/math/face-exclusion.md` (compare de Grey, Gibbs and Helm,
`arXiv:2401.06784` [degrey2024], §7.1.3): for positive rationals `U, V, W` with `U^2 + V^2 = W^2`
and any pair `(A, B)` chosen from `(U, V)`, `(U, W)`, `(V, W)`:

* `Q_AB`: the smooth affine quartic `z^2 = (t^2 + A^2)(t^2 + B^2)`.
* `E_AB`: the Weierstrass cubic `y^2 = x(x - (A + B)^2)(x - (A - B)^2)` (the exact Jacobian
  model of `Q_AB` over `ℚ`, matching `src/fiber_curves.py` including its quadratic twist).

## Main results

* `forward_on_E`: the rational map `φ(t, z) = (2*t^2 + A^2 + B^2 - 2*z, -2*t*(2*t^2 + A^2 + B^2 - 2*z))`
  sends every point `(t, z)` on `Q_AB` to a point on `E_AB`.
* `forward_x_ne_zero`: when `A > 0`, `B > 0`, `A ≠ B`, the image `x`-coordinate never vanishes.
* `forward_y_ne_zero`: when `A > 0`, `B > 0`, `A ≠ B`, and `t ≠ 0`, the image `y`-coordinate is
  nonzero, so `φ(t, z)` is distinct from all three affine 2-torsion points `(0, 0)`,
  `((A + B)^2, 0)`, and `((A - B)^2, 0)`.
* `inverse_left`, `inverse_right`, `inverse_on_Q`: on `{x ≠ 0}`, the explicit inverse
  `ψ(x, y) = (-y/(2*x), (y/(2*x))^2 + (A^2 + B^2 - x)/2)` gives a bijection between
  `Q_AB(ℚ)` and `{ (x, y) ∈ E_AB(ℚ) | x ≠ 0 }`.
* `two_torsion_points_distinct`: the three affine 2-torsion points on `E_AB` are pairwise distinct
  when `A > 0`, `B > 0`, `A ≠ B`.
* `cuboid_gives_quartic_points`: any perfect cuboid with edges in ratio `U : V` yields a point
  on `Q_AB` with `t ≠ 0` for all three pairs `(U, V)`, `(U, W)`, `(V, W)`.
* `face_exclusion_of_no_y_ne_zero`: if every affine rational point `(x, y)` on `E_AB` has `y = 0`
  (as holds whenever `rk(E_AB(ℚ)) = 0` and `|E_AB(ℚ)_tors| = 4`), then no perfect cuboid has two
  edges in ratio `U : V`.
* `halcke_face_point_witness` & `trivial_t_zero_maps_to_y_zero`: non-degenerate anti-vacuity
  witness from Halcke's brick `(44, 117, 240)` on `Q_{44, 117}`, plus the trivial `t = 0` check.

## Trust boundary (Auditor note)

What is kernel-checked here is the complete algebraic implication from a perfect cuboid with edge
ratio `U : V` to the existence of a rational point `(x, y) ∈ E_AB(ℚ)` with `y ≠ 0` (distinct from
the three 2-torsion points and `O`). What remains outside the Lean kernel is the per-fiber
certification (via PARI 2-descent or certified `L(E_AB, 1) ≠ 0` with Gross–Zagier–Kolyvagin and
modularity) that `|E_AB(ℚ)| = 4`, which implies every affine rational point on `E_AB` has `y = 0`.
-/

namespace FaceExclusion

/-- The affine quartic `Q_AB: z^2 = (t^2 + A^2)(t^2 + B^2)` over `ℚ`. -/
def OnQuartic (A B t z : ℚ) : Prop :=
  z ^ 2 = (t ^ 2 + A ^ 2) * (t ^ 2 + B ^ 2)

/-- The Weierstrass cubic `E_AB: y^2 = x(x - (A + B)^2)(x - (A - B)^2)` over `ℚ`. -/
def OnWeierstrass (A B x y : ℚ) : Prop :=
  y ^ 2 = x * (x - (A + B) ^ 2) * (x - (A - B) ^ 2)

/-- Forward map `φ : Q_AB → E_AB`, `x = 2*t^2 + A^2 + B^2 - 2*z`, `y = -2*t*x`. -/
def phiX (A B t z : ℚ) : ℚ :=
  2 * t ^ 2 + A ^ 2 + B ^ 2 - 2 * z

def phiY (A B t z : ℚ) : ℚ :=
  -2 * t * phiX A B t z

/-- Inverse map `ψ : { (x, y) ∈ E_AB | x ≠ 0 } → Q_AB`. -/
def psiT (x y : ℚ) : ℚ :=
  -y / (2 * x)

def psiZ (A B x y : ℚ) : ℚ :=
  (psiT x y) ^ 2 + (A ^ 2 + B ^ 2 - x) / 2

/-- **Forward map lands on `E_AB`.** -/
theorem forward_on_E {A B t z : ℚ} (hQ : OnQuartic A B t z) :
    OnWeierstrass A B (phiX A B t z) (phiY A B t z) := by
  unfold OnWeierstrass phiY phiX
  unfold OnQuartic at hQ
  linear_combination -4 * (2 * t ^ 2 + A ^ 2 + B ^ 2 - 2 * z) * hQ

/-- **Non-vanishing of `phiX`** for distinct positive parameters `A, B`. -/
theorem forward_x_ne_zero {A B t z : ℚ} (hA : 0 < A) (hB : 0 < B) (hAB : A ≠ B)
    (hQ : OnQuartic A B t z) : phiX A B t z ≠ 0 := by
  intro hx0
  unfold phiX at hx0
  unfold OnQuartic at hQ
  have hdiff : (A - B) ^ 2 * (A + B) ^ 2 = 0 := by
    linear_combination (2 * t ^ 2 + A ^ 2 + B ^ 2 + 2 * z) * hx0 + 4 * hQ
  have hAB1 : A - B ≠ 0 := sub_ne_zero.mpr hAB
  have hAB2 : A + B ≠ 0 := ne_of_gt (add_pos hA hB)
  have hne : (A - B) ^ 2 * (A + B) ^ 2 ≠ 0 :=
    mul_ne_zero (pow_ne_zero 2 hAB1) (pow_ne_zero 2 hAB2)
  exact hne hdiff

/-- **Non-vanishing of `phiY`** when `t ≠ 0` and `A, B > 0`, `A ≠ B`. -/
theorem forward_y_ne_zero {A B t z : ℚ} (hA : 0 < A) (hB : 0 < B) (hAB : A ≠ B)
    (ht : t ≠ 0) (hQ : OnQuartic A B t z) : phiY A B t z ≠ 0 := by
  unfold phiY
  have hx := forward_x_ne_zero hA hB hAB hQ
  have h2t : -2 * t ≠ 0 := mul_ne_zero (by norm_num) ht
  exact mul_ne_zero h2t hx

/-- **Left inverse:** `ψ(φ(t, z)) = (t, z)` for every point `(t, z)` on `Q_AB` (`A, B > 0, A ≠ B`). -/
theorem inverse_left {A B t z : ℚ} (hA : 0 < A) (hB : 0 < B) (hAB : A ≠ B)
    (hQ : OnQuartic A B t z) :
    psiT (phiX A B t z) (phiY A B t z) = t ∧
    psiZ A B (phiX A B t z) (phiY A B t z) = z := by
  have hx := forward_x_ne_zero hA hB hAB hQ
  have ht : psiT (phiX A B t z) (phiY A B t z) = t := by
    unfold psiT phiY
    field_simp [hx]
  refine ⟨ht, ?_⟩
  unfold psiZ
  rw [ht]
  unfold phiX
  ring

/-- **Right inverse & image on `Q_AB`:** on `{x ≠ 0}`, `ψ` maps `E_AB` into `Q_AB` with `φ(ψ(x, y)) = (x, y)`. -/
theorem inverse_right_and_on_Q {A B x y : ℚ} (hx : x ≠ 0) (hE : OnWeierstrass A B x y) :
    OnQuartic A B (psiT x y) (psiZ A B x y) ∧
    phiX A B (psiT x y) (psiZ A B x y) = x ∧
    phiY A B (psiT x y) (psiZ A B x y) = y := by
  unfold OnWeierstrass at hE
  refine ⟨?_, ?_, ?_⟩
  · unfold OnQuartic psiZ psiT
    field_simp [hx]
    linear_combination -4 * x ^ 3 * hE
  · unfold phiX psiZ psiT
    field_simp [hx]
    ring
  · unfold phiY phiX psiZ psiT
    field_simp [hx]
    ring

/-- **The three affine 2-torsion points** `(0, 0)`, `((A + B)^2, 0)`, `((A - B)^2, 0)` lie on
`E_AB` and are pairwise distinct whenever `A > 0`, `B > 0`, `A ≠ B`. -/
theorem two_torsion_points_distinct {A B : ℚ} (hA : 0 < A) (hB : 0 < B) (hAB : A ≠ B) :
    OnWeierstrass A B 0 0 ∧
    OnWeierstrass A B ((A + B) ^ 2) 0 ∧
    OnWeierstrass A B ((A - B) ^ 2) 0 ∧
    (0 : ℚ) ≠ (A + B) ^ 2 ∧
    (0 : ℚ) ≠ (A - B) ^ 2 ∧
    (A + B) ^ 2 ≠ (A - B) ^ 2 := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩
  · unfold OnWeierstrass; ring
  · unfold OnWeierstrass; ring
  · unfold OnWeierstrass; ring
  · exact ne_of_lt (pow_pos (add_pos hA hB) 2)
  · exact ne_of_lt (sq_pos_of_ne_zero (sub_ne_zero.mpr hAB))
  · intro h
    have h4 : 4 * A * B = 0 := by linarith
    have hpos : 0 < 4 * A * B := by positivity
    linarith

/-- Any rational cuboid (positive rationals `a = k*U, b = k*V, c` with `k > 0` and all three face
diagonals plus space diagonal rational) yields a point on `Q_AB` with `t = c / k ≠ 0` for every
choice `(A, B) ∈ {(U, V), (U, W), (V, W)}`. -/
theorem cuboid_gives_quartic_points {U V W k c d_ac d_bc g : ℚ}
    (_hU : 0 < U) (_hV : 0 < V) (_hW : 0 < W) (hk : 0 < k) (hc : 0 < c)
    (hpyth : U ^ 2 + V ^ 2 = W ^ 2)
    (h_ac : (k * U) ^ 2 + c ^ 2 = d_ac ^ 2)
    (h_bc : (k * V) ^ 2 + c ^ 2 = d_bc ^ 2)
    (h_sp : (k * U) ^ 2 + (k * V) ^ 2 + c ^ 2 = g ^ 2) :
    let t := c / k
    t ≠ 0 ∧
    OnQuartic U V t ((d_ac / k) * (d_bc / k)) ∧
    OnQuartic U W t ((d_ac / k) * (g / k)) ∧
    OnQuartic V W t ((d_bc / k) * (g / k)) := by
  intro t
  have hk_ne : k ≠ 0 := ne_of_gt hk
  have ht_ne : t ≠ 0 := div_ne_zero (ne_of_gt hc) hk_ne
  have h1 : t ^ 2 + U ^ 2 = (d_ac / k) ^ 2 := by
    dsimp only [t]; field_simp [hk_ne]; linarith
  have h2 : t ^ 2 + V ^ 2 = (d_bc / k) ^ 2 := by
    dsimp only [t]; field_simp [hk_ne]; linarith
  have h3 : t ^ 2 + W ^ 2 = (g / k) ^ 2 := by
    dsimp only [t]; field_simp [hk_ne]; nlinarith [hpyth, h_sp]
  refine ⟨ht_ne, ?_, ?_, ?_⟩
  · unfold OnQuartic; rw [h1, h2]; ring
  · unfold OnQuartic; rw [h1, h3]; ring
  · unfold OnQuartic; rw [h2, h3]; ring

/-- **Main algebraic face-exclusion theorem (`docs/math/face-exclusion.md`).**
For positive rationals `U, V, W` with `U^2 + V^2 = W^2` and `U ≠ V`:
if on any one of the three pair curves `E_UV`, `E_UW`, `E_VW` every affine rational point `(x, y)`
satisfies `y = 0` (which holds whenever `|E_AB(ℚ)| = 4`, since `O` and the three distinct 2-torsion
points already have `y = 0`), then no perfect cuboid has two edges in ratio `U : V`. -/
theorem face_exclusion_of_no_y_ne_zero {U V W : ℚ}
    (hU : 0 < U) (hV : 0 < V) (hW : 0 < W) (hUV : U ≠ V) (hpyth : U ^ 2 + V ^ 2 = W ^ 2)
    (hExcl : (∀ x y : ℚ, OnWeierstrass U V x y → y = 0) ∨
             (∀ x y : ℚ, OnWeierstrass U W x y → y = 0) ∨
             (∀ x y : ℚ, OnWeierstrass V W x y → y = 0)) :
    ¬ ∃ (k c d_ac d_bc g : ℚ),
      0 < k ∧ 0 < c ∧
      (k * U) ^ 2 + c ^ 2 = d_ac ^ 2 ∧
      (k * V) ^ 2 + c ^ 2 = d_bc ^ 2 ∧
      (k * U) ^ 2 + (k * V) ^ 2 + c ^ 2 = g ^ 2 := by
  intro ⟨k, c, d_ac, d_bc, g, hk, hc, h_ac, h_bc, h_sp⟩
  have hUW : U ≠ W := by
    intro h; subst h; nlinarith
  have hVW : V ≠ W := by
    intro h; subst h; nlinarith
  obtain ⟨ht_ne, hQ_uv, hQ_uw, hQ_vw⟩ :=
    cuboid_gives_quartic_points hU hV hW hk hc hpyth h_ac h_bc h_sp
  rcases hExcl with hE_uv | hE_uw | hE_vw
  · exact forward_y_ne_zero hU hV hUV ht_ne hQ_uv (hE_uv _ _ (forward_on_E hQ_uv))
  · exact forward_y_ne_zero hU hW hUW ht_ne hQ_uw (hE_uw _ _ (forward_on_E hQ_uw))
  · exact forward_y_ne_zero hV hW hVW ht_ne hQ_vw (hE_vw _ _ (forward_on_E hQ_vw))

/-- **Trivial `t = 0` points on `Q_AB`** map under `φ` to the 2-torsion points `((A ∓ B)^2, 0)`
with `y = 0`, confirming they are excluded by the `y ≠ 0` criterion. -/
theorem trivial_t_zero_maps_to_y_zero (A B : ℚ) :
    OnQuartic A B 0 (A * B) ∧
    OnQuartic A B 0 (-(A * B)) ∧
    phiX A B 0 (A * B) = (A - B) ^ 2 ∧ phiY A B 0 (A * B) = 0 ∧
    phiX A B 0 (-(A * B)) = (A + B) ^ 2 ∧ phiY A B 0 (-(A * B)) = 0 := by
  simp only [OnQuartic, phiX, phiY]
  refine ⟨by ring, by ring, by ring, by ring, by ring, by ring⟩

/-- **Non-degenerate anti-vacuity witness (Halcke's 1719 Euler brick):**
On the primitive face `(U, V, W) = (44, 117, 125)`, the third edge `t = 240 ≠ 0` gives the
rational point `(240, 244 * 267) = (240, 65148)` on `Q_{44, 117}`, which maps under `φ` to a
point `(x, y)` on `E_{44, 117}` with `x = 529 ≠ 0`, `y = -253920 ≠ 0` (distinct from all three
2-torsion points) and round-trips through `ψ`. -/
theorem halcke_face_point_witness :
    OnQuartic 44 117 240 65148 ∧
    OnWeierstrass 44 117 (phiX 44 117 240 65148) (phiY 44 117 240 65148) ∧
    phiX 44 117 240 65148 = 529 ∧
    phiY 44 117 240 65148 = -253920 ∧
    psiT 529 (-253920) = 240 ∧
    psiZ 44 117 529 (-253920) = 65148 := by
  simp only [OnQuartic, OnWeierstrass, phiX, phiY, psiT, psiZ]
  norm_num

end FaceExclusion

#print axioms FaceExclusion.forward_on_E
#print axioms FaceExclusion.forward_x_ne_zero
#print axioms FaceExclusion.forward_y_ne_zero
#print axioms FaceExclusion.inverse_left
#print axioms FaceExclusion.inverse_right_and_on_Q
#print axioms FaceExclusion.two_torsion_points_distinct
#print axioms FaceExclusion.cuboid_gives_quartic_points
#print axioms FaceExclusion.face_exclusion_of_no_y_ne_zero
#print axioms FaceExclusion.trivial_t_zero_maps_to_y_zero
#print axioms FaceExclusion.halcke_face_point_witness
