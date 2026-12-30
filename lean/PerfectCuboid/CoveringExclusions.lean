module

public import Mathlib.Tactic.Ring
public import Mathlib.Tactic.Linarith
public import Mathlib.Tactic.FieldSimp
public import Mathlib.Tactic.LinearCombination

@[expose] public section

/-!
# Algebraic covering-class exclusions (Golden Library Pilot D)

Formalizes the algebraic core of Sections 3 and 4.1 of `docs/math/covering-exclusions.md`:

* **Section 3 (Uniform infinity-class elimination via `E_0(ℚ(i))`):**
  On the genus-5 cuboid fiber curve `C_{U,V,W}: y_U^2 = T^2 + U^2, y_V^2 = T^2 + V^2,
  y_W^2 = T^2 + W^2` (`U^2 + V^2 = W^2`), proves the exact `ℚ(i)`-polynomial identity
  `S^2 = 2 * (W*y_U + U*y_W) * (W*y_V + V*y_W) * W^4 * ((y_W + T)^4 - (U + i*V)^4)`
  via three factored sub-lemmas, proves `μ = (y_W + T)/(U + i*V) ∉ {0, ±1, ±i}` for positive
  `U, V` and `y_W + T ≠ 0`, and deduces that no positive rational point on `C_{U,V,W}` can have
  `d_∞(P) = 1` (assuming the classical fact that `w^2 = μ^4 - 1` has only the degenerate
  `ℚ(i)`-solutions `μ ∈ {0, ±1, ±i}`).
* **Section 4.1 (Identity-class elimination via `E_±` and `C_±`):**
  Proves the `R^2` cross-cover identity `R^2 = 2*(y_U + y_W)*(y_V + y_W)*(y_U*y_V - U*V)*(T^2 - U*V + y_U*y_V)`,
  the rational map `E_± → C_±`, and that all seven finite visible torsion points of `E_±` lie on
  `E_±` and map solely to poles or degenerate values `s ∈ {0, ±1, ±R_±/W}`.

## Trust boundary (Auditor note)

What is kernel-checked here are the exact Gaussian-rational and rational identities, non-degeneracy
of `μ = (y_W + T)/(U + i*V)`, the infinity-class exclusion implication, and the `E_± → C_±`
covering map and visible-torsion degeneracy. What remains outside the Lean kernel is the classical
arithmetic fact that `E_0(ℚ(i))` has rank 0 and order 8 (giving `μ ∈ {0, ±1, ±i}` for
`w^2 = μ^4 - 1`), and the per-fiber 2-Selmer / rank-0 / torsion certifications.
-/

namespace CoveringExclusions

/-- Minimal self-contained model of the Gaussian rational field `ℚ(i)`. -/
@[ext]
structure Qi where
  re : ℚ
  im : ℚ

namespace Qi

def zero : Qi := ⟨0, 0⟩
def one : Qi := ⟨1, 0⟩
def I : Qi := ⟨0, 1⟩
def ofRat (q : ℚ) : Qi := ⟨q, 0⟩
def add (a b : Qi) : Qi := ⟨a.re + b.re, a.im + b.im⟩
def neg (a : Qi) : Qi := ⟨-a.re, -a.im⟩
def sub (a b : Qi) : Qi := ⟨a.re - b.re, a.im - b.im⟩
def mul (a b : Qi) : Qi := ⟨a.re * b.re - a.im * b.im, a.re * b.im + a.im * b.re⟩

