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

theorem sq_mod29 (n : Nat) : ((n^2) % 29 = 0 ∨ (n^2) % 29 = 1 ∨ (n^2) % 29 = 4 ∨ (n^2) % 29 = 5 ∨ (n^2) % 29 = 6 ∨ (n^2) % 29 = 7 ∨ (n^2) % 29 = 9 ∨ (n^2) % 29 = 13 ∨ (n^2) % 29 = 16 ∨ (n^2) % 29 = 20 ∨ (n^2) % 29 = 22 ∨ (n^2) % 29 = 23 ∨ (n^2) % 29 = 24 ∨ (n^2) % 29 = 25 ∨ (n^2) % 29 = 28) := by
  rw [Nat.pow_mod]
  have key : ∀ m, m < 29 → ((m^2) % 29 = 0 ∨ (m^2) % 29 = 1 ∨ (m^2) % 29 = 4 ∨ (m^2) % 29 = 5 ∨ (m^2) % 29 = 6 ∨ (m^2) % 29 = 7 ∨ (m^2) % 29 = 9 ∨ (m^2) % 29 = 13 ∨ (m^2) % 29 = 16 ∨ (m^2) % 29 = 20 ∨ (m^2) % 29 = 22 ∨ (m^2) % 29 = 23 ∨ (m^2) % 29 = 24 ∨ (m^2) % 29 = 25 ∨ (m^2) % 29 = 28) := by decide
  exact key _ (Nat.mod_lt _ (by decide))

theorem sq_zero_mod29 (n : Nat) (h : n^2 % 29 = 0) : 29 ∣ n := by
  rw [Nat.pow_mod] at h
  have key : ∀ m, m < 29 → m^2 % 29 = 0 → m = 0 := by decide
  exact Nat.dvd_of_mod_eq_zero (key _ (Nat.mod_lt _ (by decide)) h)

theorem local_mod29 : ∀ x y z : Fin 29,
    ((x.val^2 + y.val^2) % 29 = 0 ∨ (x.val^2 + y.val^2) % 29 = 1 ∨ (x.val^2 + y.val^2) % 29 = 4 ∨ (x.val^2 + y.val^2) % 29 = 5 ∨ (x.val^2 + y.val^2) % 29 = 6 ∨ (x.val^2 + y.val^2) % 29 = 7 ∨ (x.val^2 + y.val^2) % 29 = 9 ∨ (x.val^2 + y.val^2) % 29 = 13 ∨ (x.val^2 + y.val^2) % 29 = 16 ∨ (x.val^2 + y.val^2) % 29 = 20 ∨ (x.val^2 + y.val^2) % 29 = 22 ∨ (x.val^2 + y.val^2) % 29 = 23 ∨ (x.val^2 + y.val^2) % 29 = 24 ∨ (x.val^2 + y.val^2) % 29 = 25 ∨ (x.val^2 + y.val^2) % 29 = 28) →
    ((x.val^2 + z.val^2) % 29 = 0 ∨ (x.val^2 + z.val^2) % 29 = 1 ∨ (x.val^2 + z.val^2) % 29 = 4 ∨ (x.val^2 + z.val^2) % 29 = 5 ∨ (x.val^2 + z.val^2) % 29 = 6 ∨ (x.val^2 + z.val^2) % 29 = 7 ∨ (x.val^2 + z.val^2) % 29 = 9 ∨ (x.val^2 + z.val^2) % 29 = 13 ∨ (x.val^2 + z.val^2) % 29 = 16 ∨ (x.val^2 + z.val^2) % 29 = 20 ∨ (x.val^2 + z.val^2) % 29 = 22 ∨ (x.val^2 + z.val^2) % 29 = 23 ∨ (x.val^2 + z.val^2) % 29 = 24 ∨ (x.val^2 + z.val^2) % 29 = 25 ∨ (x.val^2 + z.val^2) % 29 = 28) →
    ((y.val^2 + z.val^2) % 29 = 0 ∨ (y.val^2 + z.val^2) % 29 = 1 ∨ (y.val^2 + z.val^2) % 29 = 4 ∨ (y.val^2 + z.val^2) % 29 = 5 ∨ (y.val^2 + z.val^2) % 29 = 6 ∨ (y.val^2 + z.val^2) % 29 = 7 ∨ (y.val^2 + z.val^2) % 29 = 9 ∨ (y.val^2 + z.val^2) % 29 = 13 ∨ (y.val^2 + z.val^2) % 29 = 16 ∨ (y.val^2 + z.val^2) % 29 = 20 ∨ (y.val^2 + z.val^2) % 29 = 22 ∨ (y.val^2 + z.val^2) % 29 = 23 ∨ (y.val^2 + z.val^2) % 29 = 24 ∨ (y.val^2 + z.val^2) % 29 = 25 ∨ (y.val^2 + z.val^2) % 29 = 28) →
    ((x.val^2 + y.val^2 + z.val^2) % 29 = 0 ∨ (x.val^2 + y.val^2 + z.val^2) % 29 = 1 ∨ (x.val^2 + y.val^2 + z.val^2) % 29 = 4 ∨ (x.val^2 + y.val^2 + z.val^2) % 29 = 5 ∨ (x.val^2 + y.val^2 + z.val^2) % 29 = 6 ∨ (x.val^2 + y.val^2 + z.val^2) % 29 = 7 ∨ (x.val^2 + y.val^2 + z.val^2) % 29 = 9 ∨ (x.val^2 + y.val^2 + z.val^2) % 29 = 13 ∨ (x.val^2 + y.val^2 + z.val^2) % 29 = 16 ∨ (x.val^2 + y.val^2 + z.val^2) % 29 = 20 ∨ (x.val^2 + y.val^2 + z.val^2) % 29 = 22 ∨ (x.val^2 + y.val^2 + z.val^2) % 29 = 23 ∨ (x.val^2 + y.val^2 + z.val^2) % 29 = 24 ∨ (x.val^2 + y.val^2 + z.val^2) % 29 = 25 ∨ (x.val^2 + y.val^2 + z.val^2) % 29 = 28) →
    x.val = 0 ∨ y.val = 0 ∨ z.val = 0 ∨ (x.val^2 + y.val^2) % 29 = 0 ∨ (x.val^2 + z.val^2) % 29 = 0 ∨ (y.val^2 + z.val^2) % 29 = 0 ∨ (x.val^2 + y.val^2 + z.val^2) % 29 = 0 := by
  decide +kernel

