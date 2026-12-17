---
layout: page
title: Results
permalink: /results.html
---

Every result of the project, with its status. Generated from [`results/ledger.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/results/ledger.json); updated 2026-12-17.

Status tags are explained in [docs/program.md](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/program.md#status-tags).

| ID | Result | Status | New? |
| --- | --- | --- | --- |
| R-001 | The Halcke brick is an Euler brick but not a perfect cuboid | `PROVED-LEAN` | known |
| R-002 | Every Euler brick has two edges divisible by 3, and edges divisible by 5 and 11 | `PROVED-LEAN` | known |
| R-003 | Every Euler brick has an edge divisible by 9 | `PROVED-LEAN` | known |
| R-004 | Every primitive Euler brick has an edge divisible by 16 | `PROVED-LEAN` | known |
| R-005 | Divisibility conditions for perfect cuboids: 7, 13, 17, 19, 29, 37 | `PROVED-LEAN` | known |
| R-006 | Korec: the space diagonal has no prime factor of the form 4k+3 | `PROVED-LEAN` | known |
| R-007 | All primitive Euler bricks with odd edge below one million; none is perfect | `COMPUTATIONAL` | reproduction |
| R-008 | Fiber census, m ≤ 100: E3 rank-zero test by 2-descent (reproduction) | `COMPUTATIONAL` | reproduction |
| R-009 | Fiber census, 101 ≤ m ≤ 150: 370 fibers ruled out by 2-descent | `COMPUTATIONAL` | extension |
| R-010 | Fiber census, m ≤ 100: 468 more fibers ruled out by the L-value test (reproduction) | `COMPUTATIONAL` | reproduction |
| R-011 | Fiber census, 101 ≤ m ≤ 150: 682 more fibers ruled out by the L-value test | `COMPUTATIONAL` | extension |

## R-001: The Halcke brick is an Euler brick but not a perfect cuboid

The oldest known Euler brick (Halcke, 1719) has whole-number face diagonals, but its space diagonal is not a whole number.

**Statement.** (44,117,240) has face diagonals 125, 244, 267; 44²+117²+240² = 73225 is not a perfect square.

**Status:** `PROVED-LEAN`
  
**Sources:** P. Halcke, Deliciae Mathematicae, 1719
  
**Produced by:** Claude (Anthropic)
  
**Scope:** Classical results. Comparable Lean 4 formalizations already exist in yachi/lean-playground (GitHub, pull requests #3 and #5, October 2026); ours were written independently.
  
**Files:** [`lean/PerfectCuboid/HalckeBrick.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/HalckeBrick.lean)
  
**Submitted to:** <https://github.com/google-deepmind/formal-conjectures/pull/10686>

## R-002: Every Euler brick has two edges divisible by 3, and edges divisible by 5 and 11

In any brick with whole-number face diagonals, two sides are multiples of 3, one side is a multiple of 5, and one side is a multiple of 11.

**Statement.** If a²+b², a²+c², b²+c² are squares, then 3 divides two of a, b, c, and 5 and 11 each divide at least one.

**Status:** `PROVED-LEAN`
  
**Sources:** W. Sierpiński, Pythagorean Triangles, 1962, p. 106; M. Kraitchik, Scripta Math. 11 (1945)
  
**Produced by:** Claude (Anthropic)
  
