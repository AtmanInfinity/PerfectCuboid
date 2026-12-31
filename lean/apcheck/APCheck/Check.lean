/-
A faster form of verified-lcalc's proved a_p check (`pointOrderTraceCheck`), with the multiples of
the point computed by the runnable Jacobian formulas of `APCheck.Fast`. `fastCheck_eq` proves that
it always gives the same answer, so `fastCheck_sound` is verified-lcalc's soundness theorem.
See docs/math/ap-certificates.md.
-/
module

public import VerifiedLmfdb.Verification.EllipticCurve.SparsePointCount
public import APCheck.Fast
public import APCheck.Word

@[expose] public section

namespace APCheck

open VerifiedLmfdb VerifiedLmfdb.EllipticCurve

/-- `pointOrderTraceCheck` with `k • P = 0` decided by the runnable Jacobian multiple. -/
def fastCheck (e : WeierstrassCurve ℤ) (p : ℕ) [Fact p.Prime] (x y : ℕ) (a : ℤ) : Bool :=
  let W := e.baseChange (ZMod p)
  if hg : goodReduction e p = true then
    letI : W.IsElliptic := ⟨isUnit_iff_ne_zero.mpr ((goodReduction_correct e p).mp hg)⟩
    let x' : ZMod p := x
    let y' : ZMod p := y
    if y' ^ 2 + W.a₁ * x' * y' + W.a₃ * y' = x' ^ 3 + W.a₂ * x' ^ 2 + W.a₄ * x' + W.a₆ then
      let z : ℕ → Bool := fun k => decide ((smul3 W.toJacobian (x', y', 1) k).2.2 = 0)
      let count : ℤ := (p : ℤ) + 1 - a
      let n := count.toNat
      let order := n.primeFactorsList.foldl (fun d q => if z (d / q) then d / q else d) n
      (decide (order ≠ 0) && z order && order.primeFactorsList.all (fun q => !z (order / q))) &&
        isolatesHasseCount p order count
    else false
  else false

