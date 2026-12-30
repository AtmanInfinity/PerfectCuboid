module

public import PerfectCuboid.Div25

public section

/-!
# Proof of Plick's constraint

The proof is `PerfectCuboid.Div25.plick_divisibility_by_25` (`lean/PerfectCuboid/Div25.lean`):
a finite residue check modulo 5 and 125 (`decide +kernel`) on the seven squares, transferred to
the lengths by `125 ∣ n² ↔ 25 ∣ n` and `25 ∣ n² ↔ 5 ∣ n`.
-/

theorem Plick2017.theorem_one (a b c d e f g : ℕ)
    (hd : a ^ 2 + b ^ 2 = d ^ 2) (he : a ^ 2 + c ^ 2 = e ^ 2) (hf : b ^ 2 + c ^ 2 = f ^ 2)
    (hg : a ^ 2 + b ^ 2 + c ^ 2 = g ^ 2) :
    0 < (([a, b, c, d, e, f, g] : List ℕ).filter (fun n => 25 ∣ n)).length ∧
      (2 ≤ (([a, b, c, d, e, f, g] : List ℕ).filter (fun n => 25 ∣ n)).length ∨
       3 ≤ (([a, b, c, d, e, f, g] : List ℕ).filter (fun n => 5 ∣ n)).length) :=
  PerfectCuboid.Div25.plick_divisibility_by_25 a b c d e f g hd he hf hg

#print axioms Plick2017.theorem_one
