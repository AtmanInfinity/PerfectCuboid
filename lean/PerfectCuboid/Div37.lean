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

theorem sq_mod37 (n : Nat) : ((n^2) % 37 = 0 ∨ (n^2) % 37 = 1 ∨ (n^2) % 37 = 3 ∨ (n^2) % 37 = 4 ∨ (n^2) % 37 = 7 ∨ (n^2) % 37 = 9 ∨ (n^2) % 37 = 10 ∨ (n^2) % 37 = 11 ∨ (n^2) % 37 = 12 ∨ (n^2) % 37 = 16 ∨ (n^2) % 37 = 21 ∨ (n^2) % 37 = 25 ∨ (n^2) % 37 = 26 ∨ (n^2) % 37 = 27 ∨ (n^2) % 37 = 28 ∨ (n^2) % 37 = 30 ∨ (n^2) % 37 = 33 ∨ (n^2) % 37 = 34 ∨ (n^2) % 37 = 36) := by
  rw [Nat.pow_mod]
  have key : ∀ m, m < 37 → ((m^2) % 37 = 0 ∨ (m^2) % 37 = 1 ∨ (m^2) % 37 = 3 ∨ (m^2) % 37 = 4 ∨ (m^2) % 37 = 7 ∨ (m^2) % 37 = 9 ∨ (m^2) % 37 = 10 ∨ (m^2) % 37 = 11 ∨ (m^2) % 37 = 12 ∨ (m^2) % 37 = 16 ∨ (m^2) % 37 = 21 ∨ (m^2) % 37 = 25 ∨ (m^2) % 37 = 26 ∨ (m^2) % 37 = 27 ∨ (m^2) % 37 = 28 ∨ (m^2) % 37 = 30 ∨ (m^2) % 37 = 33 ∨ (m^2) % 37 = 34 ∨ (m^2) % 37 = 36) := by decide
  exact key _ (Nat.mod_lt _ (by decide))

theorem sq_zero_mod37 (n : Nat) (h : n^2 % 37 = 0) : 37 ∣ n := by
  rw [Nat.pow_mod] at h
  have key : ∀ m, m < 37 → m^2 % 37 = 0 → m = 0 := by decide
  exact Nat.dvd_of_mod_eq_zero (key _ (Nat.mod_lt _ (by decide)) h)

