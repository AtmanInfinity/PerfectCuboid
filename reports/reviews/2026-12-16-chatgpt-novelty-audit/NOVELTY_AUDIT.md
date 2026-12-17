# Perfect Cuboid novelty audit

## Scope and result

Audited AtmanInfinity/PerfectCuboid at commit 69207c3fe6c7e5b3c2e6859b43f9af6458f15559, result R-009. The input contains all 2,542 admissible pairs with 101 <= m <= 150. The repository reports 370 E3 rank-zero, torsion-four cases.

An independent full 2-descent implementation certifies rank zero and torsion four for 52 of those 370. A separate certificate verifier checked all 52. The other 318 have 2-Selmer upper bounds too large for this method to establish rank zero. Their bounds are 2 for 246 cases, 4 for 71 cases and 6 for one case. This does not disprove the repository's claims. No additional E3 rank-zero case outside the 370 was certified by this audit.

These are computational certificates for particular fibers using an existing method. They establish an extension beyond Peschmann's stated m <= 100 range. They do not establish worldwide priority, a new general theorem, or a solution of the perfect cuboid problem. Other authors may have excluded the same fibers by other methods.

## Reproduce

Use Python 3.10 or newer, with assertions enabled. No external packages are required.

    python3 novelty_audit.py
    python3 verify_certificates.py
    python3 controls.py

The first command regenerates audit_all.csv, certified.csv and certificates.jsonl. The second independently checks the local witnesses, global squareclass enumeration, good-reduction counts and torsion test. The third compares against Peschmann's published E3/ellrank cases. The latter includes cases requiring stronger methods, so a larger 2-Selmer bound is expected.

## Method

Put U=m²-n², V=2mn, W=m²+n². Peschmann's E3 is the smooth projective model of

    y²=(V²w²+4U²)(W²w²+4U²).

It is birational over the rationals to

    Y²=X(X-(m-n)^4)(X-(m+n)^4).

For verification, set a=V²W², b=4U²(V²+W²), d=4U². For w != 0 let
X=(2d(y+d)/w²+b)/(4U²) and
Y=((2d(y+d)/w²)²-4ad²)w/(2d*8U³).
The identities follow by substitution, using W²=U²+V². The map extends on the smooth projective curves.

The Kummer map sends an ordinary point to the squareclasses of X, X-B, X-A, with B=(m-n)^4 and A=(m+n)^4. At a root the zero coordinate is replaced by the product of the two nonzero differences. A global class has squarefree representatives supported respectively on primes dividing AB, B(A-B), A(A-B). Its first coordinate is positive, and the other two have equal sign. These are necessary conditions.

At each prime dividing 2AB(A-B), the code exhibits local Kummer images using torsion points or integer X with X(X-B)(X-A) a local square. The image has size 8 over Q_2 and 4 over Q_p for odd p, since the curve has full rational 2-torsion. The witnessed subgroup attains that size, so it is the full local image. The verifier enumerates all globally possible classes and checks membership in each local image. For the 52 certificates exactly four survive. Since |E(Q)/2E(Q)| = 4*2^rank, rank is zero.

The verifier also counts points at odd primes of good reduction. The gcd of the counts is a power of two, and none of the three nonzero rational 2-torsion points is divisible by two. Thus rational torsion has order four.

The genus-three curve H in Peschmann's notation maps to E3 by w=t-1/t, with y the suitably rescaled hyperelliptic coordinate. The map has degree two. Four rational points on E3 permit at most eight rational points on H. The eight known degenerate points already account for this bound. This is Peschmann's torsion-intersection argument, applied to the certified pairs.

## Files

- novelty_audit.py generates the complete descent audit.
- verify_certificates.py verifies certificates independently of the generator.
- certificates.jsonl contains the 52 local witnesses and reduction counts.
- certified.csv lists the 52 certified pairs.
- audit_all.csv contains upper bounds for all 2,542 pairs. A positive upper bound does not establish positive rank.
- census.json and excluded.csv are the original repository inputs, renamed for convenience.
- prior.csv is the Peschmann companion dataset used by controls.py.

## Provenance

AtmanInfinity/PerfectCuboid at the commit above, data/fiber_census_m101_150.json and data/excluded_fibers_m101_150.csv. Their SHA-256 values are respectively

    7611e0ca9026b22ef62e095877daa94062bffd31f4d6811162208b6ef7ea1fb6
    e3afe06ab6536ae7597c571a2d36a1178c10b50007961ba7b80bf0285a34c472

Original repository data are attributed to AtmanInfinity/PerfectCuboid under its stated CC BY 4.0 data license.

René Peschmann, A torsion-intersection proof of perfect-cuboid nonexistence on 1072 explicit master-tuple fibers, https://arxiv.org/abs/2604.28072 . The paper gives the method, the stated m <= 100 bound and the eight degenerate points. Companion data https://github.com/renpe/euler-brick-obstructions/blob/main/paper3/data/proven_fibers.csv .

Ricky Cipollini, Elimination of René Peschmann's 968 Remaining Hard Fibers for the Perfect Cuboid Problem, https://arxiv.org/abs/2609.14526 . Its stated range is m <= 100. The preprint's more delicate arguments warrant independent scrutiny.

Benedict H. Gross, Lectures on the BSD Conjecture, Appendix B, https://people.math.harvard.edu/~gross/preprints/lectures-pcmi.pdf . Background on full 2-descent and local Kummer conditions.

A search of other publicly available projects found work on different parametrizations and restricted subfamilies. In particular https://github.com/weiqi-kids/perfect-cuboid-problem and https://github.com/nkc-daiki/perfect-cuboid-chabauty use other methods or parameter ranges. No exhaustive priority search or equivalence classification was completed.

## Recommended repository changes

Add the actual generation script, exact software versions, per-fiber rank and torsion certificates, and the source commit for every input. Separate the 52 independently certified cases from the 318 requiring stronger evidence. Replace the unqualified novelty label with a scoped statement about the extension and the literature searched. Preserve Peschmann's attribution for the method. Do not mark a general theorem as new without a proof and a prior-art comparison.
