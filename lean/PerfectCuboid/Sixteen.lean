/-
Does a Perfect Cuboid Exist? — Cycle 3, task F2 (core Lean 4, no Mathlib).
Theorem: in every PRIMITIVE Euler brick (gcd(a,b,c) = 1), some edge is divisible by 16.
Hence the same holds for every primitive perfect cuboid.

Proof idea (2-adic):
 1. Not all edges are even (primitivity).
 2. If x is odd and x²+y² = z², then 4 ∣ y        (squares mod 16).
    So the two other edges are both ≡ 0 mod 4.
 3. If 4 ∣ b, 4 ∣ c and b²+c² = f², write b = 4p, c = 4q.
    Then f² = 16(p²+q²), so 4 ∣ f, f = 4r, and p²+q² = r².
 4. In any Pythagorean triple one leg is ≡ 0 mod 4  (squares mod 16),
    so 4 ∣ p or 4 ∣ q, i.e. 16 ∣ b or 16 ∣ c.
Note: a plain residue check modulo 16, 32 or 64 cannot see this (Cycle 1, FR-002),
because step 3 divides the whole triple by 4 before step 4 is applied.
-/
module

@[expose] public section

set_option maxRecDepth 100000

def IsEulerBrick (a b c d e f : Nat) : Prop :=
  0 < a ∧ 0 < b ∧ 0 < c ∧ a^2 + b^2 = d^2 ∧ a^2 + c^2 = e^2 ∧ b^2 + c^2 = f^2

def IsPerfectCuboid (a b c d e f g : Nat) : Prop :=
  0 < a ∧ 0 < b ∧ 0 < c ∧
  a^2 + b^2 = d^2 ∧ a^2 + c^2 = e^2 ∧ b^2 + c^2 = f^2 ∧
  a^2 + b^2 + c^2 = g^2

theorem sq_mod16 (n : Nat) :
    n^2 % 16 = 0 ∨ n^2 % 16 = 1 ∨ n^2 % 16 = 4 ∨ n^2 % 16 = 9 := by
  rw [Nat.pow_mod]
  have key : ∀ m, m < 16 →
      (m^2 % 16 = 0 ∨ m^2 % 16 = 1 ∨ m^2 % 16 = 4 ∨ m^2 % 16 = 9) := by decide
  exact key _ (Nat.mod_lt _ (by decide))

/-- step 4: one leg of any Pythagorean triple is divisible by 4 (local form) -/
theorem local_pyth4 : ∀ x y : Fin 16,
    ((x.val^2 + y.val^2) % 16 = 0 ∨ (x.val^2 + y.val^2) % 16 = 1 ∨
     (x.val^2 + y.val^2) % 16 = 4 ∨ (x.val^2 + y.val^2) % 16 = 9) →
    x.val % 4 = 0 ∨ y.val % 4 = 0 := by
  decide

theorem pyth_four {x y z : Nat} (h : x^2 + y^2 = z^2) : 4 ∣ x ∨ 4 ∣ y := by
  have hx : x^2 % 16 = (x % 16)^2 % 16 := Nat.pow_mod x 2 16
  have hy : y^2 % 16 = (y % 16)^2 % 16 := Nat.pow_mod y 2 16
  have r : ((x % 16)^2 + (y % 16)^2) % 16 = z^2 % 16 := by omega
  have k := local_pyth4 ⟨x % 16, Nat.mod_lt _ (by decide)⟩ ⟨y % 16, Nat.mod_lt _ (by decide)⟩
    (by simp only; rw [r]; exact sq_mod16 z)
  simp only at k
  rcases k with k | k
  · exact Or.inl (Nat.dvd_of_mod_eq_zero (by omega))
  · exact Or.inr (Nat.dvd_of_mod_eq_zero (by omega))

/-- step 2: an odd leg forces the other leg to be divisible by 4 (local form) -/
theorem local_odd_leg : ∀ x y : Fin 16, x.val % 2 = 1 →
    ((x.val^2 + y.val^2) % 16 = 0 ∨ (x.val^2 + y.val^2) % 16 = 1 ∨
     (x.val^2 + y.val^2) % 16 = 4 ∨ (x.val^2 + y.val^2) % 16 = 9) →
    y.val % 4 = 0 := by
  decide

