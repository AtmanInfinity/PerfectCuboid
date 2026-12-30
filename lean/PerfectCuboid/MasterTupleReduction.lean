module

public import Mathlib.NumberTheory.PythagoreanTriples
public import Mathlib.Tactic.Ring
public import Mathlib.Tactic.Linarith

@[expose] public section

/-!
# Master-tuple reduction for primitive Euler bricks and perfect cuboids

Formalizes the elementary master-tuple classification (Theorem 2.4 and Lemma 2.5 of
Peschmann, `arXiv:2604.28072v1` [peschmann2026b]; classical parametrization of primitive
Pythagorean triples sharing an odd leg).

## Main results

* `primitive_euler_brick_unique_odd`: in any primitive Euler brick `(X, Y, Z)`, exactly one edge
  is odd and the other two edges are even.
* `primitive_euler_brick_master_tuple`: if `(X, Y, Z)` is a primitive Euler brick with `X` odd,
  there exist positive integers `a > b > 0` and `m > n > 0` with `Nat.Coprime a b`,
  `Nat.Coprime m n`, `(a - b) % 2 = 1`, `(m - n) % 2 = 1` such that, with
  `U₁ = a^2 - b^2`, `V₁ = 2*a*b`, `U₂ = m^2 - n^2`, `V₂ = 2*m*n`, `g = Nat.gcd U₁ U₂`:
  `X * g = U₁ * U₂`, `Y * g = V₁ * U₂`, `Z * g = U₁ * V₂`, and
  `(V₁ * U₂)^2 + (U₁ * V₂)^2 = (g * f)^2`.
* `master_tuple_unique`: for fixed `(X, Y, Z)` with `X` odd, the tuple `(a, b, m, n)` is unique.
* `perfect_cuboid_has_admissible_fiber`: every perfect cuboid scales by its edge gcd to a
  primitive perfect cuboid and therefore has two edges in ratio `(m^2 - n^2) : 2*m*n` for some
  admissible fiber `(m, n)` (`0 < n < m`, `Nat.Coprime m n`, `(m - n) % 2 = 1`).
* `halcke_master_tuple_witness`: non-degenerate anti-vacuity example on Halcke's brick
  `(117, 44, 240)` with master tuple `(a, b, m, n) = (11, 2, 8, 5)`.
-/

namespace MasterTupleReduction

/-- An Euler brick: positive integer edges `(X, Y, Z)` with integer face diagonals `(d, e, f)`. -/
def IsEulerBrick (X Y Z d e f : ℕ) : Prop :=
  0 < X ∧ 0 < Y ∧ 0 < Z ∧ X ^ 2 + Y ^ 2 = d ^ 2 ∧ X ^ 2 + Z ^ 2 = e ^ 2 ∧ Y ^ 2 + Z ^ 2 = f ^ 2

/-- A perfect cuboid: an Euler brick with integer space diagonal `g`. -/
def IsPerfectCuboid (X Y Z d e f g : ℕ) : Prop :=
  IsEulerBrick X Y Z d e f ∧ X ^ 2 + Y ^ 2 + Z ^ 2 = g ^ 2

/-- An admissible fiber `(m, n)`: coprime positive integers with `m > n` and `m - n` odd. -/
def IsAdmissibleFiber (m n : ℕ) : Prop :=
  0 < n ∧ n < m ∧ Nat.Coprime m n ∧ (m - n) % 2 = 1

/-- In any Pythagorean triple, both legs cannot be odd (since `1 + 1 ≡ 2 (mod 4)`). -/
lemma not_both_odd_pyth {x y z : ℕ} (h : x ^ 2 + y ^ 2 = z ^ 2) :
    ¬ (x % 2 = 1 ∧ y % 2 = 1) := by
  intro ⟨hx, hy⟩
  have hsq : ∀ n : ℕ, n ^ 2 % 4 = 0 ∨ n ^ 2 % 4 = 1 := by
    intro n
    rcases Nat.mod_two_eq_zero_or_one n with h0 | h1
    · left; obtain ⟨k, rfl⟩ := Nat.dvd_of_mod_eq_zero h0; ring_nf; omega
    · right
      have hk : n = 2 * (n / 2) + 1 := by omega
      rw [hk]; ring_nf; omega
  have hx4 : x ^ 2 % 4 = 1 := by
    have hk : x = 2 * (x / 2) + 1 := by omega
    rw [hk]; ring_nf; omega
  have hy4 : y ^ 2 % 4 = 1 := by
    have hk : y = 2 * (y / 2) + 1 := by omega
    rw [hk]; ring_nf; omega
  rcases hsq z with hz0 | hz1 <;> omega

/-- Every primitive Euler brick has exactly one odd edge and two even edges. -/
theorem primitive_euler_brick_unique_odd {X Y Z d e f : ℕ}
    (h : IsEulerBrick X Y Z d e f) (hprim : Nat.gcd (Nat.gcd X Y) Z = 1) :
    (X % 2 = 1 ∧ Y % 2 = 0 ∧ Z % 2 = 0) ∨
    (X % 2 = 0 ∧ Y % 2 = 1 ∧ Z % 2 = 0) ∨
    (X % 2 = 0 ∧ Y % 2 = 0 ∧ Z % 2 = 1) := by
  obtain ⟨-, -, -, hXY, hXZ, hYZ⟩ := h
  have hnotall : ¬ (X % 2 = 0 ∧ Y % 2 = 0 ∧ Z % 2 = 0) := by
    intro ⟨hx, hy, hz⟩
    have h2 : 2 ∣ Nat.gcd (Nat.gcd X Y) Z :=
      Nat.dvd_gcd (Nat.dvd_gcd (Nat.dvd_of_mod_eq_zero hx) (Nat.dvd_of_mod_eq_zero hy))
        (Nat.dvd_of_mod_eq_zero hz)
    rw [hprim] at h2
    omega
  rcases Nat.mod_two_eq_zero_or_one X with hx | hx <;>
  rcases Nat.mod_two_eq_zero_or_one Y with hy | hy <;>
  rcases Nat.mod_two_eq_zero_or_one Z with hz | hz
  · exact False.elim (hnotall ⟨hx, hy, hz⟩)
  · exact Or.inr (Or.inr ⟨hx, hy, hz⟩)
  · exact Or.inr (Or.inl ⟨hx, hy, hz⟩)
  · exact False.elim (not_both_odd_pyth hYZ ⟨hy, hz⟩)
  · exact Or.inl ⟨hx, hy, hz⟩
  · exact False.elim (not_both_odd_pyth hXZ ⟨hx, hz⟩)
  · exact False.elim (not_both_odd_pyth hXY ⟨hx, hy⟩)
  · exact False.elim (not_both_odd_pyth hXY ⟨hx, hy⟩)