instance : CommRing Qi where
  zero := zero
  one := one
  add := add
  neg := neg
  sub := sub
  mul := mul
  add_assoc := by
    rintro ⟨a1, a2⟩ ⟨b1, b2⟩ ⟨c1, c2⟩
    show Qi.mk ((a1 + b1) + c1) ((a2 + b2) + c2) = Qi.mk (a1 + (b1 + c1)) (a2 + (b2 + c2))
    ext <;> dsimp <;> ring
  zero_add := by
    rintro ⟨a1, a2⟩
    show Qi.mk (0 + a1) (0 + a2) = Qi.mk a1 a2
    ext <;> dsimp <;> ring
  add_zero := by
    rintro ⟨a1, a2⟩
    show Qi.mk (a1 + 0) (a2 + 0) = Qi.mk a1 a2
    ext <;> dsimp <;> ring
  add_comm := by
    rintro ⟨a1, a2⟩ ⟨b1, b2⟩
    show Qi.mk (a1 + b1) (a2 + b2) = Qi.mk (b1 + a1) (b2 + a2)
    ext <;> dsimp <;> ring
  nsmul := @nsmulRec Qi ⟨zero⟩ ⟨add⟩
  nsmul_zero _ := rfl
  nsmul_succ _ _ := rfl
  zsmul := @zsmulRec Qi ⟨zero⟩ ⟨add⟩ ⟨neg⟩ (@nsmulRec Qi ⟨zero⟩ ⟨add⟩)
  zsmul_zero' _ := rfl
  zsmul_succ' _ _ := rfl
  zsmul_neg' _ _ := rfl
  neg_add_cancel := by
    rintro ⟨a1, a2⟩
    show Qi.mk (-a1 + a1) (-a2 + a2) = Qi.mk 0 0
    ext <;> dsimp <;> ring
  sub_eq_add_neg := by
    rintro ⟨a1, a2⟩ ⟨b1, b2⟩
    show Qi.mk (a1 - b1) (a2 - b2) = Qi.mk (a1 + -b1) (a2 + -b2)
    ext <;> dsimp <;> ring
  mul_assoc := by
    rintro ⟨a1, a2⟩ ⟨b1, b2⟩ ⟨c1, c2⟩
    show Qi.mk ((a1 * b1 - a2 * b2) * c1 - (a1 * b2 + a2 * b1) * c2)
               ((a1 * b1 - a2 * b2) * c2 + (a1 * b2 + a2 * b1) * c1) =
         Qi.mk (a1 * (b1 * c1 - b2 * c2) - a2 * (b1 * c2 + b2 * c1))
               (a1 * (b1 * c2 + b2 * c1) + a2 * (b1 * c1 - b2 * c2))
    ext <;> dsimp <;> ring
  one_mul := by
    rintro ⟨a1, a2⟩
    show Qi.mk (1 * a1 - 0 * a2) (1 * a2 + 0 * a1) = Qi.mk a1 a2
    ext <;> dsimp <;> ring
  mul_one := by
    rintro ⟨a1, a2⟩
    show Qi.mk (a1 * 1 - a2 * 0) (a1 * 0 + a2 * 1) = Qi.mk a1 a2
    ext <;> dsimp <;> ring
  left_distrib := by
    rintro ⟨a1, a2⟩ ⟨b1, b2⟩ ⟨c1, c2⟩
    show Qi.mk (a1 * (b1 + c1) - a2 * (b2 + c2)) (a1 * (b2 + c2) + a2 * (b1 + c1)) =
         Qi.mk ((a1 * b1 - a2 * b2) + (a1 * c1 - a2 * c2))
               ((a1 * b2 + a2 * b1) + (a1 * c2 + a2 * c1))
    ext <;> dsimp <;> ring
  right_distrib := by
    rintro ⟨a1, a2⟩ ⟨b1, b2⟩ ⟨c1, c2⟩
    show Qi.mk ((a1 + b1) * c1 - (a2 + b2) * c2) ((a1 + b1) * c2 + (a2 + b2) * c1) =
         Qi.mk ((a1 * c1 - a2 * c2) + (b1 * c1 - b2 * c2))
               ((a1 * c2 + a2 * c1) + (b1 * c2 + b2 * c1))
    ext <;> dsimp <;> ring
  zero_mul := by
    rintro ⟨a1, a2⟩
    show Qi.mk (0 * a1 - 0 * a2) (0 * a2 + 0 * a1) = Qi.mk 0 0
    ext <;> dsimp <;> ring
  mul_zero := by
    rintro ⟨a1, a2⟩
    show Qi.mk (a1 * 0 - a2 * 0) (a1 * 0 + a2 * 0) = Qi.mk 0 0
    ext <;> dsimp <;> ring
  mul_comm := by
    rintro ⟨a1, a2⟩ ⟨b1, b2⟩
    show Qi.mk (a1 * b1 - a2 * b2) (a1 * b2 + a2 * b1) =
         Qi.mk (b1 * a1 - b2 * a2) (b1 * a2 + b2 * a1)
    ext <;> dsimp <;> ring

