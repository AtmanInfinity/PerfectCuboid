/-
Does a Perfect Cuboid Exist? — Cycle 5 (Lean 4.37 + Mathlib, built in the cloud).
Korec (1992) / Roberts (2010): in a primitive perfect cuboid, no prime p ≡ 3 (mod 4)
divides the space diagonal g.  Each body triangle (edge, opposite face diagonal, g) writes g²
as a sum of two squares; a prime p ≡ 3 mod 4 dividing a sum of two squares divides both
terms, so p divides all three edges, contradicting primitivity.
-/
module

public import Mathlib.NumberTheory.SumTwoSquares

@[expose] public section

def IsPerfectCuboid (a b c d e f g : ℕ) : Prop :=
  0 < a ∧ 0 < b ∧ 0 < c ∧
  a^2 + b^2 = d^2 ∧ a^2 + c^2 = e^2 ∧ b^2 + c^2 = f^2 ∧
  a^2 + b^2 + c^2 = g^2

/-- A prime p ≡ 3 (mod 4) dividing x² + y² divides x. -/
theorem dvd_left_of_dvd_sq_add_sq {p x y : ℕ} (hp : p.Prime) (h3 : p % 4 = 3)
    (h : p ∣ x^2 + y^2) : p ∣ x := by
  have := Fact.mk hp
  by_contra hx
  have hx' : (x : ZMod p) ≠ 0 := by
    rwa [Ne, ZMod.natCast_eq_zero_iff]
  have hsum : (x : ZMod p)^2 + (y : ZMod p)^2 = 0 := by
    have := (ZMod.natCast_eq_zero_iff (x^2 + y^2) p).2 h
    push_cast at this
    exact this
  have hsq : IsSquare (-1 : ZMod p) := by
    refine ⟨(y : ZMod p) / x, ?_⟩
    rw [div_mul_div_comm, ← sq, ← sq, eq_div_iff (pow_ne_zero 2 hx')]
    linear_combination -hsum
  exact (ZMod.exists_sq_eq_neg_one_iff.1 hsq) h3

/-- Korec's condition: no prime ≡ 3 (mod 4) divides the space diagonal of a primitive
perfect cuboid. -/
theorem korec_space_diagonal {a b c d e f g p : ℕ} (h : IsPerfectCuboid a b c d e f g)
    (hprim : Nat.gcd (Nat.gcd a b) c = 1) (hp : p.Prime) (hpg : p ∣ g) : p % 4 ≠ 3 := by
  intro h3
  obtain ⟨-, -, -, h1, h2, h3', h4⟩ := h
  have hg2 : p ∣ g^2 := dvd_pow hpg two_ne_zero
  have ha : p ∣ a := dvd_left_of_dvd_sq_add_sq (y := f) hp h3 (by rw [show a^2 + f^2 = g^2 by omega]; exact hg2)
  have hb : p ∣ b := dvd_left_of_dvd_sq_add_sq (y := e) hp h3 (by rw [show b^2 + e^2 = g^2 by omega]; exact hg2)
  have hc : p ∣ c := dvd_left_of_dvd_sq_add_sq (y := d) hp h3 (by rw [show c^2 + d^2 = g^2 by omega]; exact hg2)
  have := Nat.dvd_gcd (Nat.dvd_gcd ha hb) hc
  rw [hprim] at this
  exact hp.one_lt.ne' (Nat.dvd_one.1 this)

#print axioms korec_space_diagonal
