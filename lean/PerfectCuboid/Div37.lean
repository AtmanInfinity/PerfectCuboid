/- Does a Perfect Cuboid Exist? — Cycle 1 divisibility lemma (core Lean 4, no Mathlib). -/
set_option maxRecDepth 100000
set_option synthInstance.maxHeartbeats 0
set_option synthInstance.maxSize 100000

def IsPerfectCuboid (a b c d e f g : Nat) : Prop :=
  0 < a ∧ 0 < b ∧ 0 < c ∧
  a^2 + b^2 = d^2 ∧ a^2 + c^2 = e^2 ∧ b^2 + c^2 = f^2 ∧
  a^2 + b^2 + c^2 = g^2

theorem sq_mod37 (n : Nat) : ((n^2) % 37 = 0 ∨ (n^2) % 37 = 1 ∨ (n^2) % 37 = 3 ∨ (n^2) % 37 = 4 ∨ (n^2) % 37 = 7 ∨ (n^2) % 37 = 9 ∨ (n^2) % 37 = 10 ∨ (n^2) % 37 = 11 ∨ (n^2) % 37 = 12 ∨ (n^2) % 37 = 16 ∨ (n^2) % 37 = 21 ∨ (n^2) % 37 = 25 ∨ (n^2) % 37 = 26 ∨ (n^2) % 37 = 27 ∨ (n^2) % 37 = 28 ∨ (n^2) % 37 = 30 ∨ (n^2) % 37 = 33 ∨ (n^2) % 37 = 34 ∨ (n^2) % 37 = 36) := by
  rw [Nat.pow_mod]
  have key : ∀ m, m < 37 → ((m^2) % 37 = 0 ∨ (m^2) % 37 = 1 ∨ (m^2) % 37 = 3 ∨ (m^2) % 37 = 4 ∨ (m^2) % 37 = 7 ∨ (m^2) % 37 = 9 ∨ (m^2) % 37 = 10 ∨ (m^2) % 37 = 11 ∨ (m^2) % 37 = 12 ∨ (m^2) % 37 = 16 ∨ (m^2) % 37 = 21 ∨ (m^2) % 37 = 25 ∨ (m^2) % 37 = 26 ∨ (m^2) % 37 = 27 ∨ (m^2) % 37 = 28 ∨ (m^2) % 37 = 30 ∨ (m^2) % 37 = 33 ∨ (m^2) % 37 = 34 ∨ (m^2) % 37 = 36) := by decide
  exact key _ (Nat.mod_lt _ (by decide))

theorem sq_zero_mod37 (n : Nat) (h : n^2 % 37 = 0) : 37 ∣ n := by
  rw [Nat.pow_mod] at h
  have key : ∀ m, m < 37 → m^2 % 37 = 0 → m = 0 := by decide
  exact Nat.dvd_of_mod_eq_zero (key _ (Nat.mod_lt _ (by decide)) h)

