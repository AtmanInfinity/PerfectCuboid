/-
Does a Perfect Cuboid Exist? — Plick's divisibility constraint (Lean 4 with Mathlib).
Theorem: in every perfect cuboid one of the seven lengths is divisible by 25, and either another
is divisible by 25 or two others are divisible by 5.
Source: T. A. Plick, "A New Constraint on Perfect Cuboids", INTEGERS 17 (2017), A3, Theorem 1
[plick2017]. The statement here needs no positivity, so it covers every integer cuboid.

Proof idea: a square is ≡ 0, 1 or 4 mod 5 and, when divisible by 5, ≡ 0, 25 or 100 mod 125.
A finite check over residues (`decide +kernel`) shows that the seven squares of a cuboid cannot
avoid both conclusions; 125 ∣ n² ↔ 25 ∣ n and 25 ∣ n² ↔ 5 ∣ n turn this into the lengths.
-/
module

public import Mathlib.Data.Nat.Prime.Basic
public import Mathlib.Tactic.Ring
public import Mathlib.Tactic.Linarith

@[expose] public section

namespace PerfectCuboid.Div25



private def Good (n : ℕ) : Prop :=
  n % 5 = 1 ∨ n % 5 = 4 ∨ n % 125 = 0 ∨ n % 125 = 25 ∨ n % 125 = 100
private instance (n : ℕ) : Decidable (Good n) := inferInstanceAs (Decidable (_ ∨ _))
private def G5 (n : ℕ) : Prop := n%5=0 ∨ n%5=1 ∨ n%5=4
private instance (n : ℕ) : Decidable (G5 n) := inferInstanceAs (Decidable (_ ∨ _))
private def Pair5 (x y z : ℕ) : Prop :=
  (x%5=0 ∧ y%5=0) ∨ (x%5=0 ∧ z%5=0) ∨ (y%5=0 ∧ z%5=0) ∨
  (x%5=0 ∧ (y+z)%5=0) ∨ (y%5=0 ∧ (x+z)%5=0) ∨ (z%5=0 ∧ (x+y)%5=0)
private instance (x y z : ℕ) : Decidable (Pair5 x y z) := inferInstanceAs (Decidable (_ ∨ _))
private theorem pair_fin : ∀ x y z : Fin 5,
    G5 x.val → G5 y.val → G5 z.val → G5 (x.val+y.val) → G5 (x.val+z.val) →
    G5 (y.val+z.val) → G5 (x.val+y.val+z.val) → Pair5 x.val y.val z.val := by
  decide +kernel

private theorem good5 {n : ℕ} (h : Good n) : G5 n := by
  unfold Good at h
  unfold G5
  omega

private theorem pair_nat {x y z : ℕ} (hx : Good x) (hy : Good y) (hz : Good z)
    (hxy : Good (x+y)) (hxz : Good (x+z)) (hyz : Good (y+z))
    (hxyz : Good (x+y+z)) : Pair5 x y z := by
  have h := pair_fin ⟨x%5, by omega⟩ ⟨y%5, by omega⟩ ⟨z%5, by omega⟩
  have gx := good5 hx
  have gy := good5 hy
  have gz := good5 hz
  have gxy := good5 hxy
  have gxz := good5 hxz
  have gyz := good5 hyz
  have gxyz := good5 hxyz
  have hx' : G5 (x%5) := by unfold G5 at *; omega
  have hy' : G5 (y%5) := by unfold G5 at *; omega
  have hz' : G5 (z%5) := by unfold G5 at *; omega
  have hxy' : G5 (x%5+y%5) := by unfold G5 at *; omega
  have hxz' : G5 (x%5+z%5) := by unfold G5 at *; omega
  have hyz' : G5 (y%5+z%5) := by unfold G5 at *; omega
  have hxyz' : G5 (x%5+y%5+z%5) := by unfold G5 at *; omega
  have hp : Pair5 (x%5) (y%5) (z%5) := h hx' hy' hz' hxy' hxz' hyz' hxyz'
  unfold Pair5 at *
  omega


private def weight (m n : ℕ) : ℕ := if n % m = 0 then 1 else 0

private theorem filter_sum (m : ℕ) (l : List ℕ) :
    (l.filter (fun n => n % m == 0)).length = (l.map (weight m)).sum := by
  induction l with
  | nil => rfl
  | cons a l ih =>
    by_cases h : a % m = 0 <;> simp [h, weight, ih, Nat.add_comm]

private def vals (x y z : ℕ) : List ℕ := [x,y,z,x+y,x+z,y+z,x+y+z]
private def count (m x y z : ℕ) : ℕ := ((vals x y z).filter (fun n => n % m == 0)).length

private theorem count_eq (m x y z : ℕ) : count m x y z =
    weight m x + weight m y + weight m z + weight m (x+y) + weight m (x+z) +
    weight m (y+z) + weight m (x+y+z) := by
  simp [count, filter_sum, vals, Nat.add_assoc]

private theorem good_zero {n : ℕ} (hn : Good n) (h0 : n%5=0) :
    n%125=0 ∨ n%125=25 ∨ n%125=100 := by
  unfold Good at hn
  omega