@[simp] lemma ofRat_re (q : ℚ) : (ofRat q).re = q := rfl
@[simp] lemma ofRat_im (q : ℚ) : (ofRat q).im = 0 := rfl
@[simp] lemma I_re : I.re = 0 := rfl
@[simp] lemma I_im : I.im = 1 := rfl
@[simp] lemma add_re (a b : Qi) : (a + b).re = a.re + b.re := rfl
@[simp] lemma add_im (a b : Qi) : (a + b).im = a.im + b.im := rfl
@[simp] lemma sub_re (a b : Qi) : (a - b).re = a.re - b.re := rfl
@[simp] lemma sub_im (a b : Qi) : (a - b).im = a.im - b.im := rfl
@[simp] lemma neg_re (a : Qi) : (-a).re = -a.re := rfl
@[simp] lemma neg_im (a : Qi) : (-a).im = -a.im := rfl
@[simp] lemma mul_re (a b : Qi) : (a * b).re = a.re * b.re - a.im * b.im := rfl
@[simp] lemma mul_im (a b : Qi) : (a * b).im = a.re * b.im + a.im * b.re := rfl
@[simp] lemma zero_re : (0 : Qi).re = 0 := rfl
@[simp] lemma zero_im : (0 : Qi).im = 0 := rfl
@[simp] lemma one_re : (1 : Qi).re = 1 := rfl
@[simp] lemma one_im : (1 : Qi).im = 0 := rfl

/-- Explicit inverse in `ℚ(i)`: `(a + b*i)⁻¹ = (a - b*i)/(a^2 + b^2)`. -/
def inv (z : Qi) : Qi :=
  ⟨z.re / (z.re ^ 2 + z.im ^ 2), -z.im / (z.re ^ 2 + z.im ^ 2)⟩

lemma mul_inv_eq_one {z : Qi} (h : z.re ^ 2 + z.im ^ 2 ≠ 0) : z * inv z = 1 := by
  ext
  · simp [inv]; field_simp [h]; ring
  · simp [inv]; field_simp [h]; ring

lemma inv_mul_eq_one {z : Qi} (h : z.re ^ 2 + z.im ^ 2 ≠ 0) : inv z * z = 1 := by
  rw [mul_comm]; exact mul_inv_eq_one h

end Qi

open Qi

/-- Point `(T, y_U, y_V, y_W)` on the genus-5 cuboid fiber curve `C_{U,V,W}`. -/
def OnFiberCurve (U V W T yU yV yW : ℚ) : Prop :=
  U ^ 2 + V ^ 2 = W ^ 2 ∧
  yU ^ 2 = T ^ 2 + U ^ 2 ∧
  yV ^ 2 = T ^ 2 + V ^ 2 ∧
  yW ^ 2 = T ^ 2 + W ^ 2

/-- **Factor lemma 1** for Section 3:
`(W*yU + U*yW - i*V*T)^2 = 2*(W*yU + U*yW)*(U*yW - i*V*T)` on `C_{U,V,W}`. -/
lemma sec3_factor1 {U V W T yU yV yW : ℚ} (hC : OnFiberCurve U V W T yU yV yW) :
    let z1 : Qi := ⟨W * yU + U * yW, -(V * T)⟩
    z1 ^ 2 = ofRat (2 * (W * yU + U * yW)) * ⟨U * yW, -(V * T)⟩ := by
  obtain ⟨hpyth, hyU, _, hyW⟩ := hC
  ext <;> simp [sq]
  · linear_combination W ^ 2 * hyU - U ^ 2 * hyW - T ^ 2 * hpyth
  · ring

/-- **Factor lemma 2** for Section 3:
`(W*yV + V*yW + i*U*T)^2 = 2*(W*yV + V*yW)*(V*yW + i*U*T)` on `C_{U,V,W}`. -/
lemma sec3_factor2 {U V W T yU yV yW : ℚ} (hC : OnFiberCurve U V W T yU yV yW) :
    let z2 : Qi := ⟨W * yV + V * yW, U * T⟩
    z2 ^ 2 = ofRat (2 * (W * yV + V * yW)) * ⟨V * yW, U * T⟩ := by
  obtain ⟨hpyth, _, hyV, hyW⟩ := hC
  ext <;> simp [sq]
  · linear_combination W ^ 2 * hyV - V ^ 2 * hyW - T ^ 2 * hpyth
  · ring

