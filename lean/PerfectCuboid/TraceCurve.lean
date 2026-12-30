module

public import Mathlib.Tactic.Ring
public import Mathlib.Tactic.Linarith
public import Mathlib.Tactic.FieldSimp
public import Mathlib.Tactic.LinearCombination
public import Mathlib.Tactic.Positivity
public import PerfectCuboid.CoveringExclusions

@[expose] public section

/-!
# Algebraic `ℚ(i)`-trace curve reduction `E_tr` (Golden Library Pilot E)

Formalizes the algebraic core of Section 4.2 of `docs/math/covering-exclusions.md`, reusing
the self-contained Gaussian-rational ring `CoveringExclusions.Qi`:

* **Basic bound:** `k = W^2 / (U * V) > 2` for distinct positive legs `U, V` with `U^2 + V^2 = W^2`.
* **Quartic factorization & `(α, β)` system:**
  `(λ^2 + z^2)(λ^2 - z̄^2) = λ^4 + (4i/k)λ^2 - 1`, scaling to
  `W_tr^2 = (k/2)(λ^4 - 1) + 2i λ^2`, whence `(1 - i) W_tr = α + i β` gives
  `α^2 - β^2 = 4λ^2`, `2αβ = -k(λ^4 - 1)`, and `4β^4 + 16λ^2 β^2 = k^2(λ^4 - 1)^2`.
* **Explicit Mordell map over `ℚ(i)`:** verifies both `x_tr` and the explicit `y_tr` satisfy
  `E_tr : y^2 = (x + 8)(x - (8 - 8k))(x - (8 + 8k))`.
* **Twisted Weierstrass equivalence & scaling invariance:** proves the bidirectional
  `ℚ`-isomorphism between `E_tr` and the integral twisted model
  `Y^2 = X(X + d(U - V)^2)(X - d(U + V)^2)` whenever `2UV = d s^2`, proves twist-scaling
  invariance under `(d, s) ↦ (d t^2, s / t)`, and verifies the anti-trace isomorphism
  `φ(X, Y) = (-X, iY)` onto `E_tr^{(-1)}` preserving the finite 2-torsion points.
* **Four 2-torsion degeneracy cases:**
  1. `T = O` (`Im(x_tr) = 0`) forces `λ = ±1`.
  2. `T = (-8, 0)` (`|x_tr + 8|^2 = -64(k^2 - 4)`) is impossible for `k > 2`.
  3. `T = (8 + 8k, 0)` (`|x_tr - (8 + 8k)|^2 = 128k(k + 2)`) is eliminated via the biquadratic
     resultant factor `k λ^2 + 2 λ^4 + 2 > 0`.
  4. `T = (8 - 8k, 0)` (`|x_tr - (8 - 8k)|^2 = 128k(k - 2)`) forces `2 λ^4 - k λ^2 + 2 = 0` and
     hence `(2UV(λ - 1/λ))^2 = 2UV(W^2 - 4UV)`.
* **Anti-vacuity witness:** `(U, V, W) = (3, 4, 5)` (`k = 25/12`, `d = 6`, `s = 2`).

## Trust boundary (Auditor note)

What is kernel-checked here are all exact algebraic identities, rational isomorphisms,
twist-scaling invariances, and the four 2-torsion elimination steps over `ℚ` and `ℚ(i)`.
What remains outside the Lean kernel are Fermat's right-triangle theorem (ruling out
`m n (m^2 - n^2) = □` in Case 4) and the per-fiber 2-Selmer / rank-0 / torsion certifications.
-/

namespace TraceCurve

open CoveringExclusions CoveringExclusions.Qi

/-- Complex conjugation on `Qi`. -/
def conj (z : Qi) : Qi := ⟨z.re, -z.im⟩

/-- Squared Euclidean norm on `Qi`: `|a + b i|^2 = a^2 + b^2`. -/
def normSq (z : Qi) : ℚ := z.re ^ 2 + z.im ^ 2

@[simp] lemma conj_re (z : Qi) : (conj z).re = z.re := rfl
@[simp] lemma conj_im (z : Qi) : (conj z).im = -z.im := rfl

lemma normSq_nonneg (z : Qi) : 0 ≤ normSq z := by
  unfold normSq; positivity

lemma mul_conj_eq_normSq (z : Qi) : z * conj z = ofRat (normSq z) := by
  ext <;> simp [conj, normSq] <;> ring

lemma normSq_mul (a b : Qi) : normSq (a * b) = normSq a * normSq b := by
  unfold normSq; simp; ring

/-- The affine curve equation for `E_tr : y^2 = (x + 8)(x - (8 - 8k))(x - (8 + 8k))` over `ℚ`. -/
def OnEtrRat (k x y : ℚ) : Prop :=
  y ^ 2 = (x + 8) * (x - (8 - 8 * k)) * (x - (8 + 8 * k))

/-- The affine curve equation for `E_tr` over `ℚ(i)`. -/
def OnEtrQi (k : ℚ) (x y : Qi) : Prop :=
  y ^ 2 = (x + ofRat 8) * (x - ofRat (8 - 8 * k)) * (x - ofRat (8 + 8 * k))

