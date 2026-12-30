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

theorem sq_mod17 (n : Nat) : ((n^2) % 17 = 0 ∨ (n^2) % 17 = 1 ∨ (n^2) % 17 = 2 ∨ (n^2) % 17 = 4 ∨ (n^2) % 17 = 8 ∨ (n^2) % 17 = 9 ∨ (n^2) % 17 = 13 ∨ (n^2) % 17 = 15 ∨ (n^2) % 17 = 16) := by
  rw [Nat.pow_mod]
  have key : ∀ m, m < 17 → ((m^2) % 17 = 0 ∨ (m^2) % 17 = 1 ∨ (m^2) % 17 = 2 ∨ (m^2) % 17 = 4 ∨ (m^2) % 17 = 8 ∨ (m^2) % 17 = 9 ∨ (m^2) % 17 = 13 ∨ (m^2) % 17 = 15 ∨ (m^2) % 17 = 16) := by decide
  exact key _ (Nat.mod_lt _ (by decide))

theorem sq_zero_mod17 (n : Nat) (h : n^2 % 17 = 0) : 17 ∣ n := by
  rw [Nat.pow_mod] at h
  have key : ∀ m, m < 17 → m^2 % 17 = 0 → m = 0 := by decide
  exact Nat.dvd_of_mod_eq_zero (key _ (Nat.mod_lt _ (by decide)) h)

theorem local_mod17 : ∀ x y z : Fin 17,
    ((x.val^2 + y.val^2) % 17 = 0 ∨ (x.val^2 + y.val^2) % 17 = 1 ∨ (x.val^2 + y.val^2) % 17 = 2 ∨ (x.val^2 + y.val^2) % 17 = 4 ∨ (x.val^2 + y.val^2) % 17 = 8 ∨ (x.val^2 + y.val^2) % 17 = 9 ∨ (x.val^2 + y.val^2) % 17 = 13 ∨ (x.val^2 + y.val^2) % 17 = 15 ∨ (x.val^2 + y.val^2) % 17 = 16) →
    ((x.val^2 + z.val^2) % 17 = 0 ∨ (x.val^2 + z.val^2) % 17 = 1 ∨ (x.val^2 + z.val^2) % 17 = 2 ∨ (x.val^2 + z.val^2) % 17 = 4 ∨ (x.val^2 + z.val^2) % 17 = 8 ∨ (x.val^2 + z.val^2) % 17 = 9 ∨ (x.val^2 + z.val^2) % 17 = 13 ∨ (x.val^2 + z.val^2) % 17 = 15 ∨ (x.val^2 + z.val^2) % 17 = 16) →
    ((y.val^2 + z.val^2) % 17 = 0 ∨ (y.val^2 + z.val^2) % 17 = 1 ∨ (y.val^2 + z.val^2) % 17 = 2 ∨ (y.val^2 + z.val^2) % 17 = 4 ∨ (y.val^2 + z.val^2) % 17 = 8 ∨ (y.val^2 + z.val^2) % 17 = 9 ∨ (y.val^2 + z.val^2) % 17 = 13 ∨ (y.val^2 + z.val^2) % 17 = 15 ∨ (y.val^2 + z.val^2) % 17 = 16) →
    ((x.val^2 + y.val^2 + z.val^2) % 17 = 0 ∨ (x.val^2 + y.val^2 + z.val^2) % 17 = 1 ∨ (x.val^2 + y.val^2 + z.val^2) % 17 = 2 ∨ (x.val^2 + y.val^2 + z.val^2) % 17 = 4 ∨ (x.val^2 + y.val^2 + z.val^2) % 17 = 8 ∨ (x.val^2 + y.val^2 + z.val^2) % 17 = 9 ∨ (x.val^2 + y.val^2 + z.val^2) % 17 = 13 ∨ (x.val^2 + y.val^2 + z.val^2) % 17 = 15 ∨ (x.val^2 + y.val^2 + z.val^2) % 17 = 16) →
    x.val = 0 ∨ y.val = 0 ∨ z.val = 0 ∨ (x.val^2 + y.val^2) % 17 = 0 ∨ (x.val^2 + z.val^2) % 17 = 0 ∨ (y.val^2 + z.val^2) % 17 = 0 ∨ (x.val^2 + y.val^2 + z.val^2) % 17 = 0 := by
  decide +kernel

theorem cuboid_dvd_17 {a b c d e f g : Nat} (h : IsPerfectCuboid a b c d e f g) :
    17 ∣ a ∨ 17 ∣ b ∨ 17 ∣ c ∨ 17 ∣ d ∨ 17 ∣ e ∨ 17 ∣ f ∨ 17 ∣ g := by
  obtain ⟨-, -, -, h1, h2, h3, h4⟩ := h
  have ha : a^2 % 17 = (a % 17)^2 % 17 := Nat.pow_mod a 2 17
  have hb : b^2 % 17 = (b % 17)^2 % 17 := Nat.pow_mod b 2 17
  have hc : c^2 % 17 = (c % 17)^2 % 17 := Nat.pow_mod c 2 17
  have rd : ((a % 17)^2 + (b % 17)^2) % 17 = d^2 % 17 := by omega
  have re : ((a % 17)^2 + (c % 17)^2) % 17 = e^2 % 17 := by omega
  have rf : ((b % 17)^2 + (c % 17)^2) % 17 = f^2 % 17 := by omega
  have rg : ((a % 17)^2 + (b % 17)^2 + (c % 17)^2) % 17 = g^2 % 17 := by omega
  have k := local_mod17 ⟨a % 17, Nat.mod_lt _ (by decide)⟩ ⟨b % 17, Nat.mod_lt _ (by decide)⟩ ⟨c % 17, Nat.mod_lt _ (by decide)⟩
    (by simp only; rw [rd]; exact sq_mod17 d)
    (by simp only; rw [re]; exact sq_mod17 e)
    (by simp only; rw [rf]; exact sq_mod17 f)
    (by simp only; rw [rg]; exact sq_mod17 g)
  simp only at k
  rcases k with hx | hy | hz | hd | he | hf | hg
  · exact Or.inl (Nat.dvd_of_mod_eq_zero hx)
  · exact Or.inr (Or.inl (Nat.dvd_of_mod_eq_zero hy))
  · exact Or.inr (Or.inr (Or.inl (Nat.dvd_of_mod_eq_zero hz)))
  · exact Or.inr (Or.inr (Or.inr (Or.inl (sq_zero_mod17 d (by rw [← rd]; exact hd)))))
  · exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inl (sq_zero_mod17 e (by rw [← re]; exact he))))))
  · exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inl (sq_zero_mod17 f (by rw [← rf]; exact hf)))))))
  · exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (sq_zero_mod17 g (by rw [← rg]; exact hg)))))))

#print axioms cuboid_dvd_17