private theorem zero25 {n : ℕ} (hn : Good n) (h0 : n%5=0) : n%25=0 := by
  have h := good_zero hn h0
  omega

private theorem triple {u v : ℕ} (hu : Good u) (hv : Good v) (hw : Good (u+v))
    (hu0 : u%5=0) (hv0 : v%5=0) :
    (u%125=0 ∨ v%125=0 ∨ (u+v)%125=0) ∧
    u%25=0 ∧ v%25=0 ∧ (u+v)%25=0 := by
  have hw0 : (u+v)%5=0 := by omega
  have h1 := good_zero hu hu0
  have h2 := good_zero hv hv0
  have h3 := good_zero hw hw0
  exact ⟨by omega, zero25 hu hu0, zero25 hv hv0, zero25 hw hw0⟩

private theorem weight_one {m n : ℕ} (h : n % m = 0) : weight m n = 1 := by simp [weight, h]

set_option maxHeartbeats 8000000 in
private theorem check_good {x y z : ℕ} (hx : Good x) (hy : Good y) (hz : Good z)
    (hxy : Good (x+y)) (hxz : Good (x+z)) (hyz : Good (y+z))
    (hxyz : Good (x+y+z)) :
    0 < count 125 x y z ∧ 3 ≤ count 25 x y z := by
  have hp := pair_nat hx hy hz hxy hxz hyz hxyz
  unfold Pair5 at hp
  rw [count_eq, count_eq]
  rcases hp with h | h | h | h | h | h
  · obtain ⟨hu0, hv0⟩ := h
    have hw : Good (x+(y)) := by
      simpa only [Nat.add_assoc, Nat.add_left_comm, Nat.add_comm] using hxy
    obtain ⟨h125, h25u, h25v, h25w⟩ := triple (u := x) (v := y) hx hy hw hu0 hv0
    simp only [Nat.add_assoc, Nat.add_left_comm, Nat.add_comm] at *
    rcases h125 with h125 | h125 | h125
    all_goals
      have hh := weight_one h125
      have h1 := weight_one h25u
      have h2 := weight_one h25v
      have h3 := weight_one h25w
      omega
  · obtain ⟨hu0, hv0⟩ := h
    have hw : Good (x+(z)) := by
      simpa only [Nat.add_assoc, Nat.add_left_comm, Nat.add_comm] using hxz
    obtain ⟨h125, h25u, h25v, h25w⟩ := triple (u := x) (v := z) hx hz hw hu0 hv0
    simp only [Nat.add_assoc, Nat.add_left_comm, Nat.add_comm] at *
    rcases h125 with h125 | h125 | h125
    all_goals
      have hh := weight_one h125
      have h1 := weight_one h25u
      have h2 := weight_one h25v
      have h3 := weight_one h25w
      omega
  · obtain ⟨hu0, hv0⟩ := h
    have hw : Good (y+(z)) := by
      simpa only [Nat.add_assoc, Nat.add_left_comm, Nat.add_comm] using hyz
    obtain ⟨h125, h25u, h25v, h25w⟩ := triple (u := y) (v := z) hy hz hw hu0 hv0
    simp only [Nat.add_assoc, Nat.add_left_comm, Nat.add_comm] at *
    rcases h125 with h125 | h125 | h125
    all_goals
      have hh := weight_one h125
      have h1 := weight_one h25u
      have h2 := weight_one h25v
      have h3 := weight_one h25w
      omega
  · obtain ⟨hu0, hv0⟩ := h
    have hw : Good (x+(y+z)) := by
      simpa only [Nat.add_assoc, Nat.add_left_comm, Nat.add_comm] using hxyz
    obtain ⟨h125, h25u, h25v, h25w⟩ := triple (u := x) (v := y+z) hx hyz hw hu0 hv0
    simp only [Nat.add_assoc, Nat.add_left_comm, Nat.add_comm] at *
    rcases h125 with h125 | h125 | h125
    all_goals
      have hh := weight_one h125
      have h1 := weight_one h25u
      have h2 := weight_one h25v
      have h3 := weight_one h25w
      omega
  · obtain ⟨hu0, hv0⟩ := h
    have hw : Good (y+(x+z)) := by
      simpa only [Nat.add_assoc, Nat.add_left_comm, Nat.add_comm] using hxyz
    obtain ⟨h125, h25u, h25v, h25w⟩ := triple (u := y) (v := x+z) hy hxz hw hu0 hv0
    simp only [Nat.add_assoc, Nat.add_left_comm, Nat.add_comm] at *
    rcases h125 with h125 | h125 | h125
    all_goals
      have hh := weight_one h125
      have h1 := weight_one h25u
      have h2 := weight_one h25v
      have h3 := weight_one h25w
      omega
  · obtain ⟨hu0, hv0⟩ := h
    have hw : Good (z+(x+y)) := by
      simpa only [Nat.add_assoc, Nat.add_left_comm, Nat.add_comm] using hxyz
    obtain ⟨h125, h25u, h25v, h25w⟩ := triple (u := z) (v := x+y) hz hxy hw hu0 hv0
    simp only [Nat.add_assoc, Nat.add_left_comm, Nat.add_comm] at *
    rcases h125 with h125 | h125 | h125
    all_goals
      have hh := weight_one h125
      have h1 := weight_one h25u
      have h2 := weight_one h25v
      have h3 := weight_one h25w
      omega