/-- The integral twisted model `E_tr : Y^2 = X(X + d(U - V)^2)(X - d(U + V)^2)` over `ℚ`. -/
def OnEtrInt (d U V X Y : ℚ) : Prop :=
  Y ^ 2 = X * (X + d * (U - V) ^ 2) * (X - d * (U + V) ^ 2)

/-- The integral twisted model `E_tr` over `ℚ(i)`. -/
def OnEtrIntQi (d U V : ℚ) (X Y : Qi) : Prop :=
  Y ^ 2 = X * (X + ofRat (d * (U - V) ^ 2)) * (X - ofRat (d * (U + V) ^ 2))

/-- The `(-1)`-quadratic twist `E_tr^{(-1)} : Y^2 = X(X - d(U - V)^2)(X + d(U + V)^2)` over `ℚ(i)`. -/
def OnEtrM1Qi (d U V : ℚ) (X Y : Qi) : Prop :=
  Y ^ 2 = X * (X - ofRat (d * (U - V) ^ 2)) * (X + ofRat (d * (U + V) ^ 2))

/-- **1. Parameter bound:** for distinct positive legs `U, V` with `U^2 + V^2 = W^2`,
`k = W^2 / (U * V) > 2`. -/
theorem etr_k_gt_two {U V W : ℚ} (hpyth : U ^ 2 + V ^ 2 = W ^ 2)
    (hU : 0 < U) (hV : 0 < V) (hUV : U ≠ V) : 2 < W ^ 2 / (U * V) := by
  have hUVpos : 0 < U * V := mul_pos hU hV
  have hdiff : U - V ≠ 0 := sub_ne_zero.mpr hUV
  have hsq : 0 < (U - V) ^ 2 := sq_pos_of_ne_zero hdiff
  rw [lt_div_iff₀ hUVpos]
  nlinarith

/-- **2. Quartic factorization over `ℚ(i)`:** for `u^2 + v^2 = 1`, `u ≠ 0`, `v ≠ 0`,
`z = u + i v`, and `k = 1 / (u v)`:
`(λ^2 + z^2)(λ^2 - z̄^2) = (λ^4 - 1) + 4 u v λ^2 i`, and scaling by `k/2` yields
`(k/2)(λ^4 - 1) + 2 λ^2 i`. -/
theorem etr_quartic_factorization {u v lam : ℚ} (huv1 : u ^ 2 + v ^ 2 = 1)
    (hu : u ≠ 0) (hv : v ≠ 0) :
    let z : Qi := ⟨u, v⟩
    let k : ℚ := 1 / (u * v)
    (ofRat (lam ^ 2) + z ^ 2) * (ofRat (lam ^ 2) - (conj z) ^ 2) =
      ⟨lam ^ 4 - 1, 4 * u * v * lam ^ 2⟩ ∧
    ofRat (k / 2) * ((ofRat (lam ^ 2) + z ^ 2) * (ofRat (lam ^ 2) - (conj z) ^ 2)) =
      ⟨(k / 2) * (lam ^ 4 - 1), 2 * lam ^ 2⟩ := by
  intro z k
  have hfac :
      (ofRat (lam ^ 2) + z ^ 2) * (ofRat (lam ^ 2) - (conj z) ^ 2) =
        ⟨lam ^ 4 - 1, 4 * u * v * lam ^ 2⟩ := by
    ext
    · simp [z, conj, sq]
      linear_combination -(u ^ 2 + v ^ 2 + 1) * huv1
    · simp [z, conj, sq]
      ring
  refine ⟨hfac, ?_⟩
  rw [hfac]
  ext
  · simp [k]
  · simp [k]; field_simp [hu, hv]; ring

/-- **3. `(α, β)` system from `W_tr^2 = (k/2)(λ^4 - 1) + 2i λ^2`:** setting
`α + i β = (1 - i) W_tr` yields `α^2 - β^2 = 4 λ^2` and `2 α β = -k(λ^4 - 1)`. -/
theorem etr_wtr_to_alpha_beta {k lam alpha beta : ℚ} {Wtr : Qi}
    (hW : Wtr ^ 2 = ⟨(k / 2) * (lam ^ 4 - 1), 2 * lam ^ 2⟩)
    (hab : (⟨alpha, beta⟩ : Qi) = (⟨1, -1⟩ : Qi) * Wtr) :
    alpha ^ 2 - beta ^ 2 = 4 * lam ^ 2 ∧ 2 * alpha * beta = -k * (lam ^ 4 - 1) := by
  have hsq : (⟨alpha, beta⟩ : Qi) ^ 2 = ⟨4 * lam ^ 2, -k * (lam ^ 4 - 1)⟩ := by
    rw [hab]
    have hcalc : ((⟨1, -1⟩ : Qi) * Wtr) ^ 2 = (⟨1, -1⟩ : Qi) ^ 2 * Wtr ^ 2 := by ring
    rw [hcalc, hW]
    ext <;> simp [sq] <;> ring
  have hre := congrArg Qi.re hsq
  have him := congrArg Qi.im hsq
  simp [sq] at hre him
  constructor <;> linarith

