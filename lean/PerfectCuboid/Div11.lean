/- Does a Perfect Cuboid Exist? — Cycle 1 divisibility lemma (core Lean 4, no Mathlib). -/
module

@[expose] public section

set_option maxRecDepth 100000

def IsPerfectCuboid (a b c d e f g : Nat) : Prop :=
  0 < a ∧ 0 < b ∧ 0 < c ∧
  a^2 + b^2 = d^2 ∧ a^2 + c^2 = e^2 ∧ b^2 + c^2 = f^2 ∧
  a^2 + b^2 + c^2 = g^2

theorem sq_mod11 (n : Nat) : ((n^2) % 11 = 0 ∨ (n^2) % 11 = 1 ∨ (n^2) % 11 = 3 ∨ (n^2) % 11 = 4 ∨ (n^2) % 11 = 5 ∨ (n^2) % 11 = 9) := by
  rw [Nat.pow_mod]
  have key : ∀ m, m < 11 → ((m^2) % 11 = 0 ∨ (m^2) % 11 = 1 ∨ (m^2) % 11 = 3 ∨ (m^2) % 11 = 4 ∨ (m^2) % 11 = 5 ∨ (m^2) % 11 = 9) := by decide
  exact key _ (Nat.mod_lt _ (by decide))

theorem sq_zero_mod11 (n : Nat) (h : n^2 % 11 = 0) : 11 ∣ n := by
  rw [Nat.pow_mod] at h
  have key : ∀ m, m < 11 → m^2 % 11 = 0 → m = 0 := by decide
  exact Nat.dvd_of_mod_eq_zero (key _ (Nat.mod_lt _ (by decide)) h)

theorem local_mod11 : ∀ x y z : Fin 11,
    ((x.val^2 + y.val^2) % 11 = 0 ∨ (x.val^2 + y.val^2) % 11 = 1 ∨ (x.val^2 + y.val^2) % 11 = 3 ∨ (x.val^2 + y.val^2) % 11 = 4 ∨ (x.val^2 + y.val^2) % 11 = 5 ∨ (x.val^2 + y.val^2) % 11 = 9) →
    ((x.val^2 + z.val^2) % 11 = 0 ∨ (x.val^2 + z.val^2) % 11 = 1 ∨ (x.val^2 + z.val^2) % 11 = 3 ∨ (x.val^2 + z.val^2) % 11 = 4 ∨ (x.val^2 + z.val^2) % 11 = 5 ∨ (x.val^2 + z.val^2) % 11 = 9) →
    ((y.val^2 + z.val^2) % 11 = 0 ∨ (y.val^2 + z.val^2) % 11 = 1 ∨ (y.val^2 + z.val^2) % 11 = 3 ∨ (y.val^2 + z.val^2) % 11 = 4 ∨ (y.val^2 + z.val^2) % 11 = 5 ∨ (y.val^2 + z.val^2) % 11 = 9) →
    ((x.val^2 + y.val^2 + z.val^2) % 11 = 0 ∨ (x.val^2 + y.val^2 + z.val^2) % 11 = 1 ∨ (x.val^2 + y.val^2 + z.val^2) % 11 = 3 ∨ (x.val^2 + y.val^2 + z.val^2) % 11 = 4 ∨ (x.val^2 + y.val^2 + z.val^2) % 11 = 5 ∨ (x.val^2 + y.val^2 + z.val^2) % 11 = 9) →
    x.val = 0 ∨ y.val = 0 ∨ z.val = 0 := by
  decide +kernel

theorem cuboid_dvd_11 {a b c d e f g : Nat} (h : IsPerfectCuboid a b c d e f g) :
    11 ∣ a ∨ 11 ∣ b ∨ 11 ∣ c := by
  obtain ⟨-, -, -, h1, h2, h3, h4⟩ := h
  have ha : a^2 % 11 = (a % 11)^2 % 11 := Nat.pow_mod a 2 11
  have hb : b^2 % 11 = (b % 11)^2 % 11 := Nat.pow_mod b 2 11
  have hc : c^2 % 11 = (c % 11)^2 % 11 := Nat.pow_mod c 2 11
  have rd : ((a % 11)^2 + (b % 11)^2) % 11 = d^2 % 11 := by omega
  have re : ((a % 11)^2 + (c % 11)^2) % 11 = e^2 % 11 := by omega
  have rf : ((b % 11)^2 + (c % 11)^2) % 11 = f^2 % 11 := by omega
  have rg : ((a % 11)^2 + (b % 11)^2 + (c % 11)^2) % 11 = g^2 % 11 := by omega
  have k := local_mod11 ⟨a % 11, Nat.mod_lt _ (by decide)⟩ ⟨b % 11, Nat.mod_lt _ (by decide)⟩ ⟨c % 11, Nat.mod_lt _ (by decide)⟩
    (by simp only; rw [rd]; exact sq_mod11 d)
    (by simp only; rw [re]; exact sq_mod11 e)
    (by simp only; rw [rf]; exact sq_mod11 f)
    (by simp only; rw [rg]; exact sq_mod11 g)
  simp only at k
  rcases k with hx | hy | hz
  · exact Or.inl (Nat.dvd_of_mod_eq_zero hx)
  · exact Or.inr (Or.inl (Nat.dvd_of_mod_eq_zero hy))
  · exact Or.inr (Or.inr (Nat.dvd_of_mod_eq_zero hz))

#print axioms cuboid_dvd_11
