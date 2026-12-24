# Certified non-vanishing of L(E, 1)

Used by `src/lcert` (C program `lcert.c` with a Python wrapper) and `src/lcert_census.py`.

## Statement used

Let E/Q have conductor N and root number +1, and let a_n be the coefficients of its L-series.
Then (Cremona [cremona1997, §2.11])

  L(E, 1) = 2 Σ_{n ≥ 1} (a_n / n) q^n,  q = exp(−2π / √N).

If L(E, 1) ≠ 0, then E(Q) has rank 0: E is modular [bcdt2001], and for modular curves with
L(E, 1) ≠ 0 the rank is 0 by Gross–Zagier [grosszagier1986] and Kolyvagin [kolyvagin1988].

## Error bounds

Write q = exp(−2π/√N). The caller computes Qd = ⌊q·2⁶³⌋ by exact rational arithmetic (below), so the dyadic
number q_d = Qd/2⁶³ satisfies q_d ≤ q < q_d + 2⁻⁶³, and passes Qd to the program. The program
forms Ŝ ≈ S_d = 2 Σ_{n ≤ B} (a_n / n) q_dⁿ and A ≈ Σ_{n ≤ B} |2 a_n q_dⁿ / n| in long double, with
q_dⁿ built by repeated multiplication. Then

  |L(E, 1) − Ŝ| ≤ T + R,

and the curve is certified only when |Ŝ| > T + R.

- **Tail T.** |a_p| ≤ 2√p (Hasse) and multiplicativity give |a_n| ≤ d(n)√n, and d(n) ≤ 2√n,
  so |a_n| ≤ 2n. Hence |2 Σ_{n > B} (a_n / n) qⁿ| ≤ 4 q^{B+1} / (1 − q) ≤ 4 q_h^{B+1} / (1 − q_h)
  with q_h = (Qd + 1)/2⁶³ > q. T is this last number, bounded above exactly (below).
- **Rounding R.** The program refuses to run unless long double has a 64-bit significand (unit
  roundoff u = 2⁻⁶⁴), rounding is to nearest, 1/8 ≤ q_d < 1 and B ≤ 4 · 10⁹. Under these conditions
  (standard model, Higham [higham2002, ch. 3–4]):
  each computed term is the exact term times (1 + θ), |θ| ≤ γ_{n+2} (n products for q_dⁿ, one
  division, one product; 2a_n is exact); the recursive sum adds at most γ_{B−1} Σ|terms|; and
  replacing q by q_d changes the n-th term by at most 16 n u (1 + 17 n u) of its size, since
  0 ≤ q − q_d < 2u and q ≥ 1/8. Together this is at most 18 (B + 2) u A (1 + 10⁻⁸), since
  (B + 2) u < 2.2 · 10⁻¹⁰ and 17 B u < 3.7 · 10⁻⁹ for B ≤ 4 · 10⁹. The program uses
  R = 32 (B + 2) u A, plus allowances for the last printed digit of Ŝ and A. The relative-error
  argument needs every q_dⁿ and every term to be a normal number, so the program also refuses to
  print a sum unless q_d^B ≥ 2⁶⁴ · LDBL_MIN; since |2a_n/n| ≥ 2/B, every non-zero term is then
  normal, and a partial sum that cancels into the subnormal range is computed exactly.

### Computing a_p

By default the a_p come from `src/lcert/apgen.c`, which is much faster than PARI's `ellap` above
2³¹ (PARI switches method there). For p = 2, 3 and the primes dividing the discriminant of the
minimal model, a_p is taken from PARI. For the other primes below 10⁴, a_p = −Σ_x χ(x³ + Ax + B) is
counted directly, with A = −27c₄, B = −54c₆, a model isomorphic to E over Q. For larger good p:

- #E(F_p) = p + 1 − a with a² ≤ 4p (Hasse), and t | #E(F_p) where t = #E(Q)_tors, because reduction
  modulo a good odd prime is injective on torsion of order prime to p [silverman2009, VII.3.1]. The
  quadratic twist has p + 1 + a points and full 2-torsion, so 4 | p + 1 + a.