/-- **4. Eliminating `α`:** from `α^2 - β^2 = 4 λ^2` and `2 α β = -k(λ^4 - 1)`,
`4 β^4 + 16 λ^2 β^2 = k^2 (λ^4 - 1)^2`. -/
theorem etr_beta_quartic {k lam alpha beta : ℚ}
    (h1 : alpha ^ 2 - beta ^ 2 = 4 * lam ^ 2)
    (h2 : 2 * alpha * beta = -k * (lam ^ 4 - 1)) :
    4 * beta ^ 4 + 16 * lam ^ 2 * beta ^ 2 = k ^ 2 * (lam ^ 4 - 1) ^ 2 := by
  linear_combination -4 * beta ^ 2 * h1 + (2 * alpha * beta - k * (lam ^ 4 - 1)) * h2

/-- **5. Explicit Mordell map `C_tr → E_tr` over `ℚ(i)` (cleared-denominator and rational forms):**
for `α^2 - β^2 = 4 λ^2`, `2 α β = -k(λ^4 - 1)`, and `λ ≠ 1`,
`x_tr = (16(α + iβ) + 8(λ + 1)^2 - 8ik(λ^2 - 1)) / (λ - 1)^2` and the explicit `y_tr` satisfy
`E_tr : y^2 = (x + 8)(x - (8 - 8k))(x - (8 + 8k))`. -/
theorem etr_mordell_map {k lam alpha beta : ℚ}
    (h1 : alpha ^ 2 - beta ^ 2 = 4 * lam ^ 2)
    (h2 : 2 * alpha * beta = -k * (lam ^ 4 - 1))
    (hlam : lam ≠ 1) :
    let Z : Qi := ⟨alpha, beta⟩
    let D : ℚ := lam - 1
    let xNum : Qi := ofRat 16 * Z + ofRat (8 * (lam + 1) ^ 2) - ⟨0, 8 * k * (lam ^ 2 - 1)⟩
    let yNum : Qi :=
      ⟨-128 * lam * (lam + 1), 64 * k * (lam ^ 3 - 1)⟩ +
      ⟨-64 * (lam + 1), 32 * k * (lam - 1)⟩ * Z
    let x : Qi := xNum * inv (ofRat (D ^ 2))
    let y : Qi := yNum * inv (ofRat (D ^ 3))
    yNum ^ 2 = (xNum + ofRat (8 * D ^ 2)) *
               (xNum - ofRat ((8 - 8 * k) * D ^ 2)) *
               (xNum - ofRat ((8 + 8 * k) * D ^ 2)) ∧
    OnEtrQi k x y := by
  intro Z D xNum yNum x y
  have hZsq : Z ^ 2 = ⟨4 * lam ^ 2, -k * (lam ^ 4 - 1)⟩ := by
    ext <;> simp [Z, sq] <;> linarith
  have hDne : D ≠ 0 := sub_ne_zero.mpr hlam
  let Uq : Qi := ⟨-128 * lam * (lam + 1), 64 * k * (lam ^ 3 - 1)⟩
  let Vq : Qi := ⟨-64 * (lam + 1), 32 * k * (lam - 1)⟩
  let Wq : Qi := ⟨8 * (lam + 1) ^ 2, -(8 * k * (lam ^ 2 - 1))⟩
  have hxNum : xNum = Wq + ofRat 16 * Z := by
    ext <;> simp [xNum, Wq] <;> ring
  have hyNum : yNum = Uq + Vq * Z := rfl
  have hpoly : yNum ^ 2 = (xNum + ofRat (8 * D ^ 2)) *
               (xNum - ofRat ((8 - 8 * k) * D ^ 2)) *
               (xNum - ofRat ((8 + 8 * k) * D ^ 2)) := by
    have hZ3 : Z ^ 3 = Z * ⟨4 * lam ^ 2, -k * (lam ^ 4 - 1)⟩ := by
      calc Z ^ 3 = Z * Z ^ 2 := by ring
        _ = Z * ⟨4 * lam ^ 2, -k * (lam ^ 4 - 1)⟩ := by rw [hZsq]
    have hlhs : yNum ^ 2 = Uq ^ 2 + Vq ^ 2 * ⟨4 * lam ^ 2, -k * (lam ^ 4 - 1)⟩ +
        ofRat 2 * Uq * Vq * Z := by
      rw [hyNum]
      calc (Uq + Vq * Z) ^ 2 = Uq ^ 2 + Vq ^ 2 * Z ^ 2 + ofRat 2 * Uq * Vq * Z := by
              ext <;> simp [sq] <;> ring
        _ = Uq ^ 2 + Vq ^ 2 * ⟨4 * lam ^ 2, -k * (lam ^ 4 - 1)⟩ + ofRat 2 * Uq * Vq * Z := by
              rw [hZsq]
    let c1 : Qi := Wq + ofRat (8 * D ^ 2)
    let c2 : Qi := Wq - ofRat ((8 - 8 * k) * D ^ 2)
    let c3 : Qi := Wq - ofRat ((8 + 8 * k) * D ^ 2)
    have hrhs : (xNum + ofRat (8 * D ^ 2)) *
                (xNum - ofRat ((8 - 8 * k) * D ^ 2)) *
                (xNum - ofRat ((8 + 8 * k) * D ^ 2)) =
        c1 * c2 * c3 + ofRat 256 * (c1 + c2 + c3) * ⟨4 * lam ^ 2, -k * (lam ^ 4 - 1)⟩ +
        (ofRat 16 * (c1 * c2 + c2 * c3 + c3 * c1) +
         ofRat 4096 * ⟨4 * lam ^ 2, -k * (lam ^ 4 - 1)⟩) * Z := by
      have ha : xNum + ofRat (8 * D ^ 2) = c1 + ofRat 16 * Z := by rw [hxNum]; dsimp [c1]; ring
      have hb : xNum - ofRat ((8 - 8 * k) * D ^ 2) = c2 + ofRat 16 * Z := by
        rw [hxNum]; dsimp [c2]; ring
      have hc : xNum - ofRat ((8 + 8 * k) * D ^ 2) = c3 + ofRat 16 * Z := by
        rw [hxNum]; dsimp [c3]; ring
      rw [ha, hb, hc]
      calc (c1 + ofRat 16 * Z) * (c2 + ofRat 16 * Z) * (c3 + ofRat 16 * Z)
          = c1 * c2 * c3 + ofRat 256 * (c1 + c2 + c3) * Z ^ 2 +
            ofRat 16 * (c1 * c2 + c2 * c3 + c3 * c1) * Z + ofRat 4096 * Z ^ 3 := by
              ext <;> simp [pow_succ] <;> ring
        _ = c1 * c2 * c3 + ofRat 256 * (c1 + c2 + c3) * ⟨4 * lam ^ 2, -k * (lam ^ 4 - 1)⟩ +
            (ofRat 16 * (c1 * c2 + c2 * c3 + c3 * c1) +
             ofRat 4096 * ⟨4 * lam ^ 2, -k * (lam ^ 4 - 1)⟩) * Z := by
              rw [hZsq, hZ3]; ring
    rw [hlhs, hrhs]
    have hconst : Uq ^ 2 + Vq ^ 2 * ⟨4 * lam ^ 2, -k * (lam ^ 4 - 1)⟩ =
        c1 * c2 * c3 + ofRat 256 * (c1 + c2 + c3) * ⟨4 * lam ^ 2, -k * (lam ^ 4 - 1)⟩ := by
      ext <;> simp [Uq, Vq, Wq, c1, c2, c3, D, pow_succ] <;> ring
    have hcoeffZ : ofRat 2 * Uq * Vq =
        ofRat 16 * (c1 * c2 + c2 * c3 + c3 * c1) +
        ofRat 4096 * ⟨4 * lam ^ 2, -k * (lam ^ 4 - 1)⟩ := by
      ext <;> simp [Uq, Vq, Wq, c1, c2, c3, D, pow_succ] <;> ring
    rw [hconst, hcoeffZ]
  refine ⟨hpoly, ?_⟩
  unfold OnEtrQi
  have hinv_rel : inv (ofRat (D ^ 3)) ^ 2 = inv (ofRat (D ^ 2)) ^ 3 := by
    ext
    · simp [inv, pow_succ]; field_simp [hDne]
    · simp [inv, pow_succ]
  have hD2_mul : ∀ q : ℚ, ofRat q = ofRat (q * D ^ 2) * inv (ofRat (D ^ 2)) := by
    intro q
    ext
    · simp [inv]; field_simp [hDne]
    · simp [inv]
  calc y ^ 2 = yNum ^ 2 * inv (ofRat (D ^ 3)) ^ 2 := by dsimp [y]; ring
    _ = ((xNum + ofRat (8 * D ^ 2)) *
         (xNum - ofRat ((8 - 8 * k) * D ^ 2)) *
         (xNum - ofRat ((8 + 8 * k) * D ^ 2))) * inv (ofRat (D ^ 2)) ^ 3 := by
          rw [hpoly, hinv_rel]
    _ = ((xNum + ofRat (8 * D ^ 2)) * inv (ofRat (D ^ 2))) *
        ((xNum - ofRat ((8 - 8 * k) * D ^ 2)) * inv (ofRat (D ^ 2))) *
        ((xNum - ofRat ((8 + 8 * k) * D ^ 2)) * inv (ofRat (D ^ 2))) := by ring
    _ = (x + ofRat 8) * (x - ofRat (8 - 8 * k)) * (x - ofRat (8 + 8 * k)) := by
          dsimp [x]
          rw [hD2_mul 8, hD2_mul (8 - 8 * k), hD2_mul (8 + 8 * k)]; ring