private def Mod37Claim (x y z : Fin 37) : Prop :=
    ((x.val^2 + y.val^2) % 37 = 0 ∨ (x.val^2 + y.val^2) % 37 = 1 ∨ (x.val^2 + y.val^2) % 37 = 3 ∨ (x.val^2 + y.val^2) % 37 = 4 ∨ (x.val^2 + y.val^2) % 37 = 7 ∨ (x.val^2 + y.val^2) % 37 = 9 ∨ (x.val^2 + y.val^2) % 37 = 10 ∨ (x.val^2 + y.val^2) % 37 = 11 ∨ (x.val^2 + y.val^2) % 37 = 12 ∨ (x.val^2 + y.val^2) % 37 = 16 ∨ (x.val^2 + y.val^2) % 37 = 21 ∨ (x.val^2 + y.val^2) % 37 = 25 ∨ (x.val^2 + y.val^2) % 37 = 26 ∨ (x.val^2 + y.val^2) % 37 = 27 ∨ (x.val^2 + y.val^2) % 37 = 28 ∨ (x.val^2 + y.val^2) % 37 = 30 ∨ (x.val^2 + y.val^2) % 37 = 33 ∨ (x.val^2 + y.val^2) % 37 = 34 ∨ (x.val^2 + y.val^2) % 37 = 36) →
    ((x.val^2 + z.val^2) % 37 = 0 ∨ (x.val^2 + z.val^2) % 37 = 1 ∨ (x.val^2 + z.val^2) % 37 = 3 ∨ (x.val^2 + z.val^2) % 37 = 4 ∨ (x.val^2 + z.val^2) % 37 = 7 ∨ (x.val^2 + z.val^2) % 37 = 9 ∨ (x.val^2 + z.val^2) % 37 = 10 ∨ (x.val^2 + z.val^2) % 37 = 11 ∨ (x.val^2 + z.val^2) % 37 = 12 ∨ (x.val^2 + z.val^2) % 37 = 16 ∨ (x.val^2 + z.val^2) % 37 = 21 ∨ (x.val^2 + z.val^2) % 37 = 25 ∨ (x.val^2 + z.val^2) % 37 = 26 ∨ (x.val^2 + z.val^2) % 37 = 27 ∨ (x.val^2 + z.val^2) % 37 = 28 ∨ (x.val^2 + z.val^2) % 37 = 30 ∨ (x.val^2 + z.val^2) % 37 = 33 ∨ (x.val^2 + z.val^2) % 37 = 34 ∨ (x.val^2 + z.val^2) % 37 = 36) →
    ((y.val^2 + z.val^2) % 37 = 0 ∨ (y.val^2 + z.val^2) % 37 = 1 ∨ (y.val^2 + z.val^2) % 37 = 3 ∨ (y.val^2 + z.val^2) % 37 = 4 ∨ (y.val^2 + z.val^2) % 37 = 7 ∨ (y.val^2 + z.val^2) % 37 = 9 ∨ (y.val^2 + z.val^2) % 37 = 10 ∨ (y.val^2 + z.val^2) % 37 = 11 ∨ (y.val^2 + z.val^2) % 37 = 12 ∨ (y.val^2 + z.val^2) % 37 = 16 ∨ (y.val^2 + z.val^2) % 37 = 21 ∨ (y.val^2 + z.val^2) % 37 = 25 ∨ (y.val^2 + z.val^2) % 37 = 26 ∨ (y.val^2 + z.val^2) % 37 = 27 ∨ (y.val^2 + z.val^2) % 37 = 28 ∨ (y.val^2 + z.val^2) % 37 = 30 ∨ (y.val^2 + z.val^2) % 37 = 33 ∨ (y.val^2 + z.val^2) % 37 = 34 ∨ (y.val^2 + z.val^2) % 37 = 36) →
    ((x.val^2 + y.val^2 + z.val^2) % 37 = 0 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 1 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 3 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 4 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 7 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 9 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 10 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 11 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 12 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 16 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 21 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 25 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 26 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 27 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 28 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 30 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 33 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 34 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 36) →
    x.val = 0 ∨ y.val = 0 ∨ z.val = 0 ∨ (x.val^2 + y.val^2) % 37 = 0 ∨ (x.val^2 + z.val^2) % 37 = 0 ∨ (y.val^2 + z.val^2) % 37 = 0 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 0

private theorem mod37_case_0 : ∀ y z : Fin 37, Mod37Claim ⟨0, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_1 : ∀ y z : Fin 37, Mod37Claim ⟨1, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_2 : ∀ y z : Fin 37, Mod37Claim ⟨2, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_3 : ∀ y z : Fin 37, Mod37Claim ⟨3, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_4 : ∀ y z : Fin 37, Mod37Claim ⟨4, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_5 : ∀ y z : Fin 37, Mod37Claim ⟨5, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_6 : ∀ y z : Fin 37, Mod37Claim ⟨6, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_7 : ∀ y z : Fin 37, Mod37Claim ⟨7, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_8 : ∀ y z : Fin 37, Mod37Claim ⟨8, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_9 : ∀ y z : Fin 37, Mod37Claim ⟨9, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_10 : ∀ y z : Fin 37, Mod37Claim ⟨10, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_11 : ∀ y z : Fin 37, Mod37Claim ⟨11, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_12 : ∀ y z : Fin 37, Mod37Claim ⟨12, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_13 : ∀ y z : Fin 37, Mod37Claim ⟨13, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_14 : ∀ y z : Fin 37, Mod37Claim ⟨14, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_15 : ∀ y z : Fin 37, Mod37Claim ⟨15, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_16 : ∀ y z : Fin 37, Mod37Claim ⟨16, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_17 : ∀ y z : Fin 37, Mod37Claim ⟨17, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_18 : ∀ y z : Fin 37, Mod37Claim ⟨18, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_19 : ∀ y z : Fin 37, Mod37Claim ⟨19, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_20 : ∀ y z : Fin 37, Mod37Claim ⟨20, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_21 : ∀ y z : Fin 37, Mod37Claim ⟨21, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_22 : ∀ y z : Fin 37, Mod37Claim ⟨22, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_23 : ∀ y z : Fin 37, Mod37Claim ⟨23, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_24 : ∀ y z : Fin 37, Mod37Claim ⟨24, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_25 : ∀ y z : Fin 37, Mod37Claim ⟨25, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_26 : ∀ y z : Fin 37, Mod37Claim ⟨26, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_27 : ∀ y z : Fin 37, Mod37Claim ⟨27, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_28 : ∀ y z : Fin 37, Mod37Claim ⟨28, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_29 : ∀ y z : Fin 37, Mod37Claim ⟨29, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_30 : ∀ y z : Fin 37, Mod37Claim ⟨30, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_31 : ∀ y z : Fin 37, Mod37Claim ⟨31, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_32 : ∀ y z : Fin 37, Mod37Claim ⟨32, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_33 : ∀ y z : Fin 37, Mod37Claim ⟨33, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_34 : ∀ y z : Fin 37, Mod37Claim ⟨34, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_35 : ∀ y z : Fin 37, Mod37Claim ⟨35, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