/-- **Factor lemma 3** for Section 3:
`(-4*i)*(yW + T)^2*(U + i*V)^2*(U*yW - i*V*T)*(V*yW + i*U*T) = W^4*((yW + T)^4 - (U + i*V)^4)`. -/
lemma sec3_factor3 {U V W T yU yV yW : ℚ} (hC : OnFiberCurve U V W T yU yV yW) :
    let a : Qi := ⟨0, -4⟩
    let b : Qi := ofRat (yW + T)
    let c : Qi := ⟨U, V⟩
    let d1 : Qi := ⟨U * yW, -(V * T)⟩
    let d2 : Qi := ⟨V * yW, U * T⟩
    a * b ^ 2 * c ^ 2 * d1 * d2 = ofRat (W ^ 4) * (b ^ 4 - c ^ 4) := by
  obtain ⟨hpyth, _, _, hyW⟩ := hC
  ext <;> simp [pow_succ]
  · linear_combination
      (8 * T ^ 2 * U ^ 4 + 8 * T ^ 2 * U ^ 2 * V ^ 2 + 8 * T ^ 2 * V ^ 4 - 7 * T ^ 2 * W ^ 4 +
       8 * U ^ 2 * V ^ 2 * W ^ 2 - W ^ 6 + yW ^ 2 * (8 * U ^ 2 * V ^ 2 - W ^ 4) +
       yW * (4 * T * U ^ 4 + 8 * T * U ^ 2 * V ^ 2 + 4 * T * V ^ 4 - 4 * T * W ^ 4)) * hyW +
      (8 * T ^ 4 * U ^ 2 + 8 * T ^ 4 * V ^ 2 + 8 * T ^ 3 * U ^ 2 * yW + 8 * T ^ 3 * V ^ 2 * yW +
       W ^ 6 + W ^ 4 * (8 * T ^ 2 + 4 * T * yW + U ^ 2 + V ^ 2) +
       W ^ 2 * (8 * T ^ 4 + 8 * T ^ 3 * yW + 8 * T ^ 2 * U ^ 2 + 8 * T ^ 2 * V ^ 2 +
                4 * T * U ^ 2 * yW + 4 * T * V ^ 2 * yW)) * hpyth
  · linear_combination
      (4 * T ^ 2 * U ^ 3 * V - 4 * T ^ 2 * U * V ^ 3 - 4 * U ^ 3 * V * W ^ 2 +
       4 * U * V ^ 3 * W ^ 2 + yW ^ 2 * (-4 * U ^ 3 * V + 4 * U * V ^ 3)) * hyW

/-- **Exact Gaussian-rational identity for Section 3 of `docs/math/covering-exclusions.md`:**
`S^2 = 2 * (W*yU + U*yW) * (W*yV + V*yW) * W^4 * ((yW + T)^4 - (U + i*V)^4)`. -/
theorem infinity_class_gaussian_identity {U V W T yU yV yW : ℚ}
    (hC : OnFiberCurve U V W T yU yV yW) :
    let S : Qi := ⟨1, -1⟩ * ofRat (yW + T) * ⟨U, V⟩ *
                  ⟨W * yU + U * yW, -(V * T)⟩ * ⟨W * yV + V * yW, U * T⟩
    S ^ 2 = ofRat (2 * (W * yU + U * yW) * (W * yV + V * yW) * W ^ 4) *
            (ofRat (yW + T) ^ 4 - (⟨U, V⟩ : Qi) ^ 4) := by
  intro S
  have h1 := sec3_factor1 hC
  have h2 := sec3_factor2 hC
  have h3 := sec3_factor3 hC
  have h1mi : (⟨1, -1⟩ : Qi) ^ 2 = ⟨0, -2⟩ := by
    ext
    · simp [sq]
    · simp [sq]; norm_num
  have hmul : ofRat (2 * (W * yU + U * yW)) * ofRat (2 * (W * yV + V * yW)) * ⟨0, -2⟩ =
      ofRat (2 * (W * yU + U * yW) * (W * yV + V * yW)) * ⟨0, -4⟩ := by
    ext <;> simp
    ring
  have hof : ofRat (2 * (W * yU + U * yW) * (W * yV + V * yW) * W ^ 4) =
      ofRat (2 * (W * yU + U * yW) * (W * yV + V * yW)) * ofRat (W ^ 4) := by
    ext <;> simp
  calc S ^ 2
      = (⟨1, -1⟩ : Qi) ^ 2 * ofRat (yW + T) ^ 2 * (⟨U, V⟩ : Qi) ^ 2 *
          (⟨W * yU + U * yW, -(V * T)⟩ : Qi) ^ 2 * (⟨W * yV + V * yW, U * T⟩ : Qi) ^ 2 := by
        dsimp only [S]; ring
    _ = ⟨0, -2⟩ * ofRat (yW + T) ^ 2 * (⟨U, V⟩ : Qi) ^ 2 *
          (ofRat (2 * (W * yU + U * yW)) * ⟨U * yW, -(V * T)⟩) *
          (ofRat (2 * (W * yV + V * yW)) * ⟨V * yW, U * T⟩) := by
        rw [h1mi, h1, h2]
    _ = (ofRat (2 * (W * yU + U * yW)) * ofRat (2 * (W * yV + V * yW)) * ⟨0, -2⟩) *
          (ofRat (yW + T) ^ 2 * (⟨U, V⟩ : Qi) ^ 2 * ⟨U * yW, -(V * T)⟩ * ⟨V * yW, U * T⟩) := by
        ring
    _ = ofRat (2 * (W * yU + U * yW) * (W * yV + V * yW)) *
          (⟨0, -4⟩ * ofRat (yW + T) ^ 2 * (⟨U, V⟩ : Qi) ^ 2 * ⟨U * yW, -(V * T)⟩ * ⟨V * yW, U * T⟩) := by
        rw [hmul]; ring
    _ = ofRat (2 * (W * yU + U * yW) * (W * yV + V * yW)) *
          (ofRat (W ^ 4) * (ofRat (yW + T) ^ 4 - (⟨U, V⟩ : Qi) ^ 4)) := by
        rw [h3]
    _ = ofRat (2 * (W * yU + U * yW) * (W * yV + V * yW) * W ^ 4) *
          (ofRat (yW + T) ^ 4 - (⟨U, V⟩ : Qi) ^ 4) := by
        rw [hof]; ring

