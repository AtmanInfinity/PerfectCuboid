# Certified non-vanishing of L(E, 1)

Used by `src/lcert` (C program `lcert.c` with a Python wrapper) and `src/lcert_census.py`.

## Statement used

Let E/Q have conductor N and root number +1, and let a_n be the coefficients of its L-series.
Then (Cremona, *Algorithms for modular elliptic curves*, 2nd ed., §2.11)

  L(E, 1) = 2 Σ_{n ≥ 1} (a_n / n) q^n,  q = exp(−2π / √N).

If L(E, 1) ≠ 0, then E(Q) has rank 0 (modularity, with Gross–Zagier and Kolyvagin).

## Error bounds

The program sums the first B terms, S = 2 Σ_{n ≤ B} (a_n / n) q^n.

- **Tail.** |a_p| ≤ 2√p (Hasse) and multiplicativity give |a_n| ≤ d(n)√n, and d(n) ≤ 2√n,
  so |a_n| ≤ 2n. Hence |2 Σ_{n > B} (a_n / n) q^n| ≤ 4 Σ_{n > B} q^n = 4 q^{B+1} / (1 − q).
  B is chosen so this is at most 10⁻³.
- **Rounding.** The sum is formed in long double (unit roundoff about 5·10⁻²⁰) with compensated
  summation. The program allows 10⁻¹² · Σ |terms|, far above the actual rounding error.

The program prints CERTIFIED_NONZERO only when |S| exceeds the sum of both bounds; then
|L(E, 1)| > 0.

## Inputs

a_p for p ≤ B come from PARI's `ellap` (bad primes included: a_p ∈ {−1, 0, 1}). The program checks
the Hasse bound for every a_p, rebuilds a_{p^k} by the usual recursion (a_{p^k} = a_p^k at bad p),
and a_n multiplicatively.

## Checks

`tests/test_lcert.py`: the published value of L(11a1, 1); agreement with PARI's `ellL1` on 14a1,
15a1, 27a1, 36a1 and a cuboid pair curve; 389a1 (rank 2) is not certified; root number −1 is refused.

## Limits

The a_p come from PARI and are not checked independently. The cost grows like √N: about a minute
for N ≈ 10¹⁴, out of reach for the curves E_2b (N ≈ 10¹⁷–10¹⁹).
