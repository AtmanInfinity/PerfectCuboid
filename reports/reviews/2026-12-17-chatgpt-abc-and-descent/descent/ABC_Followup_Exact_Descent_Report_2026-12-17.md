# Perfect cuboid follow-up — exact descent certificates
17 December 2026

## Findings

I screened 8,125 admissible master-tuple fibers with 151 <= m <= 250. The exact local 2-isogeny screen produced 127 certificates of rank zero and torsion order four for the E3 quotient. Each certificate passed a separately written verifier. Under Peschmann's Theorem 4.5(a), these certificates rule out a perfect cuboid on the corresponding fibers. The mathematical connection to that theorem depends on the preprint's reduction. These are additional rows beyond the inspected repository's m<=150 census. I have not established priority over other publications or public computations.

| Range | Fibers tested | Rank-zero, torsion-four certificates |
| --- | ---: | ---: |
| 101–150, control | 2,542 | 42 |
| 151–200 | 3,574 | 68 |
| 201–250 | 4,551 | 59 |

All 42 control certificates agree with the repository's rank-zero records. Across all 2,542 control fibers the computed rank upper bound never fell below the repository's recorded lower bound. The repository reports 370 rank-zero cases in this range using a stronger descent. This screen is deliberately incomplete. A nonzero upper bound does not imply positive rank, and an uncertified fiber is not excluded.

## Method

Use U=m²-n², V=2mn, W=m²+n². Peschmann's E3 has the quartic model

    y² = (V²w²+4U²)(W²w²+4U²).

Its rational point (w,y)=(0,4U²) gives the following birational model. Put s=4U², A=V²W² and B=s(V²+W²). For w≠0 set

    X0 = 2s(y+s)/w²
    Y0 = (X0²-4s²A)w/(2s)
    x = (X0+B)/s
    y_new = Y0/(2U)³.

The equation becomes

    E0': y_new² = x[x²-2(V²+W²)x+U⁴].

Indeed Y0²=(X0+B)(X0²-4s²A), and (V²-W²)²=U⁴. The inverse is rational generically, so the smooth genus-one curves are isomorphic after choosing origins.

Use its 2-isogenous partner

    E0: y² = x[x²+(V²+W²)x+V²W²].

For E: y²=x(x²+ax+b), the standard 2-isogeny descent map alpha takes values in Q*/Q*². Its image is represented by signed squarefree divisors d of b. A necessary condition for d is a rational solution of

    N² = d u⁴ + a u²v² + (b/d)v⁴.

Here u,v are coprime integers, not both zero. The isogenous curve has a'=-2a, b'=a²-4b. The rank formula is 2^rank = |im alpha| |im alpha'| / 4. For E0' all real x-coordinates are nonnegative because its cubic roots are 0,(W-V)²,(W+V)², so only positive d need be tested there.

The screen enumerates all relevant squarefree classes. A class is removed only if its quartic has no primitive projective solution modulo a specified power of 2 or modulo p² for an odd prime p. For odd p, the code checks each affine residue and infinity. A nonzero square modulo p permits a lift, as does a simple zero. At a singular zero the polynomial's value modulo p² must vanish for a lift with N divisible by p. This suffices to detect the claimed obstructions; it is not a complete local-solubility algorithm. The remaining classes bound the two image sizes from above. Product 4 gives rank zero.

For torsion, the verifier recounts points at four distinct primes of good reduction, using prime-to-p torsion injectivity to bound each prime-primary part. It also checks WV is nonsquare. On E0', a rational point of order four would halve a rational point of order two. The only possible root to halve is the largest, whose differences from the other roots are (W+V)² and 4WV. The latter is nonsquare. Thus there is no rational 4-torsion. Together with the reduction bounds and the four rational 2-torsion points, this gives torsion order four for the certificates.

### Example

For (m,n)=(151,2), the allowed classes on E0 are {-3443555,-1,1,3443555} and on E0' are {1}. The product of upper bounds is 4. At primes 7, 11, 13, 19 the verified group orders on E0' are 8, 8, 16, 16. The absence of rational 4-torsion reduces the torsion bound to 4. The bundled certificate lists a modular obstruction for every excluded class.

## Verification and limits

The standalone verifier reads the certificates and independently enumerates squarefree classes, checks each obstruction and recounts the finite-field groups. It does not import the screening implementation. All 169 certificates, including the 42 controls, passed. The verifier and its mathematical argument have not been checked in Lean. The certificate tests use exact integers.

No ABC hypothesis is needed for these descent calculations. This route was chosen after the ABC quality score failed to predict rank-zero fibers. The screen does not decide the remaining 7,998 fibers in the extension range. It does not certify a perfect cuboid or solve the general problem. The reference theorem and structural reduction remain external mathematical dependencies. A separate literature or repository comparison is needed before claiming any of the 127 rows as first discoveries.

## Reproduction

Python 3, standard library only. In the extracted directory run

    python3 two_isogeny_screen.py --start 101 --end 150 --out screen_full_m101_150.csv
    python3 two_isogeny_screen.py --start 151 --end 200 --out screen_m151_200.csv
    python3 two_isogeny_screen.py --start 201 --end 250 --out screen_m201_250.csv
    python3 make_certificates.py
    python3 verify_certificates.py

The CSV files contain all tested fibers and their rank upper bounds. A blank torsion bound means it was not computed. The JSON files contain the exclusion witnesses for rank-zero/torsion-four rows. The screen's candidate flag has the precise meaning given in the method above.

## Sources

- [Peschmann, Theorem 4.5(a), arXiv:2604.28072](https://arxiv.org/html/2604.28072v1)
- [SageMath documentation for 2-isogeny descent](https://doc.sagemath.org/html/en/reference/arithmetic_curves/sage/schemes/elliptic_curves/descent_two_isogeny.html)
- Silverman and Tate, Rational Points on Elliptic Curves, Chapter III, for 2-isogeny descent.
- [Repository baseline](https://github.com/AtmanInfinity/PerfectCuboid/tree/6f663c4469517c6d7f9f71292fbb03e1bc3c3f7a)