/-- **Non-degeneracy of `μ = (yW + T)/(U + i*V)`:** for `U > 0`, `V > 0`, and `yW + T ≠ 0`,
`μ` is neither `0`, `±1`, nor `±i` (both its real and imaginary parts are nonzero). -/
theorem infinity_mu_not_degenerate {U V yW T : ℚ} (hU : 0 < U) (hV : 0 < V) (hsum : yW + T ≠ 0) :
    let μ : Qi := ofRat (yW + T) * inv ⟨U, V⟩
    μ ≠ 0 ∧ μ ≠ 1 ∧ μ ≠ -1 ∧ μ ≠ I ∧ μ ≠ -I := by
  intro μ
  have hden : 0 < U ^ 2 + V ^ 2 := by positivity
  have hre : μ.re ≠ 0 := by
    dsimp only [μ, inv]
    simp only [mul_re, ofRat_re, ofRat_im, zero_mul, sub_zero]
    exact mul_ne_zero hsum (div_ne_zero (ne_of_gt hU) (ne_of_gt hden))
  have him : μ.im ≠ 0 := by
    dsimp only [μ, inv]
    simp only [mul_im, ofRat_re, ofRat_im, zero_mul, add_zero]
    exact mul_ne_zero hsum (div_ne_zero (neg_ne_zero.mpr (ne_of_gt hV)) (ne_of_gt hden))
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · intro h; exact hre (by rw [h]; rfl)
  · intro h; exact him (by rw [h]; rfl)
  · intro h; exact him (by rw [h]; rfl)
  · intro h; exact hre (by rw [h]; rfl)
  · intro h; exact hre (by rw [h]; rfl)

