module

public import Mathlib.Tactic.Ring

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

namespace E2b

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

end E2b

#print axioms E2b.onCurve
#print axioms E2b.double_x_zero
#print axioms E2b.fourQ