theorem fastCheck_eq (e : WeierstrassCurve ℤ) (p : ℕ) [Fact p.Prime] (x y : ℕ) (a : ℤ) :
    fastCheck e p x y a = pointOrderTraceCheck e p x y a := by
  unfold fastCheck pointOrderTraceCheck
  dsimp only
  by_cases hg : goodReduction e p = true
  · rw [dif_pos hg, dif_pos hg]
    by_cases h : ((y : ZMod p) ^ 2 + (e.baseChange (ZMod p)).a₁ * x * y + (e.baseChange (ZMod p)).a₃ * y =
        (x : ZMod p) ^ 3 + (e.baseChange (ZMod p)).a₂ * x ^ 2 + (e.baseChange (ZMod p)).a₄ * x +
          (e.baseChange (ZMod p)).a₆)
    · rw [if_pos h, dif_pos h]
      letI : (e.baseChange (ZMod p)).IsElliptic :=
        ⟨isUnit_iff_ne_zero.mpr ((goodReduction_correct e p).mp hg)⟩
      have key : ∀ k : ℕ, ((smul3 (e.baseChange (ZMod p)).toJacobian ((x : ZMod p), (y : ZMod p), 1) k).2.2 = 0) ↔
          k • (WeierstrassCurve.Affine.Point.mk (W' := (e.baseChange (ZMod p)).toAffine)
            (x := (x : ZMod p)) (y := (y : ZMod p))
            (by rwa [WeierstrassCurve.Affine.equation_iff])) = 0 :=
        fun k => by
          have := congrFun (vec_smul3 (e.baseChange (ZMod p)).toJacobian ((x : ZMod p), (y : ZMod p), 1) k) 2
          rw [show (smul3 (e.baseChange (ZMod p)).toJacobian ((x : ZMod p), (y : ZMod p), 1) k).2.2 =
            vec (smul3 (e.baseChange (ZMod p)).toJacobian ((x : ZMod p), (y : ZMod p), 1) k) 2 from rfl, this]
          exact smul'_Z_eq_zero_iff _ _ k
      simp only [key, EllipticWitness.exactOrderCheck, decide_not, Bool.not_not, decide_eq_true_eq]
    · rw [if_neg h, dif_neg h]
  · rw [dif_neg hg, dif_neg hg]

/-- verified-lcalc's soundness theorem, for the fast check. -/
theorem fastCheck_sound (e : WeierstrassCurve ℤ) (p : ℕ) [Fact p.Prime] (x y : ℕ) (a : ℤ)
    (hn : e.Δ ≠ 0) (h : fastCheck e p x y a = true) : (e.baseChange ℚ).LFunction p = a :=
  pointOrderTraceCheck_sound e p x y a hn (by rwa [← fastCheck_eq])

/-! ### On 64-bit words -/

/-- The curve's coefficients reduced into 64-bit words. -/
def wordCurve (e : WeierstrassCurve ℤ) (p : ℕ) [Fact (p < 2 ^ 32)] [NeZero p] :
    WeierstrassCurve (Word p) :=
  e.map (Int.castRingHom (Word p))

theorem wordCurve_map (e : WeierstrassCurve ℤ) (p : ℕ) [Fact (p < 2 ^ 32)] [NeZero p] :
    (wordCurve e p).map toZModHom = e.baseChange (ZMod p) := by
  rw [wordCurve, WeierstrassCurve.map_map, WeierstrassCurve.baseChange]
  congr 1
  exact RingHom.ext_int _ _

/-- The point test on words decides the same as on `ZMod p`. -/
theorem word_test (e : WeierstrassCurve ℤ) (p : ℕ) [Fact (p < 2 ^ 32)] [NeZero p] (x y k : ℕ) :
    (smul3 (wordCurve e p).toJacobian (Word.ofNat x, Word.ofNat y, 1) k).2.2 = 0 ↔
      (smul3 (e.baseChange (ZMod p)).toJacobian ((x : ZMod p), (y : ZMod p), 1) k).2.2 = 0 := by
  have hm := map_smul3 (wordCurve e p).toJacobian toZModHom toZMod_injective
    (Word.ofNat x, Word.ofNat y, 1) k
  have hW : (wordCurve e p).toJacobian.map toZModHom = (e.baseChange (ZMod p)).toJacobian :=
    wordCurve_map e p
  have ht : map3 toZModHom ((Word.ofNat x, Word.ofNat y, 1) : T3 (Word p)) =
      ((x : ZMod p), (y : ZMod p), 1) := by
    simp only [map3, Prod.mk.injEq]
    exact ⟨Word.toZMod_ofNat x, Word.toZMod_ofNat y, map_one _⟩
  rw [hW, ht] at hm
  rw [hm]
  show _ ↔ toZModHom _ = 0
  exact (map_eq_zero_iff toZModHom toZMod_injective).symm

/-- `fastCheck` with the point tests on 64-bit words (for p < 2^32). -/
def wordCheck (e : WeierstrassCurve ℤ) (p : ℕ) [Fact p.Prime] [Fact (p < 2 ^ 32)] [NeZero p]
    (x y : ℕ) (a : ℤ) : Bool :=
  let W := e.baseChange (ZMod p)
  if hg : goodReduction e p = true then
    letI : W.IsElliptic := ⟨isUnit_iff_ne_zero.mpr ((goodReduction_correct e p).mp hg)⟩
    let x' : ZMod p := x
    let y' : ZMod p := y
    if y' ^ 2 + W.a₁ * x' * y' + W.a₃ * y' = x' ^ 3 + W.a₂ * x' ^ 2 + W.a₄ * x' + W.a₆ then
      let Ww := (wordCurve e p).toJacobian
      let z : ℕ → Bool := fun k => decide ((smul3 Ww (Word.ofNat x, Word.ofNat y, 1) k).2.2 = 0)
      let count : ℤ := (p : ℤ) + 1 - a
      let n := count.toNat
      let order := n.primeFactorsList.foldl (fun d q => if z (d / q) then d / q else d) n
      (decide (order ≠ 0) && z order && order.primeFactorsList.all (fun q => !z (order / q))) &&
        isolatesHasseCount p order count
    else false
  else false

theorem wordCheck_eq (e : WeierstrassCurve ℤ) (p : ℕ) [Fact p.Prime] [Fact (p < 2 ^ 32)] [NeZero p]
    (x y : ℕ) (a : ℤ) : wordCheck e p x y a = fastCheck e p x y a := by
  unfold wordCheck fastCheck
  simp only [word_test]

/-- verified-lcalc's soundness theorem, for the 64-bit check. -/
theorem wordCheck_sound (e : WeierstrassCurve ℤ) (p : ℕ) [Fact p.Prime] [Fact (p < 2 ^ 32)]
    [NeZero p] (x y : ℕ) (a : ℤ) (hn : e.Δ ≠ 0) (h : wordCheck e p x y a = true) :
    (e.baseChange ℚ).LFunction p = a :=
  fastCheck_sound e p x y a hn (by rwa [← wordCheck_eq])

end APCheck

#print axioms APCheck.fastCheck_eq
#print axioms APCheck.fastCheck_sound
#print axioms APCheck.wordCheck_eq
#print axioms APCheck.wordCheck_sound