/-- **Uniform infinity-class exclusion (Section 3 of `docs/math/covering-exclusions.md`):**
Assuming every `ℚ(i)`-solution `(μ, w)` to `w^2 = μ^4 - 1` has `μ ∈ {0, 1, -1, i, -i}`
(from `rk E_0(ℚ(i)) = 0` and `|E_0(ℚ(i))| = 8`), no positive rational point on `C_{U,V,W}`
can satisfy `2*(W*yU + U*yW)*(W*yV + V*yW) = r^2` (`d_∞(P) = 1`). -/
theorem infinity_class_excluded {U V W T yU yV yW : ℚ}
    (hU : 0 < U) (hV : 0 < V) (hW : 0 < W) (hT : 0 < T) (hyU : 0 < yU) (hyV : 0 < yV) (hyW : 0 < yW)
    (hC : OnFiberCurve U V W T yU yV yW)
    (hE0 : ∀ μ w : Qi, w ^ 2 = μ ^ 4 - 1 → μ = 0 ∨ μ = 1 ∨ μ = -1 ∨ μ = I ∨ μ = -I) :
    ¬ ∃ r : ℚ, 2 * (W * yU + U * yW) * (W * yV + V * yW) = r ^ 2 := by
  rintro ⟨r, hr⟩
  have hr_ne : r ≠ 0 := by
    intro h0
    rw [h0] at hr
    have hpos : 0 < 2 * (W * yU + U * yW) * (W * yV + V * yW) := by positivity
    linarith
  have hW_ne : W ≠ 0 := ne_of_gt hW
  have hUV_ne : U ^ 2 + V ^ 2 ≠ 0 := ne_of_gt (by positivity)
  have hsum_ne : yW + T ≠ 0 := ne_of_gt (add_pos hyW hT)
  set S : Qi := ⟨1, -1⟩ * ofRat (yW + T) * ⟨U, V⟩ *
                ⟨W * yU + U * yW, -(V * T)⟩ * ⟨W * yV + V * yW, U * T⟩
  set μ : Qi := ofRat (yW + T) * inv ⟨U, V⟩
  set w : Qi := S * ofRat (1 / (r * W ^ 2)) * (inv ⟨U, V⟩) ^ 2
  have hS2 := infinity_class_gaussian_identity hC
  have hw2 : w ^ 2 = μ ^ 4 - 1 := by
    have hinv : (⟨U, V⟩ : Qi) * inv ⟨U, V⟩ = 1 := mul_inv_eq_one hUV_ne
    have hof_r : ofRat (r ^ 2 * W ^ 4) * ofRat (1 / (r * W ^ 2)) ^ 2 = 1 := by
      ext <;> simp [sq]
      field_simp [hr_ne, hW_ne]
    calc w ^ 2
        = S ^ 2 * ofRat (1 / (r * W ^ 2)) ^ 2 * (inv ⟨U, V⟩) ^ 4 := by
          dsimp only [w]; ring
      _ = (ofRat (r ^ 2 * W ^ 4) * (ofRat (yW + T) ^ 4 - (⟨U, V⟩ : Qi) ^ 4)) *
            ofRat (1 / (r * W ^ 2)) ^ 2 * (inv ⟨U, V⟩) ^ 4 := by
          rw [hS2, hr]
      _ = (ofRat (r ^ 2 * W ^ 4) * ofRat (1 / (r * W ^ 2)) ^ 2) *
            ((ofRat (yW + T) * inv ⟨U, V⟩) ^ 4 - ((⟨U, V⟩ : Qi) * inv ⟨U, V⟩) ^ 4) := by
          ring
      _ = 1 * (μ ^ 4 - 1 ^ 4) := by rw [hof_r, hinv]
      _ = μ ^ 4 - 1 := by ring
  obtain ⟨h0, h1, hm1, hi, hmi⟩ := infinity_mu_not_degenerate hU hV hsum_ne
  rcases hE0 μ w hw2 with h | h | h | h | h
  · exact h0 h
  · exact h1 h
  · exact hm1 h
  · exact hi h
  · exact hmi h

/-- **Exact `R^2` identity for Section 4.1 (`docs/math/covering-exclusions.md`):**
`R^2 = 2*(yU + yW)*(yV + yW)*(yU*yV - U*V)*(T^2 - U*V + yU*yV)` on `C_{U,V,W}`. -/
theorem cross_cover_R_sq_identity {U V W T yU yV yW : ℚ}
    (hC : OnFiberCurve U V W T yU yV yW) :
    let R := (yU + yV) * (yU * yV - U * V) + yW * (yU * yV + T ^ 2 - U * V)
    R ^ 2 = 2 * (yU + yW) * (yV + yW) * (yU * yV - U * V) * (T ^ 2 - U * V + yU * yV) := by
  obtain ⟨hpyth, hyU, hyV, hyW⟩ := hC
  intro R
  dsimp only [R]
  linear_combination
    (-T ^ 2 * yV ^ 2 + U ^ 2 * V ^ 2 + U ^ 2 * yV ^ 2 - 2 * U * V * yU * yV +
      yU ^ 2 * yV ^ 2 + yV ^ 4 - yV ^ 2 * yW ^ 2) * hyU +
    (T ^ 2 * U ^ 2 + T ^ 2 * V ^ 2 - T ^ 2 * yW ^ 2 + U ^ 4 + 2 * U ^ 2 * V ^ 2 -
      U ^ 2 * yW ^ 2 - 2 * U * V * yU * yV + yV ^ 2 * (T ^ 2 + U ^ 2)) * hyV +
    (-T ^ 2 * U ^ 2 - T ^ 2 * V ^ 2 - 2 * U ^ 2 * V ^ 2 + 2 * U * V * yU * yV) * hyW +
    (T ^ 2 * U ^ 2 + T ^ 2 * V ^ 2 + 2 * U ^ 2 * V ^ 2 - 2 * U * V * yU * yV) * hpyth