private theorem mod37_case_36 : ∀ y z : Fin 37, Mod37Claim ⟨36, by decide⟩ y z := by
  unfold Mod37Claim
  decide +kernel

theorem local_mod37 : ∀ x y z : Fin 37,
    ((x.val^2 + y.val^2) % 37 = 0 ∨ (x.val^2 + y.val^2) % 37 = 1 ∨ (x.val^2 + y.val^2) % 37 = 3 ∨ (x.val^2 + y.val^2) % 37 = 4 ∨ (x.val^2 + y.val^2) % 37 = 7 ∨ (x.val^2 + y.val^2) % 37 = 9 ∨ (x.val^2 + y.val^2) % 37 = 10 ∨ (x.val^2 + y.val^2) % 37 = 11 ∨ (x.val^2 + y.val^2) % 37 = 12 ∨ (x.val^2 + y.val^2) % 37 = 16 ∨ (x.val^2 + y.val^2) % 37 = 21 ∨ (x.val^2 + y.val^2) % 37 = 25 ∨ (x.val^2 + y.val^2) % 37 = 26 ∨ (x.val^2 + y.val^2) % 37 = 27 ∨ (x.val^2 + y.val^2) % 37 = 28 ∨ (x.val^2 + y.val^2) % 37 = 30 ∨ (x.val^2 + y.val^2) % 37 = 33 ∨ (x.val^2 + y.val^2) % 37 = 34 ∨ (x.val^2 + y.val^2) % 37 = 36) →
    ((x.val^2 + z.val^2) % 37 = 0 ∨ (x.val^2 + z.val^2) % 37 = 1 ∨ (x.val^2 + z.val^2) % 37 = 3 ∨ (x.val^2 + z.val^2) % 37 = 4 ∨ (x.val^2 + z.val^2) % 37 = 7 ∨ (x.val^2 + z.val^2) % 37 = 9 ∨ (x.val^2 + z.val^2) % 37 = 10 ∨ (x.val^2 + z.val^2) % 37 = 11 ∨ (x.val^2 + z.val^2) % 37 = 12 ∨ (x.val^2 + z.val^2) % 37 = 16 ∨ (x.val^2 + z.val^2) % 37 = 21 ∨ (x.val^2 + z.val^2) % 37 = 25 ∨ (x.val^2 + z.val^2) % 37 = 26 ∨ (x.val^2 + z.val^2) % 37 = 27 ∨ (x.val^2 + z.val^2) % 37 = 28 ∨ (x.val^2 + z.val^2) % 37 = 30 ∨ (x.val^2 + z.val^2) % 37 = 33 ∨ (x.val^2 + z.val^2) % 37 = 34 ∨ (x.val^2 + z.val^2) % 37 = 36) →
    ((y.val^2 + z.val^2) % 37 = 0 ∨ (y.val^2 + z.val^2) % 37 = 1 ∨ (y.val^2 + z.val^2) % 37 = 3 ∨ (y.val^2 + z.val^2) % 37 = 4 ∨ (y.val^2 + z.val^2) % 37 = 7 ∨ (y.val^2 + z.val^2) % 37 = 9 ∨ (y.val^2 + z.val^2) % 37 = 10 ∨ (y.val^2 + z.val^2) % 37 = 11 ∨ (y.val^2 + z.val^2) % 37 = 12 ∨ (y.val^2 + z.val^2) % 37 = 16 ∨ (y.val^2 + z.val^2) % 37 = 21 ∨ (y.val^2 + z.val^2) % 37 = 25 ∨ (y.val^2 + z.val^2) % 37 = 26 ∨ (y.val^2 + z.val^2) % 37 = 27 ∨ (y.val^2 + z.val^2) % 37 = 28 ∨ (y.val^2 + z.val^2) % 37 = 30 ∨ (y.val^2 + z.val^2) % 37 = 33 ∨ (y.val^2 + z.val^2) % 37 = 34 ∨ (y.val^2 + z.val^2) % 37 = 36) →
    ((x.val^2 + y.val^2 + z.val^2) % 37 = 0 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 1 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 3 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 4 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 7 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 9 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 10 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 11 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 12 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 16 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 21 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 25 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 26 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 27 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 28 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 30 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 33 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 34 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 36) →
    x.val = 0 ∨ y.val = 0 ∨ z.val = 0 ∨ (x.val^2 + y.val^2) % 37 = 0 ∨ (x.val^2 + z.val^2) % 37 = 0 ∨ (y.val^2 + z.val^2) % 37 = 0 ∨ (x.val^2 + y.val^2 + z.val^2) % 37 = 0 := by
  intro x
  change ∀ y z : Fin 37, Mod37Claim x y z
  rcases x with ⟨n, hn⟩
  have h : n = 0 ∨ n = 1 ∨ n = 2 ∨ n = 3 ∨ n = 4 ∨ n = 5 ∨ n = 6 ∨ n = 7 ∨ n = 8 ∨ n = 9 ∨ n = 10 ∨ n = 11 ∨ n = 12 ∨ n = 13 ∨ n = 14 ∨ n = 15 ∨ n = 16 ∨ n = 17 ∨ n = 18 ∨ n = 19 ∨ n = 20 ∨ n = 21 ∨ n = 22 ∨ n = 23 ∨ n = 24 ∨ n = 25 ∨ n = 26 ∨ n = 27 ∨ n = 28 ∨ n = 29 ∨ n = 30 ∨ n = 31 ∨ n = 32 ∨ n = 33 ∨ n = 34 ∨ n = 35 ∨ n = 36 := by omega
  rcases h with h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h
  · subst n
    exact mod37_case_0
  · subst n
    exact mod37_case_1
  · subst n
    exact mod37_case_2
  · subst n
    exact mod37_case_3
  · subst n
    exact mod37_case_4
  · subst n
    exact mod37_case_5
  · subst n
    exact mod37_case_6
  · subst n
    exact mod37_case_7
  · subst n
    exact mod37_case_8
  · subst n
    exact mod37_case_9
  · subst n
    exact mod37_case_10
  · subst n
    exact mod37_case_11
  · subst n
    exact mod37_case_12
  · subst n
    exact mod37_case_13
  · subst n
    exact mod37_case_14
  · subst n
    exact mod37_case_15
  · subst n
    exact mod37_case_16
  · subst n
    exact mod37_case_17
  · subst n
    exact mod37_case_18
  · subst n
    exact mod37_case_19
  · subst n
    exact mod37_case_20
  · subst n
    exact mod37_case_21
  · subst n
    exact mod37_case_22
  · subst n
    exact mod37_case_23
  · subst n
    exact mod37_case_24
  · subst n
    exact mod37_case_25
  · subst n
    exact mod37_case_26
  · subst n
    exact mod37_case_27
  · subst n
    exact mod37_case_28
  · subst n
    exact mod37_case_29
  · subst n
    exact mod37_case_30
  · subst n
    exact mod37_case_31
  · subst n
    exact mod37_case_32
  · subst n
    exact mod37_case_33
  · subst n
    exact mod37_case_34
  · subst n
    exact mod37_case_35
  · subst n
    exact mod37_case_36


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
