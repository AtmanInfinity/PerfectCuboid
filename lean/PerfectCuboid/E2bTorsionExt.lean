module

public import Mathlib.Tactic.Ring
public import Mathlib.Tactic.Linarith
public import Mathlib.Tactic.Positivity
public import Mathlib.Tactic.NormNum

@[expose] public section

/-!
# Torsion of the curve E_2b

Polynomial identities behind result R-014 (see `docs/math/face-exclusion.md`) for
E_2b: Y² = (X + p)(X + q)(X + r) with p = V²W², q = U²W², r = U²V².

* `onCurve`: the point Q₈ = (VW·UW + VW·UV + UW·UV, (VW + UW)(VW + UV)(UW + UV)) is on E_2b.
* `double_x_zero`: the tangent at Q₈ gives 2Q₈ with X = 0.
* `fourQ`: for U = a² - b², V = 2ab, W = a² + b², doubling (0, ±U²V²W²) gives X = -U²V², a root
  of the cubic, so 4Q₈ is a point of order 2 and Q₈ has order 8.

The deduction from these identities (2-descent criterion, Mazur's theorem) is written in
the math note and is not formalized here. The torsion structure is classical (Ono 1996, Kubert
1976) and is formalized independently in yachi/lean-playground PR #27; see
`reports/literature/2026-12-17-novelty-review-r012-r014.md`.
-/

namespace E2bExt

variable {R : Type*} [CommRing R]

/-- Q₈ lies on E_2b. -/
theorem onCurve (U V W : R) :
    let p := V^2*W^2; let q := U^2*W^2; let r := U^2*V^2
    let X := V*W*(U*W) + V*W*(U*V) + U*W*(U*V)
    let Y := (V*W + U*W)*(V*W + U*V)*(U*W + U*V)
    Y^2 = (X + p)*(X + q)*(X + r) := by
  intro p q r X Y; simp only [p, q, r, X, Y]; ring

/-- Tangent at Q₈ meets the curve again where X = 0, so 2Q₈ has X = 0:
(3X² + 2AX + B)² = (A + 2X)·(2Y)², with A = p+q+r, B = pq+pr+qr. -/
theorem double_x_zero (U V W : R) :
    let p := V^2*W^2; let q := U^2*W^2; let r := U^2*V^2
    let A := p + q + r; let B := p*q + p*r + q*r
    let X := V*W*(U*W) + V*W*(U*V) + U*W*(U*V)
    let Y := (V*W + U*W)*(V*W + U*V)*(U*W + U*V)
    (3*X^2 + 2*A*X + B)^2 = (A + 2*X)*(2*Y)^2 := by
  intro p q r A B X Y; simp only [p, q, r, A, B, X, Y]; ring

/-- Doubling (0, U²V²W²) gives X = -U²V² (a 2-torsion point), for U = a² - b², V = 2ab,
W = a² + b²: B² = (A - U²V²)·4·(U²V²W²)². -/
theorem fourQ (a b : R) :
    let U := a^2 - b^2; let V := 2*a*b; let W := a^2 + b^2
    let p := V^2*W^2; let q := U^2*W^2; let r := U^2*V^2
    let A := p + q + r; let B := p*q + p*r + q*r
    B^2 = (A - U^2*V^2) * (4*(U^2*V^2*W^2)^2) := by
  intro U V W p q r A B; simp only [U, V, W, p, q, r, A, B]; ring

/-- The doubled point 2Q₈ = (0, U²V²W²) lies on E_2b. -/
theorem twoQ_on_curve (U V W : R) :
    let p := V^2*W^2; let q := U^2*W^2; let r := U^2*V^2
    (U^2*V^2*W^2)^2 = (0 + p)*(0 + q)*(0 + r) := by
  intro p q r; simp only [p, q, r]; ring

/-- The 4-fold point 4Q₈ = (-U²V², 0) is a 2-torsion point on E_2b. -/
theorem fourQ_is_two_torsion (U V W : R) :
    let p := V^2*W^2; let q := U^2*W^2; let r := U^2*V^2
    (0 : R)^2 = (-U^2*V^2 + p)*(-U^2*V^2 + q)*(-U^2*V^2 + r) := by
  intro p q r; simp only [p, q, r]; ring

/-- Factorization of the three shifted coordinates at Q₈. -/
theorem q8_shifted_factors (U V W : R) :
    let p := V^2*W^2; let q := U^2*W^2; let r := U^2*V^2
    let X := V*W*(U*W) + V*W*(U*V) + U*W*(U*V)
    X + p = (V*W + U*W)*(V*W + U*V) ∧
    X + q = (V*W + U*W)*(U*W + U*V) ∧
    X + r = (V*W + U*V)*(U*W + U*V) := by
  intro p q r X
  refine ⟨?_, ?_, ?_⟩ <;> simp only [p, q, r, X] <;> ring

/-- For positive U, V, W over ℤ (or ℚ), X(Q₈) > 0, Y(Q₈) > 0, and 2Q₈ ≠ O, 4Q₈ ≠ O. -/
theorem q8_not_degenerate {U V W : ℤ} (hU : 0 < U) (hV : 0 < V) (hW : 0 < W) :
    let X := V*W*(U*W) + V*W*(U*V) + U*W*(U*V)
    let Y := (V*W + U*W)*(V*W + U*V)*(U*W + U*V)
    0 < X ∧ 0 < Y ∧ 0 < U^2*V^2*W^2 ∧ -U^2*V^2 ≠ 0 := by
  intro X Y
  have hUV : 0 < U * V := mul_pos hU hV
  have hUW : 0 < U * W := mul_pos hU hW
  have hVW : 0 < V * W := mul_pos hV hW
  refine ⟨?_, ?_, ?_, ?_⟩
  · exact add_pos (add_pos (mul_pos hVW hUW) (mul_pos hVW hUV)) (mul_pos hUW hUV)
  · exact mul_pos (mul_pos (add_pos hVW hUW) (add_pos hVW hUV)) (add_pos hUW hUV)
  · positivity
  · have hpos : 0 < U^2 * V^2 := by positivity
    linarith

/-- Anti-vacuity witness on the (3, 4, 5) Pythagorean triple (a = 2, b = 1). -/
theorem q8_witness_345 :
    let U : ℤ := 3; let V : ℤ := 4; let W : ℤ := 5
    let X : ℤ := V*W*(U*W) + V*W*(U*V) + U*W*(U*V)
    let Y : ℤ := (V*W + U*W)*(V*W + U*V)*(U*W + U*V)
    X = 720 ∧ Y = 30240 ∧ Y^2 = (X + V^2*W^2)*(X + U^2*W^2)*(X + U^2*V^2) := by
  norm_num

end E2bExt

#print axioms E2bExt.onCurve
#print axioms E2bExt.double_x_zero
#print axioms E2bExt.fourQ
#print axioms E2bExt.twoQ_on_curve
#print axioms E2bExt.fourQ_is_two_torsion
#print axioms E2bExt.q8_shifted_factors
#print axioms E2bExt.q8_not_degenerate
#print axioms E2bExt.q8_witness_345