/-- **6. Twisted Weierstrass equivalence over `ℚ`:** whenever `U^2 + V^2 = W^2`, `k = W^2/(U*V)`,
and `2*U*V = d*s^2` (`U, V, d, s ≠ 0`), the maps
`(X, Y) ↦ (8X/(dUV) - 8, 32Y/(d^2 s UV))` and `(x, y) ↦ (dUV(x + 8)/8, d^2 s UV y/32)`
are mutually inverse bijections between `E_tr_int` and `E_tr`. -/
theorem etr_twisted_weierstrass_equiv {U V W d s : ℚ}
    (hpyth : U ^ 2 + V ^ 2 = W ^ 2) (hds : 2 * U * V = d * s ^ 2)
    (hU : U ≠ 0) (hV : V ≠ 0) (hd : d ≠ 0) (hs : s ≠ 0) :
    let k := W ^ 2 / (U * V)
    let toX (X : ℚ) := 8 * X / (d * U * V) - 8
    let toY (Y : ℚ) := 32 * Y / (d ^ 2 * s * U * V)
    let frX (x : ℚ) := d * U * V * (x + 8) / 8
    let frY (y : ℚ) := d ^ 2 * s * U * V * y / 32
    (∀ X Y, OnEtrInt d U V X Y → OnEtrRat k (toX X) (toY Y)) ∧
    (∀ x y, OnEtrRat k x y → OnEtrInt d U V (frX x) (frY y)) ∧
    (∀ X Y, frX (toX X) = X ∧ frY (toY Y) = Y) ∧
    (∀ x y, toX (frX x) = x ∧ toY (frY y) = y) := by
  intro k toX toY frX frY
  have hUmV : (U - V) ^ 2 = W ^ 2 - 2 * U * V := by linarith
  have hUpV : (U + V) ^ 2 = W ^ 2 + 2 * U * V := by linarith
  refine ⟨?_, ?_, ?_, ?_⟩
  · intro X Y hE
    unfold OnEtrInt at hE
    rw [hUmV, hUpV] at hE
    unfold OnEtrRat
    dsimp [toX, toY, k]
    field_simp [hU, hV, hd, hs]
    rw [hE, ← hds]
    ring
  · intro x y hE
    unfold OnEtrRat at hE
    unfold OnEtrInt
    rw [hUmV, hUpV]
    dsimp [frX, frY, k] at hE ⊢
    field_simp [hU, hV, hd, hs] at hE ⊢
    rw [mul_assoc _ d (s ^ 2), ← hds]
    linear_combination 1024 * hE
  · intro X Y
    dsimp [frX, toX, frY, toY]
    constructor
    · field_simp [hU, hV, hd, hs]; ring
    · field_simp [hU, hV, hd, hs]
  · intro x y
    dsimp [frX, toX, frY, toY]
    constructor
    · field_simp [hU, hV, hd, hs]; ring
    · field_simp [hU, hV, hd, hs]

