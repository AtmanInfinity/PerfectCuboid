/-
Residues modulo a prime p < 2^32 stored in a 64-bit word, with operations proved to match `ZMod p`.
Products of two residues are below 2^64, so `UInt64` multiplication followed by `%` is exact.
Part of the checked a_p certificates (docs/math/ap-certificates.md).
-/
module

public import Mathlib.Data.ZMod.Basic
public import Mathlib.Algebra.Ring.InjSurj

@[expose] public section

namespace APCheck

/-- A residue modulo `p`, as a 64-bit word below `p`. -/
structure Word (p : ℕ) where
  val : UInt64
  lt : val.toNat < p

variable {p : ℕ}

/-- The residue a word stands for. -/
def Word.toZMod (a : Word p) : ZMod p := (a.val.toNat : ZMod p)

theorem Word.ext' {a b : Word p} (h : a.val = b.val) : a = b := by
  cases a; cases b; simp_all

theorem toNat_modulus (hp : p < 2 ^ 32) : (UInt64.ofNat p).toNat = p := by
  rw [UInt64.toNat_ofNat']; exact Nat.mod_eq_of_lt (by omega)

theorem prod_lt (hp : p < 2 ^ 32) (a b : Word p) : a.val.toNat * b.val.toNat < 2 ^ 64 := by
  have h1 : a.val.toNat < 2 ^ 32 := by have := a.lt; omega
  have h2 : b.val.toNat < 2 ^ 32 := by have := b.lt; omega
  calc a.val.toNat * b.val.toNat < 2 ^ 32 * 2 ^ 32 := Nat.mul_lt_mul'' h1 h2
    _ = 2 ^ 64 := rfl

/-- Multiplication: exact because both factors are below p < 2^32. -/
def Word.mul (hp : p < 2 ^ 32) (a b : Word p) : Word p :=
  ⟨a.val * b.val % UInt64.ofNat p, by
    rw [UInt64.toNat_mod, toNat_modulus hp]
    exact Nat.mod_lt _ (by have := a.lt; omega)⟩

theorem Word.toNat_mul (hp : p < 2 ^ 32) (a b : Word p) :
    (Word.mul hp a b).val.toNat = a.val.toNat * b.val.toNat % p := by
  simp only [Word.mul, UInt64.toNat_mod, UInt64.toNat_mul, toNat_modulus hp,
    Nat.mod_eq_of_lt (prod_lt hp a b)]

theorem Word.toZMod_mul (hp : p < 2 ^ 32) (a b : Word p) :
    (Word.mul hp a b).toZMod = a.toZMod * b.toZMod := by
  simp only [Word.toZMod, Word.toNat_mul, ZMod.natCast_mod, Nat.cast_mul]

section Ring

variable [hp : Fact (p < 2 ^ 32)] [NeZero p]

theorem pos : 0 < p := Nat.pos_of_ne_zero (NeZero.ne p)

/-- The word of `n mod p`. -/
def Word.ofNat (n : ℕ) : Word p :=
  ⟨UInt64.ofNat (n % p), by
    rw [UInt64.toNat_ofNat']
    have := Nat.mod_lt n (pos (p := p)); rw [Nat.mod_eq_of_lt (by have := hp.out; omega)]; exact this⟩

theorem Word.toNat_ofNat (n : ℕ) : (Word.ofNat (p := p) n).val.toNat = n % p := by
  simp only [Word.ofNat, UInt64.toNat_ofNat']
  exact Nat.mod_eq_of_lt (by have := Nat.mod_lt n (pos (p := p)); have := hp.out; omega)

theorem Word.toZMod_ofNat (n : ℕ) : (Word.ofNat (p := p) n).toZMod = n := by
  simp only [Word.toZMod, Word.toNat_ofNat, ZMod.natCast_mod]

/-- Addition: the sum is below 2^33, so no overflow. -/
def Word.add (a b : Word p) : Word p :=
  ⟨(a.val + b.val) % UInt64.ofNat p, by
    rw [UInt64.toNat_mod, toNat_modulus hp.out]; exact Nat.mod_lt _ pos⟩

theorem Word.toNat_add (a b : Word p) : (Word.add a b).val.toNat = (a.val.toNat + b.val.toNat) % p := by
  have := a.lt; have := b.lt; have := hp.out
  simp only [Word.add, UInt64.toNat_mod, UInt64.toNat_add, toNat_modulus hp.out]
  rw [Nat.mod_eq_of_lt (by omega : a.val.toNat + b.val.toNat < 2 ^ 64)]

/-- Negation: p - a, reduced (so that -0 = 0). -/
def Word.neg (a : Word p) : Word p :=
  ⟨(UInt64.ofNat p - a.val) % UInt64.ofNat p, by
    rw [UInt64.toNat_mod, toNat_modulus hp.out]; exact Nat.mod_lt _ pos⟩

theorem Word.toNat_neg (a : Word p) : (Word.neg a).val.toNat = (p - a.val.toNat) % p := by
  have := a.lt; have := hp.out
  simp only [Word.neg, UInt64.toNat_mod, toNat_modulus hp.out]
  rw [UInt64.toNat_sub_of_le _ _ (by rw [UInt64.le_iff_toNat_le, toNat_modulus hp.out]; omega),
    toNat_modulus hp.out]

instance : Zero (Word p) := ⟨Word.ofNat 0⟩
instance : One (Word p) := ⟨Word.ofNat 1⟩
instance : Add (Word p) := ⟨Word.add⟩
instance : Mul (Word p) := ⟨Word.mul hp.out⟩
instance : Neg (Word p) := ⟨Word.neg⟩
instance : Sub (Word p) := ⟨fun a b => Word.add a (Word.neg b)⟩
instance : NatCast (Word p) := ⟨Word.ofNat⟩
instance : IntCast (Word p) := ⟨fun z => if 0 ≤ z then Word.ofNat z.toNat else Word.neg (Word.ofNat (-z).toNat)⟩
instance : SMul ℕ (Word p) := ⟨fun n a => Word.ofNat n * a⟩
instance : SMul ℤ (Word p) := ⟨fun z a => (z : Word p) * a⟩
instance : Pow (Word p) ℕ := ⟨fun a n => npowRec n a⟩
instance : DecidableEq (Word p) := fun a b =>
  decidable_of_iff (a.val = b.val) ⟨Word.ext', fun h => h ▸ rfl⟩

theorem toZMod_injective : Function.Injective (Word.toZMod (p := p)) := by
  intro a b h
  apply Word.ext'
  have h' := (ZMod.natCast_eq_natCast_iff' _ _ _).mp h
  rw [Nat.mod_eq_of_lt a.lt, Nat.mod_eq_of_lt b.lt] at h'
  exact UInt64.toNat_inj.mp h'

theorem toZMod_add (a b : Word p) : (a + b).toZMod = a.toZMod + b.toZMod := by
  show (Word.add a b).toZMod = _
  simp only [Word.toZMod, Word.toNat_add, ZMod.natCast_mod, Nat.cast_add]

theorem toZMod_neg (a : Word p) : (-a).toZMod = -a.toZMod := by
  show (Word.neg a).toZMod = _
  have := a.lt
  simp only [Word.toZMod, Word.toNat_neg, ZMod.natCast_mod]
  rw [Nat.cast_sub this.le, ZMod.natCast_self, zero_sub]

theorem toZMod_intCast (z : ℤ) : ((z : Word p)).toZMod = z := by
  show (if 0 ≤ z then Word.ofNat z.toNat else Word.neg (Word.ofNat (-z).toNat)).toZMod = _
  split_ifs with h
  · rw [Word.toZMod_ofNat, ← Int.cast_natCast, Int.toNat_of_nonneg h]
  · rw [show (Word.neg (Word.ofNat (-z).toNat)).toZMod = -(Word.ofNat (p := p) (-z).toNat).toZMod from
      toZMod_neg _, Word.toZMod_ofNat]
    have : ((-z).toNat : ℤ) = -z := Int.toNat_of_nonneg (by omega)
    rw [show (((-z).toNat : ℕ) : ZMod p) = ((((-z).toNat : ℕ) : ℤ) : ZMod p) from (Int.cast_natCast _).symm,
      this, Int.cast_neg, neg_neg]

/-- Residues in words form a commutative ring, isomorphic to `ZMod p` through `toZMod`. -/
instance : CommRing (Word p) :=
  Function.Injective.commRing Word.toZMod toZMod_injective
    (by show (Word.ofNat 0).toZMod = 0; rw [Word.toZMod_ofNat, Nat.cast_zero])
    (by show (Word.ofNat 1).toZMod = 1; rw [Word.toZMod_ofNat, Nat.cast_one])
    toZMod_add (fun a b => Word.toZMod_mul hp.out a b) toZMod_neg
    (fun a b => by show (Word.add a (Word.neg b)).toZMod = _
                   rw [show (Word.add a (Word.neg b)) = a + -b from rfl, toZMod_add, toZMod_neg, sub_eq_add_neg])
    (fun n a => by show (Word.mul hp.out (Word.ofNat n) a).toZMod = _
                   rw [Word.toZMod_mul, Word.toZMod_ofNat, nsmul_eq_mul])
    (fun z a => by show (Word.mul hp.out (z : Word p) a).toZMod = _
                   rw [Word.toZMod_mul, toZMod_intCast, zsmul_eq_mul])
    (fun a n => by
      show (npowRec n a).toZMod = _
      induction n with
      | zero => show (Word.ofNat 1).toZMod = _; rw [Word.toZMod_ofNat, Nat.cast_one, pow_zero]
      | succ n ih => rw [npowRec, pow_succ, ← ih]; exact Word.toZMod_mul hp.out _ _)
    Word.toZMod_ofNat toZMod_intCast

/-- The ring isomorphism's forward map, as a ring homomorphism. -/
def toZModHom : Word p →+* ZMod p where
  toFun := Word.toZMod
  map_one' := by show (Word.ofNat 1).toZMod = 1; rw [Word.toZMod_ofNat, Nat.cast_one]
  map_mul' a b := Word.toZMod_mul hp.out a b
  map_zero' := by show (Word.ofNat 0).toZMod = 0; rw [Word.toZMod_ofNat, Nat.cast_zero]
  map_add' := toZMod_add

end Ring

end APCheck

#print axioms APCheck.Word.toZMod_mul
#print axioms APCheck.toZMod_injective