private theorem good_square (n : ℕ) : Good (n^2) := by
  have key : ∀ r : Fin 125, Good (r.val^2) := by decide +kernel
  have h := key ⟨n % 125, by omega⟩
  change Good ((n % 125)^2) at h
  have hp := Nat.pow_mod n 2 125
  unfold Good at *
  omega

private theorem dvd25_square (n : ℕ) : 25 ∣ n^2 ↔ 5 ∣ n := by
  change 5^2 ∣ n^2 ↔ 5 ∣ n
  exact Nat.pow_dvd_pow_iff (by decide)

private theorem dvd125_square (n : ℕ) : 125 ∣ n^2 ↔ 25 ∣ n := by
  constructor
  · intro h
    have h5 : 5 ∣ n := (by decide : Nat.Prime 5).dvd_of_dvd_pow
      (dvd_trans (by decide : 5 ∣ 125) h)
    obtain ⟨k, rfl⟩ := h5
    have hk : 5 ∣ k^2 := by
      have h' : 25*5 ∣ 25*(k^2) := by
        simpa [mul_pow] using h
      exact (Nat.mul_dvd_mul_iff_left (by decide : 0 < 25)).mp h'
    have hk' : 5 ∣ k := (by decide : Nat.Prime 5).dvd_of_dvd_pow hk
    obtain ⟨l, rfl⟩ := hk'
    exact ⟨l, by ring⟩
  · rintro ⟨k, rfl⟩
    exact ⟨5*k^2, by ring⟩

private theorem count_squares (a b c d e f g : ℕ)
    (hd : a^2+b^2=d^2) (he : a^2+c^2=e^2) (hf : b^2+c^2=f^2)
    (hg : a^2+b^2+c^2=g^2) :
    0 < (([a,b,c,d,e,f,g] : List ℕ).filter (fun n => 25 ∣ n)).length ∧
      (2 ≤ (([a,b,c,d,e,f,g] : List ℕ).filter (fun n => 25 ∣ n)).length ∨
       3 ≤ (([a,b,c,d,e,f,g] : List ℕ).filter (fun n => 5 ∣ n)).length) := by
  have h := check_good (good_square a) (good_square b) (good_square c)
    (hd ▸ good_square d) (he ▸ good_square e) (hf ▸ good_square f) (hg ▸ good_square g)

  have h125 (n : ℕ) : (n^2 % 125 == 0) = decide (25 ∣ n) := by
    apply Bool.eq_iff_iff.mpr
    simpa only [beq_iff_eq, decide_eq_true_eq, ← Nat.dvd_iff_mod_eq_zero] using dvd125_square n
  have h25 (n : ℕ) : (n^2 % 25 == 0) = decide (5 ∣ n) := by
    apply Bool.eq_iff_iff.mpr
    simpa only [beq_iff_eq, decide_eq_true_eq, ← Nat.dvd_iff_mod_eq_zero] using dvd25_square n
  have transfer (m k : ℕ) (hk : ∀ n : ℕ, (n^2 % m == 0) = decide (k ∣ n)) :
      count m (a^2) (b^2) (c^2) =
        (([a,b,c,d,e,f,g] : List ℕ).filter (fun n => decide (k ∣ n))).length := by
    unfold count vals
    rw [hg, hd, he, hf]
    change ((([a,b,c,d,e,f,g] : List ℕ).map (·^2)).filter
      (fun n => n % m == 0)).length = _
    rw [List.filter_map, List.length_map]
    simp only [Function.comp_def, hk]
  rw [transfer 125 25 h125, transfer 25 5 h25] at h
  exact ⟨h.1, Or.inr h.2⟩

/-- **Plick's constraint** ([plick2017], Theorem 1). Among the seven lengths of an integer cuboid
(edges `a, b, c`, face diagonals `d, e, f`, space diagonal `g`), at least one is divisible by 25,
and either another is divisible by 25 or at least three are divisible by 5. The list counts
positions, so equal lengths in different positions count separately. No positivity is needed. -/
theorem plick_divisibility_by_25 (a b c d e f g : ℕ)
    (hd : a^2+b^2=d^2) (he : a^2+c^2=e^2) (hf : b^2+c^2=f^2)
    (hg : a^2+b^2+c^2=g^2) :
    0 < (([a,b,c,d,e,f,g] : List ℕ).filter (fun n => 25 ∣ n)).length ∧
      (2 ≤ (([a,b,c,d,e,f,g] : List ℕ).filter (fun n => 25 ∣ n)).length ∨
       3 ≤ (([a,b,c,d,e,f,g] : List ℕ).filter (fun n => 5 ∣ n)).length) :=
  count_squares a b c d e f g hd he hf hg

end PerfectCuboid.Div25

#print axioms PerfectCuboid.Div25.plick_divisibility_by_25
