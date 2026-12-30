/- Does a Perfect Cuboid Exist? — Euler-brick lemmas (core Lean 4, no Mathlib).
These use only the three face equations; the space diagonal is not used. -/
module

@[expose] public section

set_option maxRecDepth 100000
set_option synthInstance.maxHeartbeats 0
set_option synthInstance.maxSize 100000

def IsEulerBrick (a b c d e f : Nat) : Prop :=
  0 < a ∧ 0 < b ∧ 0 < c ∧ a^2 + b^2 = d^2 ∧ a^2 + c^2 = e^2 ∧ b^2 + c^2 = f^2

theorem sq_mod3 (n : Nat) : ((n^2) % 3 = 0 ∨ (n^2) % 3 = 1) := by
  rw [Nat.pow_mod]
  have key : ∀ m, m < 3 → ((m^2) % 3 = 0 ∨ (m^2) % 3 = 1) := by decide
  exact key _ (Nat.mod_lt _ (by decide))

theorem brick_local_mod3 : ∀ x y z : Fin 3,
    ((x.val^2 + y.val^2) % 3 = 0 ∨ (x.val^2 + y.val^2) % 3 = 1) →
    ((x.val^2 + z.val^2) % 3 = 0 ∨ (x.val^2 + z.val^2) % 3 = 1) →
    ((y.val^2 + z.val^2) % 3 = 0 ∨ (y.val^2 + z.val^2) % 3 = 1) →
    (x.val = 0 ∧ y.val = 0) ∨ (x.val = 0 ∧ z.val = 0) ∨ (y.val = 0 ∧ z.val = 0) := by
  decide +kernel

theorem brick_dvd_3 {a b c d e f : Nat} (h : IsEulerBrick a b c d e f) :
    (3 ∣ a ∧ 3 ∣ b) ∨ (3 ∣ a ∧ 3 ∣ c) ∨ (3 ∣ b ∧ 3 ∣ c) := by
  obtain ⟨-, -, -, h1, h2, h3⟩ := h
  have ha : a^2 % 3 = (a % 3)^2 % 3 := Nat.pow_mod a 2 3
  have hb : b^2 % 3 = (b % 3)^2 % 3 := Nat.pow_mod b 2 3
  have hc : c^2 % 3 = (c % 3)^2 % 3 := Nat.pow_mod c 2 3
  have rd : ((a % 3)^2 + (b % 3)^2) % 3 = d^2 % 3 := by omega
  have re : ((a % 3)^2 + (c % 3)^2) % 3 = e^2 % 3 := by omega
  have rf : ((b % 3)^2 + (c % 3)^2) % 3 = f^2 % 3 := by omega
  have k := brick_local_mod3 ⟨a % 3, Nat.mod_lt _ (by decide)⟩ ⟨b % 3, Nat.mod_lt _ (by decide)⟩ ⟨c % 3, Nat.mod_lt _ (by decide)⟩
    (by simp only; rw [rd]; exact sq_mod3 d)
    (by simp only; rw [re]; exact sq_mod3 e)
    (by simp only; rw [rf]; exact sq_mod3 f)
  simp only at k
  rcases k with ⟨hx, hy⟩ | ⟨hx, hz⟩ | ⟨hy, hz⟩
  · exact Or.inl ⟨Nat.dvd_of_mod_eq_zero hx, Nat.dvd_of_mod_eq_zero hy⟩
  · exact Or.inr (Or.inl ⟨Nat.dvd_of_mod_eq_zero hx, Nat.dvd_of_mod_eq_zero hz⟩)
  · exact Or.inr (Or.inr ⟨Nat.dvd_of_mod_eq_zero hy, Nat.dvd_of_mod_eq_zero hz⟩)

theorem sq_mod5 (n : Nat) : ((n^2) % 5 = 0 ∨ (n^2) % 5 = 1 ∨ (n^2) % 5 = 4) := by
  rw [Nat.pow_mod]
  have key : ∀ m, m < 5 → ((m^2) % 5 = 0 ∨ (m^2) % 5 = 1 ∨ (m^2) % 5 = 4) := by decide
  exact key _ (Nat.mod_lt _ (by decide))

theorem brick_local_mod5 : ∀ x y z : Fin 5,
    ((x.val^2 + y.val^2) % 5 = 0 ∨ (x.val^2 + y.val^2) % 5 = 1 ∨ (x.val^2 + y.val^2) % 5 = 4) →
    ((x.val^2 + z.val^2) % 5 = 0 ∨ (x.val^2 + z.val^2) % 5 = 1 ∨ (x.val^2 + z.val^2) % 5 = 4) →
    ((y.val^2 + z.val^2) % 5 = 0 ∨ (y.val^2 + z.val^2) % 5 = 1 ∨ (y.val^2 + z.val^2) % 5 = 4) →
    x.val = 0 ∨ y.val = 0 ∨ z.val = 0 := by
  decide +kernel