theorem local_mod37 : ∀ x y z : Fin 37,
    ((x.val^2 + y.val^2) % 37 = 0 ∨ (x.val^2 + y.val^2) % 37 = 1 ∨ (x.val^2 + y.val^2) % 37 = 3 ∨ (x.val^2 + y.val^2) % 37 = 4 ∨ (x.val^2 + y.val^2) % 37 = 7 ∨ (x.val^2 + y.val^2) % 37 = 9 ∨ (x.val^2 + y.val^2) % 37 = 10 ∨ (x.val^2 + y.val^2) % 37 = 11 ∨ (x.val^2 + y.val^2) % 37 = 12 ∨ (x.val^2 + y.val^2) % 37 = 16 ∨ (x.val^2 + y.val^2) % 37 = 21 ∨ (x.val^2 + y.val^2) % 37 = 25 ∨ (x.val^2 + y.val^2) % 37 = 26 ∨ (x.val^2 + y.val^2) % 37 = 27 ∨ (x.val^2 + y.val^2) % 37 = 28 ∨ (x.val^2 + y.val^2) % 37 = 30 ∨ (x.val^2 + y.val^2) % 37 = 33 ∨ (x.val^2 + y.val^2) % 37 = 34 ∨ (x.val^2 + y.val^2) % 37 = 36) →
    ((x.val^2 + z.val^2) % 37 = 0 ∨ (x.val^2 + z.val^2) % 37 = 1 ∨ (x.val^2 + z.val^2) % 37 = 3 ∨ (x.val^2 + z.val^2) % 37 = 4 ∨ (x.val^2 + z.val^2) % 37 = 7 ∨ (x.val^2 + z.val^2) % 37 = 9 ∨ (x.val^2 + z.val^2) % 37 = 10 ∨ (x.val^2 + z.val^2) % 37 = 11 ∨ (x.val^2 + z.val^2) % 37 = 12 ∨ (x.val^2 + z.val^2) % 37 = 16 ∨ (x.val^2 + z.val^2) % 37 = 21 ∨ (x.val^2 + z.val^2) % 37 = 25 ∨ (x.val^2 + z.val^2) % 37 = 26 ∨ (x.val^2 + z.val^2) % 37 = 27 ∨ (x.val^2 + z.val^2) % 37 = 28 ∨ (x.val^2 + z.val^2) % 37 = 30 ∨ (x.val^2 + z.val^2) % 37 = 33 ∨ (x.val^2 + z.val^2) % 37 = 34 ∨ (x.val^2 + z.val^2) % 37 = 36) →
    ((y.val^2 + z.val^2) % 37 = 0 ∨ (y.val^2 + z.val^2) % 37 = 1 ∨ (y.val^2 + z.val^2) % 37 = 3 ∨ (y.val^2 + z.val^2) % 37 = 4 ∨ (y.val^2 + z.val^2) % 37 = 7 ∨ (y.val^2 + z.val^2) % 37 = 9 ∨ (y.val^2 + z.val^2) % 37 = 10 ∨ (y.val^2 + z.val^2) % 37 = 11 ∨ (y.val^2 + z.val^2) % 37 = 12 ∨ (y.val^2 + z.val^2) % 37 = 16 ∨ (y.val^2 + z.val^2) % 37 = 21 ∨ (y.val^2 + z.val^2) % 37 = 25 ∨ (y.val^2 + z.val^2) % 37 = 26 ∨ (y.val^2 + z.val^2) % 37 = 27 ∨ (y.val^2 + z.val^2) % 37 = 28 ∨ (y.val^2 + z.val^2) % 37 = 30 ∨ (y.val^2 + z.val^2) % 37 = 33 ∨ (y.val^2 + z.val^2) % 37 = 34 ∨ (y.val^2 + z.val^2) % 37 = 36) →
    ((x.val^2 + y.val^2 + z.val^2) % 37 = 0 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 1 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 3 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 4 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 7 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 9 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 10 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 11 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 12 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 16 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 21 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 25 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 26 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 27 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 28 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 30 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 33 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 34 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 36) →
    x.val = 0 ∨ y.val = 0 ∨ z.val = 0 ∨ (x.val^2 + y.val^2) % 37 = 0 ∨ (x.val^2 + z.val^2) % 37 = 0 ∨ (y.val^2 + z.val^2) % 37 = 0 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 0 := by
  decide +kernel

theorem cuboid_dvd_37 {a b c d e f g : Nat} (h : IsPerfectCuboid a b c d e f g) :
    37 ∣ a ∨ 37 ∣ b ∨ 37 ∣ c ∨ 37 ∣ d ∨ 37 ∣ e ∨ 37 ∣ f ∨ 37 ∣ g := by
  obtain ⟨-, -, -, h1, h2, h3, h4⟩ := h
  have ha : a^2 % 37 = (a % 37)^2 % 37 := Nat.pow_mod a 2 37
  have hb : b^2 % 37 = (b % 37)^2 % 37 := Nat.pow_mod b 2 37
  have hc : c^2 % 37 = (c % 37)^2 % 37 := Nat.pow_mod c 2 37
  have rd : ((a % 37)^2 + (b % 37)^2) % 37 = d^2 % 37 := by omega
  have re : ((a % 37)^2 + (c % 37)^2) % 37 = e^2 % 37 := by omega
  have rf : ((b % 37)^2 + (c % 37)^2) % 37 = f^2 % 37 := by omega
  have rg : ((a % 37)^2 + (b % 37)^2 + (c % 37)^2) % 37 = g^2 % 37 := by omega
  have k := local_mod37 ⟨a % 37, Nat.mod_lt _ (by decide)⟩ ⟨b % 37, Nat.mod_lt _ (by decide)⟩ ⟨c % 37, Nat.mod_lt _ (by decide)⟩
    (by simp only; rw [rd]; exact sq_mod37 d)
    (by simp only; rw [re]; exact sq_mod37 e)
    (by simp only; rw [rf]; exact sq_mod37 f)
    (by simp only; rw [rg]; exact sq_mod37 g)
  simp only at k
  rcases k with hx | hy | hz | hd | he | hf | hg
  · exact Or.inl (Nat.dvd_of_mod_eq_zero hx)
  · exact Or.inr (Or.inl (Nat.dvd_of_mod_eq_zero hy))
  · exact Or.inr (Or.inr (Or.inl (Nat.dvd_of_mod_eq_zero hz)))
  · exact Or.inr (Or.inr (Or.inr (Or.inl (sq_zero_mod37 d (by rw [← rd]; exact hd)))))
  · exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inl (sq_zero_mod37 e (by rw [← re]; exact he))))))
  · exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inl (sq_zero_mod37 f (by rw [← rf]; exact hf)))))))
  · exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (sq_zero_mod37 g (by rw [← rg]; exact hg)))))))

#print axioms cuboid_dvd_37
