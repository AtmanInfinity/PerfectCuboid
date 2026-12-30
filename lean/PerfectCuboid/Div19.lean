/- Does a Perfect Cuboid Exist? — Cycle 1 divisibility lemma (core Lean 4, no Mathlib). -/
module

@[expose] public section

set_option maxRecDepth 100000
set_option synthInstance.maxHeartbeats 0
set_option synthInstance.maxSize 100000

def IsPerfectCuboid (a b c d e f g : Nat) : Prop :=
  0 < a ∧ 0 < b ∧ 0 < c ∧
  a^2 + b^2 = d^2 ∧ a^2 + c^2 = e^2 ∧ b^2 + c^2 = f^2 ∧
  a^2 + b^2 + c^2 = g^2

theorem sq_mod19 (n : Nat) : ((n^2) % 19 = 0 ∨ (n^2) % 19 = 1 ∨ (n^2) % 19 = 4 ∨ (n^2) % 19 = 5 ∨ (n^2) % 19 = 6 ∨ (n^2) % 19 = 7 ∨ (n^2) % 19 = 9 ∨ (n^2) % 19 = 11 ∨ (n^2) % 19 = 16 ∨ (n^2) % 19 = 17) := by
  rw [Nat.pow_mod]
  have key : ∀ m, m < 19 → ((m^2) % 19 = 0 ∨ (m^2) % 19 = 1 ∨ (m^2) % 19 = 4 ∨ (m^2) % 19 = 5 ∨ (m^2) % 19 = 6 ∨ (m^2) % 19 = 7 ∨ (m^2) % 19 = 9 ∨ (m^2) % 19 = 11 ∨ (m^2) % 19 = 16 ∨ (m^2) % 19 = 17) := by decide
  exact key _ (Nat.mod_lt _ (by decide))

theorem sq_zero_mod19 (n : Nat) (h : n^2 % 19 = 0) : 19 ∣ n := by
  rw [Nat.pow_mod] at h
  have key : ∀ m, m < 19 → m^2 % 19 = 0 → m = 0 := by decide
  exact Nat.dvd_of_mod_eq_zero (key _ (Nat.mod_lt _ (by decide)) h)

theorem local_mod19 : ∀ x y z : Fin 19,
    ((x.val^2 + y.val^2) % 19 = 0 ∨ (x.val^2 + y.val^2) % 19 = 1 ∨ (x.val^2 + y.val^2) % 19 = 4 ∨ (x.val^2 + y.val^2) % 19 = 5 ∨ (x.val^2 + y.val^2) % 19 = 6 ∨ (x.val^2 + y.val^2) % 19 = 7 ∨ (x.val^2 + y.val^2) % 19 = 9 ∨ (x.val^2 + y.val^2) % 19 = 11 ∨ (x.val^2 + y.val^2) % 19 = 16 ∨ (x.val^2 + y.val^2) % 19 = 17) →
    ((x.val^2 + z.val^2) % 19 = 0 ∨ (x.val^2 + z.val^2) % 19 = 1 ∨ (x.val^2 + z.val^2) % 19 = 4 ∨ (x.val^2 + z.val^2) % 19 = 5 ∨ (x.val^2 + z.val^2) % 19 = 6 ∨ (x.val^2 + z.val^2) % 19 = 7 ∨ (x.val^2 + z.val^2) % 19 = 9 ∨ (x.val^2 + z.val^2) % 19 = 11 ∨ (x.val^2 + z.val^2) % 19 = 16 ∨ (x.val^2 + z.val^2) % 19 = 17) →
    ((y.val^2 + z.val^2) % 19 = 0 ∨ (y.val^2 + z.val^2) % 19 = 1 ∨ (y.val^2 + z.val^2) % 19 = 4 ∨ (y.val^2 + z.val^2) % 19 = 5 ∨ (y.val^2 + z.val^2) % 19 = 6 ∨ (y.val^2 + z.val^2) % 19 = 7 ∨ (y.val^2 + z.val^2) % 19 = 9 ∨ (y.val^2 + z.val^2) % 19 = 11 ∨ (y.val^2 + z.val^2) % 19 = 16 ∨ (y.val^2 + z.val^2) % 19 = 17) →
    ((x.val^2 + y.val^2 + z.val^2) % 19 = 0 ∨ (x.val^2 + y.val^2 + z.val^2) % 19 = 1 ∨ (x.val^2 + y.val^2 + z.val^2) % 19 = 4 ∨ (x.val^2 + y.val^2 + z.val^2) % 19 = 5 ∨ (x.val^2 + y.val^2 + z.val^2) % 19 = 6 ∨ (x.val^2 + y.val^2 + z.val^2) % 19 = 7 ∨ (x.val^2 + y.val^2 + z.val^2) % 19 = 9 ∨ (x.val^2 + y.val^2 + z.val^2) % 19 = 11 ∨ (x.val^2 + y.val^2 + z.val^2) % 19 = 16 ∨ (x.val^2 + y.val^2 + z.val^2) % 19 = 17) →
    x.val = 0 ∨ y.val = 0 ∨ z.val = 0 := by
  decide +kernel

theorem cuboid_dvd_19 {a b c d e f g : Nat} (h : IsPerfectCuboid a b c d e f g) :
    19 ∣ a ∨ 19 ∣ b ∨ 19 ∣ c := by
  obtain ⟨-, -, -, h1, h2, h3, h4⟩ := h
  have ha : a^2 % 19 = (a % 19)^2 % 19 := Nat.pow_mod a 2 19
  have hb : b^2 % 19 = (b % 19)^2 % 19 := Nat.pow_mod b 2 19
  have hc : c^2 % 19 = (c % 19)^2 % 19 := Nat.pow_mod c 2 19
  have rd : ((a % 19)^2 + (b % 19)^2) % 19 = d^2 % 19 := by omega
  have re : ((a % 19)^2 + (c % 19)^2) % 19 = e^2 % 19 := by omega
  have rf : ((b % 19)^2 + (c % 19)^2) % 19 = f^2 % 19 := by omega
  have rg : ((a % 19)^2 + (b % 19)^2 + (c % 19)^2) % 19 = g^2 % 19 := by omega
  have k := local_mod19 ⟨a % 19, Nat.mod_lt _ (by decide)⟩ ⟨b % 19, Nat.mod_lt _ (by decide)⟩ ⟨c % 19, Nat.mod_lt _ (by decide)⟩
    (by simp only; rw [rd]; exact sq_mod19 d)
    (by simp only; rw [re]; exact sq_mod19 e)
    (by simp only; rw [rf]; exact sq_mod19 f)
    (by simp only; rw [rg]; exact sq_mod19 g)
  simp only at k
  rcases k with hx | hy | hz
  · exact Or.inl (Nat.dvd_of_mod_eq_zero hx)
  · exact Or.inr (Or.inl (Nat.dvd_of_mod_eq_zero hy))
  · exact Or.inr (Or.inr (Nat.dvd_of_mod_eq_zero hz))

#print axioms cuboid_dvd_19