theorem odd_leg_four {x y z : Nat} (hx : x % 2 = 1) (h : x^2 + y^2 = z^2) : 4 ∣ y := by
  have ex : x^2 % 16 = (x % 16)^2 % 16 := Nat.pow_mod x 2 16
  have ey : y^2 % 16 = (y % 16)^2 % 16 := Nat.pow_mod y 2 16
  have r : ((x % 16)^2 + (y % 16)^2) % 16 = z^2 % 16 := by omega
  have k := local_odd_leg ⟨x % 16, Nat.mod_lt _ (by decide)⟩ ⟨y % 16, Nat.mod_lt _ (by decide)⟩
    (by simp only; omega) (by simp only; rw [r]; exact sq_mod16 z)
  simp only at k
  exact Nat.dvd_of_mod_eq_zero (by omega)

theorem sq_zero16_four (n : Nat) (h : n^2 % 16 = 0) : 4 ∣ n := by
  rw [Nat.pow_mod] at h
  have key : ∀ m, m < 16 → m^2 % 16 = 0 → m % 4 = 0 := by decide
  have := key _ (Nat.mod_lt _ (by decide)) h
  exact Nat.dvd_of_mod_eq_zero (by omega)

/-- step 3 + 4 -/
theorem four_four {b c f : Nat} (hb : 4 ∣ b) (hc : 4 ∣ c) (h : b^2 + c^2 = f^2) :
    16 ∣ b ∨ 16 ∣ c := by
  obtain ⟨p, rfl⟩ := hb
  obtain ⟨q, rfl⟩ := hc
  simp only [Nat.mul_pow, Nat.reducePow] at h
  have hf : 4 ∣ f := sq_zero16_four f (by omega)
  obtain ⟨r, rfl⟩ := hf
  simp only [Nat.mul_pow, Nat.reducePow] at h
  have h' : p^2 + q^2 = r^2 := by omega
  rcases pyth_four h' with ⟨s, rfl⟩ | ⟨s, rfl⟩
  · exact Or.inl ⟨s, by omega⟩
  · exact Or.inr ⟨s, by omega⟩

theorem primitive_euler_brick_sixteen {a b c d e f : Nat}
    (h : IsEulerBrick a b c d e f) (hp : Nat.gcd (Nat.gcd a b) c = 1) :
    16 ∣ a ∨ 16 ∣ b ∨ 16 ∣ c := by
  obtain ⟨-, -, -, h1, h2, h3⟩ := h
  have hnot : ¬ (2 ∣ a ∧ 2 ∣ b ∧ 2 ∣ c) := by
    intro ⟨ha, hb, hc⟩
    have := Nat.dvd_gcd (Nat.dvd_gcd ha hb) hc
    rw [hp] at this
    omega
  rcases Nat.mod_two_eq_zero_or_one a with ha | ha
  · rcases Nat.mod_two_eq_zero_or_one b with hb | hb
    · have hc : c % 2 = 1 := by
        rcases Nat.mod_two_eq_zero_or_one c with hc | hc
        · exact absurd ⟨Nat.dvd_of_mod_eq_zero ha, Nat.dvd_of_mod_eq_zero hb,
            Nat.dvd_of_mod_eq_zero hc⟩ hnot
        · exact hc
      have h4a := odd_leg_four (y := a) hc (by omega : c^2 + a^2 = e^2)
      have h4b := odd_leg_four (y := b) hc (by omega : c^2 + b^2 = f^2)
      rcases four_four h4a h4b h1 with k | k
      · exact Or.inl k
      · exact Or.inr (Or.inl k)
    · have h4a := odd_leg_four (y := a) hb (by omega : b^2 + a^2 = d^2)
      have h4c := odd_leg_four hb h3
      rcases four_four h4a h4c h2 with k | k
      · exact Or.inl k
      · exact Or.inr (Or.inr k)
  · have h4b := odd_leg_four ha h1
    have h4c := odd_leg_four ha h2
    rcases four_four h4b h4c h3 with k | k
    · exact Or.inr (Or.inl k)
    · exact Or.inr (Or.inr k)

theorem primitive_perfect_cuboid_sixteen {a b c d e f g : Nat}
    (h : IsPerfectCuboid a b c d e f g) (hp : Nat.gcd (Nat.gcd a b) c = 1) :
    16 ∣ a ∨ 16 ∣ b ∨ 16 ∣ c := by
  obtain ⟨h0, h0', h0'', h1, h2, h3, -⟩ := h
  exact primitive_euler_brick_sixteen ⟨h0, h0', h0'', h1, h2, h3⟩ hp

#print axioms primitive_euler_brick_sixteen
#print axioms primitive_perfect_cuboid_sixteen