**Scope:** Classical results. Comparable Lean 4 formalizations already exist in yachi/lean-playground (GitHub, pull requests #3 and #5, October 2026); ours were written independently.
  
**Files:** [`lean/PerfectCuboid/EulerBrickCore.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/EulerBrickCore.lean)
  
**Submitted to:** <https://github.com/google-deepmind/formal-conjectures/pull/10686>

## R-003: Every Euler brick has an edge divisible by 9

In any brick with whole-number face diagonals, some side is a multiple of 9.

**Statement.** If a²+b², a²+c², b²+c² are squares, then 9 divides one of a, b, c.

**Status:** `PROVED-LEAN`
  
**Sources:** M. Kraitchik, Scripta Math. 11 (1945)
  
**Produced by:** Claude (Anthropic)
  
**Scope:** Classical results. Comparable Lean 4 formalizations already exist in yachi/lean-playground (GitHub, pull requests #3 and #5, October 2026); ours were written independently.
  
**Files:** [`lean/PerfectCuboid/EulerBrickCore.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/EulerBrickCore.lean), [`lean/PerfectCuboid/Nine.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/Nine.lean)

## R-004: Every primitive Euler brick has an edge divisible by 16

In any brick with whole-number face diagonals and no common factor, some side is a multiple of 16.

**Statement.** If gcd(a,b,c)=1 and a²+b², a²+c², b²+c² are squares, then 16 divides one of a, b, c.

**Status:** `PROVED-LEAN`
  
**Sources:** M. Kraitchik, Scripta Math. 11 (1945)
  
**Produced by:** Claude (Anthropic)
  
**Scope:** Classical results. Comparable Lean 4 formalizations already exist in yachi/lean-playground (GitHub, pull requests #3 and #5, October 2026); ours were written independently.
  
**Files:** [`lean/PerfectCuboid/Sixteen.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/Sixteen.lean)

## R-005: Divisibility conditions for perfect cuboids: 7, 13, 17, 19, 29, 37

Any perfect cuboid would need sides (or diagonals) that are multiples of several specific prime numbers.

**Statement.** In a perfect cuboid: 7 and 19 each divide an edge; 13 divides an edge or the space diagonal; 17, 29 and 37 each divide one of the seven lengths.

**Status:** `PROVED-LEAN`
  
**Sources:** M. Kraitchik, Scripta Math. 11 (1945)
  
**Produced by:** Claude (Anthropic)
  
**Scope:** Classical results. Comparable Lean 4 formalizations already exist in yachi/lean-playground (GitHub, pull requests #3 and #5, October 2026); ours were written independently.
  
**Files:** [`lean/PerfectCuboid/Div3.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/Div3.lean), [`lean/PerfectCuboid/Div5.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/Div5.lean), [`lean/PerfectCuboid/Div7.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/Div7.lean), [`lean/PerfectCuboid/Div11.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/Div11.lean), [`lean/PerfectCuboid/Div13.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/Div13.lean), [`lean/PerfectCuboid/Div17.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/Div17.lean), [`lean/PerfectCuboid/Div19.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/Div19.lean), [`lean/PerfectCuboid/Div29.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/Div29.lean), [`lean/PerfectCuboid/Div37.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/Div37.lean)
  
**Submitted to:** <https://github.com/google-deepmind/formal-conjectures/pull/10686>

## R-006: Korec: the space diagonal has no prime factor of the form 4k+3

If a perfect cuboid exists, its space diagonal can only be built from primes like 5, 13, 17, 29 (one more than a multiple of 4).

**Statement.** In a primitive perfect cuboid, no prime p ≡ 3 (mod 4) divides the space diagonal g.

**Status:** `PROVED-LEAN`
  
**Sources:** I. Korec, Math. Slovaca 42 (1992); J. Roberts, 2010
  
**Produced by:** Claude (Anthropic)
  
**Scope:** Classical results. Comparable Lean 4 formalizations already exist in yachi/lean-playground (GitHub, pull requests #3 and #5, October 2026); ours were written independently.
  
**Files:** [`lean/PerfectCuboid/Korec.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/Korec.lean)

## R-007: All primitive Euler bricks with odd edge below one million; none is perfect

We listed every small Euler brick of a certain kind (416 of them). None of them is a perfect cuboid.

**Statement.** There are exactly 416 primitive Euler bricks whose odd edge is below 10^6; none has a square a²+b²+c².

**Status:** `COMPUTATIONAL`
  
**Sources:** R. L. Rathbun, The Rational Cuboid Table of Maurice Kraitchik, arXiv:math/0111229
  
**Produced by:** Claude (Anthropic)
  
**Checked by:** ChatGPT (OpenAI): independent enumeration in C and Python (program cycle 2). Outcome: identical list of 416 bricks.
  
**Scope:** Confirms the count of 416 given by R. L. Rathbun, arXiv:math/0111229 (2001).
  
**Files:** [`data/bricks/euler_bricks_primitive_oddedge_lt_1e6.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/bricks/euler_bricks_primitive_oddedge_lt_1e6.csv)

## R-008: Fiber census, m ≤ 100: E3 rank-zero test by 2-descent (reproduction)

For bins labelled up to 100, we re-did the first of the paper's three tests and got exactly the paper's count, 359.

**Statement.** Of the 2040 admissible fibers with m ≤ 100, exactly 359 have E3 of rank 0 by PARI's 2-descent (ellrank) with torsion of order 4, so they contain no perfect cuboid. This reproduces the E3/ellrank subset of Peschmann's 1072 proven fibers (1072 = 359 by E3 ellrank + 468 by E3 L-value certification + 245 by the E_uV lift refinement).

**Status:** `COMPUTATIONAL`
  
**Depends on:** Peschmann, arXiv:2604.28072 (master-tuple reduction, Thm 2.4) (PROVED-PREPRINT)
  
**Sources:** Peschmann, arXiv:2604.28072
  
**Produced by:** Claude (Anthropic)
  
**Checked by:** Claude (Anthropic): second, independent method: L(E3,1) computed for every fiber ruled out by 2-descent (src/e3_lvalues.py, selection rank0). Outcome: all nonzero (smallest |L| = 0.031), so rank 0 is confirmed; analytic Sha is a perfect square in every case.
  
**Checked by:** Claude (Anthropic): full rerun of the census from src/e3_census.py. Outcome: same 359 fibers; rank lower bounds differed for 6 of 4,582 fibers through randomized point search, never affecting which fibers are ruled out.
  
**Scope:** Reproduces counts stated by Peschmann (arXiv:2604.28072); other public reproductions exist, e.g. drew2apps/perfect-cuboid-census (GitHub, 2026).
  
**Files:** [`data/census/fiber_census_m2_100.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/fiber_census_m2_100.json), [`src/e3_census.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/e3_census.py), [`data/lvalues/e3_lvalues_rank0_by_descent_m2_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/e3_lvalues_rank0_by_descent_m2_150.csv)

## R-009: Fiber census, 101 ≤ m ≤ 150: 370 fibers ruled out by 2-descent

For bins labelled 101 to 150, our computations indicate 370 bins with no perfect cuboid by the 2-descent test. Others have run closely related tests over this range.

**Statement.** Of the 2542 admissible fibers with 101 ≤ m ≤ 150, 370 have E3 of rank 0 with torsion of order 4, so they contain no perfect cuboid.

**Status:** `COMPUTATIONAL`
  
**Depends on:** Peschmann, arXiv:2604.28072 (master-tuple reduction, Thm 2.4) (PROVED-PREPRINT)
  
**Sources:** Peschmann, arXiv:2604.28072; A. de Grey, J. Gibbs, D. Helm, Geombinatorics 33(3) (2024) 107-131, arXiv:2401.06784
  
**Produced by:** Claude (Anthropic)
  
**Checked by:** ChatGPT (OpenAI): independent full 2-descent in pure Python with verified local certificates (reports/reviews/2026-12-16-chatgpt-novelty-audit). Outcome: certified 52 of the 370; for the other 318 plain 2-descent gives Selmer bounds 2 to 6, which neither confirms nor contradicts rank 0.
  
**Checked by:** Claude (Anthropic): second, independent method: L(E3,1) computed for every fiber ruled out by 2-descent (src/e3_lvalues.py, selection rank0). Outcome: all nonzero (smallest |L| = 0.031), so rank 0 is confirmed; analytic Sha is a perfect square in every case.
  
**Checked by:** Claude (Anthropic): full rerun of the census from src/e3_census.py. Outcome: same 370 fibers.
  
**Scope:** Partially overlapping with earlier work. E3 is 2-isogenous over Q to the face-cuboid curve y^2 = x(x+(2mn)^2)(x+(m^2+n^2)^2) (checked here on 200 random fibers), so its rank equals that curve's rank. A. de Grey, J. Gibbs, D. Helm, Geombinatorics 33(3) (2024) 107-131, arXiv:2401.06784 applied rank-zero exclusion of face ratios for p <= 1000 and report aggregate counts; carrotRakko/perfect-cuboid-playground (GitHub, 2026; unreviewed) ran 2-descent on this and related curves for all faces with p <= 200. What we did not find in the literature searched (arXiv; the papers of Peschmann, Cipollini and de Grey et al.; public GitHub repositories) is a per-fiber table of L(E3,1) values for 101 <= m <= 150.
  
**Files:** [`data/census/fiber_census_m101_150.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/fiber_census_m101_150.json), [`data/census/excluded_fibers_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/excluded_fibers_m101_150.csv), [`src/e3_census.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/e3_census.py), [`data/lvalues/e3_lvalues_rank0_by_descent_m2_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/e3_lvalues_rank0_by_descent_m2_150.csv)

## R-010: Fiber census, m ≤ 100: 468 more fibers ruled out by the L-value test (reproduction)

For bins up to 100 that the first test could not decide, a second test proved 468 empty: exactly the number in Peschmann's paper.

**Statement.** Of the 524 fibers with m ≤ 100 where 2-descent left the rank of E3 undecided (torsion 4, rank bounds 0 and > 0), exactly 468 have L(E3,1) ≠ 0, hence rank 0, so they contain no perfect cuboid. The other 56 have L(E3,1) = 0 numerically.

**Status:** `COMPUTATIONAL`
  
**Depends on:** Peschmann, arXiv:2604.28072 (master-tuple reduction, Thm 2.4) (PROVED-PREPRINT); Gross-Zagier, Kolyvagin and modularity: L(E,1) ≠ 0 implies rank 0 (PROVED-PEER)
  
**Sources:** Peschmann, arXiv:2604.28072
  
**Produced by:** Claude (Anthropic)
  
**Scope:** Reproduces counts stated by Peschmann (arXiv:2604.28072); other public reproductions exist, e.g. drew2apps/perfect-cuboid-census (GitHub, 2026).
  
**Files:** [`data/lvalues/e3_lvalues_ambiguous_m2_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/e3_lvalues_ambiguous_m2_150.csv), [`src/e3_lvalues.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/e3_lvalues.py)

## R-011: Fiber census, 101 ≤ m ≤ 150: 682 more fibers ruled out by the L-value test

For bins labelled 101 to 150, the L-value test indicates 682 more bins with no perfect cuboid (1,052 in total). We list the L-value for every bin; we did not find such a list published elsewhere.

**Statement.** Of the 831 fibers with 101 ≤ m ≤ 150 where 2-descent left the rank of E3 undecided, 682 have L(E3,1) ≠ 0, hence rank 0, so they contain no perfect cuboid. The other 149 have L(E3,1) = 0 numerically. With R-009, 1052 of the 2542 admissible fibers in this range are ruled out.

**Status:** `COMPUTATIONAL`
  
**Depends on:** Peschmann, arXiv:2604.28072 (master-tuple reduction, Thm 2.4) (PROVED-PREPRINT); Gross-Zagier, Kolyvagin and modularity: L(E,1) ≠ 0 implies rank 0 (PROVED-PEER)
  
**Sources:** Peschmann, arXiv:2604.28072; A. de Grey, J. Gibbs, D. Helm, Geombinatorics 33(3) (2024) 107-131, arXiv:2401.06784
  
**Produced by:** Claude (Anthropic)
  
**Scope:** Partially overlapping with earlier work. E3 is 2-isogenous over Q to the face-cuboid curve y^2 = x(x+(2mn)^2)(x+(m^2+n^2)^2) (checked here on 200 random fibers), so its rank equals that curve's rank. A. de Grey, J. Gibbs, D. Helm, Geombinatorics 33(3) (2024) 107-131, arXiv:2401.06784 applied rank-zero exclusion of face ratios for p <= 1000 and report aggregate counts; carrotRakko/perfect-cuboid-playground (GitHub, 2026; unreviewed) ran 2-descent on this and related curves for all faces with p <= 200. What we did not find in the literature searched (arXiv; the papers of Peschmann, Cipollini and de Grey et al.; public GitHub repositories) is a per-fiber table of L(E3,1) values for 101 <= m <= 150.
  
**Files:** [`data/lvalues/e3_lvalues_ambiguous_m2_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/e3_lvalues_ambiguous_m2_150.csv), [`src/e3_lvalues.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/e3_lvalues.py)