/-- The elliptic curve `E_± : Y^2 = (X - 2*W*Rpm)*(X + 2*W*Rpm)*(X - (W^2 + Rpm^2))`. -/
def OnEpm (W Rpm X Y : ℚ) : Prop :=
  Y ^ 2 = (X - 2 * W * Rpm) * (X + 2 * W * Rpm) * (X - (W ^ 2 + Rpm ^ 2))

/-- The quartic cross-cover `C_± : q^2 = (s^2 - 1)*(s^2 - (Rpm/W)^2)`. -/
def OnCpm (W Rpm s q : ℚ) : Prop :=
  q ^ 2 = (s ^ 2 - 1) * (s ^ 2 - (Rpm / W) ^ 2)

/-- **Rational covering map `E_± → C_±` (Section 4.1):**
away from the poles `X^2 = (2*W*Rpm)^2`, `(X, Y) ↦ (s, q)` maps `E_±` into `C_±`. -/
theorem epm_to_cpm_map {W Rpm X Y : ℚ} (hW : W ≠ 0) (hden : X ^ 2 - (2 * W * Rpm) ^ 2 ≠ 0)
    (hE : OnEpm W Rpm X Y) :
    let den := X ^ 2 - (2 * W * Rpm) ^ 2
    let s := 2 * Rpm * Y / den
    let q := Rpm * (X - 2 * W ^ 2) * (X - 2 * Rpm ^ 2) / (W * den)
    OnCpm W Rpm s q := by
  intro den s q
  unfold OnEpm at hE
  unfold OnCpm
  dsimp only [s, q]
  have hden' : den ≠ 0 := hden
  have hW2 : W ^ 2 ≠ 0 := pow_ne_zero 2 hW
  have hden4 : den ^ 4 ≠ 0 := pow_ne_zero 4 hden'
  have hscale : W ^ 2 * den ^ 4 ≠ 0 := mul_ne_zero hW2 hden4
  apply mul_right_cancel₀ hscale
  have hlhs : (Rpm * (X - 2 * W ^ 2) * (X - 2 * Rpm ^ 2) / (W * den)) ^ 2 * (W ^ 2 * den ^ 4) =
      Rpm ^ 2 * (X - 2 * W ^ 2) ^ 2 * (X - 2 * Rpm ^ 2) ^ 2 * den ^ 2 := by
    field_simp [hW, hden']
  have hrhs : ((2 * Rpm * Y / den) ^ 2 - 1) * ((2 * Rpm * Y / den) ^ 2 - (Rpm / W) ^ 2) *
      (W ^ 2 * den ^ 4) =
      (4 * Rpm ^ 2 * Y ^ 2 - den ^ 2) * (4 * W ^ 2 * Rpm ^ 2 * Y ^ 2 - Rpm ^ 2 * den ^ 2) := by
    field_simp [hW, hden']
    ring
  rw [hlhs, hrhs]
  dsimp only [den]
  linear_combination
    (-16 * W ^ 2 * Rpm ^ 4 * Y ^ 2 -
     16 * W ^ 2 * Rpm ^ 4 * (X - 2 * W * Rpm) * (X + 2 * W * Rpm) * (X - (W ^ 2 + Rpm ^ 2)) +
     4 * Rpm ^ 2 * (W ^ 2 + Rpm ^ 2) * (X ^ 2 - 4 * W ^ 2 * Rpm ^ 2) ^ 2) * hE

/-- **All seven finite visible rational points of `E_±` lie on `E_±` and map exclusively to
poles (`X^2 = (2*W*Rpm)^2`) or degenerate values `s ∈ {0, ±1, ±Rpm/W}`.** -/
theorem epm_visible_torsion_degenerate {W Rpm : ℚ} (hW : W ≠ 0) (hRpm : Rpm ≠ 0)
    (hWR : W ^ 2 ≠ Rpm ^ 2) :
    OnEpm W Rpm (W ^ 2 + Rpm ^ 2) 0 ∧
    OnEpm W Rpm (2 * W * Rpm) 0 ∧
    OnEpm W Rpm (-(2 * W * Rpm)) 0 ∧
    OnEpm W Rpm (2 * W ^ 2) (2 * W * (W ^ 2 - Rpm ^ 2)) ∧
    OnEpm W Rpm (2 * W ^ 2) (-(2 * W * (W ^ 2 - Rpm ^ 2))) ∧
    OnEpm W Rpm (2 * Rpm ^ 2) (2 * Rpm * (Rpm ^ 2 - W ^ 2)) ∧
    OnEpm W Rpm (2 * Rpm ^ 2) (-(2 * Rpm * (Rpm ^ 2 - W ^ 2))) ∧
    2 * Rpm * (0 : ℚ) / ((W ^ 2 + Rpm ^ 2) ^ 2 - (2 * W * Rpm) ^ 2) = 0 ∧
    2 * Rpm * (2 * W * (W ^ 2 - Rpm ^ 2)) / ((2 * W ^ 2) ^ 2 - (2 * W * Rpm) ^ 2) = Rpm / W ∧
    2 * Rpm * (-(2 * W * (W ^ 2 - Rpm ^ 2))) / ((2 * W ^ 2) ^ 2 - (2 * W * Rpm) ^ 2) = -(Rpm / W) ∧
    2 * Rpm * (2 * Rpm * (Rpm ^ 2 - W ^ 2)) / ((2 * Rpm ^ 2) ^ 2 - (2 * W * Rpm) ^ 2) = 1 ∧
    2 * Rpm * (-(2 * Rpm * (Rpm ^ 2 - W ^ 2))) / ((2 * Rpm ^ 2) ^ 2 - (2 * W * Rpm) ^ 2) = -1 := by
  have hdiff : W ^ 2 - Rpm ^ 2 ≠ 0 := sub_ne_zero.mpr hWR
  have hdiff2 : Rpm ^ 2 - W ^ 2 ≠ 0 := sub_ne_zero.mpr hWR.symm
  have hdenR : (2 * Rpm ^ 2) ^ 2 - (2 * W * Rpm) ^ 2 ≠ 0 := by
    have hfac : (2 * Rpm ^ 2) ^ 2 - (2 * W * Rpm) ^ 2 = 4 * Rpm ^ 2 * (Rpm ^ 2 - W ^ 2) := by ring
    rw [hfac]
    exact mul_ne_zero (mul_ne_zero (by norm_num) (pow_ne_zero 2 hRpm)) hdiff2
  have hdenW : (2 * W ^ 2) ^ 2 - (2 * W * Rpm) ^ 2 ≠ 0 := by
    have hfac : (2 * W ^ 2) ^ 2 - (2 * W * Rpm) ^ 2 = 4 * W ^ 2 * (W ^ 2 - Rpm ^ 2) := by ring
    rw [hfac]
    exact mul_ne_zero (mul_ne_zero (by norm_num) (pow_ne_zero 2 hW)) hdiff
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · unfold OnEpm; ring
  · unfold OnEpm; ring
  · unfold OnEpm; ring
  · unfold OnEpm; ring
  · unfold OnEpm; ring
  · unfold OnEpm; ring
  · unfold OnEpm; ring
  · simp
  · field_simp [hW, hdenW]
  · field_simp [hW, hdenW]
  · field_simp [hdenR]
  · field_simp [hdenR]

/-- Anti-vacuity witness on the minimal Pythagorean fiber `(U, V, W) = (3, 4, 5)` (`R_+ = 7`,
`R_- = -1`): the visible torsion point `(50, -240)` on `E_+` maps to `(s, q) = (7/5, 0)` on `C_+`. -/
theorem minimal_fiber_epm_witness :
    OnEpm 5 7 50 (-240) ∧
    OnCpm 5 7 (7 / 5) 0 ∧
    (2 * 7 * (-240 : ℚ) / (50 ^ 2 - (2 * 5 * 7) ^ 2) = 7 / 5) := by
  unfold OnEpm OnCpm
  norm_num

end CoveringExclusions

#print axioms CoveringExclusions.infinity_class_gaussian_identity
#print axioms CoveringExclusions.infinity_mu_not_degenerate
#print axioms CoveringExclusions.infinity_class_excluded
#print axioms CoveringExclusions.cross_cover_R_sq_identity
#print axioms CoveringExclusions.epm_to_cpm_map
#print axioms CoveringExclusions.epm_visible_torsion_degenerate
#print axioms CoveringExclusions.minimal_fiber_epm_witness