/-- Euclid parametrization of a primitive Pythagorean triple `(u, v, w)` with `u` odd and `u, v > 0`. -/
lemma primitive_pyth_euclid {u v w : ℕ} (hu : 0 < u) (hv : 0 < v)
    (hu_odd : u % 2 = 1) (hcop : Nat.Coprime u v) (hpyth : u ^ 2 + v ^ 2 = w ^ 2) :
    ∃ a b : ℕ, IsAdmissibleFiber a b ∧ u = a ^ 2 - b ^ 2 ∧ v = 2 * a * b ∧ w = a ^ 2 + b ^ 2 := by
  have hpt : PythagoreanTriple (u : ℤ) (v : ℤ) (w : ℤ) := by
    change (u : ℤ) * u + (v : ℤ) * v = (w : ℤ) * w
    have : (u : ℤ) ^ 2 + (v : ℤ) ^ 2 = (w : ℤ) ^ 2 := by exact_mod_cast hpyth
    linarith
  have hgcd : Int.gcd (u : ℤ) (v : ℤ) = 1 := by
    simpa [Int.gcd] using hcop
  obtain ⟨m, n, hmn_eq, hz_eq, hmn_gcd, hmn_par⟩ :=
    (PythagoreanTriple.coprime_classification.mp ⟨hpt, hgcd⟩)
  have hcase : (u : ℤ) = m ^ 2 - n ^ 2 ∧ (v : ℤ) = 2 * m * n := by
    rcases hmn_eq with h1 | h2
    · exact h1
    · exfalso
      have h2' : (u : ℤ) = 2 * (m * n) := by linarith [h2.1]
      have : ((u : ℤ) % 2) = 0 := by rw [h2']; omega
      have : u % 2 = 0 := by omega
      omega
  set a : ℕ := m.natAbs
  set b : ℕ := n.natAbs
  have ha2 : (a : ℤ) ^ 2 = m ^ 2 := by simp [a, sq_abs]
  have hb2 : (b : ℤ) ^ 2 = n ^ 2 := by simp [b, sq_abs]
  have hu_int : (u : ℤ) = (a : ℤ) ^ 2 - (b : ℤ) ^ 2 := by linarith [hcase.1, ha2, hb2]
  have hv_int : (v : ℤ) = 2 * (a : ℤ) * (b : ℤ) := by
    have hmul_abs : (a : ℤ) * (b : ℤ) = |m * n| := by
      simp [a, b, abs_mul]
    have hmn_pos : 0 < m * n := by linarith [hcase.2, (show (0 : ℤ) < v by exact_mod_cast hv)]
    rw [abs_of_pos hmn_pos] at hmul_abs
    linarith [hcase.2, hmul_abs]
  have hb_lt_a : b < a := by
    have hsq_lt : (b : ℤ) ^ 2 < (a : ℤ) ^ 2 := by
      have : (0 : ℤ) < u := by exact_mod_cast hu
      linarith
    nlinarith
  have hb_pos : 0 < b := by
    by_contra h0
    have hb0 : b = 0 := by omega
    rw [hb0] at hv_int
    have : v = 0 := by omega
    omega
  have hab_cop : Nat.Coprime a b := by
    simpa [Nat.Coprime, Int.gcd, a, b] using hmn_gcd
  have hab_par : (a - b) % 2 = 1 := by
    have hm_mod : m.natAbs % 2 = (m % 2).toNat := by omega
    have hn_mod : n.natAbs % 2 = (n % 2).toNat := by omega
    rcases hmn_par with ⟨hm0, hn1⟩ | ⟨hm1, hn0⟩ <;> omega
  have hu_nat : u = a ^ 2 - b ^ 2 := by
    have hle : b ^ 2 ≤ a ^ 2 := Nat.pow_le_pow_left hb_lt_a.le 2
    zify [hle]
    exact hu_int
  have hv_nat : v = 2 * a * b := by
    exact_mod_cast hv_int
  have hw_nat : w = a ^ 2 + b ^ 2 := by
    have hw2 : (w : ℤ) ^ 2 = ((a : ℤ) ^ 2 + (b : ℤ) ^ 2) ^ 2 := by
      have h1 : (u : ℤ) ^ 2 + (v : ℤ) ^ 2 = (w : ℤ) ^ 2 := by exact_mod_cast hpyth
      rw [hu_int, hv_int] at h1
      linarith
    have hw_eq : (w : ℤ) = (a : ℤ) ^ 2 + (b : ℤ) ^ 2 := by nlinarith
    exact_mod_cast hw_eq
  exact ⟨a, b, ⟨hb_pos, hb_lt_a, hab_cop, hab_par⟩, hu_nat, hv_nat, hw_nat⟩

/-- Uniqueness of `(a, b)` in the Euclid parametrization. -/
lemma primitive_pyth_euclid_unique {a₁ b₁ a₂ b₂ : ℕ}
    (h1 : IsAdmissibleFiber a₁ b₁) (h2 : IsAdmissibleFiber a₂ b₂)
    (hU : a₁ ^ 2 - b₁ ^ 2 = a₂ ^ 2 - b₂ ^ 2) (hV : 2 * a₁ * b₁ = 2 * a₂ * b₂) :
    a₁ = a₂ ∧ b₁ = b₂ := by
  have hle1 : b₁ ^ 2 ≤ a₁ ^ 2 := Nat.pow_le_pow_left h1.2.1.le 2
  have hle2 : b₂ ^ 2 ≤ a₂ ^ 2 := Nat.pow_le_pow_left h2.2.1.le 2
  have hUz : (a₁ : ℤ) ^ 2 - (b₁ : ℤ) ^ 2 = (a₂ : ℤ) ^ 2 - (b₂ : ℤ) ^ 2 := by
    have := congrArg (Nat.cast (R := ℤ)) hU
    simpa [Int.ofNat_sub hle1, Int.ofNat_sub hle2] using this
  have hVz : 2 * (a₁ : ℤ) * (b₁ : ℤ) = 2 * (a₂ : ℤ) * (b₂ : ℤ) := by exact_mod_cast hV
  have hWz2 : ((a₁ : ℤ) ^ 2 + (b₁ : ℤ) ^ 2) ^ 2 = ((a₂ : ℤ) ^ 2 + (b₂ : ℤ) ^ 2) ^ 2 := by
    have hsq1 : ((a₁ : ℤ) ^ 2 - (b₁ : ℤ) ^ 2) ^ 2 + (2 * a₁ * b₁) ^ 2 =
        ((a₁ : ℤ) ^ 2 + (b₁ : ℤ) ^ 2) ^ 2 := by ring
    have hsq2 : ((a₂ : ℤ) ^ 2 - (b₂ : ℤ) ^ 2) ^ 2 + (2 * a₂ * b₂) ^ 2 =
        ((a₂ : ℤ) ^ 2 + (b₂ : ℤ) ^ 2) ^ 2 := by ring
    rw [← hsq1, ← hsq2, hUz, hVz]
  have hWz : (a₁ : ℤ) ^ 2 + (b₁ : ℤ) ^ 2 = (a₂ : ℤ) ^ 2 + (b₂ : ℤ) ^ 2 := by nlinarith
  have ha2 : (a₁ : ℤ) ^ 2 = (a₂ : ℤ) ^ 2 := by linarith
  have hb2 : (b₁ : ℤ) ^ 2 = (b₂ : ℤ) ^ 2 := by linarith
  have ha : (a₁ : ℤ) = a₂ := by nlinarith
  have hb : (b₁ : ℤ) = b₂ := by nlinarith
  exact ⟨by exact_mod_cast ha, by exact_mod_cast hb⟩

/-- Key gcd identity: if `d * U₁ = e * U₂` with `Nat.Coprime d e` and `0 < U₁`, `0 < U₂`, then
`d * g = U₂` and `e * g = U₁` where `g = Nat.gcd U₁ U₂`. -/
lemma coprime_mul_eq_gcd {d e U₁ U₂ : ℕ} (hcop : Nat.Coprime d e)
    (heq : d * U₁ = e * U₂) :
    d * Nat.gcd U₁ U₂ = U₂ ∧ e * Nat.gcd U₁ U₂ = U₁ := by
  have hd : d ∣ U₂ := hcop.dvd_of_dvd_mul_left ⟨U₁, heq.symm⟩
  have he : e ∣ U₁ := hcop.symm.dvd_of_dvd_mul_left ⟨U₂, heq⟩
  obtain ⟨k, hk⟩ := hd
  obtain ⟨l, hl⟩ := he
  have hkl : d * e * l = d * e * k := by
    calc d * e * l = d * (e * l) := by ring
      _ = d * U₁ := by rw [← hl]
      _ = e * U₂ := heq
      _ = e * (d * k) := by rw [hk]
      _ = d * e * k := by ring
  by_cases hde : d * e = 0
  · rcases mul_eq_zero.mp hde with rfl | rfl
    · simp only [Nat.coprime_zero_left] at hcop
      subst hcop
      simp_all
    · simp only [Nat.coprime_zero_right] at hcop
      subst hcop
      simp_all
  · have hlk : l = k := Nat.eq_of_mul_eq_mul_left (Nat.pos_of_ne_zero hde) hkl
    subst hlk
    have hgcd : Nat.gcd U₁ U₂ = l := by
      rw [hl, hk]
      calc Nat.gcd (e * l) (d * l) = Nat.gcd e d * l := Nat.gcd_mul_right e l d
        _ = 1 * l := by rw [hcop.symm]
        _ = l := one_mul l
    rw [hgcd]
    exact ⟨hk.symm, hl.symm⟩

/-- **Theorem 2.4 (Master-tuple reduction for primitive Euler bricks).**
Every primitive Euler brick `(X, Y, Z)` with odd edge `X` arises from a unique master tuple
`(a, b, m, n)` of admissible fibers such that, with `U₁ = a^2 - b^2`, `V₁ = 2*a*b`,
`U₂ = m^2 - n^2`, `V₂ = 2*m*n`, and `g = Nat.gcd U₁ U₂`:
`X = U₁*U₂/g`, `Y = V₁*U₂/g`, `Z = U₁*V₂/g`, and `(V₁*U₂)^2 + (U₁*V₂)^2 = (g*f)^2`. -/
theorem primitive_euler_brick_master_tuple {X Y Z d e f : ℕ}
    (h : IsEulerBrick X Y Z d e f) (hprim : Nat.gcd (Nat.gcd X Y) Z = 1)
    (hXodd : X % 2 = 1) :
    ∃ a b m n : ℕ,
      IsAdmissibleFiber a b ∧ IsAdmissibleFiber m n ∧
      let U₁ := a ^ 2 - b ^ 2
      let V₁ := 2 * a * b
      let U₂ := m ^ 2 - n ^ 2
      let V₂ := 2 * m * n
      let g := Nat.gcd U₁ U₂
      X * g = U₁ * U₂ ∧ Y * g = V₁ * U₂ ∧ Z * g = U₁ * V₂ ∧
      X = U₁ * U₂ / g ∧ Y = V₁ * U₂ / g ∧ Z = U₁ * V₂ / g ∧
      (V₁ * U₂) ^ 2 + (U₁ * V₂) ^ 2 = (g * f) ^ 2 := by
  obtain ⟨hXpos, hYpos, hZpos, hXY, hXZ, hYZ⟩ := h
  set p := Nat.gcd X Y
  set q := Nat.gcd X Z
  have hp_pos : 0 < p := Nat.gcd_pos_of_pos_left Y hXpos
  have hq_pos : 0 < q := Nat.gcd_pos_of_pos_left Z hXpos
  have hpX : p ∣ X := Nat.gcd_dvd_left X Y
  have hpY : p ∣ Y := Nat.gcd_dvd_right X Y
  have hqX : q ∣ X := Nat.gcd_dvd_left X Z
  have hqZ : q ∣ Z := Nat.gcd_dvd_right X Z
  have hp_d : p ∣ d := by
    have hpd2 : p ^ 2 ∣ d ^ 2 := by
      rw [← hXY]
      exact dvd_add (pow_dvd_pow_of_dvd hpX 2) (pow_dvd_pow_of_dvd hpY 2)
    exact (Nat.pow_dvd_pow_iff two_ne_zero).mp hpd2
  have hq_e : q ∣ e := by
    have hqe2 : q ^ 2 ∣ e ^ 2 := by
      rw [← hXZ]
      exact dvd_add (pow_dvd_pow_of_dvd hqX 2) (pow_dvd_pow_of_dvd hqZ 2)
    exact (Nat.pow_dvd_pow_iff two_ne_zero).mp hqe2
  obtain ⟨u₁, hu₁⟩ := hpX
  obtain ⟨v₁, hv₁⟩ := hpY
  obtain ⟨w₁, hw₁⟩ := hp_d
  obtain ⟨u₂, hu₂⟩ := hqX
  obtain ⟨v₂, hv₂⟩ := hqZ
  obtain ⟨w₂, hw₂⟩ := hq_e
  have hp2_pos : 0 < p ^ 2 := pow_pos hp_pos 2
  have hq2_pos : 0 < q ^ 2 := pow_pos hq_pos 2
  have hpyth1 : u₁ ^ 2 + v₁ ^ 2 = w₁ ^ 2 := by
    apply Nat.eq_of_mul_eq_mul_left hp2_pos
    calc p ^ 2 * (u₁ ^ 2 + v₁ ^ 2) = (p * u₁) ^ 2 + (p * v₁) ^ 2 := by ring
      _ = X ^ 2 + Y ^ 2 := by rw [← hu₁, ← hv₁]
      _ = d ^ 2 := hXY
      _ = (p * w₁) ^ 2 := by rw [hw₁]
      _ = p ^ 2 * w₁ ^ 2 := by ring
  have hpyth2 : u₂ ^ 2 + v₂ ^ 2 = w₂ ^ 2 := by
    apply Nat.eq_of_mul_eq_mul_left hq2_pos
    calc q ^ 2 * (u₂ ^ 2 + v₂ ^ 2) = (q * u₂) ^ 2 + (q * v₂) ^ 2 := by ring
      _ = X ^ 2 + Z ^ 2 := by rw [← hu₂, ← hv₂]
      _ = e ^ 2 := hXZ
      _ = (q * w₂) ^ 2 := by rw [hw₂]
      _ = q ^ 2 * w₂ ^ 2 := by ring
  have hu₁_pos : 0 < u₁ := by nlinarith
  have hv₁_pos : 0 < v₁ := by nlinarith
  have hu₂_pos : 0 < u₂ := by nlinarith
  have hv₂_pos : 0 < v₂ := by nlinarith
  have hu₁_odd : u₁ % 2 = 1 := by
    have hmul : (p * u₁) % 2 = 1 := by rw [← hu₁]; exact hXodd
    rw [Nat.mul_mod] at hmul
    rcases Nat.mod_two_eq_zero_or_one p with hp | hp <;>
    rcases Nat.mod_two_eq_zero_or_one u₁ with hu | hu <;> simp_all
  have hu₂_odd : u₂ % 2 = 1 := by
    have hmul : (q * u₂) % 2 = 1 := by rw [← hu₂]; exact hXodd
    rw [Nat.mul_mod] at hmul
    rcases Nat.mod_two_eq_zero_or_one q with hq | hq <;>
    rcases Nat.mod_two_eq_zero_or_one u₂ with hu | hu <;> simp_all
  have hcop1 : Nat.Coprime u₁ v₁ := by
    have hmul : p * Nat.gcd u₁ v₁ = p * 1 := by
      calc p * Nat.gcd u₁ v₁ = Nat.gcd (p * u₁) (p * v₁) := (Nat.gcd_mul_left p u₁ v₁).symm
        _ = Nat.gcd X Y := by rw [← hu₁, ← hv₁]
        _ = p * 1 := by simp [p]
    exact Nat.eq_of_mul_eq_mul_left hp_pos hmul
  have hcop2 : Nat.Coprime u₂ v₂ := by
    have hmul : q * Nat.gcd u₂ v₂ = q * 1 := by
      calc q * Nat.gcd u₂ v₂ = Nat.gcd (q * u₂) (q * v₂) := (Nat.gcd_mul_left q u₂ v₂).symm
        _ = Nat.gcd X Z := by rw [← hu₂, ← hv₂]
        _ = q * 1 := by simp [q]
    exact Nat.eq_of_mul_eq_mul_left hq_pos hmul
  obtain ⟨a, b, hab, rfl, rfl, -⟩ := primitive_pyth_euclid hu₁_pos hv₁_pos hu₁_odd hcop1 hpyth1
  obtain ⟨m, n, hmn, rfl, rfl, -⟩ := primitive_pyth_euclid hu₂_pos hv₂_pos hu₂_odd hcop2 hpyth2
  have hpq_cop : Nat.Coprime p q := by
    rw [Nat.coprime_iff_gcd_eq_one]
    apply Nat.dvd_one.mp
    rw [← hprim]
    apply Nat.dvd_gcd
    · exact Nat.dvd_gcd (dvd_trans (Nat.gcd_dvd_left p q) (Nat.gcd_dvd_left X Y))
        (dvd_trans (Nat.gcd_dvd_left p q) (Nat.gcd_dvd_right X Y))
    · exact dvd_trans (Nat.gcd_dvd_right p q) (Nat.gcd_dvd_right X Z)
  have hpe : p * (a ^ 2 - b ^ 2) = q * (m ^ 2 - n ^ 2) := by rw [← hu₁, ← hu₂]
  obtain ⟨hpg, hqg⟩ := coprime_mul_eq_gcd hpq_cop hpe
  set U₁ := a ^ 2 - b ^ 2
  set V₁ := 2 * a * b
  set U₂ := m ^ 2 - n ^ 2
  set V₂ := 2 * m * n
  set g := Nat.gcd U₁ U₂
  have hg_pos : 0 < g := Nat.gcd_pos_of_pos_left U₂ hu₁_pos
  have hXg : X * g = U₁ * U₂ := by
    calc X * g = (p * U₁) * g := by rw [hu₁]
      _ = U₁ * (p * g) := by ring
      _ = U₁ * U₂ := by rw [hpg]
  have hYg : Y * g = V₁ * U₂ := by
    calc Y * g = (p * V₁) * g := by rw [hv₁]
      _ = V₁ * (p * g) := by ring
      _ = V₁ * U₂ := by rw [hpg]
  have hZg : Z * g = U₁ * V₂ := by
    calc Z * g = (q * V₂) * g := by rw [hv₂]
      _ = (q * g) * V₂ := by ring
      _ = U₁ * V₂ := by rw [hqg]
  have hXdiv : X = U₁ * U₂ / g := by rw [← hXg, Nat.mul_div_cancel X hg_pos]
  have hYdiv : Y = V₁ * U₂ / g := by rw [← hYg, Nat.mul_div_cancel Y hg_pos]
  have hZdiv : Z = U₁ * V₂ / g := by rw [← hZg, Nat.mul_div_cancel Z hg_pos]
  have hM : (V₁ * U₂) ^ 2 + (U₁ * V₂) ^ 2 = (g * f) ^ 2 := by
    rw [← hYg, ← hZg]
    calc (Y * g) ^ 2 + (Z * g) ^ 2 = g ^ 2 * (Y ^ 2 + Z ^ 2) := by ring
      _ = g ^ 2 * f ^ 2 := by rw [hYZ]
      _ = (g * f) ^ 2 := by ring
  exact ⟨a, b, m, n, hab, hmn, hXg, hYg, hZg, hXdiv, hYdiv, hZdiv, hM⟩

/-- **Uniqueness of the master tuple** for a given primitive Euler brick `(X, Y, Z)` with odd edge `X`
and fixed labelling of `(Y, Z)`. -/
theorem master_tuple_unique {X Y Z a₁ b₁ m₁ n₁ a₂ b₂ m₂ n₂ : ℕ}
    (_hXpos : 0 < X)
    (hab₁ : IsAdmissibleFiber a₁ b₁) (hmn₁ : IsAdmissibleFiber m₁ n₁)
    (hab₂ : IsAdmissibleFiber a₂ b₂) (hmn₂ : IsAdmissibleFiber m₂ n₂)
    (hX₁ : X * Nat.gcd (a₁ ^ 2 - b₁ ^ 2) (m₁ ^ 2 - n₁ ^ 2) = (a₁ ^ 2 - b₁ ^ 2) * (m₁ ^ 2 - n₁ ^ 2))
    (hY₁ : Y * Nat.gcd (a₁ ^ 2 - b₁ ^ 2) (m₁ ^ 2 - n₁ ^ 2) = (2 * a₁ * b₁) * (m₁ ^ 2 - n₁ ^ 2))
    (hZ₁ : Z * Nat.gcd (a₁ ^ 2 - b₁ ^ 2) (m₁ ^ 2 - n₁ ^ 2) = (a₁ ^ 2 - b₁ ^ 2) * (2 * m₁ * n₁))
    (hX₂ : X * Nat.gcd (a₂ ^ 2 - b₂ ^ 2) (m₂ ^ 2 - n₂ ^ 2) = (a₂ ^ 2 - b₂ ^ 2) * (m₂ ^ 2 - n₂ ^ 2))
    (hY₂ : Y * Nat.gcd (a₂ ^ 2 - b₂ ^ 2) (m₂ ^ 2 - n₂ ^ 2) = (2 * a₂ * b₂) * (m₂ ^ 2 - n₂ ^ 2))
    (hZ₂ : Z * Nat.gcd (a₂ ^ 2 - b₂ ^ 2) (m₂ ^ 2 - n₂ ^ 2) = (a₂ ^ 2 - b₂ ^ 2) * (2 * m₂ * n₂)) :
    a₁ = a₂ ∧ b₁ = b₂ ∧ m₁ = m₂ ∧ n₁ = n₂ := by
  have cop_uv : ∀ {a b : ℕ}, IsAdmissibleFiber a b → Nat.Coprime (a ^ 2 - b ^ 2) (2 * a * b) := by
    intro a b ⟨hb_pos, hb_lt, hcop, hpar⟩
    have hodd : (a ^ 2 - b ^ 2) % 2 = 1 := by
      have hle : b ^ 2 ≤ a ^ 2 := Nat.pow_le_pow_left hb_lt.le 2
      have hsq2 : ∀ t : ℕ, t ^ 2 % 2 = t % 2 := by
        intro t
        rw [sq, Nat.mul_mod]
        rcases Nat.mod_two_eq_zero_or_one t with ht | ht <;> simp [ht]
      have hadd : a ^ 2 = (a ^ 2 - b ^ 2) + b ^ 2 := by omega
      have hmod := congrArg (· % 2) hadd
      rw [Nat.add_mod, hsq2 a, hsq2 b] at hmod
      omega
    have h2 : Nat.Coprime (a ^ 2 - b ^ 2) 2 := by
      rw [Nat.coprime_two_right]; exact Nat.odd_iff.mpr hodd
    have ha : Nat.Coprime (a ^ 2 - b ^ 2) a := by
      rw [Nat.coprime_comm]
      have hsub : Nat.Coprime a (a ^ 2 - b ^ 2) ↔ Nat.Coprime a (b ^ 2) := by
        have hle : b ^ 2 ≤ a ^ 2 := Nat.pow_le_pow_left hb_lt.le 2
        constructor <;> intro hc
        · rw [Nat.coprime_iff_gcd_eq_one] at hc ⊢
          apply Nat.dvd_one.mp; rw [← hc]
          have hd1 : Nat.gcd a (b ^ 2) ∣ a := Nat.gcd_dvd_left _ _
          have hd2 : Nat.gcd a (b ^ 2) ∣ b ^ 2 := Nat.gcd_dvd_right _ _
          exact Nat.dvd_gcd hd1 (Nat.dvd_sub (dvd_trans hd1 (dvd_pow_self a two_ne_zero)) hd2)
        · rw [Nat.coprime_iff_gcd_eq_one] at hc ⊢
          apply Nat.dvd_one.mp; rw [← hc]
          set g := Nat.gcd a (a ^ 2 - b ^ 2)
          have hd1 : g ∣ a := Nat.gcd_dvd_left _ _
          have hd2 : g ∣ a ^ 2 - b ^ 2 := Nat.gcd_dvd_right _ _
          have hd3 : g ∣ a ^ 2 := dvd_trans hd1 (dvd_pow_self a two_ne_zero)
          have hadd : b ^ 2 = a ^ 2 - (a ^ 2 - b ^ 2) := by omega
          have hd4 : g ∣ b ^ 2 := by rw [hadd]; exact Nat.dvd_sub hd3 hd2
          exact Nat.dvd_gcd hd1 hd4
      exact hsub.mpr (hcop.pow_right 2)
    have hb : Nat.Coprime (a ^ 2 - b ^ 2) b := by
      rw [Nat.coprime_comm]
      have hle : b ^ 2 ≤ a ^ 2 := Nat.pow_le_pow_left hb_lt.le 2
      have hsub : Nat.Coprime b (a ^ 2 - b ^ 2) ↔ Nat.Coprime b (a ^ 2) := by
        constructor <;> intro hc
        · rw [Nat.coprime_iff_gcd_eq_one] at hc ⊢
          apply Nat.dvd_one.mp; rw [← hc]
          have hd1 : Nat.gcd b (a ^ 2) ∣ b := Nat.gcd_dvd_left _ _
          have hd2 : Nat.gcd b (a ^ 2) ∣ a ^ 2 := Nat.gcd_dvd_right _ _
          exact Nat.dvd_gcd hd1 (Nat.dvd_sub hd2 (dvd_trans hd1 (dvd_pow_self b two_ne_zero)))
        · rw [Nat.coprime_iff_gcd_eq_one] at hc ⊢
          apply Nat.dvd_one.mp; rw [← hc]
          set g := Nat.gcd b (a ^ 2 - b ^ 2)
          have hd1 : g ∣ b := Nat.gcd_dvd_left _ _
          have hd2 : g ∣ a ^ 2 - b ^ 2 := Nat.gcd_dvd_right _ _
          have hd3 : g ∣ b ^ 2 := dvd_trans hd1 (dvd_pow_self b two_ne_zero)
          have hadd : a ^ 2 = (a ^ 2 - b ^ 2) + b ^ 2 := by omega
          have hd4 : g ∣ a ^ 2 := by rw [hadd]; exact dvd_add hd2 hd3
          exact Nat.dvd_gcd hd1 hd4
      exact hsub.mpr (hcop.symm.pow_right 2)
    have h2a := h2.mul_right ha
    simpa [mul_assoc] using h2a.mul_right hb
  have ratio_eq : ∀ {u₁ v₁ u₂ v₂ : ℕ},
      0 < u₁ → 0 < u₂ → Nat.Coprime u₁ v₁ → Nat.Coprime u₂ v₂ →
      u₁ * v₂ = u₂ * v₁ → u₁ = u₂ ∧ v₁ = v₂ := by
    intro u₁ v₁ u₂ v₂ hu₁ hu₂ hc₁ hc₂ hmul
    have hd1 : u₁ ∣ u₂ := hc₁.dvd_of_dvd_mul_right ⟨v₂, hmul.symm⟩
    have hd2 : u₂ ∣ u₁ := hc₂.dvd_of_dvd_mul_right ⟨v₁, hmul⟩
    have hu : u₁ = u₂ := Nat.dvd_antisymm hd1 hd2
    subst hu
    have hv : v₁ = v₂ := Nat.eq_of_mul_eq_mul_left hu₁ hmul.symm
    exact ⟨rfl, hv⟩
  have hU_pos : ∀ {a b : ℕ}, IsAdmissibleFiber a b → 0 < a ^ 2 - b ^ 2 := by
    intro a b ⟨_, hlt, _, _⟩
    have : b ^ 2 < a ^ 2 := Nat.pow_lt_pow_left hlt two_ne_zero
    omega
  set U₁ := a₁ ^ 2 - b₁ ^ 2; set V₁ := 2 * a₁ * b₁
  set U₂ := m₁ ^ 2 - n₁ ^ 2; set V₂ := 2 * m₁ * n₁
  set U₁' := a₂ ^ 2 - b₂ ^ 2; set V₁' := 2 * a₂ * b₂
  set U₂' := m₂ ^ 2 - n₂ ^ 2; set V₂' := 2 * m₂ * n₂
  set g₁ := Nat.gcd U₁ U₂; set g₂ := Nat.gcd U₁' U₂'
  have hg₁_pos : 0 < g₁ := Nat.gcd_pos_of_pos_left U₂ (hU_pos hab₁)
  have hg₂_pos : 0 < g₂ := Nat.gcd_pos_of_pos_left U₂' (hU_pos hab₂)
  have hXY_eq : U₁ * V₁' = U₁' * V₁ := by
    have hmul : (U₁ * V₁') * (U₂ * U₂') = (U₁' * V₁) * (U₂ * U₂') := by
      calc (U₁ * V₁') * (U₂ * U₂') = (U₁ * U₂) * (V₁' * U₂') := by ring
        _ = (X * g₁) * (Y * g₂) := by rw [← hX₁, ← hY₂]
        _ = (X * g₂) * (Y * g₁) := by ring
        _ = (U₁' * U₂') * (V₁ * U₂) := by rw [hX₂, hY₁]
        _ = (U₁' * V₁) * (U₂ * U₂') := by ring
    exact Nat.eq_of_mul_eq_mul_right (mul_pos (hU_pos hmn₁) (hU_pos hmn₂)) hmul
  have hXZ_eq : U₂ * V₂' = U₂' * V₂ := by
    have hmul : (U₂ * V₂') * (U₁ * U₁') = (U₂' * V₂) * (U₁ * U₁') := by
      calc (U₂ * V₂') * (U₁ * U₁') = (U₁ * U₂) * (U₁' * V₂') := by ring
        _ = (X * g₁) * (Z * g₂) := by rw [← hX₁, ← hZ₂]
        _ = (X * g₂) * (Z * g₁) := by ring
        _ = (U₁' * U₂') * (U₁ * V₂) := by rw [hX₂, hZ₁]
        _ = (U₂' * V₂) * (U₁ * U₁') := by ring
    exact Nat.eq_of_mul_eq_mul_right (mul_pos (hU_pos hab₁) (hU_pos hab₂)) hmul
  obtain ⟨hU1eq, hV1eq⟩ := ratio_eq (hU_pos hab₁) (hU_pos hab₂) (cop_uv hab₁) (cop_uv hab₂) hXY_eq
  obtain ⟨hU2eq, hV2eq⟩ := ratio_eq (hU_pos hmn₁) (hU_pos hmn₂) (cop_uv hmn₁) (cop_uv hmn₂) hXZ_eq
  obtain ⟨ha, hb⟩ := primitive_pyth_euclid_unique hab₁ hab₂ hU1eq hV1eq
  obtain ⟨hm, hn⟩ := primitive_pyth_euclid_unique hmn₁ hmn₂ hU2eq hV2eq
  exact ⟨ha, hb, hm, hn⟩

/-- **Scaling lemma (Lemma 2.5):** dividing a perfect cuboid by `k = gcd(gcd(X, Y), Z)` produces
a primitive perfect cuboid with the same edge ratios. -/
theorem perfect_cuboid_scale_to_primitive {X Y Z d e f g : ℕ}
    (h : IsPerfectCuboid X Y Z d e f g) :
    ∃ k X' Y' Z' d' e' f' g' : ℕ,
      0 < k ∧
      X = k * X' ∧ Y = k * Y' ∧ Z = k * Z' ∧
      IsPerfectCuboid X' Y' Z' d' e' f' g' ∧
      Nat.gcd (Nat.gcd X' Y') Z' = 1 := by
  obtain ⟨⟨hX, hY, hZ, hXY, hXZ, hYZ⟩, hXYZ⟩ := h
  set k := Nat.gcd (Nat.gcd X Y) Z
  have hk_pos : 0 < k := Nat.gcd_pos_of_pos_left Z (Nat.gcd_pos_of_pos_left Y hX)
  have hkX : k ∣ X := dvd_trans (Nat.gcd_dvd_left _ _) (Nat.gcd_dvd_left X Y)
  have hkY : k ∣ Y := dvd_trans (Nat.gcd_dvd_left _ _) (Nat.gcd_dvd_right X Y)
  have hkZ : k ∣ Z := Nat.gcd_dvd_right _ _
  have hkd : k ∣ d := (Nat.pow_dvd_pow_iff two_ne_zero).mp (by
    rw [← hXY]; exact dvd_add (pow_dvd_pow_of_dvd hkX 2) (pow_dvd_pow_of_dvd hkY 2))
  have hke : k ∣ e := (Nat.pow_dvd_pow_iff two_ne_zero).mp (by
    rw [← hXZ]; exact dvd_add (pow_dvd_pow_of_dvd hkX 2) (pow_dvd_pow_of_dvd hkZ 2))
  have hkf : k ∣ f := (Nat.pow_dvd_pow_iff two_ne_zero).mp (by
    rw [← hYZ]; exact dvd_add (pow_dvd_pow_of_dvd hkY 2) (pow_dvd_pow_of_dvd hkZ 2))
  have hkg : k ∣ g := (Nat.pow_dvd_pow_iff two_ne_zero).mp (by
    rw [← hXYZ]
    exact dvd_add (dvd_add (pow_dvd_pow_of_dvd hkX 2) (pow_dvd_pow_of_dvd hkY 2))
      (pow_dvd_pow_of_dvd hkZ 2))
  obtain ⟨X', hXeq⟩ := hkX
  obtain ⟨Y', hYeq⟩ := hkY
  obtain ⟨Z', hZeq⟩ := hkZ
  obtain ⟨d', hdeq⟩ := hkd
  obtain ⟨e', heeq⟩ := hke
  obtain ⟨f', hfeq⟩ := hkf
  obtain ⟨g', hgeq⟩ := hkg
  have hk2 : 0 < k ^ 2 := pow_pos hk_pos 2
  have hX' : 0 < X' := by nlinarith
  have hY' : 0 < Y' := by nlinarith
  have hZ' : 0 < Z' := by nlinarith
  have hXY' : X' ^ 2 + Y' ^ 2 = d' ^ 2 := by
    apply Nat.eq_of_mul_eq_mul_left hk2
    calc k ^ 2 * (X' ^ 2 + Y' ^ 2) = (k * X') ^ 2 + (k * Y') ^ 2 := by ring
      _ = X ^ 2 + Y ^ 2 := by rw [← hXeq, ← hYeq]
      _ = d ^ 2 := hXY
      _ = (k * d') ^ 2 := by rw [hdeq]
      _ = k ^ 2 * d' ^ 2 := by ring
  have hXZ' : X' ^ 2 + Z' ^ 2 = e' ^ 2 := by
    apply Nat.eq_of_mul_eq_mul_left hk2
    calc k ^ 2 * (X' ^ 2 + Z' ^ 2) = (k * X') ^ 2 + (k * Z') ^ 2 := by ring
      _ = X ^ 2 + Z ^ 2 := by rw [← hXeq, ← hZeq]
      _ = e ^ 2 := hXZ
      _ = (k * e') ^ 2 := by rw [heeq]
      _ = k ^ 2 * e' ^ 2 := by ring
  have hYZ' : Y' ^ 2 + Z' ^ 2 = f' ^ 2 := by
    apply Nat.eq_of_mul_eq_mul_left hk2
    calc k ^ 2 * (Y' ^ 2 + Z' ^ 2) = (k * Y') ^ 2 + (k * Z') ^ 2 := by ring
      _ = Y ^ 2 + Z ^ 2 := by rw [← hYeq, ← hZeq]
      _ = f ^ 2 := hYZ
      _ = (k * f') ^ 2 := by rw [hfeq]
      _ = k ^ 2 * f' ^ 2 := by ring
  have hXYZ' : X' ^ 2 + Y' ^ 2 + Z' ^ 2 = g' ^ 2 := by
    apply Nat.eq_of_mul_eq_mul_left hk2
    calc k ^ 2 * (X' ^ 2 + Y' ^ 2 + Z' ^ 2)
        = (k * X') ^ 2 + (k * Y') ^ 2 + (k * Z') ^ 2 := by ring
      _ = X ^ 2 + Y ^ 2 + Z ^ 2 := by rw [← hXeq, ← hYeq, ← hZeq]
      _ = g ^ 2 := hXYZ
      _ = (k * g') ^ 2 := by rw [hgeq]
      _ = k ^ 2 * g' ^ 2 := by ring
  have hprim' : Nat.gcd (Nat.gcd X' Y') Z' = 1 := by
    have hmul : k * Nat.gcd (Nat.gcd X' Y') Z' = k * 1 := by
      calc k * Nat.gcd (Nat.gcd X' Y') Z'
          = Nat.gcd (k * Nat.gcd X' Y') (k * Z') := (Nat.gcd_mul_left k _ Z').symm
        _ = Nat.gcd (Nat.gcd (k * X') (k * Y')) (k * Z') := by rw [← Nat.gcd_mul_left]
        _ = Nat.gcd (Nat.gcd X Y) Z := by rw [← hXeq, ← hYeq, ← hZeq]
        _ = k * 1 := by simp [k]
    exact Nat.eq_of_mul_eq_mul_left hk_pos hmul
  exact ⟨k, X', Y', Z', d', e', f', g', hk_pos, hXeq, hYeq, hZeq,
    ⟨⟨hX', hY', hZ', hXY', hXZ', hYZ'⟩, hXYZ'⟩, hprim'⟩

/-- **Fiber-census reduction corollary:** every perfect cuboid (up to permuting its three edges)
has two edges in ratio `(m^2 - n^2) : 2*m*n` for some admissible fiber `(m, n)`.
In particular, if no perfect cuboid has two edges in ratio `(m^2 - n^2) : 2*m*n` for any
admissible fiber `(m, n)`, then no perfect cuboid exists. -/
theorem perfect_cuboid_has_admissible_fiber {X Y Z d e f g : ℕ}
    (h : IsPerfectCuboid X Y Z d e f g) :
    ∃ (X' Y' Z' d' e' f' g' m n : ℕ),
      IsPerfectCuboid X' Y' Z' d' e' f' g' ∧
      IsAdmissibleFiber m n ∧
      X' * (2 * m * n) = Z' * (m ^ 2 - n ^ 2) := by
  obtain ⟨k, X₁, Y₁, Z₁, d₁, e₁, f₁, g₁, -, -, -, -, hpc, hprim⟩ :=
    perfect_cuboid_scale_to_primitive h
  have hodd := primitive_euler_brick_unique_odd hpc.1 hprim
  rcases hodd with ⟨hXodd, -, -⟩ | ⟨-, hYodd, -⟩ | ⟨-, -, hZodd⟩
  · obtain ⟨a, b, m, n, _, hmn, hXg, _, hZg, _, _, _, _⟩ :=
      primitive_euler_brick_master_tuple hpc.1 hprim hXodd
    refine ⟨X₁, Y₁, Z₁, d₁, e₁, f₁, g₁, m, n, hpc, hmn, ?_⟩
    set g0 := Nat.gcd (a ^ 2 - b ^ 2) (m ^ 2 - n ^ 2)
    have hg_pos : 0 < g0 := by
      have hm_lt : n ^ 2 < m ^ 2 := Nat.pow_lt_pow_left hmn.2.1 two_ne_zero
      exact Nat.gcd_pos_of_pos_right _ (by omega)
    apply Nat.eq_of_mul_eq_mul_right hg_pos
    calc X₁ * (2 * m * n) * g0
        = (X₁ * g0) * (2 * m * n) := by ring
      _ = ((a ^ 2 - b ^ 2) * (m ^ 2 - n ^ 2)) * (2 * m * n) := by rw [hXg]
      _ = ((a ^ 2 - b ^ 2) * (2 * m * n)) * (m ^ 2 - n ^ 2) := by ring
      _ = (Z₁ * g0) * (m ^ 2 - n ^ 2) := by rw [← hZg]
      _ = Z₁ * (m ^ 2 - n ^ 2) * g0 := by ring
  · have hpc' : IsPerfectCuboid Y₁ X₁ Z₁ d₁ f₁ e₁ g₁ := by
      obtain ⟨⟨h1, h2, h3, h4, h5, h6⟩, h7⟩ := hpc
      exact ⟨⟨h2, h1, h3, by linarith, h6, h5⟩, by linarith⟩
    have hprim' : Nat.gcd (Nat.gcd Y₁ X₁) Z₁ = 1 := by rwa [Nat.gcd_comm Y₁ X₁]
    obtain ⟨a, b, m, n, _, hmn, hXg, _, hZg, _, _, _, _⟩ :=
      primitive_euler_brick_master_tuple hpc'.1 hprim' hYodd
    refine ⟨Y₁, X₁, Z₁, d₁, f₁, e₁, g₁, m, n, hpc', hmn, ?_⟩
    set g0 := Nat.gcd (a ^ 2 - b ^ 2) (m ^ 2 - n ^ 2)
    have hg_pos : 0 < g0 := by
      have hm_lt : n ^ 2 < m ^ 2 := Nat.pow_lt_pow_left hmn.2.1 two_ne_zero
      exact Nat.gcd_pos_of_pos_right _ (by omega)
    apply Nat.eq_of_mul_eq_mul_right hg_pos
    calc Y₁ * (2 * m * n) * g0
        = (Y₁ * g0) * (2 * m * n) := by ring
      _ = ((a ^ 2 - b ^ 2) * (m ^ 2 - n ^ 2)) * (2 * m * n) := by rw [hXg]
      _ = ((a ^ 2 - b ^ 2) * (2 * m * n)) * (m ^ 2 - n ^ 2) := by ring
      _ = (Z₁ * g0) * (m ^ 2 - n ^ 2) := by rw [← hZg]
      _ = Z₁ * (m ^ 2 - n ^ 2) * g0 := by ring
  · have hpc' : IsPerfectCuboid Z₁ Y₁ X₁ f₁ e₁ d₁ g₁ := by
      obtain ⟨⟨h1, h2, h3, h4, h5, h6⟩, h7⟩ := hpc
      exact ⟨⟨h3, h2, h1, by linarith, by linarith, by linarith⟩, by linarith⟩
    have hprim' : Nat.gcd (Nat.gcd Z₁ Y₁) X₁ = 1 := by
      calc Nat.gcd (Nat.gcd Z₁ Y₁) X₁ = Nat.gcd Z₁ (Nat.gcd Y₁ X₁) := Nat.gcd_assoc Z₁ Y₁ X₁
        _ = Nat.gcd (Nat.gcd Y₁ X₁) Z₁ := Nat.gcd_comm _ _
        _ = Nat.gcd (Nat.gcd X₁ Y₁) Z₁ := by rw [Nat.gcd_comm Y₁ X₁]
        _ = 1 := hprim
    obtain ⟨a, b, m, n, _, hmn, hXg, _, hZg, _, _, _, _⟩ :=
      primitive_euler_brick_master_tuple hpc'.1 hprim' hZodd
    refine ⟨Z₁, Y₁, X₁, f₁, e₁, d₁, g₁, m, n, hpc', hmn, ?_⟩
    set g0 := Nat.gcd (a ^ 2 - b ^ 2) (m ^ 2 - n ^ 2)
    have hg_pos : 0 < g0 := by
      have hm_lt : n ^ 2 < m ^ 2 := Nat.pow_lt_pow_left hmn.2.1 two_ne_zero
      exact Nat.gcd_pos_of_pos_right _ (by omega)
    apply Nat.eq_of_mul_eq_mul_right hg_pos
    calc Z₁ * (2 * m * n) * g0
        = (Z₁ * g0) * (2 * m * n) := by ring
      _ = ((a ^ 2 - b ^ 2) * (m ^ 2 - n ^ 2)) * (2 * m * n) := by rw [hXg]
      _ = ((a ^ 2 - b ^ 2) * (2 * m * n)) * (m ^ 2 - n ^ 2) := by ring
      _ = (X₁ * g0) * (m ^ 2 - n ^ 2) := by rw [← hZg]
      _ = X₁ * (m ^ 2 - n ^ 2) * g0 := by ring

/-- Anti-vacuity witness: Halcke's brick `(117, 44, 240)` is a primitive Euler brick with odd
edge `117` and master tuple `(a, b, m, n) = (11, 2, 8, 5)`. -/
theorem halcke_master_tuple_witness :
    IsEulerBrick 117 44 240 125 267 244 ∧
    Nat.gcd (Nat.gcd 117 44) 240 = 1 ∧
    IsAdmissibleFiber 11 2 ∧ IsAdmissibleFiber 8 5 ∧
    117 = (11 ^ 2 - 2 ^ 2) * (8 ^ 2 - 5 ^ 2) / Nat.gcd (11 ^ 2 - 2 ^ 2) (8 ^ 2 - 5 ^ 2) ∧
    44 = (2 * 11 * 2) * (8 ^ 2 - 5 ^ 2) / Nat.gcd (11 ^ 2 - 2 ^ 2) (8 ^ 2 - 5 ^ 2) ∧
    240 = (11 ^ 2 - 2 ^ 2) * (2 * 8 * 5) / Nat.gcd (11 ^ 2 - 2 ^ 2) (8 ^ 2 - 5 ^ 2) := by
  refine ⟨⟨by decide, by decide, by decide, by decide, by decide, by decide⟩, by decide,
    ⟨by decide, by decide, by decide, by decide⟩,
    ⟨by decide, by decide, by decide, by decide⟩,
    by decide, by decide, by decide⟩

end MasterTupleReduction

#print axioms MasterTupleReduction.primitive_euler_brick_unique_odd
#print axioms MasterTupleReduction.primitive_euler_brick_master_tuple
#print axioms MasterTupleReduction.master_tuple_unique
#print axioms MasterTupleReduction.perfect_cuboid_scale_to_primitive
#print axioms MasterTupleReduction.perfect_cuboid_has_admissible_fiber
#print axioms MasterTupleReduction.halcke_master_tuple_witness
