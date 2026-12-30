/- Does a Perfect Cuboid Exist? — Cycle 1 divisibility lemma (core Lean 4, no Mathlib). -/
module

@[expose] public section

set_option maxRecDepth 100000

def IsPerfectCuboid (a b c d e f g : Nat) : Prop :=
  0 < a ∧ 0 < b ∧ 0 < c ∧
  a^2 + b^2 = d^2 ∧ a^2 + c^2 = e^2 ∧ b^2 + c^2 = f^2 ∧
  a^2 + b^2 + c^2 = g^2

theorem sq_mod5 (n : Nat) : ((n^2) % 5 = 0 ∨ (n^2) % 5 = 1 ∨ (n^2) % 5 = 4) := by
  rw [Nat.pow_mod]
  have key : ∀ m, m < 5 → ((m^2) % 5 = 0 ∨ (m^2) % 5 = 1 ∨ (m^2) % 5 = 4) := by decide
  exact key _ (Nat.mod_lt _ (by decide))

theorem sq_zero_mod5 (n : Nat) (h : n^2 % 5 = 0) : 5 ∣ n := by
  rw [Nat.pow_mod] at h
  have key : ∀ m, m < 5 → m^2 % 5 = 0 → m = 0 := by decide
  exact Nat.dvd_of_mod_eq_zero (key _ (Nat.mod_lt _ (by decide)) h)

theorem local_mod5 : ∀ x y z : Fin 5,
    ((x.val^2 + y.val^2) % 5 = 0 ∨ (x.val^2 + y.val^2) % 5 = 1 ∨ (x.val^2 + y.val^2) % 5 = 4) →
    ((x.val^2 + z.val^2) % 5 = 0 ∨ (x.val^2 + z.val^2) % 5 = 1 ∨ (x.val^2 + z.val^2) % 5 = 4) →
    ((y.val^2 + z.val^2) % 5 = 0 ∨ (y.val^2 + z.val^2) % 5 = 1 ∨ (y.val^2 + z.val^2) % 5 = 4) →
    ((x.val^2 + y.val^2 + z.val^2) % 5 = 0 ∨ (x.val^2 + y.val^2 + z.val^2) % 5 = 1 ∨ (x.val^2 + y.val^2 + z.val^2) % 5 = 4) →
    x.val = 0 ∨ y.val = 0 ∨ z.val = 0 := by
  decide +kernel

theorem cuboid_dvd_5 {a b c d e f g : Nat} (h : IsPerfectCuboid a b c d e f g) :
    5 ∣ a ∨ 5 ∣ b ∨ 5 ∣ c := by
  obtain ⟨-, -, -, h1, h2, h3, h4⟩ := h
  have ha : a^2 % 5 = (a % 5)^2 % 5 := Nat.pow_mod a 2 5
  have hb : b^2 % 5 = (b % 5)^2 % 5 := Nat.pow_mod b 2 5
  have hc : c^2 % 5 = (c % 5)^2 % 5 := Nat.pow_mod c 2 5
  have rd : ((a % 5)^2 + (b % 5)^2) % 5 = d^2 % 5 := by omega
  have re : ((a % 5)^2 + (c % 5)^2) % 5 = e^2 % 5 := by omega
  have rf : ((b % 5)^2 + (c % 5)^2) % 5 = f^2 % 5 := by omega
  have rg : ((a % 5)^2 + (b % 5)^2 + (c % 5)^2) % 5 = g^2 % 5 := by omega
  have k := local_mod5 ⟨a % 5, Nat.mod_lt _ (by decide)⟩ ⟨b % 5, Nat.mod_lt _ (by decide)⟩ ⟨c % 5, Nat.mod_lt _ (by decide)⟩
    (by simp only; rw [rd]; exact sq_mod5 d)
    (by simp only; rw [re]; exact sq_mod5 e)
    (by simp only; rw [rf]; exact sq_mod5 f)
    (by simp only; rw [rg]; exact sq_mod5 g)
  simp only at k
  rcases k with hx | hy | hz
  · exact Or.inl (Nat.dvd_of_mod_eq_zero hx)
  · exact Or.inr (Or.inl (Nat.dvd_of_mod_eq_zero hy))
  · exact Or.inr (Or.inr (Nat.dvd_of_mod_eq_zero hz))

#print axioms cuboid_dvd_5
