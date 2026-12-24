# Checked a_p: certificates for the coefficients of the L-value sums

Status: **implemented as a check on samples.** The checker is in
[`lean/apcheck/`](../../lean/apcheck/README.md) and is used on samples of primes and on all small
primes, not on every prime of a long sum (it takes about 8.5 ms per prime near 10⁹). Nothing here
changes a result: every a_p used by `src/lcert` comes from `src/lcert/apgen.c` (proved by the
argument in [certified-l-values.md](certified-l-values.md#computing-a_p), tested against PARI and
Sagebrush) or from PARI. This note specifies how each a_p can have a machine-checked proof.

## Idea

Keep the fast C program as the *finder*. For each prime p it also writes a short certificate.
A small checker, proved correct once in Lean 4, accepts a certificate only if it proves the
claimed a_p. This needs no proof about the C program.

For a prime p of good reduction, the certificate is a point P on the reduction E mod p and the
claimed count N = p + 1 − a_p, with the prime factors of N. The checker confirms that:

1. P is on the curve, and N · P = O;
2. (N/q) · P ≠ O for each prime q | N after the factors of N that P does not need are removed, so
   the remaining divisor m is the exact order of P;
3. m divides N, and N − m and N + m both lie outside the Hasse interval
   (x − p − 1)² ≤ 4p.

Lagrange's theorem (m divides #E(F_p)) and Hasse's bound then leave N as the only possible count.

## What already exists

- **The soundness theorem.** verified-lcalc [wilson2026] proves exactly this check sound:
  `pointOrderTraceCheck_sound` (file `VerifiedLmfdb/Verification/EllipticCurve/SparsePointCount.lean`)
  concludes that the L-series coefficient of the curve over Q at p equals the claimed a_p. Its
  `frobeniusTrace_of_point_order` combines the order of a point with Hasse's bound, which it imports
  from TauCeti (`TauCeti.AlgebraicGeometry.EllipticCurve.HasseBound`, `WeierstrassCurve.hasse_bound`).
  MIT licence. Pinned versions: Lean v4.37.0-rc1, TauCeti `e0e414ce57522ba17560057ad0d7f2edab91bf0c`,
  Mathlib `31ce06eaadf4a200c0e1407c5f10953cf606b8f8`.
- **Fast arithmetic tied to Mathlib's group law.** hex-ecpp-theory [hexecpp2026] proves that its
  executable affine point arithmetic represents Mathlib's points (`add_rep` in
  `HexECPPTheory/Reduction.lean`, `replayBits_rep` in `HexECPPTheory/Soundness.lean`). Apache 2.0.
- **Coverage.** On 46,568 sample primes for each of three test curves ((172, 143) uw, (109, 84) e₋,
  (101, 4) e_tr; ranges starting at 10⁵, 10⁸ and 10⁹), the group exponent of E(F_p) was always
  above 4√p. So one point on E itself suffices there, and no twist is needed. Small primes, where
  this can fail, are counted directly.

## Work to do

1. **Certificates** (C, done): `src/lcert/apcert.c` reads apgen's a_p and writes `p x y a` per
   prime, with (x, y) a point on the integral model mod p whose order isolates p + 1 − a, the
   input of verified-lcalc's check. Tested against PARI (`tests/test_apcert.py`); on three curves
   and nine ranges up to 4 · 10⁹ every certificate passed, and only 14 to 22 primes below 3 · 10⁵
   per curve had none (those go to direct counting). Not yet tuned: 20 to 120 µs per prime.
2. **Lean environment** (done; the package is `lean/apcheck/`, with its own pins): Lean v4.37.0-rc1 with verified-lcalc
   at commit `38ab3f3` as a Lake dependency, using the prebuilt Mathlib and TauCeti files; about
   10 GB, and 4.6 minutes to build the imported modules. Native code for a runnable checker took
   about 10 more minutes.
3. **First measurement** (done): verified-lcalc's `pointOrderTraceCheck`, compiled, with a primality
   test of p, accepted all 9,677 of our certificates for two curves ((109, 84) e₋ and (172, 143) uw)
   on ranges near 10⁴, 10⁶, 10⁹ and 4 · 10⁹, and rejected a certificate with a wrong a_p. It took
   0.75 to 2.6 ms per prime, about a hundred times our C counter: enough for spot checks of
   thousands of primes per curve, not yet for whole sums (about 5 · 10⁷ primes for 10⁹ terms).
   Near 10⁹ the primality test of p took 156 µs and factoring N 82 µs of the 3,162 µs per prime, so
   about 90% is the point arithmetic (affine, with an inverse at each step, in general-purpose
   numbers). That decides step 4: projective (Jacobian) formulas with no inverses, on 64-bit words,
   proved to agree with Mathlib's Jacobian formulas, whose agreement with the group law Mathlib
   already proves.

   Progress (`lean/apcheck/`): runnable Jacobian doubling, addition and
   scalar multiplication over any field, proved to give the group law (`toAffine_add'`,
   `smul'_spec`), and a checker `fastCheck` proved to return exactly what `pointOrderTraceCheck`
   returns (`fastCheck_eq`), so verified-lcalc's soundness theorem applies to it. Only Lean's three
   standard axioms are used. It accepts the same certificates and rejects a wrong a_p, but is 5 to 9
   times slower than verified-lcalc's check (7 to 27 ms per prime): Mathlib's symmetric addition
   formulas use many more multiplications than the usual ones, and the arithmetic is still general
   purpose. Points must be stored as triples, since closures recompute entries (exponential time).
   Then: residues modulo p < 2³² in 64-bit words, made a commutative ring whose map to ZMod p is a
   proved injective ring homomorphism (`toZMod_injective`); the point operations proved to commute
   with injective ring maps (`map_smul3`); and `wordCheck`, the check with its point tests on words,
   proved to return what `fastCheck` returns (`wordCheck_eq`, so `wordCheck_sound`). It is 3 times
   faster than `fastCheck` (8.5 ms per prime near 10⁹) but still about 4 times slower than
   verified-lcalc's check: the point code is generic over rings, so compiled words are boxed and
   every operation allocates, and the symmetric formulas are long.
   Next: a monomorphic word version of the point operations and the cheaper standard formulas,
   each proved equal to the current ones.
4. **Fast checker**: 64-bit modular arithmetic and point operations, proved equal to Mathlib's
   (following hex-ecpp-theory), and primality of the factors q of N (Hex's verified certificates,
   or trial division by a checked table of primes up to 65,536).
5. **The prime list**: a checked sieve, so that the primes up to B are exactly the ones certified.
6. **Runs and spot checks**: check every certificate of each curve that excludes a fiber; replay a
   random sample in the Lean kernel (slow, but trusts no compiler).

Trusted base of the compiled checker: the Lean kernel and compiler, Lean's standard axioms, and the
statements of the imported theorems (to be read). Scope: this checks a_p only; the sum in
`src/lcert/lcert.c` remains proved on paper and tested.
