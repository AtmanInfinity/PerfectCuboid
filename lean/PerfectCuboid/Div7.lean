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

theorem sq_mod7 (n : Nat) : ((n^2) % 7 = 0 ∨ (n^2) % 7 = 1 ∨ (n^2) % 7 = 2 ∨ (n^2) % 7 = 4) := by
  rw [Nat.pow_mod]
  have key : ∀ m, m < 7 → ((m^2) % 7 = 0 ∨ (m^2) % 7 = 1 ∨ (m^2) % 7 = 2 ∨ (m^2) % 7 = 4) := by decide
  exact key _ (Nat.mod_lt _ (by decide))

theorem sq_zero_mod7 (n : Nat) (h : n^2 % 7 = 0) : 7 ∣ n := by
  rw [Nat.pow_mod] at h
  have key : ∀ m, m < 7 → m^2 % 7 = 0 → m = 0 := by decide
  exact Nat.dvd_of_mod_eq_zero (key _ (Nat.mod_lt _ (by decide)) h)

theorem local_mod7 : ∀ x y z : Fin 7,
    ((x.val^2 + y.val^2) % 7 = 0 ∨ (x.val^2 + y.val^2) % 7 = 1 ∨ (x.val^2 + y.val^2) % 7 = 2 ∨ (x.val^2 + y.val^2) % 7 = 4) →
    ((x.val^2 + z.val^2) % 7 = 0 ∨ (x.val^2 + z.val^2) % 7 = 1 ∨ (x.val^2 + z.val^2) % 7 = 2 ∨ (x.val^2 + z.val^2) % 7 = 4) →
    ((y.val^2 + z.val^2) % 7 = 0 ∨ (y.val^2 + z.val^2) % 7 = 1 ∨ (y.val^2 + z.val^2) % 7 = 2 ∨ (y.val^2 + z.val^2) % 7 = 4) →
    ((x.val^2 + y.val^2 + z.val^2) % 7 = 0 ∨ (x.val^2 + y.val^2 + z.val^2) % 7 = 1 ∨ (x.val^2 + y.val^2 + z.val^2) % 7 = 2 ∨ (x.val^2 + y.val^2 + z.val^2) % 7 = 4) →
    x.val = 0 ∨ y.val = 0 ∨ z.val = 0 := by
  decide +kernel

theorem cuboid_dvd_7 {a b c d e f g : Nat} (h : IsPerfectCuboid a b c d e f g) :
    7 ∣ a ∨ 7 ∣ b ∨ 7 ∣ c := by
  obtain ⟨-, -, -, h1, h2, h3, h4⟩ := h
  have ha : a^2 % 7 = (a % 7)^2 % 7 := Nat.pow_mod a 2 7
  have hb : b^2 % 7 = (b % 7)^2 % 7 := Nat.pow_mod b 2 7
  have hc : c^2 % 7 = (c % 7)^2 % 7 := Nat.pow_mod c 2 7
  have rd : ((a % 7)^2 + (b % 7)^2) % 7 = d^2 % 7 := by omega
  have re : ((a % 7)^2 + (c % 7)^2) % 7 = e^2 % 7 := by omega
  have rf : ((b % 7)^2 + (c % 7)^2) % 7 = f^2 % 7 := by omega
  have rg : ((a % 7)^2 + (b % 7)^2 + (c % 7)^2) % 7 = g^2 % 7 := by omega
  have k := local_mod7 ⟨a % 7, Nat.mod_lt _ (by decide)⟩ ⟨b % 7, Nat.mod_lt _ (by decide)⟩ ⟨c % 7, Nat.mod_lt _ (by decide)⟩
    (by simp only; rw [rd]; exact sq_mod7 d)
    (by simp only; rw [re]; exact sq_mod7 e)
    (by simp only; rw [rf]; exact sq_mod7 f)
    (by simp only; rw [rg]; exact sq_mod7 g)
  simp only at k
  rcases k with hx | hy | hz
  · exact Or.inl (Nat.dvd_of_mod_eq_zero hx)
  · exact Or.inr (Or.inl (Nat.dvd_of_mod_eq_zero hy))
  · exact Or.inr (Or.inr (Nat.dvd_of_mod_eq_zero hz))

#print axioms cuboid_dvd_7