/-- **7. Twist-scaling invariance:** replacing `(d, s)` by `(d t^2, s / t)` (`t ≠ 0`) induces the
`ℚ`-isomorphism `(X, Y) ↦ (t^2 X, t^3 Y)` on `E_tr_int`. -/
theorem etr_twist_scaling_invariance {d U V t X Y : ℚ} (ht : t ≠ 0) :
    OnEtrInt d U V X Y ↔ OnEtrInt (d * t ^ 2) U V (t ^ 2 * X) (t ^ 3 * Y) := by
  unfold OnEtrInt
  constructor
  · intro h
    linear_combination t ^ 6 * h
  · intro h
    have ht6 : t ^ 6 ≠ 0 := pow_ne_zero 6 ht
    have hmul : t ^ 6 * (Y ^ 2 - X * (X + d * (U - V) ^ 2) * (X - d * (U + V) ^ 2)) = 0 := by
      linear_combination h
    have hzero := (mul_eq_zero.mp hmul).resolve_left ht6
    linarith

/-- **8. Anti-trace quadratic twist isomorphism `φ(X, Y) = (-X, iY)`:** maps `E_tr_int` to
`E_tr^{(-1)}` over `ℚ(i)` and maps the three finite 2-torsion points bijectively. -/
theorem etr_anti_trace_twist {d U V : ℚ} :
    (∀ X Y : Qi, OnEtrIntQi d U V X Y ↔ OnEtrM1Qi d U V (-X) (I * Y)) ∧
    OnEtrIntQi d U V 0 0 ∧ OnEtrM1Qi d U V (-0) (I * 0) ∧
    OnEtrIntQi d U V (ofRat (-(d * (U - V) ^ 2))) 0 ∧
    OnEtrM1Qi d U V (-ofRat (-(d * (U - V) ^ 2))) (I * 0) ∧
    OnEtrIntQi d U V (ofRat (d * (U + V) ^ 2)) 0 ∧
    OnEtrM1Qi d U V (-ofRat (d * (U + V) ^ 2)) (I * 0) := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · intro X Y
    unfold OnEtrIntQi OnEtrM1Qi
    have h1 : (I * Y) ^ 2 = -(Y ^ 2) := by ext <;> simp [sq]
    have h2 : (-X) * (-X - ofRat (d * (U - V) ^ 2)) * (-X + ofRat (d * (U + V) ^ 2)) =
        -(X * (X + ofRat (d * (U - V) ^ 2)) * (X - ofRat (d * (U + V) ^ 2))) := by ring
    rw [h1, h2]
    constructor <;> intro h
    · rw [h]
    · exact neg_injective h
  · unfold OnEtrIntQi; ext <;> simp [sq]
  · unfold OnEtrM1Qi; ext <;> simp [sq]
  · unfold OnEtrIntQi; ext <;> simp [sq]
  · unfold OnEtrM1Qi; ext <;> simp [sq]
  · unfold OnEtrIntQi; ext <;> simp [sq]
  · unfold OnEtrM1Qi; ext <;> simp [sq]

