/-
Does a Perfect Cuboid Exist? — Cycle 1 formal lemmas (core Lean 4, no Mathlib).
Every theorem is kernel-checked; `#print axioms` is logged at the end.
-/

module

@[expose] public section

def IsPerfectCuboid (a b c d e f g : Nat) : Prop :=
  0 < a ∧ 0 < b ∧ 0 < c ∧
  a^2 + b^2 = d^2 ∧ a^2 + c^2 = e^2 ∧ b^2 + c^2 = f^2 ∧
  a^2 + b^2 + c^2 = g^2

/-! ## F4: the smallest Euler brick (44, 117, 240) -/

theorem brick_faces :
    44^2 + 117^2 = 125^2 ∧ 44^2 + 240^2 = 244^2 ∧ 117^2 + 240^2 = 267^2 := by
  decide

theorem brick_space_sum : 44^2 + 117^2 + 240^2 = 73225 := by decide

theorem brick_44_117_240_not_perfect :
    ¬ ∃ g : Nat, g^2 = 44^2 + 117^2 + 240^2 := by
  intro ⟨g, hg⟩
  rw [brick_space_sum] at hg
  cases Nat.lt_or_ge g 271 with
  | inl h =>
    have h' : g ≤ 270 := Nat.le_of_lt_succ h
    have : g^2 ≤ 270^2 := Nat.pow_le_pow_left h' 2
    have : (270:Nat)^2 = 72900 := by decide
    omega
  | inr h =>
    have : 271^2 ≤ g^2 := Nat.pow_le_pow_left h 2
    have : (271:Nat)^2 = 73441 := by decide
    omega

/-! ## F3: divisibility by 5 — one edge of every perfect cuboid is divisible by 5 -/

/-- squares modulo 5 are 0, 1 or 4 -/
theorem sq_mod5 (n : Nat) : n^2 % 5 = 0 ∨ n^2 % 5 = 1 ∨ n^2 % 5 = 4 := by
  rw [Nat.pow_mod]
  have h : n % 5 < 5 := Nat.mod_lt _ (by decide)
  generalize n % 5 = m at h ⊢
  revert m
  decide

/-- the finite (local) statement, checked case by case by the kernel -/
theorem local_mod5 : ∀ x y z : Fin 5,
    ((x.val^2 + y.val^2) % 5 = 0 ∨ (x.val^2 + y.val^2) % 5 = 1 ∨ (x.val^2 + y.val^2) % 5 = 4) →
    ((x.val^2 + z.val^2) % 5 = 0 ∨ (x.val^2 + z.val^2) % 5 = 1 ∨ (x.val^2 + z.val^2) % 5 = 4) →
    ((y.val^2 + z.val^2) % 5 = 0 ∨ (y.val^2 + z.val^2) % 5 = 1 ∨ (y.val^2 + z.val^2) % 5 = 4) →
    x.val = 0 ∨ y.val = 0 ∨ z.val = 0 := by
  decide

theorem cuboid_five_dvd {a b c d e f g : Nat} (h : IsPerfectCuboid a b c d e f g) :
    5 ∣ a ∨ 5 ∣ b ∨ 5 ∣ c := by
  obtain ⟨-, -, -, h1, h2, h3, -⟩ := h
  have ha : a^2 % 5 = (a % 5)^2 % 5 := Nat.pow_mod a 2 5
  have hb : b^2 % 5 = (b % 5)^2 % 5 := Nat.pow_mod b 2 5
  have hc : c^2 % 5 = (c % 5)^2 % 5 := Nat.pow_mod c 2 5
  have sd := sq_mod5 d
  have se := sq_mod5 e
  have sf := sq_mod5 f
  have k := local_mod5 ⟨a % 5, Nat.mod_lt _ (by decide)⟩
    ⟨b % 5, Nat.mod_lt _ (by decide)⟩ ⟨c % 5, Nat.mod_lt _ (by decide)⟩
    (by simp only; omega) (by simp only; omega) (by simp only; omega)
  simp only at k
  omega

#print axioms brick_44_117_240_not_perfect
#print axioms cuboid_five_dvd
