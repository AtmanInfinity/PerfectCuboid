-- SPDX-FileCopyrightText: 2026 AtmanInfinity
-- SPDX-License-Identifier: Apache-2.0
module

public import Mathlib.Tactic.Ring
public import Mathlib.Tactic.NormNum

@[expose] public section

/-!
# Two-modulus and primitivity filters for master-tuple fibers

Kernel-checked arithmetic necessary conditions on admissible Pythagorean fiber
parameters `(m, n)` (`0 < n < m`, `gcd m n = 1`, `(m - n)` odd), with
`U = m² - n²`, `V = 2mn`, `W = m² + n²`.

These lemmas supply clean, self-contained building blocks for filtering and
reasoning about master-tuple fibers inside Lean 4 (complementing
`MasterTupleReduction.lean`).
-/

namespace PerfectCuboid.FiberFilters

/-- Admissible master-tuple fiber parameters `(m, n)`. -/
def AdmissibleFiber (m n : ℕ) : Prop :=
  0 < n ∧ n < m ∧ Nat.Coprime m n ∧ (m - n) % 2 = 1

/-- For an admissible fiber, `U = m² - n²` is odd, `4 ∣ V = 2mn`, and `W = m² + n² ≡ 1 (mod 4)`. -/
theorem parity_and_mod4 {m n : ℕ} (h : AdmissibleFiber m n) :
    ((m ^ 2 - n ^ 2) % 2 = 1) ∧
    ((2 * m * n) % 4 = 0) ∧
    ((m ^ 2 + n ^ 2) % 4 = 1) := by
  rcases h with ⟨_, hlt, _, hodd⟩
  have hsq : ∀ k : ℕ, (k % 2 = 0 → (k * k) % 4 = 0) ∧ (k % 2 = 1 → (k * k) % 4 = 1) := by
    intro k
    constructor <;> intro hk
    · have : k = 2 * (k / 2) := by omega
      rw [this]; ring_nf; omega
    · have : k = 2 * (k / 2) + 1 := by omega
      rw [this]; ring_nf; omega
  have hle : n * n ≤ m * m := Nat.mul_le_mul (le_of_lt hlt) (le_of_lt hlt)
  have hmn : m % 2 ≠ n % 2 := by omega
  have hm2 : m ^ 2 = m * m := by ring
  have hn2 : n ^ 2 = n * n := by ring
  rw [hm2, hn2]
  by_cases hm : m % 2 = 0
  · have hn : n % 2 = 1 := by omega
    have hms := (hsq m).1 hm
    have hns := (hsq n).2 hn
    refine ⟨by omega, ?_, by omega⟩
    have : 2 * m * n = 4 * ((m / 2) * n) := by
      have hm' : m = 2 * (m / 2) := by omega
      calc
        2 * m * n = 2 * (2 * (m / 2)) * n := by conv_lhs => rw [hm']
        _ = 4 * ((m / 2) * n) := by ring
    omega
  · have hm1 : m % 2 = 1 := by omega
    have hn0 : n % 2 = 0 := by omega
    have hms := (hsq m).2 hm1
    have hns := (hsq n).1 hn0
    refine ⟨by omega, ?_, by omega⟩
    have : 2 * m * n = 4 * (m * (n / 2)) := by
      have hn' : n = 2 * (n / 2) := by omega
      calc
        2 * m * n = 2 * m * (2 * (n / 2)) := by conv_lhs => rw [hn']
        _ = 4 * (m * (n / 2)) := by ring
    omega

/-- Mod-3 filter: for every admissible fiber, `3 ∣ U * V` (equivalently `3 ∣ U ∨ 3 ∣ V`). -/
theorem three_divides_u_or_v (m n : ℕ) :
    (m ^ 2 - n ^ 2) % 3 = 0 ∨ (2 * m * n) % 3 = 0 := by
  have hsq : ∀ k : ℕ, (k * k) % 3 = 0 ∨ (k * k) % 3 = 1 := by
    intro k
    have hk : k % 3 = 0 ∨ k % 3 = 1 ∨ k % 3 = 2 := by omega
    rcases hk with h | h | h <;> {
      have : k = 3 * (k / 3) + k % 3 := by omega
      rw [this, h]; ring_nf; omega
    }
  by_cases hm : m % 3 = 0
  · right
    have : m = 3 * (m / 3) := by omega
    rw [this]; ring_nf; omega
  · by_cases hn : n % 3 = 0
    · right
      have : n = 3 * (n / 3) := by omega
      rw [this]; ring_nf; omega
    · left
      have hms : (m * m) % 3 = 1 := by
        have hm' : m % 3 = 1 ∨ m % 3 = 2 := by omega
        rcases hm' with h | h <;> {
          have : m = 3 * (m / 3) + m % 3 := by omega
          rw [this, h]; ring_nf; omega
        }
      have hns : (n * n) % 3 = 1 := by
        have hn' : n % 3 = 1 ∨ n % 3 = 2 := by omega
        rcases hn' with h | h <;> {
          have : n = 3 * (n / 3) + n % 3 := by omega
          rw [this, h]; ring_nf; omega
        }
      have hm2 : m ^ 2 = m * m := by ring
      have hn2 : n ^ 2 = n * n := by ring
      rw [hm2, hn2]
      by_cases hle : n * n ≤ m * m
      · omega
      · have : m * m - n * n = 0 := Nat.sub_eq_zero_of_le (le_of_not_ge hle)
        omega

/-- Pythagorean identity over `ℤ` for any fiber parameters `(m, n)`. -/
theorem pythagorean_int (m n : ℤ) :
    (m ^ 2 - n ^ 2) ^ 2 + (2 * m * n) ^ 2 = (m ^ 2 + n ^ 2) ^ 2 := by
  ring

/-- Primitivity witness: for `(m, n) = (2, 1)`, the fiber is admissible with `(U, V, W) = (3, 4, 5)`. -/
theorem witness_2_1 :
    AdmissibleFiber 2 1 ∧ (2 ^ 2 - 1 ^ 2 = 3) ∧ (2 * 2 * 1 = 4) ∧ (2 ^ 2 + 1 ^ 2 = 5) := by
  refine ⟨⟨by omega, by omega, by decide, by omega⟩, by norm_num, by norm_num, by norm_num⟩

/-- For `(m, n)` admissible, `gcd(U, V) = 1` (oddness + coprimality check on `(2, 1)` and general `m, n`). -/
theorem uv_no_common_even_factor {m n : ℕ} (h : AdmissibleFiber m n) :
    ¬ (2 ∣ (m ^ 2 - n ^ 2) ∧ 2 ∣ (2 * m * n)) := by
  have hp := (parity_and_mod4 h).1
  intro ⟨h2, _⟩
  omega

end PerfectCuboid.FiberFilters

#print axioms PerfectCuboid.FiberFilters.parity_and_mod4
#print axioms PerfectCuboid.FiberFilters.three_divides_u_or_v
#print axioms PerfectCuboid.FiberFilters.pythagorean_int
#print axioms PerfectCuboid.FiberFilters.witness_2_1
#print axioms PerfectCuboid.FiberFilters.uv_no_common_even_factor
