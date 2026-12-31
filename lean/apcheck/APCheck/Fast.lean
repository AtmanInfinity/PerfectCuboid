/-
Runnable Jacobian doubling for Weierstrass curves, proved equal to Mathlib's `dblXYZ`
(whose agreement with the group law Mathlib proves: `Jacobian.Point.toAffine_add`,
`Jacobian.add_self`). Part of the checked a_p certificates (docs/math/ap-certificates.md).
-/
module

public import Mathlib.AlgebraicGeometry.EllipticCurve.Jacobian.Point

@[expose] public section

namespace APCheck

open WeierstrassCurve WeierstrassCurve.Jacobian

variable {R : Type*} [CommRing R] (W : WeierstrassCurve.Jacobian R)

/-- `dblU` written out, so that it can be evaluated (Mathlib's goes through `MvPolynomial.eval`). -/
def dblU' (P : Fin 3 → R) : R :=
  W.a₁ * P 1 * P 2 - (3 * P 0 ^ 2 + 2 * W.a₂ * P 0 * P 2 ^ 2 + W.a₄ * P 2 ^ 4)

theorem dblU'_eq (P : Fin 3 → R) : dblU' W P = W.dblU P := by
  rw [dblU_eq]; rfl

/-- Runnable doubling: Mathlib's formulas with `dblU'` for `dblU`. -/
def dblXYZ' (P : Fin 3 → R) : Fin 3 → R :=
  let u := dblU' W P
  let n := P 1 - W.negY P
  let X := u ^ 2 - W.a₁ * u * P 2 * n - W.a₂ * P 2 ^ 2 * n ^ 2 - 2 * P 0 * n ^ 2
  let Y := -u * (X - P 0 * n ^ 2) + P 1 * n ^ 3
  let Z := P 2 * n
  ![X, W.negY ![X, Y, Z], Z]

theorem dblXYZ'_eq (P : Fin 3 → R) : dblXYZ' W P = W.dblXYZ P := by
  simp only [dblXYZ', dblXYZ, dblX, dblY, negDblY, dblZ, dblU'_eq]

section Ring

variable [DecidableEq R]

/-- Runnable addition of Jacobian representatives: the point at infinity (Z = 0) is the identity,
equal points are doubled, and otherwise Mathlib's addition formulas are used. -/
def add' (P Q : Fin 3 → R) : Fin 3 → R :=
  if P 2 = 0 then Q
  else if Q 2 = 0 then P
  else if P 0 * Q 2 ^ 2 = Q 0 * P 2 ^ 2 ∧ P 1 * Q 2 ^ 3 = Q 1 * P 2 ^ 3 then dblXYZ' W P
  else ![W.addX P Q, W.addY P Q, addZ P Q]

/-- `n` times a representative, by doubling and adding (binary, most significant bit last). -/
def smul' (P : Fin 3 → R) : ℕ → Fin 3 → R
  | 0 => ![1, 1, 0]
  | n + 1 =>
    let h := smul' P ((n + 1) / 2)
    let d := add' W h h
    if (n + 1) % 2 = 1 then add' W d P else d
decreasing_by omega

/-! ### The same operations on stored triples

`Fin 3 → F` values built with `![X, Y, Z]` are closures, and compiled code may recompute an entry at
every use; through a chain of doublings that is exponential. The triples below store the three
numbers, and each operation is proved to agree with the one above. -/

/-- A Jacobian representative stored as three numbers. -/
abbrev T3 (R : Type*) := R × R × R

/-- The representative a triple stands for. -/
def vec (t : T3 R) : Fin 3 → R := ![t.1, t.2.1, t.2.2]

/-- The triple of a representative. -/
def ofVec (P : Fin 3 → R) : T3 R := (P 0, P 1, P 2)

theorem vec_ofVec (P : Fin 3 → R) : vec (ofVec P) = P := by
  ext i; fin_cases i <;> rfl

/-- `add'` on triples. -/
def add3 (s t : T3 R) : T3 R := ofVec (add' W (vec s) (vec t))

/-- `smul'` on triples: the same recursion, so that every intermediate point is stored. -/
def smul3 (t : T3 R) : ℕ → T3 R
  | 0 => (1, 1, 0)
  | n + 1 =>
    let h := smul3 t ((n + 1) / 2)
    let d := add3 W h h
    if (n + 1) % 2 = 1 then add3 W d t else d
decreasing_by omega

end Ring

section Map

variable {S : Type*} [CommRing S] [DecidableEq R] [DecidableEq S] (f : R →+* S)

theorem map_dblXYZ' (P : Fin 3 → R) : dblXYZ' (W.map f) (f ∘ P) = f ∘ dblXYZ' W P := by
  rw [dblXYZ'_eq, dblXYZ'_eq, map_dblXYZ]

theorem map_add' (hf : Function.Injective f) (P Q : Fin 3 → R) :
    add' (W.map f) (f ∘ P) (f ∘ Q) = f ∘ add' W P Q := by
  have z : ∀ a : R, f a = 0 ↔ a = 0 := fun a => map_eq_zero_iff f hf
  have e : ∀ a b : R, f a = f b ↔ a = b := fun a b => hf.eq_iff
  unfold add'
  simp only [Function.comp_apply, z, ← map_pow, ← map_mul, e]
  split_ifs
  · rfl
  · rfl
  · exact map_dblXYZ' W f P
  · ext i
    fin_cases i
    · exact map_addX ..
    · exact map_addY ..
    · exact map_addZ ..

/-- A ring map applied to the three numbers of a triple. -/
def map3 (t : T3 R) : T3 S := (f t.1, f t.2.1, f t.2.2)

theorem vec_map3 (t : T3 R) : vec (map3 f t) = f ∘ vec t := by
  ext i; fin_cases i <;> rfl

theorem map3_ofVec (P : Fin 3 → R) : map3 f (ofVec P) = ofVec (f ∘ P) := rfl

theorem map_add3 (hf : Function.Injective f) (s t : T3 R) :
    add3 (W.map f) (map3 f s) (map3 f t) = map3 f (add3 W s t) := by
  unfold add3
  rw [vec_map3, vec_map3, map_add' W f hf, map3_ofVec]

theorem map_smul3 (hf : Function.Injective f) (t : T3 R) (n : ℕ) :
    smul3 (W.map f) (map3 f t) n = map3 f (smul3 W t n) := by
  induction n using Nat.strong_induction_on with
  | _ n ih =>
    match n with
    | 0 => rw [smul3, smul3]; simp [map3]
    | n + 1 =>
      rw [smul3, smul3]
      dsimp only
      rw [ih ((n + 1) / 2) (by omega)]
      split_ifs <;> simp only [map_add3 W f hf]

end Map

section Field

variable {F : Type*} [Field F] [DecidableEq F] (W : WeierstrassCurve.Jacobian F)

theorem add'_eq_add {P Q : Fin 3 → F} (hPz : P 2 ≠ 0) (hQz : Q 2 ≠ 0) : add' W P Q = W.add P Q := by
  unfold add'
  simp only [hPz, hQz, ↓reduceIte]
  split_ifs with h
  · rw [dblXYZ'_eq, add_of_equiv (equiv_of_X_eq_of_Y_eq hPz hQz h.1 h.2)]
  · rw [add_of_not_equiv]
    · rfl
    · intro hPQ
      apply h
      by_contra hxy
      rcases not_and_or.mp hxy with hx | hy
      · exact not_equiv_of_X_ne hx hPQ
      · exact not_equiv_of_Y_ne hy hPQ

theorem nonsingular_add' {P Q : Fin 3 → F} (hP : W.Nonsingular P) (hQ : W.Nonsingular Q) :
    W.Nonsingular (add' W P Q) := by
  by_cases hPz : P 2 = 0
  · simpa [add', hPz] using hQ
  by_cases hQz : Q 2 = 0
  · simpa [add', hPz, hQz] using hP
  rw [add'_eq_add W hPz hQz]
  exact nonsingular_add hP hQ

theorem toAffine_add' {P Q : Fin 3 → F} (hP : W.Nonsingular P) (hQ : W.Nonsingular Q) :
    Point.toAffine W (add' W P Q) = Point.toAffine W P + Point.toAffine W Q := by
  by_cases hPz : P 2 = 0
  · simp [add', hPz, Point.toAffine_of_Z_eq_zero hPz]
  by_cases hQz : Q 2 = 0
  · simp [add', hPz, hQz, Point.toAffine_of_Z_eq_zero hQz]
  rw [add'_eq_add W hPz hQz]
  exact Point.toAffine_add hP hQ

theorem smul'_spec {P : Fin 3 → F} (hP : W.Nonsingular P) (n : ℕ) :
    W.Nonsingular (smul' W P n) ∧ Point.toAffine W (smul' W P n) = n • Point.toAffine W P := by
  induction n using Nat.strong_induction_on with
  | _ n ih =>
    match n with
    | 0 =>
      refine ⟨by simpa [smul'] using nonsingular_zero (W' := W), ?_⟩
      simp [smul', Point.toAffine_zero]
    | n + 1 =>
      obtain ⟨hh, eh⟩ := ih ((n + 1) / 2) (by omega)
      have hd := nonsingular_add' W hh hh
      have ed : Point.toAffine W (add' W (smul' W P ((n + 1) / 2)) (smul' W P ((n + 1) / 2))) =
          (2 * ((n + 1) / 2)) • Point.toAffine W P := by
        rw [toAffine_add' W hh hh, eh, two_mul, add_smul]
      rw [smul']
      dsimp only
      split_ifs with hodd
      · refine ⟨nonsingular_add' W hd hP, ?_⟩
        rw [toAffine_add' W hd hP, ed, ← succ_nsmul]
        congr 1
        omega
      · refine ⟨hd, ?_⟩
        rw [ed]
        congr 1
        omega

theorem vec_add3 (s t : T3 F) : vec (add3 W s t) = add' W (vec s) (vec t) := vec_ofVec _

theorem vec_smul3 (t : T3 F) (n : ℕ) : vec (smul3 W t n) = smul' W (vec t) n := by
  induction n using Nat.strong_induction_on with
  | _ n ih =>
    match n with
    | 0 =>
      rw [smul3, smul']
      ext i; fin_cases i <;> rfl
    | n + 1 =>
      rw [smul3, smul']
      dsimp only
      have h := ih ((n + 1) / 2) (by omega)
      split_ifs <;> simp only [vec_add3, h]

/-- The point-at-infinity test on the runnable multiple decides `n • P = 0` for an affine point. -/
theorem smul'_Z_eq_zero_iff (E : WeierstrassCurve F) {x y : F} (h : E.toAffine.Nonsingular x y)
    (n : ℕ) : smul' E.toJacobian ![x, y, 1] n 2 = 0 ↔
      n • (WeierstrassCurve.Affine.Point.some x y h : E.toAffine.Point) = 0 := by
  have hR : E.toJacobian.Nonsingular ![x, y, 1] := (nonsingular_some ..).mpr h
  obtain ⟨hn, he⟩ := smul'_spec E.toJacobian hR n
  rw [Point.toAffine_some hR] at he
  constructor
  · intro hz
    rw [← he]
    exact Point.toAffine_of_Z_eq_zero hz
  · intro h0
    by_contra hz
    rw [Point.toAffine_of_Z_ne_zero hn hz] at he
    exact WeierstrassCurve.Affine.Point.some_ne_zero _ (he.trans h0)

end Field

end APCheck

#print axioms APCheck.dblXYZ'_eq
#print axioms APCheck.toAffine_add'
#print axioms APCheck.nonsingular_add'
#print axioms APCheck.smul'_spec
#print axioms APCheck.smul'_Z_eq_zero_iff
#print axioms APCheck.map_smul3