theorem brick_dvd_5 {a b c d e f : Nat} (h : IsEulerBrick a b c d e f) :
    5 ∣ a ∨ 5 ∣ b ∨ 5 ∣ c := by
  obtain ⟨-, -, -, h1, h2, h3⟩ := h
  have ha : a^2 % 5 = (a % 5)^2 % 5 := Nat.pow_mod a 2 5
  have hb : b^2 % 5 = (b % 5)^2 % 5 := Nat.pow_mod b 2 5
  have hc : c^2 % 5 = (c % 5)^2 % 5 := Nat.pow_mod c 2 5
  have rd : ((a % 5)^2 + (b % 5)^2) % 5 = d^2 % 5 := by omega
  have re : ((a % 5)^2 + (c % 5)^2) % 5 = e^2 % 5 := by omega
  have rf : ((b % 5)^2 + (c % 5)^2) % 5 = f^2 % 5 := by omega
  have k := brick_local_mod5 ⟨a % 5, Nat.mod_lt _ (by decide)⟩ ⟨b % 5, Nat.mod_lt _ (by decide)⟩ ⟨c % 5, Nat.mod_lt _ (by decide)⟩
    (by simp only; rw [rd]; exact sq_mod5 d)
    (by simp only; rw [re]; exact sq_mod5 e)
    (by simp only; rw [rf]; exact sq_mod5 f)
  simp only at k
  rcases k with hx | hy | hz
  · exact Or.inl (Nat.dvd_of_mod_eq_zero hx)
  · exact Or.inr (Or.inl (Nat.dvd_of_mod_eq_zero hy))
  · exact Or.inr (Or.inr (Nat.dvd_of_mod_eq_zero hz))

theorem sq_mod11 (n : Nat) : ((n^2) % 11 = 0 ∨ (n^2) % 11 = 1 ∨ (n^2) % 11 = 3 ∨ (n^2) % 11 = 4 ∨ (n^2) % 11 = 5 ∨ (n^2) % 11 = 9) := by
  rw [Nat.pow_mod]
  have key : ∀ m, m < 11 → ((m^2) % 11 = 0 ∨ (m^2) % 11 = 1 ∨ (m^2) % 11 = 3 ∨ (m^2) % 11 = 4 ∨ (m^2) % 11 = 5 ∨ (m^2) % 11 = 9) := by decide
  exact key _ (Nat.mod_lt _ (by decide))

theorem brick_local_mod11 : ∀ x y z : Fin 11,
    ((x.val^2 + y.val^2) % 11 = 0 ∨ (x.val^2 + y.val^2) % 11 = 1 ∨ (x.val^2 + y.val^2) % 11 = 3 ∨ (x.val^2 + y.val^2) % 11 = 4 ∨ (x.val^2 + y.val^2) % 11 = 5 ∨ (x.val^2 + y.val^2) % 11 = 9) →
    ((x.val^2 + z.val^2) % 11 = 0 ∨ (x.val^2 + z.val^2) % 11 = 1 ∨ (x.val^2 + z.val^2) % 11 = 3 ∨ (x.val^2 + z.val^2) % 11 = 4 ∨ (x.val^2 + z.val^2) % 11 = 5 ∨ (x.val^2 + z.val^2) % 11 = 9) →
    ((y.val^2 + z.val^2) % 11 = 0 ∨ (y.val^2 + z.val^2) % 11 = 1 ∨ (y.val^2 + z.val^2) % 11 = 3 ∨ (y.val^2 + z.val^2) % 11 = 4 ∨ (y.val^2 + z.val^2) % 11 = 5 ∨ (y.val^2 + z.val^2) % 11 = 9) →
    x.val = 0 ∨ y.val = 0 ∨ z.val = 0 := by
  decide +kernel

