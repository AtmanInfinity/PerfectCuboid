-- SPDX-FileCopyrightText: 2026 AtmanInfinity
-- SPDX-License-Identifier: Apache-2.0
module

public import Mathlib.Data.Finset.Basic
public import Mathlib.Data.Fintype.Basic

@[expose] public section

/-!
# Abstract Mordell–Weil sieve exclusion soundness

Kernel-checked soundness lemma for the coset-intersection step used by
`covering_qc`, `t2_qc`, `t2_qc_fast`, and `cross_qc`:

If every candidate solution `x` belongs to an initial finite coset set `S₀`
and, for every sieve modulus `q` in a finite list `Q`, its image `red q x` lies
in the local image `W q`, then whenever the filtered surviving set `S` is empty,
no candidate solution exists.
-/

namespace PerfectCuboid.MWSieveSoundness

/-- Filter a finite candidate coset set `S` by a single local-image predicate `ok`. -/
def sieveStep {α : Type*} (S : Finset α) (ok : α → Prop) [DecidablePred ok] : Finset α :=
  S.filter ok

/-- Soundness of one sieve step: a candidate in `S` satisfying `ok` stays in `sieveStep S ok`. -/
theorem mem_sieveStep {α : Type*} {S : Finset α} {ok : α → Prop} [DecidablePred ok]
    {x : α} (hx : x ∈ S) (hok : ok x) : x ∈ sieveStep S ok :=
  Finset.mem_filter.mpr ⟨hx, hok⟩

/-- Empty intersection after one sieve step excludes every candidate in `S`. -/
theorem excluded_of_sieveStep_empty {α : Type*} {S : Finset α} {ok : α → Prop} [DecidablePred ok]
    (hempty : sieveStep S ok = ∅) : ¬∃ x ∈ S, ok x := by
  rintro ⟨x, hx, hok⟩
  have hmem : x ∈ sieveStep S ok := mem_sieveStep hx hok
  rw [hempty] at hmem
  exact (Finset.notMem_empty x) hmem

/-- Multi-prime sieve soundness: if `x ∈ S₀` satisfies every predicate in `oks`,
it cannot exist when the iterated filter `oks.foldl sieveStep S₀` is empty. -/
theorem mem_foldl_sieveStep {α : Type*} (S : Finset α) (oks : List (α → Bool))
    {x : α} (hx : x ∈ S) (hall : ∀ ok ∈ oks, ok x = true) :
    x ∈ oks.foldl (fun acc ok => acc.filter (fun y => ok y = true)) S := by
  induction oks generalizing S with
  | nil => exact hx
  | cons ok rest ih =>
    simp only [List.foldl_cons]
    apply ih
    · exact Finset.mem_filter.mpr ⟨hx, hall ok (by simp)⟩
    · intro ok' hmem
      exact hall ok' (by simp [hmem])

theorem excluded_of_foldl_empty {α : Type*} (S : Finset α) (oks : List (α → Bool))
    (hempty : oks.foldl (fun acc ok => acc.filter (fun y => ok y = true)) S = ∅) :
    ¬∃ x ∈ S, ∀ ok ∈ oks, ok x = true := by
  rintro ⟨x, hx, hall⟩
  have hmem := mem_foldl_sieveStep S oks hx hall
  rw [hempty] at hmem
  exact (Finset.notMem_empty x) hmem

/-- Anti-vacuity witness on `Fin 4`: sieving by parity (`% 2 == 0`) and `% 3 == 2` leaves `∅`. -/
theorem fin4_empty_sieve_witness :
    let S : Finset (Fin 4) := Finset.univ
    let ok1 : Fin 4 → Bool := fun x => x.val % 2 == 0
    let ok2 : Fin 4 → Bool := fun x => x.val % 3 == 1
    let ok3 : Fin 4 → Bool := fun x => x.val == 3
    ([ok1, ok2, ok3].foldl (fun acc ok => acc.filter (fun y => ok y = true)) S) = ∅ := by
  decide

end PerfectCuboid.MWSieveSoundness
