/- Does a Perfect Cuboid Exist? — Cycle 1 divisibility lemma (core Lean 4, no Mathlib). -/
module

@[expose] public section

set_option maxRecDepth 100000

def IsPerfectCuboid (a b c d e f g : Nat) : Prop :=
  0 < a ∧ 0 < b ∧ 0 < c ∧
  a^2 + b^2 = d^2 ∧ a^2 + c^2 = e^2 ∧ b^2 + c^2 = f^2 ∧
  a^2 + b^2 + c^2 = g^2

theorem sq_mod13 (n : Nat) : ((n^2) % 13 = 0 ∨ (n^2) % 13 = 1 ∨ (n^2) % 13 = 3 ∨ (n^2) % 13 = 4 ∨ (n^2) % 13 = 9 ∨ (n^2) % 13 = 10 ∨ (n^2) % 13 = 12) := by
  rw [Nat.pow_mod]
  have key : ∀ m, m < 13 → ((m^2) % 13 = 0 ∨ (m^2) % 13 = 1 ∨ (m^2) % 13 = 3 ∨ (m^2) % 13 = 4 ∨ (m^2) % 13 = 9 ∨ (m^2) % 13 = 10 ∨ (m^2) % 13 = 12) := by decide
  exact key _ (Nat.mod_lt _ (by decide))

theorem sq_zero_mod13 (n : Nat) (h : n^2 % 13 = 0) : 13 ∣ n := by
  rw [Nat.pow_mod] at h
  have key : ∀ m, m < 13 → m^2 % 13 = 0 → m = 0 := by decide
  exact Nat.dvd_of_mod_eq_zero (key _ (Nat.mod_lt _ (by decide)) h)

theorem local_mod13 : ∀ x y z : Fin 13,
    ((x.val^2 + y.val^2) % 13 = 0 ∨ (x.val^2 + y.val^2) % 13 = 1 ∨ (x.val^2 + y.val^2) % 13 = 3 ∨ (x.val^2 + y.val^2) % 13 = 4 ∨ (x.val^2 + y.val^2) % 13 = 9 ∨ (x.val^2 + y.val^2) % 13 = 10 ∨ (x.val^2 + y.val^2) % 13 = 12) →
    ((x.val^2 + z.val^2) % 13 = 0 ∨ (x.val^2 + z.val^2) % 13 = 1 ∨ (x.val^2 + z.val^2) % 13 = 3 ∨ (x.val^2 + z.val^2) % 13 = 4 ∨ (x.val^2 + z.val^2) % 13 = 9 ∨ (x.val^2 + z.val^2) % 13 = 10 ∨ (x.val^2 + z.val^2) % 13 = 12) →
    ((y.val^2 + z.val^2) % 13 = 0 ∨ (y.val^2 + z.val^2) % 13 = 1 ∨ (y.val^2 + z.val^2) % 13 = 3 ∨ (y.val^2 + z.val^2) % 13 = 4 ∨ (y.val^2 + z.val^2) % 13 = 9 ∨ (y.val^2 + z.val^2) % 13 = 10 ∨ (y.val^2 + z.val^2) % 13 = 12) →
    ((x.val^2 + y.val^2 + z.val^2) % 13 = 0 ∨ (x.val^2 + y.val^2 + z.val^2) % 13 = 1 ∨ (x.val^2 + y.val^2 + z.val^2) % 13 = 3 ∨ (x.val^2 + y.val^2 + z.val^2) % 13 = 4 ∨ (x.val^2 + y.val^2 + z.val^2) % 13 = 9 ∨ (x.val^2 + y.val^2 + z.val^2) % 13 = 10 ∨ (x.val^2 + y.val^2 + z.val^2) % 13 = 12) →
    x.val = 0 ∨ y.val = 0 ∨ z.val = 0 ∨ (x.val^2 + y.val^2 + z.val^2) % 13 = 0 := by
  decide +kernel

theorem cuboid_dvd_13 {a b c d e f g : Nat} (h : IsPerfectCuboid a b c d e f g) :
    13 ∣ a ∨ 13 ∣ b ∨ 13 ∣ c ∨ 13 ∣ g := by
  obtain ⟨-, -, -, h1, h2, h3, h4⟩ := h
  have ha : a^2 % 13 = (a % 13)^2 % 13 := Nat.pow_mod a 2 13
  have hb : b^2 % 13 = (b % 13)^2 % 13 := Nat.pow_mod b 2 13
  have hc : c^2 % 13 = (c % 13)^2 % 13 := Nat.pow_mod c 2 13
  have rd : ((a % 13)^2 + (b % 13)^2) % 13 = d^2 % 13 := by omega
  have re : ((a % 13)^2 + (c % 13)^2) % 13 = e^2 % 13 := by omega
  have rf : ((b % 13)^2 + (c % 13)^2) % 13 = f^2 % 13 := by omega
  have rg : ((a % 13)^2 + (b % 13)^2 + (c % 13)^2) % 13 = g^2 % 13 := by omega
  have k := local_mod13 ⟨a % 13, Nat.mod_lt _ (by decide)⟩ ⟨b % 13, Nat.mod_lt _ (by decide)⟩ ⟨c % 13, Nat.mod_lt _ (by decide)⟩
    (by simp only; rw [rd]; exact sq_mod13 d)
    (by simp only; rw [re]; exact sq_mod13 e)
    (by simp only; rw [rf]; exact sq_mod13 f)
    (by simp only; rw [rg]; exact sq_mod13 g)
  simp only at k
  rcases k with hx | hy | hz | hg
  · exact Or.inl (Nat.dvd_of_mod_eq_zero hx)
  · exact Or.inr (Or.inl (Nat.dvd_of_mod_eq_zero hy))
  · exact Or.inr (Or.inr (Or.inl (Nat.dvd_of_mod_eq_zero hz)))
  · exact Or.inr (Or.inr (Or.inr (sq_zero_mod13 g (by rw [← rg]; exact hg))))

#print axioms cuboid_dvd_13