theorem brick_dvd_11 {a b c d e f : Nat} (h : IsEulerBrick a b c d e f) :
    11 ∣ a ∨ 11 ∣ b ∨ 11 ∣ c := by
  obtain ⟨-, -, -, h1, h2, h3⟩ := h
  have ha : a^2 % 11 = (a % 11)^2 % 11 := Nat.pow_mod a 2 11
  have hb : b^2 % 11 = (b % 11)^2 % 11 := Nat.pow_mod b 2 11
  have hc : c^2 % 11 = (c % 11)^2 % 11 := Nat.pow_mod c 2 11
  have rd : ((a % 11)^2 + (b % 11)^2) % 11 = d^2 % 11 := by omega
  have re : ((a % 11)^2 + (c % 11)^2) % 11 = e^2 % 11 := by omega
  have rf : ((b % 11)^2 + (c % 11)^2) % 11 = f^2 % 11 := by omega
  have k := brick_local_mod11 ⟨a % 11, Nat.mod_lt _ (by decide)⟩ ⟨b % 11, Nat.mod_lt _ (by decide)⟩ ⟨c % 11, Nat.mod_lt _ (by decide)⟩
    (by simp only; rw [rd]; exact sq_mod11 d)
    (by simp only; rw [re]; exact sq_mod11 e)
    (by simp only; rw [rf]; exact sq_mod11 f)
  simp only at k
  rcases k with hx | hy | hz
  · exact Or.inl (Nat.dvd_of_mod_eq_zero hx)
  · exact Or.inr (Or.inl (Nat.dvd_of_mod_eq_zero hy))
  · exact Or.inr (Or.inr (Nat.dvd_of_mod_eq_zero hz))


theorem sq_zero_mod3 (n : Nat) (h : n^2 % 3 = 0) : 3 ∣ n := by
  rw [Nat.pow_mod] at h
  have key : ∀ m, m < 3 → m^2 % 3 = 0 → m = 0 := by decide
  exact Nat.dvd_of_mod_eq_zero (key _ (Nat.mod_lt _ (by decide)) h)

theorem pyth_three {x y z : Nat} (h : x^2 + y^2 = z^2) : 3 ∣ x ∨ 3 ∣ y := by
  have hx : x^2 % 3 = (x % 3)^2 % 3 := Nat.pow_mod x 2 3
  have hy : y^2 % 3 = (y % 3)^2 % 3 := Nat.pow_mod y 2 3
  have hz := sq_mod3 z
  have key : ∀ u v : Fin 3, ((u.val^2 + v.val^2) % 3 = 0 ∨ (u.val^2 + v.val^2) % 3 = 1) →
      u.val = 0 ∨ v.val = 0 := by decide
  have k := key ⟨x % 3, Nat.mod_lt _ (by decide)⟩ ⟨y % 3, Nat.mod_lt _ (by decide)⟩
    (by simp only; omega)
  simp only at k
  rcases k with k | k
  · exact Or.inl (Nat.dvd_of_mod_eq_zero k)
  · exact Or.inr (Nat.dvd_of_mod_eq_zero k)

theorem three_three {b c f : Nat} (hb : 3 ∣ b) (hc : 3 ∣ c) (h : b^2 + c^2 = f^2) :
    9 ∣ b ∨ 9 ∣ c := by
  obtain ⟨p, rfl⟩ := hb
  obtain ⟨q, rfl⟩ := hc
  simp only [Nat.mul_pow, Nat.reducePow] at h
  have hf : 3 ∣ f := sq_zero_mod3 f (by omega)
  obtain ⟨r, rfl⟩ := hf
  simp only [Nat.mul_pow, Nat.reducePow] at h
  have h' : p^2 + q^2 = r^2 := by omega
  rcases pyth_three h' with ⟨s, rfl⟩ | ⟨s, rfl⟩
  · exact Or.inl ⟨s, by omega⟩
  · exact Or.inr ⟨s, by omega⟩

/-- Every Euler brick has an edge divisible by 9 (space diagonal not used). -/
theorem brick_nine {a b c d e f : Nat} (h : IsEulerBrick a b c d e f) :
    9 ∣ a ∨ 9 ∣ b ∨ 9 ∣ c := by
  have h3 := brick_dvd_3 h
  obtain ⟨-, -, -, h1, h2, h3'⟩ := h
  rcases h3 with ⟨ha, hb⟩ | ⟨ha, hc⟩ | ⟨hb, hc⟩
  · rcases three_three ha hb h1 with k | k
    · exact Or.inl k
    · exact Or.inr (Or.inl k)
  · rcases three_three ha hc h2 with k | k
    · exact Or.inl k
    · exact Or.inr (Or.inr k)
  · rcases three_three hb hc h3' with k | k
    · exact Or.inr (Or.inl k)
    · exact Or.inr (Or.inr k)

#print axioms brick_dvd_3
#print axioms brick_dvd_5
#print axioms brick_dvd_11
#print axioms brick_nine