theorem cuboid_dvd_29 {a b c d e f g : Nat} (h : IsPerfectCuboid a b c d e f g) :
    29 ∣ a ∨ 29 ∣ b ∨ 29 ∣ c ∨ 29 ∣ d ∨ 29 ∣ e ∨ 29 ∣ f ∨ 29 ∣ g := by
  obtain ⟨-, -, -, h1, h2, h3, h4⟩ := h
  have ha : a^2 % 29 = (a % 29)^2 % 29 := Nat.pow_mod a 2 29
  have hb : b^2 % 29 = (b % 29)^2 % 29 := Nat.pow_mod b 2 29
  have hc : c^2 % 29 = (c % 29)^2 % 29 := Nat.pow_mod c 2 29
  have rd : ((a % 29)^2 + (b % 29)^2) % 29 = d^2 % 29 := by omega
  have re : ((a % 29)^2 + (c % 29)^2) % 29 = e^2 % 29 := by omega
  have rf : ((b % 29)^2 + (c % 29)^2) % 29 = f^2 % 29 := by omega
  have rg : ((a % 29)^2 + (b % 29)^2 + (c % 29)^2) % 29 = g^2 % 29 := by omega
  have k := local_mod29 ⟨a % 29, Nat.mod_lt _ (by decide)⟩ ⟨b % 29, Nat.mod_lt _ (by decide)⟩ ⟨c % 29, Nat.mod_lt _ (by decide)⟩
    (by simp only; rw [rd]; exact sq_mod29 d)
    (by simp only; rw [re]; exact sq_mod29 e)
    (by simp only; rw [rf]; exact sq_mod29 f)
    (by simp only; rw [rg]; exact sq_mod29 g)
  simp only at k
  rcases k with hx | hy | hz | hd | he | hf | hg
  · exact Or.inl (Nat.dvd_of_mod_eq_zero hx)
  · exact Or.inr (Or.inl (Nat.dvd_of_mod_eq_zero hy))
  · exact Or.inr (Or.inr (Or.inl (Nat.dvd_of_mod_eq_zero hz)))
  · exact Or.inr (Or.inr (Or.inr (Or.inl (sq_zero_mod29 d (by rw [← rd]; exact hd)))))
  · exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inl (sq_zero_mod29 e (by rw [← re]; exact he))))))
  · exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inl (sq_zero_mod29 f (by rw [← rf]; exact hf)))))))
  · exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (sq_zero_mod29 g (by rw [← rg]; exact hg)))))))

#print axioms cuboid_dvd_29