- When the short model's 2-torsion is rational (x³ + Ax + B = (x − e₁)(x − e₂)(x − e₃) with
  integers eᵢ, true for every curve tested so far), #E(F_p) is also known modulo 8. Over any field
  of characteristic other than 2, a point P is in 2E(K) exactly when x(P) − e₁, x(P) − e₂ and
  x(P) − e₃ are all squares [zarhin2016, introduction; there attributed to Knapp, *Elliptic
  Curves*, Theorem 4.2]. With E[2] rational, 8 divides #E(F_p) exactly when some (eᵢ, 0) is
  halvable (then there is a point of order 4); otherwise the 2-part is (Z/2)² and #E(F_p) ≡ 4
  (mod 8). Three quadratic-residue symbols of eᵢ − eⱼ decide this, and the twist by a non-square d
  has roots d·eᵢ, so its symbols are the opposite ones. Every candidate a then satisfies a
  congruence modulo 8 on E and on the twist, which halves the search interval for torsion-4 curves.
  If the inputs ever contradicted the rational torsion (8 | #E with no halvable point), the program
  reports failure rather than guess.
- Points need no square root: for a random x₀ with f₀ = x₀³ + Ax₀ + B ≠ 0, the point (x₀f₀, f₀²)
  lies on y² = x³ + Af₀²x + Bf₀³. That curve is E when f₀ is a square mod p and the quadratic twist
  when it is not (all non-square twists are isomorphic over F_p); Euler's criterion tells which.
- For such random points on E and on the twist, baby-step giant-step lists **every** a in the Hasse
  interval that satisfies the congruence and annihilates the point. The true a is in every such
  list, so it is in their intersection; the program stops when exactly one a is left. If that does
  not happen within 64 points it reports failure, and the driver recomputes the whole sum from
  PARI's a_p instead (nothing from the failed attempt is used).

So every a_p used is proved by the theorem above together with an exhaustive search, not taken
from a heuristic. `tests/test_apgen.py` compares it with PARI on all primes up to 2 · 10⁵ and on
ranges near 10⁸, 2 · 10⁹ and 4 · 10⁹ for several curves; before use it was also compared on all
primes up to 2 · 10⁶ for nine curves, again after each speed change. The speed changes (mixed
affine–Jacobian additions, the square-root-free points above, an exact ⌊2√p⌋, c₄ and c₆ reduced from
base-10⁹ limbs, a search table reused without clearing, signed-digit scalar multiplication,
the modulo-8 congruence above, preferring the curve whose order is known modulo the larger number,
`-O3`)
changed no output. The driver compiles each C program from a snapshot of its source taken when the
process starts, under a name that carries the source's hash, so a running census never picks up a
later, untested edit.

For the largest sums (from 2.6 · 10⁹ terms, which the census runs one at a time to stay within
memory), two apgen processes count the primes below and above a split point at the same time; the
upper ones go to a temporary file that is passed to lcert.c after the lower ones, so lcert.c reads
the same a_p in the same order and its output is the same (`tests/test_lcert.py`). The split point
balances the measured time per prime; on an idle machine a 6 · 10⁷-term sum took 11.6–11.9 s
instead of 20.2–20.9 s.

### Exact bounds for Qd and T

`lcert.bounds` uses no floating point and no library transcendental function. π is enclosed by
Machin's formula π = 16 arctan(1/5) − 4 arctan(1/239), each arctangent by its alternating series
with the error below the next term (width under 10⁻⁸⁰). √N is enclosed by an integer square root at
scale 10⁸⁰. These give x_lo ≤ 2π/√N ≤ x_hi, rounded outward to multiples of 2⁻³²⁰, and e^{−x} is
enclosed by its Taylor polynomial of degree 60 plus or minus the Lagrange remainder x⁶¹/61!. Qd is
the floor of 2⁶³ times the lower end; the code fails if the upper end reaches (Qd + 1)/2⁶³, so
q_d ≤ q < q_h holds exactly. q_h^{B+1} is bounded above by square-and-multiply in 256-bit fixed
point with every product rounded up, and T = 4 · that bound / (1 − q_h) is an exact fraction.

The sum itself has no calls to `exp` or other library functions, so the bound does not depend on
how a C library rounds them. `lcert_census.py` first tries B with T ≤ 1 and keeps that sum if it
already certifies (a larger valid bound is still a valid bound); otherwise it uses B with T ≤ 10⁻³.
Each data row records its own B, T and R.

## Inputs

a_p for p ≤ B come from PARI's `ellap` (bad primes included: a_p ∈ {−1, 0, 1}). The program checks
the Hasse bound for every a_p, rebuilds a_{p^k} by the usual recursion (a_{p^k} = a_p^k at bad p),
and a_n multiplicatively.

## Checks

`tests/test_lcert_exact_bounds.py`: the exact enclosures bracket PARI's value of q at 200 digits, the
directed power is an upper bound, and every certified row in `data/lvalues/` still certifies with the
exact T. `tests/test_lcert.py`: the published value of L(11a1, 1); agreement with PARI's `ellL1` on 14a1,
15a1, 27a1, 36a1 and a cuboid pair curve; 389a1 (rank 2) is not certified; root number −1 is refused.

**How strong the a_p checks are.** `tools/mutate_apgen.py` changes `src/lcert/apgen.c` in one place at a
time (an operator swapped or a small constant moved by one; 678 such changes in the code) and runs each
version on three curves with torsion 4, 8 and 16, with and without the roots of the short model and
with the torsion hint lowered, on all primes up to 1.1 × 10⁶ and a window near 2 × 10⁹, plus seven
arguments it must refuse. On 2026-12-23, 432 of the 678 changes were caught (wrong a_p, a refusal,
a crash or a timeout). Of the 246 that were not, 151 are in code whose role is to allocate, retry,
fail or parse rather than to compute a value (buffer and segment sizes 62, retries and failure paths 59, argument handling 23,
the random choice of points 6, hash-table bookkeeping 1), and 95 lie in arithmetic or search code. Many of these touch cases that the inputs never reach
(for example `u ≥ P` versus `u > P` in the Montgomery reduction differs only when u equals P). The tool
prints each surviving change, for a closer look. This measures the tests; it is not a proof: the
correctness of apgen rests on the argument above and on the comparison with PARI and Sagebrush
(`src/ap_crosscheck.py`).

## History

Rows computed before 2026-12-18 used `expl` for each term and an allowance of 10⁻¹² Σ|terms|, which
is far above the real rounding error but not a proved bound. All certified rows were recomputed
with the bounds above (see the review in `reports/reviews/2026-12-17T2349-chatgpt-independent-review/`).

On 2026-12-22 an external review
(`reports/reviews/2026-12-22T0145-chatgpt-review-r021-lvalues/`) found that Qd and T had been
computed with PARI at 80 digits plus a margin, which is not a proved enclosure, and that the rounding
argument did not exclude underflow. Both are now proved as above; every stored certified row was
checked again with the exact T (`tests/test_lcert_exact_bounds.py`), and the review checked the
seven curves of Cycle 17 independently.

## Limits

The program builds a_n segment by segment (2¹⁸ integers at a time) from the small primes up to
max(√B, 30) and their prime-power values, and keeps a_p only for the larger primes, in a mod-30
wheel of 32-bit integers (about 1.07 bytes per term); |a_n| ≤ d(n)√n < 1.3 · 10⁸ < 2³¹ for n ≤ 4 · 10⁹
(d(n) ≤ 1,920 there, the most being at the highly composite 3,491,888,400) is checked as
it goes. The terms are added in the same order with the same operations as before, so the output is
unchanged; the driver streams the a_p range by range. B = 10⁹ needs about 1.1 GB in all, so two
curves fit in 8 GB at once. Since 2026-12-22 (commit `ebe76c3`) stored tail and rounding bounds are
rounded upward to binary64; rows summed before that store them rounded to nearest, so a stored bound can
be one unit in the last place below the exact one (438 of the 1,329 rows of `data/lvalues/lcert*.csv`,
found by the review of 2026-12-23). So the certificates do not rest on the stored bounds:
`tests/test_lcert_exact_bounds.py` rechecks every stored certificate against the exact tail bound,
recomputed by `lcert.bounds`, and the stored rounding bound plus one unit in the last place.
The rounding argument covers B ≤ 4 · 10⁹ (raised from 10⁹ in Cycle 18, when the memory allowed it;
n then still fits in an unsigned 32-bit integer), so curves that need more terms are refused before
any work. B = 4 · 10⁹ needs about 4.3 GB.

The a_p come from PARI and are not checked independently. The cost grows like √N: about a minute
for N ≈ 10¹⁴, out of reach for the curves E_2b (N ≈ 10¹⁷–10¹⁹).
