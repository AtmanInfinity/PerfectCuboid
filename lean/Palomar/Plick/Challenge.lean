module

public import Mathlib.Data.Nat.Prime.Basic

public section

/-!
# Plick's constraint on perfect cuboids

T. A. Plick, *A new constraint on perfect cuboids*, Integers 17 (2017), A3, Theorem 1.

A perfect cuboid has edges `a, b, c`, face diagonals `d, e, f` and space diagonal `g`, all
natural numbers, with `a² + b² = d²`, `a² + c² = e²`, `b² + c² = f²` and `a² + b² + c² = g²`.
Theorem 1 says that at least one of these seven lengths is divisible by 25, and either a second
one is divisible by 25 or two others are divisible by 5.

The seven lengths are written as the list `[a, b, c, d, e, f, g]` and counted by position, so
equal lengths in different positions count separately. "Two others divisible by 5" is stated as
"at least three of the seven are divisible by 5", since a length divisible by 25 is also
divisible by 5. The paper assumes positive lengths; the statement below needs no positivity, so
it is slightly more general.
-/

/-- **Plick's constraint** (Theorem 1 of Plick 2017). For natural numbers with
`a² + b² = d²`, `a² + c² = e²`, `b² + c² = f²` and `a² + b² + c² = g²`, at least one of the seven
lengths is divisible by 25, and either at least two are divisible by 25 or at least three are
divisible by 5. -/
theorem Plick2017.theorem_one (a b c d e f g : ℕ)
    (hd : a ^ 2 + b ^ 2 = d ^ 2) (he : a ^ 2 + c ^ 2 = e ^ 2) (hf : b ^ 2 + c ^ 2 = f ^ 2)
    (hg : a ^ 2 + b ^ 2 + c ^ 2 = g ^ 2) :
    0 < (([a, b, c, d, e, f, g] : List ℕ).filter (fun n => 25 ∣ n)).length ∧
      (2 ≤ (([a, b, c, d, e, f, g] : List ℕ).filter (fun n => 25 ∣ n)).length ∨
       3 ≤ (([a, b, c, d, e, f, g] : List ℕ).filter (fun n => 5 ∣ n)).length) := by
  sorry
