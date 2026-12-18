# Face exclusion from a rank-zero pair curve

This note records the elementary argument behind the fiber exclusions in the results ledger.
It is classical in substance (compare de Grey, Gibbs and Helm,
[arXiv:2401.06784](https://arxiv.org/abs/2401.06784), section 7.1.3); it is written out here
so that the results do not depend on an unreviewed preprint.

## Statement

Let U, V, W be positive integers with U² + V² = W². Let (A, B) be one of the pairs
(U, V), (U, W), (V, W), and let E_AB be the Jacobian of the quartic

    Q_AB:  z² = (t² + A²)(t² + B²).

If E_AB(Q) has rank 0 and torsion subgroup of order 4, then no perfect cuboid has two
edges in ratio U : V.

## Proof

1. Suppose a perfect cuboid has edges a = kU, b = kV and c, with k > 0 rational, and put
   t = c / k ≠ 0. Then t² + U², t² + V² and t² + W² are rational squares, because
   b² + c², a² + c² and a² + b² + c² = k²(W² + t²) are squares of rational numbers.
   Hence, for each pair (A, B), (t² + A²)(t² + B²) is a square, and Q_AB has a rational
   point with t ≠ 0.
2. Q_AB has four rational points with t = 0 or t = ∞: (0, AB), (0, −AB), and the two
   points at infinity, which are rational because the leading coefficient 1 is a square.
   These four points are distinct.
3. Q_AB is a smooth curve of genus 1 with a rational point, so it is isomorphic over Q to
   its Jacobian E_AB. Therefore |Q_AB(Q)| = |E_AB(Q)| = 4.
4. So the four points of step 2 are all the rational points of Q_AB, and none has t ≠ 0,
   contradicting step 1. ∎

## Relation to Peschmann's curve E3

For U = m² − n², V = 2mn, W = m² + n², the Jacobian of Q_VW is the curve E3 of Peschmann
(arXiv:2604.28072), y² = x(x − (m − n)⁴)(x − (m + n)⁴). This was checked by comparing
minimal models on 60 random fibers with 101 ≤ m ≤ 150. Every fiber that the ledger records
as excluded by E3 (rank 0, torsion 4) is therefore excluded by this argument alone.

## Dependencies

The argument uses only the standard facts that a genus-1 curve with a rational point is
isomorphic to its Jacobian, and the rank and torsion computations themselves. Rank 0 is
established either by 2-descent (PARI `ellrank`, or the exact certificates in
`reports/reviews/2026-12-17-chatgpt-abc-and-descent/descent/`) or by L(E, 1) ≠ 0 together with
the theorems of Gross–Zagier [grosszagier1986] and Kolyvagin [kolyvagin1988], with modularity [bcdt2001].

## The genus-2 quotient and its two elliptic curves

These curves and facts are known: E_2b is de Grey, Gibbs and Helm's curve EF2 and E_2a is the
curve of their Theorem 2 ([arXiv:2401.06784](https://arxiv.org/abs/2401.06784)); see
`reports/literature/2026-12-17-novelty-review-r012-r014.md`.

A perfect cuboid as in step 1 also gives a rational point with t ≠ 0 on the genus-2 curve
w² = (t² + U²)(t² + V²)(t² + W²). This curve maps to two elliptic curves of the form
E_pqr: Y² = (X + p)(X + q)(X + r):

- E_2a, with (p, q, r) = (U², V², W²), through X = t², Y = w;
- E_2b, with (p, q, r) = (V²W², U²W², U²V²), through X = (UVW / t)², Y = U²V²W² w / t³.

Both identities were checked symbolically in PARI. In each case the image point has X equal to
a nonzero rational square. So if E_pqr(Q) has rank 0 and none of its torsion points has X equal
to a nonzero rational square, there is no perfect cuboid with two edges in ratio U : V.

E_2a never gives an exclusion in our data: on all 898 fibers checked its torsion has order 4
(only the points with Y = 0), so the point (0, UVW) has infinite order and the rank is at least 1.

## E_2b: rank 0 alone is enough

The torsion structure below is classical: E_2b is isomorphic to y² = x(x + U⁴)(x + V⁴), whose
torsion is Z/2 × Z/8 (K. Ono, Acta Arith. 1996; D. S. Kubert, Proc. London Math. Soc. 1976). The
same lemma is formalized in yachi/lean-playground PR #27. It is written out here for completeness.

A rational point on E_2b that comes from a perfect cuboid has X, X + V²W², X + U²W² and
X + U²V² all squares: X = (UVW/t)², and X + V²W² = V²W²(t² + U²)/t², and similarly for the other
two. On a curve Y² = (X − e₁)(X − e₂)(X − e₃) with rational e_i, a point whose X − e_i are all
squares lies in 2E(Q) (the standard 2-descent criterion). So the point lies in 2E_2b(Q).

For every fiber, E_2b(Q) contains the point Q₈ = (VW·UW + VW·UV + UW·UV, (VW + UW)(VW + UV)(UW + UV))
of order 8, with 2Q₈ = (0, ±U²V²W²) and 4Q₈ = (−U²V², 0); together with T = (−V²W², 0) it
generates a subgroup Z/2 × Z/8. These are identities of rational functions in m and n, checked
by `src/e2b_torsion.py`. Since 4Q₈ ≠ T, the subgroup is Z/2 × Z/8, which by Mazur's theorem [mazur1977] is
the whole torsion subgroup. Hence 2·E_2b(Q)_tors = {O, 2Q₈, 4Q₈, 6Q₈}, whose X-coordinates are
∞, 0, −U²V² and 0: none is a nonzero square.

Therefore, for every fiber: **if E_2b(Q) has rank 0, the fiber contains no perfect cuboid.**
No torsion check is needed fiber by fiber.