/-- **9. Case 1 (`T = O`):** `Im(x_tr) = 0` (`16 β = 8 k (λ^2 - 1)`) with `k > 2` forces `λ = ±1`. -/
theorem etr_case1_O {k lam alpha beta : ℚ}
    (hk : 2 < k)
    (h1 : alpha ^ 2 - beta ^ 2 = 4 * lam ^ 2)
    (h2 : 2 * alpha * beta = -k * (lam ^ 4 - 1))
    (him : 16 * beta - 8 * k * (lam ^ 2 - 1) = 0) :
    lam = 1 ∨ lam = -1 := by
  have hb : beta = (k / 2) * (lam ^ 2 - 1) := by linarith
  have hq := etr_beta_quartic h1 h2
  rw [hb] at hq
  have hfac : (k ^ 2 - 4) * (lam ^ 2 - 1) ^ 2 = 0 := by
    have hmul : (k ^ 2 / 4) * (lam ^ 2 - 1) ^ 2 * ((k ^ 2 - 4) * (lam ^ 2 - 1) ^ 2 - 0) = 0 := by
      linear_combination hq
    have hk_pos : k ^ 2 / 4 ≠ 0 := by positivity
    rcases mul_eq_zero.mp hmul with h | h
    · rcases mul_eq_zero.mp h with h' | h'
      · exact (hk_pos h').elim
      · simp [h']
    · linarith
  have hk2 : k ^ 2 - 4 ≠ 0 := by nlinarith
  have hlam2 : (lam ^ 2 - 1) ^ 2 = 0 := (mul_eq_zero.mp hfac).resolve_left hk2
  have hlam_sq : lam ^ 2 = 1 := by nlinarith
  have : (lam - 1) * (lam + 1) = 0 := by linarith
  rcases mul_eq_zero.mp this with h | h <;> [left; right] <;> linarith

/-- **10. Case 2 (`T = (-8, 0)`):** `|x_tr + 8|^2 = -64(k^2 - 4)` is impossible for `k > 2`. -/
theorem etr_case2_neg8 {k : ℚ} {z : Qi} (hk : 2 < k)
    (hnorm : normSq z = -64 * (k ^ 2 - 4)) : False := by
  have hnn : 0 ≤ normSq z := normSq_nonneg z
  nlinarith

/-- Helper: three-step biquadratic elimination shared by Cases 3 (`sgn = -1`) and 4 (`sgn = +1`). -/
private lemma etr_case34_elim {k lam alpha beta : ℚ} (sgn : ℚ)
    (hsgn : sgn = 1 ∨ sgn = -1)
    (h1 : alpha ^ 2 - beta ^ 2 = 4 * lam ^ 2)
    (h2 : 2 * alpha * beta = -k * (lam ^ 4 - 1))
    (hk : 2 < k) (hlam1 : lam ≠ 1)
    (hnorm : (16 * alpha + 32 * lam + sgn * 8 * k * (lam - 1) ^ 2) ^ 2 +
             (16 * beta - 8 * k * (lam ^ 2 - 1)) ^ 2 =
             128 * k * (k - sgn * 2) * (lam - 1) ^ 4) :
    4 * k ^ 3 * lam ^ 2 * (k - 2) * (k + 2) * (lam - 1) ^ 4 * (lam + 1) ^ 4 *
      (lam ^ 2 + 1) ^ 4 * (k * lam ^ 2 - sgn * (2 * lam ^ 4 + 2)) = 0 := by
  have hk_ne : k ≠ 0 := by linarith
  have hlam1_ne : lam - 1 ≠ 0 := sub_ne_zero.mpr hlam1
  have hR : 4 * beta ^ 4 + 16 * lam ^ 2 * beta ^ 2 - k ^ 2 * (lam ^ 4 - 1) ^ 2 = 0 := by
    linarith [etr_beta_quartic h1 h2]
  set t : ℚ := beta ^ 2 with ht_def
  have hQt : 4 * t ^ 2 + 16 * lam ^ 2 * t - k ^ 2 * (lam ^ 4 - 1) ^ 2 = 0 := by
    rw [ht_def]; linear_combination hR
  have hH : (16 * alpha + 32 * lam + sgn * 8 * k * (lam - 1) ^ 2) ^ 2 +
            (16 * beta - 8 * k * (lam ^ 2 - 1)) ^ 2 -
            128 * k * (k - sgn * 2) * (lam - 1) ^ 4 = 0 := by linarith
  have h2ab : 2 * alpha * beta + k * (lam ^ 4 - 1) = 0 := by linarith
  set c_val : ℚ := 32 * lam + sgn * 8 * k * (lam - 1) ^ 2
  set E : ℚ := k * lam ^ 7 + k * lam ^ 6 + k * lam ^ 5 + k * lam ^ 4 - k * lam ^ 3 +
    2 * k * lam ^ 2 * t - k * lam ^ 2 - 2 * k * lam * t - k * lam - k +
    sgn * (2 * lam ^ 3 * t - 2 * lam ^ 2 * t + 2 * lam * t - 2 * t)
  set O : ℚ := -sgn * (k * lam ^ 5 - k * lam ^ 4 - k * lam + k) -
    4 * lam ^ 4 - 4 * lam ^ 3 - 4 * lam ^ 2 - 2 * lam * t - 4 * lam - 2 * t
  have hEO_zero : E + beta * O = 0 := by
    have hmul : 128 * k * (lam - 1) * (E + beta * O) = 0 := by
      have hid : beta ^ 2 * ((16 * alpha + c_val) ^ 2 + (16 * beta - 8 * k * (lam ^ 2 - 1)) ^ 2 -
            128 * k * (k - sgn * 2) * (lam - 1) ^ 4) -
          8 * (2 * alpha * beta + k * (lam ^ 4 - 1)) *
            (16 * alpha * beta + 2 * c_val * beta - 8 * k * (lam ^ 4 - 1)) -
          64 * (4 * beta ^ 4 + 16 * lam ^ 2 * beta ^ 2 - k ^ 2 * (lam ^ 4 - 1) ^ 2) =
          128 * k * (lam - 1) * (E + beta * O) := by
        rcases hsgn with rfl | rfl <;> (dsimp [c_val, E, O]; rw [ht_def]; ring)
      have hH' : (16 * alpha + c_val) ^ 2 + (16 * beta - 8 * k * (lam ^ 2 - 1)) ^ 2 -
          128 * k * (k - sgn * 2) * (lam - 1) ^ 4 = 0 := by
        dsimp only [c_val]; linarith
      rw [← hid, hH', h2ab, hR]; ring
    exact (mul_eq_zero.mp hmul).resolve_left
      (mul_ne_zero (mul_ne_zero (by norm_num) hk_ne) hlam1_ne)
  have hEO_sq : E ^ 2 - t * O ^ 2 = 0 := by
    rw [ht_def]
    linear_combination (E - beta * O) * hEO_zero
  set C1 : ℚ := 2 * (k * lam ^ 8 + 6 * k * lam ^ 4 + k - sgn * (8 * lam ^ 6 + 8 * lam ^ 2))
  set C0 : ℚ := -k ^ 2 * (lam - 1) ^ 2 * (lam + 1) ^ 2 * (lam ^ 2 + 1) ^ 2 *
    (k * lam ^ 2 - sgn * (lam ^ 4 + 1))
  have hlin : C1 * t + C0 = 0 := by
    set qEO : ℚ := k ^ 2 * lam ^ 4 - 2 * k ^ 2 * lam ^ 3 + k ^ 2 * lam ^ 2 -
      sgn * (k * lam ^ 6 - 2 * k * lam ^ 5 + 3 * k * lam ^ 4 -
             4 * k * lam ^ 3 + 3 * k * lam ^ 2 - 2 * k * lam + k) +
      lam ^ 6 - 6 * lam ^ 5 - lam ^ 4 - 4 * lam ^ 3 - lam ^ 2 - 6 * lam +
      t * (-lam ^ 2 - 2 * lam - 1) + 1
    have hmul : -((k - sgn * 2) * (lam - 1) ^ 2) * (C1 * t + C0) = 0 := by
      have hid : E ^ 2 - t * O ^ 2 -
          qEO * (4 * t ^ 2 + 16 * lam ^ 2 * t - k ^ 2 * (lam ^ 4 - 1) ^ 2) =
          -((k - sgn * 2) * (lam - 1) ^ 2) * (C1 * t + C0) := by
        rcases hsgn with rfl | rfl <;> (dsimp [E, O, qEO, C1, C0]; ring)
      rw [← hid, hEO_sq, hQt]; ring
    have hksgn : k - sgn * 2 ≠ 0 := by
      rcases hsgn with rfl | rfl <;> linarith
    exact (mul_eq_zero.mp hmul).resolve_left
      (neg_ne_zero.mpr (mul_ne_zero hksgn (pow_ne_zero 2 hlam1_ne)))
  have hid_final : C1 ^ 2 * (4 * t ^ 2 + 16 * lam ^ 2 * t - k ^ 2 * (lam ^ 4 - 1) ^ 2) -
      (4 * C1 * t - 4 * C0 + 16 * lam ^ 2 * C1) * (C1 * t + C0) =
      4 * k ^ 3 * lam ^ 2 * (k - 2) * (k + 2) * (lam - 1) ^ 4 * (lam + 1) ^ 4 *
        (lam ^ 2 + 1) ^ 4 * (k * lam ^ 2 - sgn * (2 * lam ^ 4 + 2)) := by
    rcases hsgn with rfl | rfl <;> (dsimp [C1, C0]; ring)
  rw [← hid_final, hQt, hlin]; ring

/-- **11. Case 3 (`T = (8 + 8k, 0)`):** `|x_tr - (8 + 8k)|^2 = 128k(k + 2)` is impossible for
`k > 2`, `λ ∉ {0, ±1}`. -/
theorem etr_case3_pos8k {k lam alpha beta : ℚ}
    (h1 : alpha ^ 2 - beta ^ 2 = 4 * lam ^ 2)
    (h2 : 2 * alpha * beta = -k * (lam ^ 4 - 1))
    (hk : 2 < k) (hlam0 : lam ≠ 0) (hlam1 : lam ≠ 1) (hlam_m1 : lam ≠ -1)
    (hnorm : (16 * alpha + 32 * lam - 8 * k * (lam - 1) ^ 2) ^ 2 +
             (16 * beta - 8 * k * (lam ^ 2 - 1)) ^ 2 =
             128 * k * (k + 2) * (lam - 1) ^ 4) : False := by
  have he := etr_case34_elim (-1) (Or.inr rfl) h1 h2 hk hlam1 (by linarith)
  have hpre : 4 * k ^ 3 * lam ^ 2 * (k - 2) * (k + 2) * (lam - 1) ^ 4 * (lam + 1) ^ 4 *
      (lam ^ 2 + 1) ^ 4 ≠ 0 := by
    have hk_pos : 0 < k := by linarith
    have hkm2 : 0 < k - 2 := by linarith
    have hkp2 : 0 < k + 2 := by linarith
    have hlam1_ne : lam - 1 ≠ 0 := sub_ne_zero.mpr hlam1
    have hlam_m1_ne : lam + 1 ≠ 0 := by intro h; exact hlam_m1 (by linarith)
    have hlam2_pos : 0 < lam ^ 2 + 1 := by positivity
    positivity
  have htail := (mul_eq_zero.mp he).resolve_left hpre
  have hpos : 0 < k * lam ^ 2 + 2 * lam ^ 4 + 2 := by positivity
  linarith

/-- **12. Case 4 (`T = (8 - 8k, 0)`):** `|x_tr - (8 - 8k)|^2 = 128k(k - 2)` forces
`2 λ^4 - k λ^2 + 2 = 0`. -/
theorem etr_case4_neg8k {k lam alpha beta : ℚ}
    (h1 : alpha ^ 2 - beta ^ 2 = 4 * lam ^ 2)
    (h2 : 2 * alpha * beta = -k * (lam ^ 4 - 1))
    (hk : 2 < k) (hlam0 : lam ≠ 0) (hlam1 : lam ≠ 1) (hlam_m1 : lam ≠ -1)
    (hnorm : (16 * alpha + 32 * lam + 8 * k * (lam - 1) ^ 2) ^ 2 +
             (16 * beta - 8 * k * (lam ^ 2 - 1)) ^ 2 =
             128 * k * (k - 2) * (lam - 1) ^ 4) :
    2 * lam ^ 4 - k * lam ^ 2 + 2 = 0 := by
  have he := etr_case34_elim 1 (Or.inl rfl) h1 h2 hk hlam1 (by linarith)
  have hpre : 4 * k ^ 3 * lam ^ 2 * (k - 2) * (k + 2) * (lam - 1) ^ 4 * (lam + 1) ^ 4 *
      (lam ^ 2 + 1) ^ 4 ≠ 0 := by
    have hk_pos : 0 < k := by linarith
    have hkm2 : 0 < k - 2 := by linarith
    have hkp2 : 0 < k + 2 := by linarith
    have hlam1_ne : lam - 1 ≠ 0 := sub_ne_zero.mpr hlam1
    have hlam_m1_ne : lam + 1 ≠ 0 := by intro h; exact hlam_m1 (by linarith)
    have hlam2_pos : 0 < lam ^ 2 + 1 := by positivity
    positivity
  have htail := (mul_eq_zero.mp he).resolve_left hpre
  linarith

/-- Consequence of Case 4 for `k = W^2 / (U V)`: `2 U V (W^2 - 4 U V)` is a rational square. -/
theorem etr_case4_square_condition {U V W lam : ℚ}
    (hU : U ≠ 0) (hV : V ≠ 0) (hlam0 : lam ≠ 0)
    (hpoly : 2 * lam ^ 4 - (W ^ 2 / (U * V)) * lam ^ 2 + 2 = 0) :
    (2 * U * V * (lam - 1 / lam)) ^ 2 = 2 * U * V * (W ^ 2 - 4 * U * V) := by
  have h1 : 2 * U * V * lam ^ 4 - W ^ 2 * lam ^ 2 + 2 * U * V = 0 := by
    field_simp [hU, hV] at hpoly
    linarith
  have hlam2 : lam ^ 2 ≠ 0 := pow_ne_zero 2 hlam0
  apply mul_right_cancel₀ hlam2
  field_simp [hlam0]
  linear_combination h1

/-- **Anti-vacuity witness on the minimal fiber `(U, V, W) = (3, 4, 5)`** (`k = 25/12`, `d = 6`,
`s = 2`, `2 * 3 * 4 = 6 * 2^2`). -/
theorem etr_witness_345 :
    2 < (5 : ℚ) ^ 2 / (3 * 4) ∧
    (2 : ℚ) * 3 * 4 = 6 * 2 ^ 2 ∧
    OnEtrInt 6 3 4 0 0 ∧
    OnEtrInt 6 3 4 (-6) 0 ∧
    OnEtrInt 6 3 4 294 0 := by
  unfold OnEtrInt
  norm_num

end TraceCurve

#print axioms TraceCurve.etr_k_gt_two
#print axioms TraceCurve.etr_quartic_factorization
#print axioms TraceCurve.etr_wtr_to_alpha_beta
#print axioms TraceCurve.etr_beta_quartic
#print axioms TraceCurve.etr_mordell_map
#print axioms TraceCurve.etr_twisted_weierstrass_equiv
#print axioms TraceCurve.etr_twist_scaling_invariance
#print axioms TraceCurve.etr_anti_trace_twist
#print axioms TraceCurve.etr_case1_O
#print axioms TraceCurve.etr_case2_neg8
#print axioms TraceCurve.etr_case3_pos8k
#print axioms TraceCurve.etr_case4_neg8k
#print axioms TraceCurve.etr_case4_square_condition
#print axioms TraceCurve.etr_witness_345
