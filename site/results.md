---
layout: page
title: Results
permalink: /results.html
---

Every result of the project, with its status. Generated from [`results/ledger.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/results/ledger.json); updated 2027-01-01.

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
| R-012 | E3 rank zero on 127 fibers with 151 ≤ m ≤ 250 (exact certificates) | `COMPUTATIONAL` | extension |
| R-013 | 1,902 of 2,542 fibers with 101 ≤ m ≤ 150 excluded by five factor curves | `COMPUTATIONAL` | extension |
| R-014 | E_2b has torsion Z/2 × Z/8 on every fiber; rank 0 excludes the fiber (known; checked here) | `COMPUTATIONAL` | known |
| R-015 | 180 further fibers with 101 ≤ m ≤ 150 excluded by 2-descent on isogenous curves | `COMPUTATIONAL` | extension |
| R-016 | 125 fibers (37 beyond R-015) with 101 ≤ m ≤ 150 excluded by certified L(E,1) ≠ 0 | `COMPUTATIONAL` | extension |
| R-017 | Covering-class exclusions: 295 further fibers with 101 ≤ m ≤ 150 | `GAP-FOUND` | extension |
| R-018 | Certified L-values on covering curves: 22 further fibers with 101 ≤ m ≤ 150 | `GAP-FOUND` | extension |
| R-019 | Quadratic Chabauty, Mordell-Weil sieving, and L-values: 84 fibers (101 ≤ m ≤ 150) | `GAP-FOUND` | extension |
| R-020 | Covering-class exclusions with corrected trace curves: 295 further fibers with 101 ≤ m ≤ 150 | `COMPUTATIONAL` | extension |
| R-021 | Certified L-values on the open fibers: 2 further fibers with 101 ≤ m ≤ 150 | `COMPUTATIONAL` | extension |
| R-022 | Higher 2-power isogeny descent (Magma): 16 further fibers with 101 ≤ m ≤ 150, conditional on Magma | `CONDITIONAL` | extension |
| R-023 | 5,023 of 8,125 fibers with 151 ≤ m ≤ 250 excluded by five factor curves | `COMPUTATIONAL` | extension |
| R-024 | 990 further fibers with 151 ≤ m ≤ 250 excluded by 2-descent on isogenous curves | `COMPUTATIONAL` | extension |
| R-025 | 5 further fibers with 101 ≤ m ≤ 150 excluded by certified L-values | `COMPUTATIONAL` | extension |
| R-026 | 1,418 further fibers with 151 ≤ m ≤ 250 excluded by covering classes | `COMPUTATIONAL` | extension |
| R-027 | 97 further fibers with 151 ≤ m ≤ 250 excluded by certified L-values (first batch) | `COMPUTATIONAL` | extension |
| R-028 | 20 further fibers with 151 ≤ m ≤ 250 excluded by certified L-values (second batch) | `COMPUTATIONAL` | extension |
| R-029 | The six largest test curves with 101 ≤ m ≤ 150: two more fibers excluded unconditionally | `COMPUTATIONAL` | extension |
| R-030 | 5 more fibers with 101 ≤ m ≤ 150 excluded by certified L-values on E_2b | `COMPUTATIONAL` | extension |
| R-031 | 22 further fibers with 151 ≤ m ≤ 250 excluded by certified L-values (third batch) | `COMPUTATIONAL` | extension |
| R-032 | 59 fibers with 101 ≤ m ≤ 150 excluded by covering-curve quadratic Chabauty (proved) | `COMPUTATIONAL` | extension |
| R-033 | 4 further fibers with 151 ≤ m ≤ 250 excluded by certified L-values (fourth batch) | `COMPUTATIONAL` | extension |
| R-034 | 10 more fibers with 101 ≤ m ≤ 150 excluded by covering-curve QC with new generators | `COMPUTATIONAL` | extension |
| R-035 | 1,134 more fibers with m ≤ 100 re-proved with this project's own tests (reproduction) | `COMPUTATIONAL` | reproduction |
| R-036 | 6 further fibers with 151 ≤ m ≤ 250 excluded by certified L-values (fifth batch) | `COMPUTATIONAL` | extension |
| R-037 | 48 more fibers with m ≤ 100 re-proved by certified L-values and covering-curve QC (reproduction) | `COMPUTATIONAL` | reproduction |
| R-038 | 3 further fibers with 151 ≤ m ≤ 250 excluded by certified L-values (sixth batch) | `COMPUTATIONAL` | extension |
| R-039 | Master-tuple reduction for primitive Euler bricks and perfect cuboids (Theorem 2.4) | `PROVED-LEAN` | known |
| R-040 | Algebraic face-exclusion reduction and curve equivalences (Q_AB ↔ E_AB, E_3 ≅ Q_VW, E_uV ~_2 E_2b) | `PROVED-LEAN` | known |
| R-041 | Algebraic covering-class exclusions in Lean 4 (E_0(Q(i)) infinity class and E_pm -> C_pm) | `PROVED-LEAN` | known |
| R-042 | 49 further fibers with 151 <= m <= 250 excluded by proved covering-curve QC | `COMPUTATIONAL` | extension |
| R-043 | Algebraic Q(i)-trace curve reduction E_tr formalized in Lean 4 | `PROVED-LEAN` | known |
| R-044 | 2 further fibers with m <= 100 re-proved by deeper primes in covering-curve QC (reproduction) | `COMPUTATIONAL` | reproduction |
| R-045 | 5 further fibers with m <= 100 re-proved by covering-curve QC (reproduction) | `COMPUTATIONAL` | reproduction |
| R-046 | Eight opposite-edge ratios c:d:g excluded by PARI-free 2-Selmer descent | `COMPUTATIONAL` | extension |
| R-047 | All 2,040 fibers with m <= 100 re-proved, none depending on Magma (reproduction) | `COMPUTATIONAL` | reproduction |
| R-048 | 311 fibers with 101 <= m <= 300 excluded by proved t2, cross and H-quotient QC | `COMPUTATIONAL` | extension |
| R-049 | 269 fibers with 101 <= m <= 300 excluded by cycle-30 covering-curve QC with proved root counts | `COMPUTATIONAL` | extension |
| R-050 | 113 fibers with 101 <= m <= 300 excluded by rank 0 of E_VW through its isogeny class | `COMPUTATIONAL` | extension |
| R-051 | (248, 153) excluded by certified L(E_UV, 1) and (199, 44) by QC on the genus-2 quotient H | `COMPUTATIONAL` | extension |
| R-052 | 56 fibers with 151 <= m <= 300 excluded by proved covering and cross QC with Magma-found generators | `COMPUTATIONAL` | extension |
| R-053 | Plick's constraint: a length divisible by 25 in every perfect cuboid | `PROVED-LEAN` | known |
| R-054 | 117 fibers with 101 <= m <= 300 excluded in Cycle 31 by proved QC and certified L-values | `COMPUTATIONAL` | extension |

## R-001: The Halcke brick is an Euler brick but not a perfect cuboid

The oldest known Euler brick (Halcke, 1719) has whole-number face diagonals, but its space diagonal is not a whole number.

**Statement.** (44,117,240) has face diagonals 125, 244, 267; 44²+117²+240² = 73225 is not a perfect square.

**Status:** `PROVED-LEAN`

**Sources:** P. Halcke, Deliciae Mathematicae, 1719

**Produced by:** Claude (Anthropic)

**Checked by:** Google Antigravity, model Gemini Neon High, reasoning High (Turbo mode): Verified ledger evidence SHA-256, read lean/PerfectCuboid/HalckeBrick.lean, and compiled the full Lean 4.37.0 project from scratch with lake build (checking #print axioms output). Outcome: confirmed.

**Checked by:** Lean 4.37.0 kernel with the pinned Mathlib (lake build): After the port to the Lean module system (35ff6b2), which changed only file headers, the project was rebuilt and every #print axioms report compared with the one before the port: identical, standard axioms only.. Outcome: confirmed.

**Scope:** Classical results. Comparable Lean 4 formalizations already exist in yachi/lean-playground (GitHub, pull requests #3 and #5, October 2026); ours were written independently.

**Files:** [`lean/PerfectCuboid/HalckeBrick.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/HalckeBrick.lean)

**Published in:** <https://github.com/google-deepmind/formal-conjectures/pull/10686>

## R-002: Every Euler brick has two edges divisible by 3, and edges divisible by 5 and 11

In any brick with whole-number face diagonals, two sides are multiples of 3, one side is a multiple of 5, and one side is a multiple of 11.

**Statement.** If a²+b², a²+c², b²+c² are squares, then 3 divides two of a, b, c, and 5 and 11 each divide at least one.

**Status:** `PROVED-LEAN`

**Sources:** W. Sierpiński, Pythagorean Triangles, 1962, p. 106; M. Kraitchik, Scripta Math. 11 (1945)

**Produced by:** Claude (Anthropic)

**Checked by:** Google Antigravity, model Gemini Neon High, reasoning High (Turbo mode): Verified evidence SHA-256, read lean/PerfectCuboid/EulerBrickCore.lean, confirmed theorem statements match the ledger claim, and kernel-checked with Lean 4.37.0 lake build. Outcome: confirmed.

**Checked by:** Lean 4.37.0 kernel with the pinned Mathlib (lake build): After the port to the Lean module system (35ff6b2), which changed only file headers, the project was rebuilt and every #print axioms report compared with the one before the port: identical, standard axioms only.. Outcome: confirmed.

**Scope:** Classical results. Comparable Lean 4 formalizations already exist in yachi/lean-playground (GitHub, pull requests #3 and #5, October 2026); ours were written independently.

**Files:** [`lean/PerfectCuboid/EulerBrickCore.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/EulerBrickCore.lean)

**Published in:** <https://github.com/google-deepmind/formal-conjectures/pull/10686>

## R-003: Every Euler brick has an edge divisible by 9

In any brick with whole-number face diagonals, some side is a multiple of 9.

**Statement.** If a²+b², a²+c², b²+c² are squares, then 9 divides one of a, b, c.

**Status:** `PROVED-LEAN`

**Sources:** M. Kraitchik, Scripta Math. 11 (1945)

**Produced by:** Claude (Anthropic)

**Checked by:** Google Antigravity, model Gemini Neon High, reasoning High (Turbo mode): Verified evidence SHA-256s, read lean/PerfectCuboid/EulerBrickCore.lean and lean/PerfectCuboid/Nine.lean, confirmed theorem statements, and kernel-checked with Lean 4.37.0 lake build. Outcome: confirmed.

**Checked by:** Lean 4.37.0 kernel with the pinned Mathlib (lake build): After the port to the Lean module system (35ff6b2), which changed only file headers, the project was rebuilt and every #print axioms report compared with the one before the port: identical, standard axioms only.. Outcome: confirmed.

**Scope:** Classical results. Comparable Lean 4 formalizations already exist in yachi/lean-playground (GitHub, pull requests #3 and #5, October 2026); ours were written independently.

**Files:** [`lean/PerfectCuboid/EulerBrickCore.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/EulerBrickCore.lean), [`lean/PerfectCuboid/Nine.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/Nine.lean)

**Submitted to:** <https://github.com/google-deepmind/formal-conjectures/pull/13221>

## R-004: Every primitive Euler brick has an edge divisible by 16

In any brick with whole-number face diagonals and no common factor, some side is a multiple of 16.

**Statement.** If gcd(a,b,c)=1 and a²+b², a²+c², b²+c² are squares, then 16 divides one of a, b, c.

**Status:** `PROVED-LEAN`

**Sources:** M. Kraitchik, Scripta Math. 11 (1945)

**Produced by:** Claude (Anthropic)

**Checked by:** Google Antigravity, model Gemini Neon High, reasoning High (Turbo mode): Verified evidence SHA-256, read lean/PerfectCuboid/Sixteen.lean, confirmed primitive Euler brick and cuboid theorem statements, and kernel-checked with Lean 4.37.0 lake build. Outcome: confirmed.

**Checked by:** Lean 4.37.0 kernel with the pinned Mathlib (lake build): After the port to the Lean module system (35ff6b2), which changed only file headers, the project was rebuilt and every #print axioms report compared with the one before the port: identical, standard axioms only.. Outcome: confirmed.

**Scope:** Classical results. Comparable Lean 4 formalizations already exist in yachi/lean-playground (GitHub, pull requests #3 and #5, October 2026); ours were written independently.

**Files:** [`lean/PerfectCuboid/Sixteen.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/Sixteen.lean)

**Submitted to:** <https://github.com/google-deepmind/formal-conjectures/pull/13221>

## R-005: Divisibility conditions for perfect cuboids: 7, 13, 17, 19, 29, 37

Any perfect cuboid would need sides (or diagonals) that are multiples of several specific prime numbers.

**Statement.** In a perfect cuboid: 7 and 19 each divide an edge; 13 divides an edge or the space diagonal; 17, 29 and 37 each divide one of the seven lengths.

**Status:** `PROVED-LEAN`

**Sources:** M. Kraitchik, Scripta Math. 11 (1945)

**Produced by:** Claude (Anthropic)

**Checked by:** Google Antigravity, model Gemini Neon High, reasoning High (Turbo mode): Verified all nine evidence SHA-256s, read Div3.lean through Div37.lean, confirmed theorem statements match the divisibility claim for 7, 13, 17, 19, 29, and 37, and kernel-checked all modules with Lean 4.37.0 lake build. Outcome: confirmed.

**Checked by:** Claude (Anthropic), model Claude Opus 5.5 (claude-opus-5-5[1m]), effort high, a Claude Duet task thread (cross-review of the other model's package): Review of the package at 58ea256: the Lean statements read in full and kernel-checked with standard axioms; a residue count reproduces each prime's conclusion.. Outcome: confirmed.

**Checked by:** ChatGPT (OpenAI), model 6 Luna, reasoning Extra High: Review at 23acb70: Compared the original and split definitions and theorem statements, built all of Lean and printed the theorem axioms.. Outcome: confirmed.

**Checked by:** Lean 4.37.0 kernel with the pinned Mathlib (lake build): After the port to the Lean module system (35ff6b2), which changed only file headers, the project was rebuilt and every #print axioms report compared with the one before the port: identical, standard axioms only.. Outcome: confirmed.

**Scope:** Classical results. Comparable Lean 4 formalizations already exist in yachi/lean-playground (GitHub, pull requests #3 and #5, October 2026); ours were written independently. Of these conditions, the formal-conjectures pull request carries those for 7, 13 and 19 (with the Euler-brick conditions of R-002); the conditions for 17, 29 and 37 are submitted in formal-conjectures pull request 13221.

**Files:** [`lean/PerfectCuboid/Div3.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/Div3.lean), [`lean/PerfectCuboid/Div5.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/Div5.lean), [`lean/PerfectCuboid/Div7.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/Div7.lean), [`lean/PerfectCuboid/Div11.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/Div11.lean), [`lean/PerfectCuboid/Div13.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/Div13.lean), [`lean/PerfectCuboid/Div17.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/Div17.lean), [`lean/PerfectCuboid/Div19.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/Div19.lean), [`lean/PerfectCuboid/Div29.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/Div29.lean), [`lean/PerfectCuboid/Div37.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/Div37.lean)

**Published in:** <https://github.com/google-deepmind/formal-conjectures/pull/10686>

**Submitted to:** <https://github.com/google-deepmind/formal-conjectures/pull/13221>

## R-006: Korec: the space diagonal has no prime factor of the form 4k+3

If a perfect cuboid exists, its space diagonal can only be built from primes like 5, 13, 17, 29 (one more than a multiple of 4).

**Statement.** In a primitive perfect cuboid, no prime p ≡ 3 (mod 4) divides the space diagonal g.

**Status:** `PROVED-LEAN`

**Sources:** I. Korec, Math. Slovaca 42 (1992); J. Roberts, 2010

**Produced by:** Claude (Anthropic)

**Checked by:** Google Antigravity, model Gemini Neon High, reasoning High (Turbo mode): Verified evidence SHA-256, read lean/PerfectCuboid/Korec.lean, confirmed korec_space_diagonal matches the ledger claim, and kernel-checked with Lean 4.37.0 and Mathlib commit 863b4fa6ef1ceaa4cc239a10006b71955bb73dcd. Outcome: confirmed.

**Checked by:** Lean 4.37.0 kernel with the pinned Mathlib (lake build): After the port to the Lean module system (35ff6b2), which changed only file headers, the project was rebuilt and every #print axioms report compared with the one before the port: identical, standard axioms only.. Outcome: confirmed.

**Scope:** Classical results. Comparable Lean 4 formalizations already exist in yachi/lean-playground (GitHub, pull requests #3, #5 and #18, October 2026); ours were written independently.

**Files:** [`lean/PerfectCuboid/Korec.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/Korec.lean)

**Submitted to:** <https://github.com/google-deepmind/formal-conjectures/pull/13221>

## R-007: All primitive Euler bricks with odd edge below one million; none is perfect

The agents listed every small Euler brick of a certain kind (416 of them). None of them is a perfect cuboid.

**Statement.** There are exactly 416 primitive Euler bricks whose odd edge is below 10^6; none has a square a²+b²+c².

**Status:** `COMPUTATIONAL`

**Sources:** R. L. Rathbun, The Rational Cuboid Table of Maurice Kraitchik, arXiv:math/0111229

**Produced by:** Claude (Anthropic)

**Checked by:** ChatGPT (OpenAI), model Luna 6, reasoning Extra High: independent enumeration in C and Python (cycle 2). Outcome: identical list of 416 bricks.

**Checked by:** Google Antigravity, model Gemini Neon High, reasoning High (Turbo mode): Wrote and ran an independent C enumerator (enum_bricks.c) factoring a^2 for all odd a < 1,000,000 using 128-bit integer arithmetic and compared its output row-for-row against data/bricks/euler_bricks_primitive_oddedge_lt_1e6.csv. Outcome: confirmed.

**Scope:** Confirms the count of 416 given by R. L. Rathbun, arXiv:math/0111229 (2001).

**Files:** [`data/bricks/euler_bricks_primitive_oddedge_lt_1e6.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/bricks/euler_bricks_primitive_oddedge_lt_1e6.csv)

## R-008: Fiber census, m ≤ 100: E3 rank-zero test by 2-descent (reproduction)

For bins labelled up to 100, the agents re-did the first of the paper's three tests and got exactly the paper's count, 359.

**Statement.** Of the 2040 admissible fibers with m ≤ 100, exactly 359 have E3 of rank 0 by PARI's 2-descent (ellrank) with torsion of order 4, so they contain no perfect cuboid. This reproduces the E3/ellrank subset of Peschmann's 1072 proven fibers (1072 = 359 by E3 ellrank + 468 by E3 L-value certification + 245 by the E_uV lift refinement).

**Status:** `COMPUTATIONAL`

**Depends on:** docs/math/face-exclusion.md (elementary; compare de Grey, Gibbs, Helm 2024, section 7.1.3) (PROVED-PEER)

**Sources:** Peschmann, arXiv:2604.28072

**Produced by:** Claude (Anthropic)

**Checked by:** Claude (Anthropic): second, independent method: L(E3,1) computed for every fiber ruled out by 2-descent (src/e3_lvalues.py, selection rank0). Outcome: all nonzero (smallest |L| = 0.031), so rank 0 is confirmed; analytic Sha is a perfect square in every case.

**Checked by:** Claude (Anthropic): full rerun of the census from src/e3_census.py. Outcome: same 359 fibers; rank lower bounds differed for 6 of 4,582 fibers through randomized point search, never affecting which fibers are ruled out.

**Checked by:** Claude (Anthropic): scripts refactored to share src/fiber_curves.py (DRY); the refactored scripts rerun on samples (E3 census 181 fibers, pair census 82, E_2 census 8) reproduce the recorded data exactly. Outcome: identical output.

**Checked by:** Google Antigravity, model Gemini Neon High, reasoning High (Turbo mode): Symbolically verified the quartic-to-Jacobian reduction and E_VW = E3 identity in SymPy, independently enumerated all 2,040 admissible fibers for 2 <= m <= 100, and recomputed PARI 2.19.1 ellrank, elltors, and conductors on all 359 rank-0 fibers. Outcome: confirmed.

**Scope:** Reproduces counts stated by Peschmann (arXiv:2604.28072); other public reproductions exist, e.g. drew2apps/perfect-cuboid-census (GitHub, 2026).

**Files:** [`data/census/fiber_census_m2_100.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/fiber_census_m2_100.json), [`src/e3_census.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/e3_census.py), [`data/lvalues/e3_lvalues_rank0_by_descent_m2_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/e3_lvalues_rank0_by_descent_m2_150.csv), [`docs/math/face-exclusion.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/face-exclusion.md), [`src/fiber_curves.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_curves.py)

## R-009: Fiber census, 101 ≤ m ≤ 150: 370 fibers ruled out by 2-descent

For bins labelled 101 to 150, the agents' computations indicate 370 bins with no perfect cuboid by the 2-descent test. Others have run closely related tests over this range.

**Statement.** Of the 2542 admissible fibers with 101 ≤ m ≤ 150, 370 have E3 of rank 0 with torsion of order 4, so they contain no perfect cuboid.

**Status:** `COMPUTATIONAL`

**Depends on:** docs/math/face-exclusion.md (elementary; compare de Grey, Gibbs, Helm 2024, section 7.1.3) (PROVED-PEER)

**Sources:** Peschmann, arXiv:2604.28072; A. de Grey, P. Gibbs, L. Helm, Geombinatorics 33(3) (2024) 107-131, arXiv:2401.06784

**Produced by:** Claude (Anthropic)

**Checked by:** ChatGPT (OpenAI), model Luna 6, reasoning Extra High: independent full 2-descent in pure Python with verified local certificates (reports/reviews/2026-12-16-chatgpt-novelty-audit). Outcome: certified 52 of the 370; for the other 318 plain 2-descent gives Selmer bounds 2 to 6, which neither confirms nor contradicts rank 0.

**Checked by:** Claude (Anthropic): second, independent method: L(E3,1) computed for every fiber ruled out by 2-descent (src/e3_lvalues.py, selection rank0). Outcome: all nonzero (smallest |L| = 0.031), so rank 0 is confirmed; analytic Sha is a perfect square in every case.

**Checked by:** Claude (Anthropic): full rerun of the census from src/e3_census.py. Outcome: same 370 fibers.

**Checked by:** ChatGPT (OpenAI), model Luna 6, reasoning Extra High: exact 2-isogeny descent certificates checked by a separate verifier. Outcome: 42 of the 370 certified; none contradicts the census.

**Checked by:** Claude (Anthropic): scripts refactored to share src/fiber_curves.py (DRY); the refactored scripts rerun on samples (E3 census 181 fibers, pair census 82, E_2 census 8) reproduce the recorded data exactly. Outcome: identical output.

**Checked by:** Google Antigravity, model Gemini Neon High, reasoning High (Turbo mode): Symbolically verified E_VW = E3 and its 2-isogeny to the face-cuboid curve in SymPy, enumerated all 2,542 admissible fibers for 101 <= m <= 150, verified excluded_fibers_m101_150.csv against fiber_census_m101_150.json, and recomputed PARI 2.19.1 ellrank, elltors, and conductors on all 370 fibers. Outcome: confirmed.

**Scope:** Partially overlapping with earlier work. E3 is 2-isogenous over Q to the face-cuboid curve y^2 = x(x+(2mn)^2)(x+(m^2+n^2)^2) (checked here on 200 random fibers), so its rank equals that curve's rank. A. de Grey, P. Gibbs, L. Helm, Geombinatorics 33(3) (2024) 107-131, arXiv:2401.06784 applied rank-zero exclusion of face ratios for p <= 1000 and report aggregate counts; carrotRakko/perfect-cuboid-playground (GitHub, 2026; unreviewed) ran 2-descent on this and related curves for all faces with p <= 200. What was not found in the literature searched (arXiv; the papers of Peschmann, Cipollini and de Grey et al.; public GitHub repositories) is a per-fiber table of L(E3,1) values for 101 <= m <= 150.

**Files:** [`data/census/fiber_census_m101_150.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/fiber_census_m101_150.json), [`data/census/excluded_fibers_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/excluded_fibers_m101_150.csv), [`src/e3_census.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/e3_census.py), [`data/lvalues/e3_lvalues_rank0_by_descent_m2_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/e3_lvalues_rank0_by_descent_m2_150.csv), [`docs/math/face-exclusion.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/face-exclusion.md), [`src/fiber_curves.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_curves.py)

## R-010: Fiber census, m ≤ 100: 468 more fibers ruled out by the L-value test (reproduction)

For bins up to 100 that the first test could not decide, a second test proved 468 empty: exactly the number in Peschmann's paper.

**Statement.** Of the 524 fibers with m ≤ 100 where 2-descent left the rank of E3 undecided (torsion 4, rank bounds 0 and > 0), exactly 468 have L(E3,1) ≠ 0, hence rank 0, so they contain no perfect cuboid. The other 56 have L(E3,1) = 0 numerically.

**Status:** `COMPUTATIONAL`

**Depends on:** Gross-Zagier, Kolyvagin and modularity: L(E,1) ≠ 0 implies rank 0 (PROVED-PEER); docs/math/face-exclusion.md (elementary; compare de Grey, Gibbs, Helm 2024, section 7.1.3) (PROVED-PEER)

**Sources:** Peschmann, arXiv:2604.28072

**Produced by:** Claude (Anthropic)

**Checked by:** Claude (Anthropic): scripts refactored to share src/fiber_curves.py (DRY); the refactored scripts rerun on samples (E3 census 181 fibers, pair census 82, E_2 census 8) reproduce the recorded data exactly. Outcome: identical output.

**Checked by:** Claude (Anthropic): certified sum for L(E3,1) with explicit tail and rounding bounds (src/lcert, docs/math/certified-l-values.md) on all 468 curves (m ≤ 100). Outcome: L(E3,1) ≠ 0 certified on all 468; the sums agree with the earlier numerical values to within the stated bounds (largest difference 0.0044).

**Checked by:** ChatGPT (OpenAI), Codex agent, model 6 Luna, reasoning Extra high: Fresh PARI rank and torsion checks on the recorded ambiguous selection, independent nonzero sums and numerical L1 checks.. Outcome: confirmed.

**Checked by:** Claude (Anthropic): all certified sums recomputed with proved tail and rounding bounds (exact dyadic q, rounding bound under checked floating-point conditions; docs/math/certified-l-values.md), after the external review found the earlier rounding allowance unproved. Outcome: L(E3,1) ≠ 0 certified again on all 468; sums agree with the earlier ones to within 4e-14.

**Checked by:** Google Antigravity, model Gemini Neon High, reasoning High (Turbo mode): Audited docs/math/certified-l-values.md and src/lcert/, cross-checked pure-Python F_p point counts against PARI ellap (807 good-prime checks, 0 mismatches) and 50-digit mpmath.iv intervals, independently recomputed all 468 certified E3 sums via hardware directed-interval C arithmetic (independent_lcert.c) with 100-digit mpmath tail bounds, and checked all 56 numerical zeros via PARI ellL1. Outcome: confirmed.

**Scope:** Reproduces counts stated by Peschmann (arXiv:2604.28072); other public reproductions exist, e.g. drew2apps/perfect-cuboid-census (GitHub, 2026).

**Files:** [`data/lvalues/e3_lvalues_ambiguous_m2_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/e3_lvalues_ambiguous_m2_150.csv), [`src/e3_lvalues.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/e3_lvalues.py), [`docs/math/face-exclusion.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/face-exclusion.md), [`src/fiber_curves.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_curves.py), [`data/lvalues/e3_lcert_m2_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/e3_lcert_m2_150.csv), [`src/lcert/lcert.c`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/lcert.c), [`src/lcert/__init__.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/__init__.py), [`docs/math/certified-l-values.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/certified-l-values.md), [`data/lvalues/jobs/e3_lcert_m2_150_jobs.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/jobs/e3_lcert_m2_150_jobs.csv)

## R-011: Fiber census, 101 ≤ m ≤ 150: 682 more fibers ruled out by the L-value test

For bins labelled 101 to 150, the L-value test shows 682 more bins with no perfect cuboid (1,052 in total); each L-value is now certified with a guaranteed error bound. The L-value for every bin is listed; no such list was found published elsewhere.

**Statement.** Of the 831 fibers with 101 ≤ m ≤ 150 where 2-descent left the rank of E3 undecided, 682 have L(E3,1) ≠ 0, hence rank 0, so they contain no perfect cuboid. The other 149 have L(E3,1) = 0 numerically. With R-009, 1052 of the 2542 admissible fibers in this range are ruled out.

**Status:** `COMPUTATIONAL`

**Depends on:** Gross-Zagier, Kolyvagin and modularity: L(E,1) ≠ 0 implies rank 0 (PROVED-PEER); docs/math/face-exclusion.md (elementary; compare de Grey, Gibbs, Helm 2024, section 7.1.3) (PROVED-PEER)

**Sources:** Peschmann, arXiv:2604.28072; A. de Grey, P. Gibbs, L. Helm, Geombinatorics 33(3) (2024) 107-131, arXiv:2401.06784

**Produced by:** Claude (Anthropic)

**Checked by:** Claude (Anthropic): scripts refactored to share src/fiber_curves.py (DRY); the refactored scripts rerun on samples (E3 census 181 fibers, pair census 82, E_2 census 8) reproduce the recorded data exactly. Outcome: identical output.

**Checked by:** Claude (Anthropic): certified sum for L(E3,1) with explicit tail and rounding bounds (src/lcert, docs/math/certified-l-values.md) on all 682 curves (101 ≤ m ≤ 150). Outcome: L(E3,1) ≠ 0 certified on all 682; the sums agree with the earlier numerical values to within the stated bounds (largest difference 0.0044).

**Checked by:** ChatGPT (OpenAI), Codex agent, model 6 Luna, reasoning Extra high: Recomputed all 682 recorded nonzero central values and checked all 149 numerical zeros and the E3 census.. Outcome: confirmed.

**Checked by:** Claude (Anthropic): all certified sums recomputed with proved tail and rounding bounds (exact dyadic q, rounding bound under checked floating-point conditions; docs/math/certified-l-values.md), after the external review found the earlier rounding allowance unproved. Outcome: L(E3,1) ≠ 0 certified again on all 682; sums agree with the earlier ones to within 4e-14.

**Checked by:** Google Antigravity, model Gemini Neon High, reasoning High (Turbo mode): Independently recomputed all 682 certified E3 sums (101 <= m <= 150) using hardware directed-interval C arithmetic (independent_lcert.c) and 100-digit mpmath bounds, verified all 149 numerical zeros via PARI ellL1, and checked census ambiguity counts (831 = 682 + 149) and total (370 + 682 = 1,052). Outcome: confirmed.

**Scope:** Partially overlapping with earlier work. E3 is 2-isogenous over Q to the face-cuboid curve y^2 = x(x+(2mn)^2)(x+(m^2+n^2)^2) (checked here on 200 random fibers), so its rank equals that curve's rank. A. de Grey, P. Gibbs, L. Helm, Geombinatorics 33(3) (2024) 107-131, arXiv:2401.06784 applied rank-zero exclusion of face ratios for p <= 1000 and report aggregate counts; carrotRakko/perfect-cuboid-playground (GitHub, 2026; unreviewed) ran 2-descent on this and related curves for all faces with p <= 200. What was not found in the literature searched (arXiv; the papers of Peschmann, Cipollini and de Grey et al.; public GitHub repositories) is a per-fiber table of L(E3,1) values for 101 <= m <= 150.

**Files:** [`data/lvalues/e3_lvalues_ambiguous_m2_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/e3_lvalues_ambiguous_m2_150.csv), [`src/e3_lvalues.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/e3_lvalues.py), [`docs/math/face-exclusion.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/face-exclusion.md), [`src/fiber_curves.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_curves.py), [`data/lvalues/e3_lcert_m2_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/e3_lcert_m2_150.csv), [`src/lcert/lcert.c`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/lcert.c), [`src/lcert/__init__.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/__init__.py), [`docs/math/certified-l-values.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/certified-l-values.md), [`data/lvalues/jobs/e3_lcert_m2_150_jobs.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/jobs/e3_lcert_m2_150_jobs.csv)

## R-012: E3 rank zero on 127 fibers with 151 ≤ m ≤ 250 (exact certificates)

For 127 more bins, labelled 151 to 250, exact whole-number certificates show the bin contains no perfect cuboid. Most bins in this range are not decided.

**Statement.** For 127 admissible fibers with 151 ≤ m ≤ 250, E3 has rank 0 and torsion of order 4, by exact 2-isogeny descent certificates; hence no perfect cuboid has two edges in ratio (m²−n²):2mn for these fibers. The screen is incomplete: the other 7,998 fibers in this range are not decided.

**Status:** `COMPUTATIONAL`

**Depends on:** docs/math/face-exclusion.md (elementary; compare de Grey, Gibbs, Helm 2024, section 7.1.3) (PROVED-PEER)

**Sources:** A. de Grey, P. Gibbs, L. Helm, arXiv:2401.06784; Peschmann, arXiv:2604.28072

**Produced by:** ChatGPT (OpenAI)

**Checked by:** Claude (Anthropic): ran the certificate verifier; PARI 2-descent (ellrank) on all 127; L(E3,1) on 37. Outcome: all 127 rank 0 with torsion 4; the 37 L-values are nonzero.

**Checked by:** ChatGPT (OpenAI), Codex agent, model 6 Luna, reasoning Extra high: Ran the supplied certificate verifier, independently recomputed rank and torsion on all 127 fibers with PARI, and enumerated the admissible parameters.. Outcome: confirmed.

**Checked by:** Google Antigravity, model Gemini Neon High, reasoning High (Turbo mode): Audited the mathematical logic of verify_certificates.py, ran it on both certificate JSON files (68 + 59 = 127 PASS), independently enumerated all 8,125 admissible fibers for 151 <= m <= 250 (leaving 7,998 undecided), and recomputed PARI 2.19.1 ellrank and elltors on all 127 fibers. Outcome: confirmed.

**Scope:** The curve family is the face-cuboid family of de Grey, Gibbs and Helm (arXiv:2401.06784); carrotRakko/perfect-cuboid-playground (GitHub, 2026) reports aggregate rank computations for faces with p <= 200. Not a claimed first result.

**Files:** [`reports/reviews/2026-12-17-chatgpt-abc-and-descent/descent/screen_m151_200_certificates.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/reviews/2026-12-17-chatgpt-abc-and-descent/descent/screen_m151_200_certificates.json), [`reports/reviews/2026-12-17-chatgpt-abc-and-descent/descent/screen_m201_250_certificates.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/reviews/2026-12-17-chatgpt-abc-and-descent/descent/screen_m201_250_certificates.json), [`reports/reviews/2026-12-17-chatgpt-abc-and-descent/descent/verify_certificates.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/reviews/2026-12-17-chatgpt-abc-and-descent/descent/verify_certificates.py), [`data/census/e3_rank0_m151_250_pari_check.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/e3_rank0_m151_250_pari_check.csv), [`docs/math/face-exclusion.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/face-exclusion.md)

## R-013: 1,902 of 2,542 fibers with 101 ≤ m ≤ 150 excluded by five factor curves

About three in four bins from 101 to 150 are shown to hold no perfect cuboid, using five related curves instead of one. These tests left 640 bins open; later results (R-015, R-016) close more.

**Statement.** Among the 2,542 admissible fibers with 101 ≤ m ≤ 150, 1,902 are excluded: 1,052 by E3 (2-descent or L(E3,1) ≠ 0), a further 592 by 2-descent on the pair curves E_UV or E_UW (rank 0, torsion 4), and a further 258 by 2-descent on E_2b (rank 0, no torsion point with X a nonzero square). 640 fibers remain undecided by these tests.

**Status:** `COMPUTATIONAL`

**Depends on:** docs/math/face-exclusion.md (elementary; compare de Grey, Gibbs, Helm 2024, section 7.1.3) (PROVED-PEER); R-011 (COMPUTATIONAL)

**Sources:** A. de Grey, P. Gibbs, L. Helm, arXiv:2401.06784; carrotRakko/perfect-cuboid-playground (GitHub)

**Produced by:** Claude (Anthropic)

**Checked by:** Claude (Anthropic): the (V,W) pair curve reproduces the 370 E3 exclusions exactly; the E_2 maps checked symbolically; on all 258 E_2b exclusions the point (0, U²V²W²) is torsion, as rank 0 requires. Outcome: consistent.

**Checked by:** Claude (Anthropic): PARI 2-descent (different seed) on the three 2-isogenous curves of each excluding E_2b (rank is the same across an isogeny). Outcome: 191 of 258 confirmed by at least one isogenous curve with rank upper bound 0; the other 67 have upper bound 2 on all three and rest on one curve's bound.

**Checked by:** Claude (Anthropic): scripts refactored to share src/fiber_curves.py (DRY); the refactored scripts rerun on samples (E3 census 181 fibers, pair census 82, E_2 census 8) reproduce the recorded data exactly. Outcome: identical output.

**Checked by:** ChatGPT (OpenAI), Codex agent, model 6 Luna, reasoning Extra high: Enumerated the parameter set, recomputed all positive pair and E2b descents and all E3 nonzero sums, and checked a stratified random sample of 50 fibers.. Outcome: confirmed.

**Checked by:** Google Antigravity, model Gemini Neon High, reasoning High (Turbo mode): Symbolically verified all five curve reductions in SymPy, independently verified the disjoint decomposition (1,052 E3 + 592 pair + 258 E_2b = 1,902 of 2,542; 640 open), recomputed PARI 2.19.1 ellrank and elltors on all 669 excluding pair curves (592 fibers) and all 258 E_2b exclusions (including checking no torsion point has nonzero square X), and ran src/fiber_status.py. Outcome: confirmed.

**Scope:** Same five factor curves as drew2apps/perfect-cuboid-census (m <= 100) and carrotRakko (aggregate, p <= 200); Cipollini settles m <= 100 completely. No complete or per-fiber published list for 101 <= m <= 150 found. See reports/literature/2026-12-17-novelty-review-r012-r014.md.

**Files:** [`data/census/pair_census_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/pair_census_m101_150.csv), [`data/census/e2_census_undecided_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/e2_census_undecided_m101_150.csv), [`src/pair_census.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/pair_census.py), [`src/e2_census.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/e2_census.py), [`docs/math/face-exclusion.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/face-exclusion.md), [`data/census/e2b_isogeny_check_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/e2b_isogeny_check_m101_150.csv), [`src/fiber_curves.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_curves.py)

## R-014: E_2b has torsion Z/2 × Z/8 on every fiber; rank 0 excludes the fiber (known; checked here)

A known fact (Ono 1996, Kubert 1976; used for cuboids by de Grey, Gibbs and Helm): one of the five curves of every bin always has the same 16 special points, none of which can come from a perfect cuboid. This project re-checked it by computer, and its key identities in Lean.

**Statement.** For every primitive Pythagorean triple (U, V, W) = (m²−n², 2mn, m²+n²), the curve E_2b: Y² = (X + V²W²)(X + U²W²)(X + U²V²) has rational torsion subgroup Z/2 × Z/8, generated by an explicit point of order 8 and a 2-torsion point; and if E_2b(Q) has rank 0 then no perfect cuboid has two edges in ratio U : V.

**Status:** `COMPUTATIONAL`

**Depends on:** docs/math/face-exclusion.md (COMPUTATIONAL)

**Sources:** K. Ono, Euler's concordant forms, Acta Arith. 78 (1996); D. S. Kubert, Proc. London Math. Soc. (3) 33 (1976); A. de Grey, P. Gibbs, L. Helm, arXiv:2401.06784; yachi/lean-playground PR #27 (GitHub)

**Produced by:** Claude (Anthropic)

**Checked by:** Claude (Anthropic): numerical: elltors gives order 16 on all 898 fibers in data/census/e2_census_undecided_m101_150.csv, and no torsion point there has X a nonzero square. Outcome: consistent.

**Checked by:** Claude (Anthropic): Lean 4.37 + Mathlib: the three polynomial identities (Q₈ on the curve, X(2Q₈) = 0, X(4Q₈) = -U²V²) proved by ring; axioms propext, Quot.sound only. Outcome: identities verified; the deduction via 2-descent and Mazur is not formalized.

**Checked by:** ChatGPT (OpenAI), Codex agent, model 6 Luna, reasoning Extra high: Verified the polynomial identities with SymPy and the supplied symbolic script, then applied the split-cubic descent criterion and Mazur torsion classification.. Outcome: confirmed.

**Checked by:** Google Antigravity, model Gemini Neon High, reasoning High (Turbo mode): Independently verified the E_2b curve isomorphism to y^2 = x(x+U^4)(x+V^4), all group-law identities for Q_8, 2Q_8, 4Q_8, and T, and the split-cubic 2-descent criterion in SymPy; ran src/e2b_torsion.py; and kernel-checked lean/PerfectCuboid/E2bTorsion.lean with Lean 4.37.0 lake build. Outcome: confirmed.

**Checked by:** Lean 4.37.0 kernel with the pinned Mathlib (lake build): After the port to the Lean module system (35ff6b2), which changed only file headers, the project was rebuilt and every #print axioms report compared with the one before the port: identical, standard axioms only.. Outcome: confirmed.

**Scope:** Known: torsion by Ono (Acta Arith. 1996) and Kubert (1976), see also Halbeisen–Hungerbühler arXiv:2101.08163; exclusion criterion is de Grey–Gibbs–Helm EF2 (arXiv:2401.06784, Thm 1); formalized in yachi/lean-playground PR #27. See reports/literature/2026-12-17-novelty-review-r012-r014.md.

**Files:** [`src/e2b_torsion.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/e2b_torsion.py), [`docs/math/face-exclusion.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/face-exclusion.md), [`lean/PerfectCuboid/E2bTorsion.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/E2bTorsion.lean)

## R-015: 180 further fibers with 101 ≤ m ≤ 150 excluded by 2-descent on isogenous curves

A quicker way to show a curve has no extra points: check its 'relatives' (curves linked to it by an isogeny), which share the answer and are often easier. Across all 640 bins left open by R-013, this closes 180 more bins from 101 to 150, leaving 460 open at this step.

**Statement.** Rank is the same on isogenous curves. For each of the 640 fibers with 101 ≤ m ≤ 150 left undecided by R-013, PARI's 2-descent (ellrank, setrand(1), 60 s limit) was run on every curve isogenous to the pair curves E_UV and E_UW with torsion of order 4, and to E_2b with no torsion point whose X is a nonzero square (1,920 candidate curves in total). On 180 fibers (194 positive curves: 103 E_UV, 86 E_UW, 5 E_2b) some isogenous curve has rank upper bound 0, so the factor curve has rank 0 and the fiber is excluded by the argument of R-013. Together with R-013: 2,082 of 2,542 fibers excluded, 460 undecided by these tests.

**Status:** `COMPUTATIONAL`

**Depends on:** R-013 (COMPUTATIONAL); docs/math/face-exclusion.md (PROVED-PEER)

**Sources:** R. Cipollini, arXiv:2609.14526; R. Peschmann, arXiv:2604.28072

**Produced by:** Claude (Anthropic), Google Antigravity (Gemini Neon High)

**Checked by:** Claude (Anthropic): known-answer tests on Cremona classes 11a, 14a, 15a, 37a, 389a (class sizes; rank-1 classes never give bound 0). Outcome: pass.

**Checked by:** Claude (Anthropic): no curve proved rank 0 here has 2-descent rank lower bound > 0; none has a numerically zero L(E,1); on the 8 curves with a nonzero L-value already computed, 6 are also proved rank 0 here, consistent. Outcome: consistent.

**Checked by:** Claude (Anthropic): src/fiber_status.py on the R-013 inputs alone reproduces 1,902 exactly before adding this file. Outcome: identical.

**Checked by:** ChatGPT (OpenAI), Codex agent, model 6 Luna, reasoning Extra high: Recomputed PARI isogeny classes and rank bounds for all 95 positive rows and checked all candidate classes in 50 randomly sampled incremental fibers.. Outcome: confirmed.

**Checked by:** Google Antigravity, model Gemini Neon High, reasoning High (Turbo mode): Independently recomputed PARI 2.19.1 ellisomat, ellrank, and torsion conditions on all 95 positive rows (92 fibers) and 50 random negative rows of data/census/isogeny_rank_m101_150.csv; reconstructed the full candidate set on all 640 R-013-open fibers; and ran PARI ellisomat + ellrank (setrand(1), 60 s limit) on all 121 omitted fibers (363 curves). Outcome: disputed (see response.md).

**Checked by:** Google Antigravity, model Gemini Neon High, reasoning High (Turbo mode): Ran src/isogeny_rank.py on all 640 R-013-open fibers to produce data/census/isogeny_rank_m101_150_complete.csv (1,920 rows, 0 timeouts, 0 errors); verified 194 positive rows (180 fibers: 103 E_UV, 86 E_UW, 5 E_2b), matching the independent review's 88 additional fiber exclusions exactly; verified combined counts with src/fiber_status.py (2,082 settled / 460 open after R-015; 2,119 settled / 423 open with R-016). Outcome: confirmed (resolves prior R-015 dispute).

**Scope:** Method known (Cipollini, arXiv:2609.14526, uses higher 2-isogeny descent for m <= 100, which he settles completely). No per-fiber published list for 101 <= m <= 150 found. See reports/literature/2026-12-17-novelty-review-r015.md. An earlier table (data/census/isogeny_rank_m101_150.csv, 1,557 rows) covered 519 of the 640 fibers and excluded 92; the 2026-12-18 independent review identified the 121 omitted fibers, which are now included in data/census/isogeny_rank_m101_150_complete.csv (1,920 rows, 180 fibers excluded).

**Files:** [`data/census/isogeny_rank_m101_150_complete.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/isogeny_rank_m101_150_complete.csv), [`data/census/isogeny_rank_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/isogeny_rank_m101_150.csv), [`src/isogeny_rank.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/isogeny_rank.py), [`src/fiber_status.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_status.py), [`src/fiber_curves.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_curves.py)

## R-016: 125 fibers (37 beyond R-015) with 101 ≤ m ≤ 150 excluded by certified L(E,1) ≠ 0

For 125 bins, a carefully bounded calculation shows a key number (the L-value) is not zero, which proves the curve has no extra points. 88 of these are also confirmed by the completed isogeny-descent table (R-015), and 37 are closed uniquely by this test. 423 bins from 101 to 150 are still open.

**Statement.** For the 548 fibers with 101 ≤ m ≤ 150 left undecided by R-013 and the initial 519-fiber R-015 table, a direct sum for L(E,1) with proved tail and rounding bounds (docs/math/certified-l-values.md) was run on 257 candidate pair curves (torsion of order 4, root number +1, no point found by 2-descent): 146 E_UW, 49 E_UV and 62 E_VW curves. L(E,1) ≠ 0 was certified for 123 E_UW and 10 E_UV curves, so these curves have rank 0 (modularity, Gross–Zagier, Kolyvagin) and 125 fibers are excluded by the argument of R-013 (88 of these are also independently excluded by the complete 640-fiber R-015 table, and 37 are newly excluded by R-016 alone). Together with R-013 and R-015: 2,119 of 2,542 fibers excluded, 423 undecided by these tests. The other 124 sums did not certify; that does not show L(E,1) = 0. 77 further E_UV candidate curves (54 on the 423 still-open fibers, conductors up to about 10^16) were not tested in this run.

**Status:** `COMPUTATIONAL`

**Depends on:** R-013 (COMPUTATIONAL); R-015 (COMPUTATIONAL); docs/math/face-exclusion.md (PROVED-PEER); docs/math/certified-l-values.md (Gross-Zagier, Kolyvagin; modularity) (PROVED-PEER)

**Sources:** R. Cipollini, arXiv:2609.14526; R. Peschmann, arXiv:2604.28072; J. E. Cremona, Algorithms for modular elliptic curves, 2nd ed., section 2.11

**Produced by:** Claude (Anthropic)

**Checked by:** Claude (Anthropic): known-answer tests: published L(11a1,1); PARI ellL1 on 14a1, 15a1, 27a1, 36a1 and a cuboid pair curve; 389a1 (rank 2) not certified. Outcome: pass.

**Checked by:** Claude (Anthropic): on the E_UW curves the certified sums agree with PARI's earlier numerical ellL1 values (e.g. (103,70): 2.5735114525 vs 2.573511452399). Outcome: consistent.

**Checked by:** Claude (Anthropic): no curve certified here has a 2-descent rank lower bound > 0 (all have lower bound 0 by construction of the candidate list). Outcome: consistent.

**Checked by:** ChatGPT (OpenAI), Codex agent, model 6 Luna, reasoning Extra high: Reconstructed the eligibility pool, independently summed all 53 candidate curves in 50 sampled additional fibers, and tested the 23 omitted eligible E_UW curves.. Outcome: disputed (see response.md).

**Checked by:** Claude (Anthropic): all 234 earlier sums recomputed with proved tail and rounding bounds, and the 23 E_UW candidates missing from the first run (left out because PARI's numerical L-value was zero) run as well; candidate list rebuilt by src/triage_open.py. Outcome: the same 133 curves certify; none of the 23 added curves certifies; counts unchanged (2,119 excluded, 423 undecided; reproduced by src/fiber_status.py).

**Checked by:** Google Antigravity, model Gemini Neon High, reasoning High (Turbo mode): Independently reconstructed the full triage pool on all 548 fibers open after the recorded R-015 file with fresh PARI root numbers; independently verified ALL 133 certified sums (123 E_UW + 10 E_UV, covering 125 fibers) plus 97 non-certifying sums (all 23 newly added E_UW, all 62 E_VW, and 12 E_UV with B <= 35M) via hardware directed-interval C arithmetic (independent_lcert.c) and 100-digit mpmath bounds; verified conductor, torsion, root number, tail bound, and non-certification inequality on the remaining 27 large non-certifying E_UV rows; and ran src/fiber_status.py. Outcome: confirmed.

**Scope:** Method known (Cipollini, arXiv:2609.14526, certifies central L-values for m <= 100; Peschmann, arXiv:2604.28072). No per-fiber published list for 101 <= m <= 150 found. a_p are taken from PARI (ellap) and not checked independently. See reports/literature/2026-12-17-novelty-review-r016.md. An earlier wording said every candidate E_UW curve was tested; 23 had been left out (found by the external review of 2026-12-18) and have since been run.

**Files:** [`data/lvalues/lcert_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/lcert_m101_150.csv), [`src/lcert/lcert.c`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/lcert.c), [`src/lcert/__init__.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/__init__.py), [`src/lcert_census.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert_census.py), [`src/fiber_status.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_status.py), [`docs/math/certified-l-values.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/certified-l-values.md), [`src/triage_open.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/triage_open.py), [`data/lvalues/jobs/lcert_m101_150_jobs.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/jobs/lcert_m101_150_jobs.csv), [`data/lvalues/jobs/r016_uw_untested.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/jobs/r016_uw_untested.csv)

## R-017: Covering-class exclusions: 295 further fibers with 101 ≤ m ≤ 150

Withdrawn: the third helper curve was built with the wrong twist. Most of the bins still close; the corrected count is R-020. Original summary: By linking all five elliptic curves attached to each fiber and checking small primes, every remaining fiber splits into just two cases: one is ruled out once and for all, and the other maps to three auxiliary curves (E_+, E_-, E_tr). Showing at least one of those curves has rank 0 closes 295 more bins from 101 to 150, bringing the total to 2,414 of 2,542 closed and leaving 128 open.

**Statement.** Withdrawn 2026-12-21 (GAP-FOUND). The code built E_tr as Y^2 = X(X - (U-V)^2)(X + (U+V)^2), which is the quadratic twist by 2UV (up to squares) of the trace curve in docs/math/covering-exclusions.md (section 4.2), not that curve; the proof needs Y^2 = X(X + d(U-V)^2)(X - d(U+V)^2) with d = sqfree(2UV). On the correct curve, 251 of the 295 claimed exclusions still hold (by E_+ or E_-, or by the correct E_tr), 44 do not, and 41 other fibers are excluded instead. The corrected result is R-020. Original statement, kept for the record: On all 423 fibers with 101 ≤ m ≤ 150 left undecided by R-013, R-015, and R-016, a PARI-free 5-curve coupled 2-Selmer computation intersected with exact good-prime local images (at most 15 good odd primes per fiber) reduces every fiber's positive covering classes to exactly the identity class (d_+ = 1, delta_1(Q_B) = 1) and the infinity class (d_inf = 1). The infinity class is excluded uniformly via E_0(Q(i)). On 295 of the 423 fibers, rank 0 is proved by 2-descent across the Q-isogeny class of at least one of the three covering curves (139 E_+ with torsion 8, 117 E_- with torsion 8, 177 E_tr with torsion 4; 210 via E_+ or E_-, 85 uniquely via E_tr; 187 of the 295 fibers certified PARI-free end-to-end by src/descent_cert.py), excluding 295 further fibers (docs/math/covering-exclusions.md). Together with R-013, R-015, and R-016: 2,414 of 2,542 fibers excluded (94.96%), 128 undecided.

**Status:** `GAP-FOUND`

**Depends on:** R-013 (COMPUTATIONAL); R-015 (COMPUTATIONAL); R-016 (COMPUTATIONAL); stoll2019 (PROVED-PEER); silverman2009 (PROVED-PEER); cipollini2026 (PROVED-PREPRINT)

**Sources:** Stoll (2019), Diagonal genus 5 curves, elliptic curves over Q(t), and rational diophantine quintuples, Acta Arith. 190, 239-261 [stoll2019]; Cipollini (2026), Elimination of René Peschmann's 968 remaining hard fibers for the perfect cuboid problem, arXiv:2609.14526, Sec. 2 [cipollini2026]; Silverman (2009), The Arithmetic of Elliptic Curves, 2nd ed., Ch. VII & X [silverman2009]

**Produced by:** Google Antigravity, model Gemini Neon High, reasoning High (Turbo mode)

**Checked by:** Google Antigravity, model Gemini Neon High, reasoning High (Turbo mode): Exact zero-remainder SymPy verification of all covering identities (C_pm, E_0(Q(i)), Q_B coordinates, E_tr Galois-trace resultants) plus known-answer positive, negative ((7,2)), and Sha[2]-blocked ((88,83)) fiber tests. Outcome: pass.

**Checked by:** Google Antigravity, model Gemini Neon High, reasoning High (Turbo mode): Dual-method cross-check: PARI-free positive-witness 2-Selmer certifier (src/descent_cert.py) independently certifies 243 rank-0 covering curves across 187 of the 295 excluded fibers (84 E_+, 64 E_-, 95 E_tr), with 100% agreement against PARI 2.19.1 isogeny-class ellrank and zero timeouts; combined counts verified via src/fiber_status.py (2,414 settled, 128 open). Outcome: confirmed.

**Checked by:** ChatGPT (OpenAI), model Luna 6, reasoning Extra High: Independent review of the R-017 to R-019 package at commit 7b5cb6d: recomputed the trace map and found the coded E_tr differs from the curve in the proof by a quadratic twist. Outcome: disputed.

**Checked by:** Claude (Anthropic), model Claude Opus 5.5: Formal review at commit 7b5cb6d: exact SymPy checks of all covering identities, cross-curve relations at 2,232 finite-field points, local images against 7,780 p-adic points (all pass); PARI 2.19.1 isogeny-class ranks on the proof curve E_tr for all 423 fibers. Outcome: disputed: E_+/E_- flags and the sieve confirmed; E_tr model wrong; 292 of 423 fibers excluded on the correct curves.

**Scope:** Covering-class method (diagonal genus-5 two-coverings, E_0(Q(i)), E_+, E_-, E_tr) is known from Stoll [stoll2019] and Cipollini [cipollini2026, Sec. 2] (who applied it to m <= 100). Per-fiber covering-class exclusions for 101 <= m <= 150 were not found in the literature searched (arXiv, journals, GitHub; see reports/literature/2026-12-18-novelty-review-r017.md).

**Files:** [`data/census/covering_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_m101_150.csv), [`src/covering_census.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/covering_census.py), [`src/descent_cert.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/descent_cert.py), [`src/fiber_status.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_status.py), [`docs/math/covering-exclusions.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/covering-exclusions.md)

## R-018: Certified L-values on covering curves: 22 further fibers with 101 ≤ m ≤ 150

Withdrawn: 20 of the 22 certified L-values were computed on the wrongly twisted curve. The other 2 are correct and are counted in R-020. Original summary: For 31 of the remaining open bins from 101 to 150 where a covering curve looked likely to have rank 0 despite 2-descent being stuck, a certified sum for L(E, 1) proved 22 of them nonzero (hence rank 0). This closes 22 more bins, bringing the total to 2,436 of 2,542 closed and leaving 106 open.

**Statement.** Withdrawn 2026-12-21 (GAP-FOUND). Twenty of the 22 certified L-values are on the wrongly twisted E_tr of R-017, so they do not exclude their fibers. The two on E_+ (136,135) and E_- (101,92) are correct and are carried into R-020. Original statement, kept for the record: On the 128 fibers with 101 ≤ m ≤ 150 left undecided by R-017 (all already certified to have other_classes = 0 without PARI, with the infinity class excluded uniformly by E_0(Q(i))), evaluating the certified central L-value sum (src/lcert, docs/math/certified-l-values.md) on all 31 live even-parity candidates (w = +1, rk_lo = 0, exact required torsion, conductor N ≤ 4.807 × 10^14; 26 E_tr, 1 E_+, 1 E_-, 3 E_UV) certifies L(E, 1) ≠ 0 unconditionally on 22 curves (20 E_tr with torsion 4, 1 E_+ with torsion 8 on (136, 135), and 1 E_- with torsion 8 on (101, 92); 9 curves have |S| < 10^-6). By modularity and Gross–Zagier / Kolyvagin, each certified curve has rank 0, excluding 22 further fibers. Together with R-013, R-015, R-016, and R-017: 2,436 of 2,542 fibers excluded (95.83%), 106 undecided.

**Status:** `GAP-FOUND`

**Depends on:** R-017 (COMPUTATIONAL); docs/math/covering-exclusions.md (PROVED-PREPRINT); docs/math/certified-l-values.md (Gross-Zagier, Kolyvagin; modularity) (PROVED-PEER)

**Sources:** Cremona (1997), Algorithms for Modular Elliptic Curves, 2nd ed., Sec. 2.11 [cremona1997]; Breuil, Conrad, Diamond, Taylor (2001), J. Amer. Math. Soc. 14, 843-939 [bcdt2001]; Gross and Zagier (1986), Invent. Math. 84, 225-320 [grosszagier1986]; Kolyvagin (1988), Izv. Akad. Nauk SSSR Ser. Mat. 52, 522-540 [kolyvagin1988]; Cipollini (2026), Elimination of René Peschmann's 968 remaining hard fibers for the perfect cuboid problem, arXiv:2609.14526 [cipollini2026]

**Produced by:** Google Antigravity, model Gemini Neon High, reasoning High (Turbo mode)

**Checked by:** Google Antigravity, model Gemini Neon High, reasoning High (Turbo mode): Exact CSV/job alignment, exact Fraction inequality |S| > tail_bound + round_bound, covering_m101_150.csv other_classes == 0 verification, PARI 2.19.1 conductor/root-number/torsion agreement on all 22 certified rows, known-answer lcert test on (5, 2) E_tr, and fiber_status.py other_classes guard and combined counts (2,436 settled, 106 open). Outcome: confirmed.

**Checked by:** Claude (Anthropic), model Claude Opus 5.5: Rebuilt E_+ (136,135) and E_- (101,92) independently and reran src/lcert: torsion 8, root number +1, same certified sums; checked the curve of every E_tr row. Outcome: disputed: 2 of 22 stand, 20 are on the wrong curve.

**Scope:** Certified central L(E, 1) enclosures follow Cremona [cremona1997], modularity [bcdt2001], and Gross–Zagier / Kolyvagin [grosszagier1986], [kolyvagin1988]; covering curves E_+, E_-, E_tr follow Stoll [stoll2019] and Cipollini [cipollini2026] (who applied covering methods and Method 12 L-values to m <= 100). No per-fiber certified L-value exclusions on E_tr, E_+, or E_- for 101 <= m <= 150 were found in the literature searched (see reports/literature/2026-12-19-novelty-review-r018.md).

**Files:** [`data/lvalues/covering_lcert_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/covering_lcert_m101_150.csv), [`data/lvalues/jobs/covering_lcert_m101_150_jobs.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/jobs/covering_lcert_m101_150_jobs.csv), [`src/lcert/lcert.c`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/lcert.c), [`src/lcert/__init__.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/__init__.py), [`src/lcert_census.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert_census.py), [`src/fiber_status.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_status.py), [`docs/math/certified-l-values.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/certified-l-values.md), [`docs/math/covering-exclusions.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/covering-exclusions.md)

## R-019: Quadratic Chabauty, Mordell-Weil sieving, and L-values: 84 fibers (101 ≤ m ≤ 150)

Withdrawn: the L-values on the twisted curve do not count, and the p-adic method is not proved complete. One L-value is correct and is counted in R-020. Original summary: Using certified L-values plus two p-adic height (quadratic Chabauty) and Mordell-Weil sieve tests on the 106 remaining bins from 101 to 150, we rule out 84 more bins (5 by L-values, 53 by covering bielliptic curves, and 26 by pairs of fiber curves sharing X = T^2). That brings 101 to 150 to 2,520 of 2,542 bins closed (99.13%), leaving 22 open.

**Statement.** Withdrawn 2026-12-21 (GAP-FOUND). The four E_tr L-values are on the wrongly twisted curve; the E_- L-value on (145,48) is correct and is carried into R-020. The 79 quadratic Chabauty exclusions are not established: the p-adic root counts are not proved complete (roots_of_series checks only the last three computed coefficients, which does not bound the series tail), and the closed-form local height set fails at q = 17 on (107,84), where E_UV has type I_4 and the point reduces to the singular point. Original statement, kept for the record: On the 106 fibers with 101 ≤ m ≤ 150 left undecided by R-018, three clean-room methods exclude 84 further fibers: (1) certified central L-values (src/lcert, N ≤ 1.83 × 10^15) exclude 5 fibers (4 E_tr, 1 E_-); (2) 2-torsion translated covering bielliptic quadratic Chabauty on X_pm, X_puv, X_muv with closed-form minimal-model local-height sets and full-group B-saturated Bruin-Stoll Mordell-Weil sieving (src/covering_qc.py, guarded by R-017 other_classes = 0) excludes 53 fibers (29 X_pm, 14 X_muv, 10 X_puv); (3) unified X = T^2 quadratic Chabauty on pairs in {E_UV, E_UW, E_VW, E_2a} with C_{U,V,W}(F_ell) Mordell-Weil sieving (src/t2_qc.py, unconditional on C_{U,V,W}) excludes 26 fibers (12 uw_vw, 5 vw_e2a, 4 uv_vw, 2 uv_uw, 2 uw_e2a, 1 uv_e2a). Together with R-013, R-015, R-016, R-017, and R-018: 2,520 of 2,542 fibers excluded (99.13%), 22 undecided.

**Status:** `GAP-FOUND`

**Depends on:** R-017 (COMPUTATIONAL); R-018 (COMPUTATIONAL); docs/math/covering-bielliptic-qc.md (Bianchi 2020; Bruin-Stoll 2009) (PROVED-PEER); docs/math/certified-l-values.md (Gross-Zagier, Kolyvagin; modularity) (PROVED-PEER)

**Sources:** Bianchi (2020), Quadratic Chabauty for (bi)elliptic curves and Kim's conjecture, Algebra Number Theory 14, 2369-2416 [bianchi2020]; Bruin and Stoll (2010), The Mordell-Weil sieve: proving non-existence of rational points on curves, LMS J. Comput. Math. 13, 272-306 [bruinstoll2010]; Stoll (2019), Diagonal genus 5 curves, elliptic curves over Q(t), and rational diophantine quintuples, Acta Arith. 190, 239-261 [stoll2019]; Cipollini (2026), Elimination of René Peschmann's 968 remaining hard fibers for the perfect cuboid problem, arXiv:2609.14526 [cipollini2026]; Cremona (1997), Algorithms for Modular Elliptic Curves, 2nd ed., Sec. 2.11 [cremona1997]

**Produced by:** Google Antigravity, model Gemini Neon High, reasoning High (Turbo mode)

**Checked by:** Google Antigravity, model Gemini Neon High, reasoning High (Turbo mode): Exact rational identity checks for X_pm/X_puv/X_muv; real-fiber positive control tests confirming genuine non-trivial rational points survive both QC and full MW sieving ((10,1) X_puv, (16,11) X_pm, C_{5,9,16} T*=12); full vs symmetry disk equality; dual-method live replay on (101,84) independently excluded by both CoveringQC and T2QC; exact Fraction lcert inequalities; other_classes == 0 guard; and combined fiber_status.py tally (2,520 settled, 22 open). Outcome: confirmed.

**Checked by:** ChatGPT (OpenAI), model Luna 6, reasoning Extra High: Independent review: constructed a counterexample to the local height set at q = 17 on fiber (107,84), T = 975. Outcome: disputed.

**Checked by:** Claude (Anthropic), model Claude Opus 5.5: Confirmed the q = 17 counterexample in PARI 2.19.1 (E_UV type I_4, c = 4, point reduces to the singular point); read the root finder; rebuilt E_- (145,48) and reran src/lcert. Outcome: disputed: 1 L-value stands; 79 Chabauty exclusions not established.

**Checked by:** ChatGPT (OpenAI), model 6 Luna, reasoning Extra High: Independent review at commit 70dd96c of the repair of gap (b) (docs/math/covering-qc-local-sets.md): Lemma A, Claim C and Claim E reproved; target inclusion on the 59 fibers confirmed independently (odd primes by a root-trie enumeration and breakpoint audit, q = 2 by class splitting and from Bianchi's tables). Disputed as written for Lemma B at branch values and the tail scan's missing bound, both since corrected. Gap (a) not reviewed here; R-019 stays withdrawn. Outcome: disputed.

**Checked by:** ChatGPT (OpenAI), model 6 Luna, reasoning Extra High: Independent review at commit d057c06 of the repair of gap (a) (docs/math/covering-qc-root-counts.md, src/bseries.py, src/covering_qc_series.py): Strassmann and Hensel reasoning, disk coordinates and the limit at W confirmed; (101, 4) reproduced (84 candidates, 0 after the sieve). Disputed for the integrality of sigma/t, the unchecked precision of k mod p^2, the error omitted by compose_small, the windowed tail bound and the generators on each disk, since corrected. R-019 stays withdrawn. Outcome: disputed.

**Checked by:** ChatGPT (OpenAI), model 6 Luna, reasoning Extra High: Independent re-review at commit b885938 of both corrected repairs: Lemma B, Claim D (rerun and an independent tail implementation, 4,466 tails), the sigma bound and the cancellation of c confirmed; (101, 4) reproduced. Disputed for a fresh-start failure of run_qc_proved, a padded sigma series, an unchecked precision of log G, a two-of-three test in tail_check and floating-point rounding in sigma_envelope, since corrected. R-019 stays withdrawn. Outcome: disputed.

**Scope:** Bielliptic quadratic Chabauty with p-adic sigma functions and minimal-model local-height tables is Bianchi [bianchi2020], Mordell-Weil sieving is Bruin-Stoll [bruinstoll2010], covering curves are Stoll [stoll2019] and Cipollini [cipollini2026] (m <= 100 only; unlicensed archive cite-only), and central L-values follow Cremona [cremona1997], [bcdt2001], [grosszagier1986], [kolyvagin1988]. No per-fiber quadratic Chabauty or covering L-value exclusions in 101 <= m <= 150 were found in the literature searched (see reports/literature/2026-12-19-novelty-review-r019.md).

**Files:** [`data/lvalues/covering_lcert_r019_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/covering_lcert_r019_m101_150.csv), [`data/lvalues/jobs/covering_lcert_r019_m101_150_jobs.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/jobs/covering_lcert_r019_m101_150_jobs.csv), [`data/census/covering_qc_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_m101_150.csv), [`data/census/t2_qc_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/t2_qc_m101_150.csv), [`src/covering_qc.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/covering_qc.py), [`src/t2_qc.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/t2_qc.py), [`src/lcert_census.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert_census.py), [`src/fiber_status.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_status.py), [`docs/math/covering-bielliptic-qc.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/covering-bielliptic-qc.md), [`docs/math/covering-exclusions.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/covering-exclusions.md), [`docs/math/certified-l-values.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/certified-l-values.md)

## R-020: Covering-class exclusions with corrected trace curves: 295 further fibers with 101 ≤ m ≤ 150

Linking the five elliptic curves of each remaining bin leaves two cases; one is ruled out once and for all, and the other is ruled out whenever one of three helper curves has no infinite family of points. With the third helper curve now built correctly, this closes 295 more bins from 101 to 150. That makes 2,414 of 2,542 closed, with 128 still open. It replaces the withdrawn R-017, R-018 and R-019.

**Statement.** On the 423 fibers with 101 ≤ m ≤ 150 left undecided by R-013, R-015 and R-016, the 5-curve coupled 2-Selmer computation with good-prime local images leaves only the identity and infinity covering classes on every fiber (other_classes = 0), and the infinity class is excluded uniformly via E_0(Q(i)) (docs/math/covering-exclusions.md). A fiber is then excluded when one of these curves has rank 0 over Q with the stated torsion: E_+ or E_- (torsion 8), or the trace curve E_tr : Y^2 = X(X + d(U-V)^2)(X - d(U+V)^2), d = sqfree(2UV) (torsion 4). Rank 0 is proved by 2-descent over the Q-isogeny class (PARI 2.19.1) on 292 fibers (139 via E_+, 117 via E_-, 153 via E_tr; 82 only via E_tr; 178 also certified PARI-free by src/descent_cert.py), and by certified L(E, 1) ≠ 0 with modularity, Gross–Zagier and Kolyvagin on 3 more: E_+ on (136,135), E_- on (101,92) and (145,48). The (-1)-twist of E_tr settles none. Together with R-013, R-015 and R-016: 2,414 of 2,542 fibers excluded, 128 undecided.

**Status:** `COMPUTATIONAL`

**Depends on:** R-013 (COMPUTATIONAL); R-015 (COMPUTATIONAL); R-016 (COMPUTATIONAL); docs/math/covering-exclusions.md (PROVED-PREPRINT); docs/math/certified-l-values.md (Gross-Zagier, Kolyvagin; modularity) (PROVED-PEER)

**Sources:** Stoll (2019), Diagonal genus 5 curves, elliptic curves over Q(t), and rational diophantine quintuples, Acta Arith. 190, 239-261 [stoll2019]; Cipollini (2026), Elimination of René Peschmann's 968 remaining hard fibers for the perfect cuboid problem, arXiv:2609.14526, Sec. 2 [cipollini2026]; Silverman (2009), The Arithmetic of Elliptic Curves, 2nd ed., Ch. VII & X [silverman2009]; Cremona (1997), Algorithms for Modular Elliptic Curves, 2nd ed. [cremona1997]; Breuil, Conrad, Diamond, Taylor (2001), modularity [bcdt2001]; Gross, Zagier (1986) [grosszagier1986]; Kolyvagin (1988) [kolyvagin1988]

**Produced by:** Google Antigravity, model Gemini Neon High, reasoning High (Turbo mode) (covering sieve, E_+/E_- census, code), Claude (Anthropic), model Claude Opus 5.5 (corrected E_tr census and counts)

**Checked by:** Claude (Anthropic), model Claude Opus 5.5: Formal review at commit 7b5cb6d: exact SymPy checks of the covering identities, 2,232 finite-field cross-curve checks, 7,780 p-adic local-image samples, independent recomputation of E_+/E_- flags and of E_tr on the proof curve for all 423 fibers. Outcome: confirmed (E_+/E_- flags identical; 292 fibers by descent).

**Checked by:** Google Antigravity, model Gemini Neon High, reasoning High (Turbo mode): Independent corrected E_tr and E_tr^(-1) census on 131 fibers (commit f2ca276, data/census/covering_etr_r020_m101_150.csv). Outcome: confirmed: rank-0 flags agree on all 131 rows.

**Checked by:** ChatGPT (OpenAI), model Luna 6, reasoning Extra High: Independent review at commit 02af237: replayed the covering sieve on all 423 fibers, checked 1,692 curve models including twists, regenerated 215 positive-witness certificates and recomputed the counts; did not rederive the global argument or rerun PARI. Outcome: unclear.

**Scope:** Methods follow Stoll [stoll2019] and Cipollini [cipollini2026], who applied covering curves and certified L-values to all fibers with m <= 100; certified L-values follow [cremona1997], [bcdt2001], [grosszagier1986], [kolyvagin1988]. No per-fiber covering-class exclusions for 101 <= m <= 150 were found in the literature searched (reports/literature/2026-12-21-novelty-review-r020.md).

**Files:** [`data/census/covering_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_m101_150.csv), [`data/census/covering_etr_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_etr_m101_150.csv), [`data/lvalues/covering_lcert_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/covering_lcert_m101_150.csv), [`data/lvalues/covering_lcert_r019_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/covering_lcert_r019_m101_150.csv), [`src/covering_census.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/covering_census.py), [`src/descent_cert.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/descent_cert.py), [`src/lcert_census.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert_census.py), [`src/lcert/lcert.c`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/lcert.c), [`src/fiber_status.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_status.py), [`docs/math/covering-exclusions.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/covering-exclusions.md), [`docs/math/certified-l-values.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/certified-l-values.md), [`reports/cycles/cycle-14.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/cycles/cycle-14.md)

## R-021: Certified L-values on the open fibers: 2 further fibers with 101 ≤ m ≤ 150

For the 128 bins still open, a certified L-value test was run on 82 of the 125 helper curves where it could work. It closes 2 more bins; for the other 80 curves the test could not decide. That makes 2,416 of 2,542 closed, with 126 open.

**Statement.** On the 128 fibers left open by R-020, every test curve was classified by conductor, root number, torsion and 2-descent rank bounds (data/census/open_invariants_m101_150.csv). Of the 125 curves with root number +1, the required torsion, conductor below 2^64 and no earlier L-value run, the 82 with the smallest conductors (up to 3.36 × 10^15) were evaluated with src/lcert. L(E, 1) ≠ 0 is certified for E_- on (109, 84) (torsion 8; the fiber has other_classes = 0) and for the pair curve E_UV on (144, 137) (torsion 4), so both fibers are excluded (docs/math/covering-exclusions.md, docs/math/face-exclusion.md, docs/math/certified-l-values.md). For the other 80 the computed sum is below 10^-4, too small for the certificate to prove L(E, 1) ≠ 0; this does not show that L(E, 1) = 0, and those fibers stay open. Together with earlier results: 2,416 of 2,542 fibers excluded, 126 undecided (data/census/open_fibers_m101_150.csv). (These are the first 82 rows of data/lvalues/lcert_c15_open_m101_150.csv; the later rows are R-025.)

**Status:** `COMPUTATIONAL`

**Depends on:** R-020 (COMPUTATIONAL); docs/math/covering-exclusions.md (PROVED-PREPRINT); docs/math/certified-l-values.md (Gross-Zagier, Kolyvagin; modularity) (PROVED-PEER)

**Sources:** Cremona (1997), Algorithms for Modular Elliptic Curves, 2nd ed. [cremona1997]; Breuil, Conrad, Diamond, Taylor (2001), modularity [bcdt2001]; Gross, Zagier (1986) [grosszagier1986]; Kolyvagin (1988) [kolyvagin1988]

**Produced by:** Claude (Anthropic), model Claude Opus 5.5

**Checked by:** Claude (Anthropic), model Claude Opus 5.5: Same agent: Magma higher descent (R-022) independently gives rank bound 0 for both curves; tests/test_r020_counts.py reproduces the counts. Outcome: consistent (not an independent review).

**Checked by:** ChatGPT (OpenAI), model Luna 6, reasoning Extra High: Independent review at commit 02af237: confirmed the candidate selection, root numbers and conductors (Magma), the dyadic q floors and tail bounds, and the first 2,000 terms of both sums; the full Magma L-value runs failed with a server error. Disputed the wording that the 80 small sums imply analytic rank at least 2 (corrected). Outcome: disputed.

**Checked by:** ChatGPT (OpenAI), model Luna 6, reasoning Extra High: Independent review at commit e4de306: all 896 invariant records recomputed with standalone PARI/GP 2.19.1; independent C sums with their own sieve for the two R-021 curves and five later certificates (agreement with the stored sums within 3e-15; enclosures of L(E,1) bounded away from 0; L(E,1)/Omega close to k/t^2); exact rational checks of the dyadic floors and tail bounds. Found that the general code used 80-digit floating evaluations for Qd and the tail and had no underflow guard; both fixed and all stored certificates rechecked (tests/test_lcert_exact_bounds.py). Outcome: confirmed.

**Scope:** Certified central L-values follow [cremona1997], [bcdt2001], [grosszagier1986], [kolyvagin1988]; the covering and pair-curve arguments follow [stoll2019], [cipollini2026], [peschmann2026b]. No per-fiber results for 101 <= m <= 150 were found in the literature searched (reports/literature/2026-12-21-novelty-review-r021-r022.md).

**Files:** [`data/census/open_invariants_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/open_invariants_m101_150.csv), [`data/lvalues/jobs/lcert_c15_open_jobs.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/jobs/lcert_c15_open_jobs.csv), [`data/lvalues/lcert_c15_open_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/lcert_c15_open_m101_150.csv), [`data/census/jobs/undecided_after_r034_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r034_m101_150.csv), [`src/open_invariants.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/open_invariants.py), [`src/lcert_census.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert_census.py), [`src/lcert/lcert.c`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/lcert.c), [`src/fiber_status.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_status.py), [`reports/cycles/cycle-15.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/cycles/cycle-15.md), [`reports/cycles/cycle-16.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/cycles/cycle-16.md)

## R-022: Higher 2-power isogeny descent (Magma): 16 further fibers with 101 ≤ m ≤ 150, conditional on Magma

A stronger rank test from the Magma program closes 16 more bins, including two that other agents had singled out. Magma is closed-source and no second program here can run the same test, so this result counts only as conditional: if Magma is right, 2,432 of 2,542 bins are closed and 110 are open. On the two bins where an independent test also works, both agree.

**Statement.** On the open fibers, 38 test curves with the required torsion were left undecided by PARI 2.19.1 ellrank (2-descent and the 2-part of the Cassels pairing) at search effort 3 (data/census/open_rank_effort3_m101_150.csv): 36 with rank bound 0 or 2, and 2 with bound 0 to 4 (E_UV on (140, 137), bound 0 or 2 in the earlier isogeny-class run, and E_tr^(-1) on (129, 80)); Magma gives bound 2 for both, so neither is excluded. Magma V2.30-1 TwoPowerIsogenyDescentRankBound [fisher2015], [bosma1997], run from each rational 2-torsion point on the free online calculator (src/magma_descent.py; every input and reply stored in data/census/magma_descent_m101_150.jsonl), gives rank bound 0 for 19 of them: 10 E_tr, 5 E_+, 3 E_-, 1 E_UV, on 18 fibers. With the torsion checked on the same curves and other_classes = 0 for the covering curves, these fibers are excluded. Two of them, (109, 84) and (144, 137), are also excluded unconditionally by R-021, and four more, (109, 30), (123, 116), (125, 102) and (149, 18), by R-025, and two more, (127, 106) and (149, 142), by R-029, so 10 rest on Magma alone. Controls: two curves with two independent points found by PARI get bound 2; E_+ on (136, 135), of rank 0 by a certified L-value, gets bound 0. If the Magma computations are correct: 2,432 of 2,542 fibers excluded at the time (110 undecided); with R-025, 2,433 excluded and 109 undecided (data/census/open_fibers_conditional_m101_150.csv).

**Status:** `CONDITIONAL`

**Depends on:** R-021 (COMPUTATIONAL); docs/math/covering-exclusions.md (PROVED-PREPRINT); Magma V2.30-1 TwoPowerIsogenyDescentRankBound (closed source, not independently verified) (CLAIMED-UNVERIFIED)

**Sources:** Fisher (2015), Higher descents on an elliptic curve with a rational 2-torsion point, arXiv:1509.03234 [fisher2015]; Bosma, Cannon, Playoust (1997), The Magma algebra system I, J. Symbolic Comput. 24, 235-265 [bosma1997]; Cipollini (2026), arXiv:2609.14526 [cipollini2026]; The LMFDB Collaboration, The L-functions and modular forms database, https://www.lmfdb.org [lmfdb2026]

**Produced by:** Claude (Anthropic), model Claude Opus 5.5

**Checked by:** Claude (Anthropic), model Claude Opus 5.5: Same agent: stored replies re-parsed and inputs regenerated (tests/test_magma_descent.py); controls; agreement with certified L-values on (109, 84), (144, 137) and (136, 135). Outcome: consistent (not an independent review).

**Checked by:** Claude (Anthropic), model Claude Opus 5.5: Cycle 16: known-answer test of the same Magma method on 32 LMFDB curves of known rank, 20 of them undecidable by PARI (all bounds equal the LMFDB rank); descent on every other curve of each isogeny class (each of the 19 classes has a second curve with bound 0); PARI point search at effort 5 (no point). Outcome: consistent; still a single closed-source system, so CONDITIONAL.

**Checked by:** ChatGPT (OpenAI), model Luna 6, reasoning Extra High: Independent review at commit 02af237: re-ran all 20 archived Magma inputs (all bounds match), checked rational isomorphism of every curve (c4, c6) and its torsion by point counts. Disputed the wording that all 38 curves had PARI bound 0 or 2 (two had bound 4; corrected; no count changes). Outcome: disputed.

**Scope:** Higher 2-isogeny descent is Fisher [fisher2015]; Cipollini [cipollini2026] used it for fibers with m <= 100. No per-fiber results for 101 <= m <= 150 were found in the literature searched (reports/literature/2026-12-21-novelty-review-r021-r022.md). The status is CONDITIONAL because the computation rests on closed-source Magma with no second system able to repeat it here.

**Files:** [`data/census/jobs/open_rank0or2_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/open_rank0or2_m101_150.csv), [`data/census/open_rank_effort3_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/open_rank_effort3_m101_150.csv), [`data/census/jobs/magma_descent_c15_jobs.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/magma_descent_c15_jobs.csv), [`data/census/magma_descent_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/magma_descent_m101_150.csv), [`data/census/magma_descent_m101_150.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/magma_descent_m101_150.jsonl), [`data/census/jobs/undecided_after_r034_conditional_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r034_conditional_m101_150.csv), [`src/magma_descent.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/magma_descent.py), [`src/open_invariants.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/open_invariants.py), [`src/fiber_status.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_status.py), [`reports/cycles/cycle-15.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/cycles/cycle-15.md), [`tools/validate_magma_descent.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tools/validate_magma_descent.py), [`tools/check_magma_isogenous.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tools/check_magma_isogenous.py), [`data/census/magma_validation_lmfdb.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/magma_validation_lmfdb.csv), [`data/census/magma_validation_lmfdb.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/magma_validation_lmfdb.jsonl), [`data/census/magma_isogenous_check_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/magma_isogenous_check_m101_150.csv), [`data/census/magma_isogenous_check_m101_150.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/magma_isogenous_check_m101_150.jsonl), [`data/census/magma_rank0_pointsearch_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/magma_rank0_pointsearch_m101_150.csv), [`reports/cycles/cycle-16.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/cycles/cycle-16.md)

## R-023: 5,023 of 8,125 fibers with 151 ≤ m ≤ 250 excluded by five factor curves

For the next range of bins, m from 151 to 250, the same five-curve test as for 101 to 150 closes 5,023 of the 8,125 bins; 3,102 are still open there.

**Statement.** For each of the 8,125 admissible fibers with 151 ≤ m ≤ 250, PARI 2.19.1 ellrank (fixed seed, time limit; the run log, which is not kept in the repository, records no timeouts) gives rank upper bound 0 together with rational torsion of order 4 on at least one pair curve E_UV, E_UW or E_VW for 3,780 fibers (data/census/pair_census_m151_250.csv), and on E_2b for 1,243 of the remaining 4,345 (data/census/e2_census_undecided_m151_250.csv). By the argument of docs/math/face-exclusion.md these 5,023 fibers hold no perfect cuboid; 3,102 remain open (data/census/jobs/undecided_after_r023_m151_250.csv). The 127 fibers of R-012 are all among those excluded by E_VW.

**Status:** `COMPUTATIONAL`

**Depends on:** docs/math/face-exclusion.md (elementary; compare de Grey, Gibbs, Helm 2024, section 7.1.3) (PROVED-PEER)

**Sources:** A. de Grey, P. Gibbs, L. Helm, arXiv:2401.06784; carrotRakko/perfect-cuboid-playground (GitHub)

**Produced by:** Claude (Anthropic), model Claude Opus 5.5

**Checked by:** Claude (Anthropic), model Claude Opus 5.5: Agreement with R-012: all 127 of its E3 rank-0 certificates appear among the E_VW exclusions; tests/test_r023_counts.py reproduces the counts. Outcome: consistent (not an independent review).

**Checked by:** ChatGPT (OpenAI), model Luna 6, reasoning Extra High: Independent review at commit 02af237: recomputed the counts 5,023 / 3,102 and the 127 R-012 fibers; checked torsion on 75 sampled curves and their rank bounds by positive-witness 2-Selmer certificates, with Magma higher descent on the five that method left at 2; did not rerun PARI ellrank. Outcome: unclear.

**Checked by:** ChatGPT (OpenAI), model Luna 6, reasoning Extra High: Independent review at commit 3e73b9c: own PARI/GP 2.19.1 census of all 24,375 pair curves and 4,345 E_2b curves (zero differences from the stored torsion and rank bounds, no timeouts); Magma V2.30-1 on a 40-curve sample (35 exclusions with bound 0 and required torsion, 5 positive-rank controls with bound at least 1); symbolic check of the E_2b torsion identities. Unclear only on the absence of timeouts in the original run, whose log is not in the repository. Outcome: unclear.

**Scope:** Same five factor curves and test as for m <= 100 [drew2apps2026], [peschmann2026b]; aggregate face-ratio counts with p <= 1000 [degrey2024] and p <= 200 [carrotrakko2026]. No per-fiber list for 151 <= m <= 250 was found in the literature searched (reports/literature/2026-12-21-novelty-review-r023.md).

**Files:** [`data/census/pair_census_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/pair_census_m151_250.csv), [`data/census/jobs/undecided_after_pairs_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_pairs_m151_250.csv), [`data/census/e2_census_undecided_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/e2_census_undecided_m151_250.csv), [`data/census/jobs/undecided_after_r023_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r023_m151_250.csv), [`src/pair_census.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/pair_census.py), [`src/e2_census.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/e2_census.py), [`src/fiber_curves.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_curves.py), [`src/fiber_status.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_status.py), [`docs/math/face-exclusion.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/face-exclusion.md), [`reports/cycles/cycle-17.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/cycles/cycle-17.md)

## R-024: 990 further fibers with 151 ≤ m ≤ 250 excluded by 2-descent on isogenous curves

A second test, on curves related to the ones R-023 used, closes 990 more bins in the range 151 to 250: 6,013 of 8,125 closed, 2,112 open.

**Statement.** Rank is the same on isogenous curves. For each of the 3,102 fibers with 151 ≤ m ≤ 250 left undecided by R-023, PARI 2.19.1 ellrank (setrand(1), 60 s limit; the run log records no timeouts) was run on every curve isogenous to the pair curves E_UV and E_UW with torsion of order 4, and to E_2b with no torsion point whose X is a nonzero square (9,306 candidate curves, data/census/isogeny_rank_m151_250.csv). On 990 fibers some isogenous curve has rank upper bound 0 (1,074 positive curves: 562 E_UV, 493 E_UW, 19 E_2b), so the factor curve has rank 0 and the fiber is excluded by the argument of R-023. Together with R-023: 6,013 of 8,125 fibers excluded, 2,112 undecided by these tests (data/census/jobs/undecided_after_r024_m151_250.csv).

**Status:** `COMPUTATIONAL`

**Depends on:** R-023 (COMPUTATIONAL); docs/math/face-exclusion.md (elementary; compare de Grey, Gibbs, Helm 2024, section 7.1.3) (PROVED-PEER)

**Sources:** R. Cipollini, arXiv:2609.14526; R. Peschmann, arXiv:2604.28072

**Produced by:** Claude (Anthropic), model Claude Opus 5.5

**Checked by:** Claude (Anthropic), model Claude Opus 5.5: Same code and combiner as R-015 (reviewed); tests/test_r024_counts.py reproduces the counts from the stored tables. Outcome: consistent (not an independent review).

**Checked by:** ChatGPT (OpenAI), model Luna 6, reasoning Extra High: Independent review at commit 1e66470: own PARI/GP 2.19.1 rerun of all 9,306 isogeny-class records (all match, totals match, no timeouts). Unclear only on the absence of timeouts in the original run, whose log is not in the repository. Outcome: unclear.

**Scope:** Method known (Cipollini, arXiv:2609.14526, uses higher 2-isogeny descent for m <= 100, which he reports settling completely; this project used the same isogenous-curve 2-descent for 101 <= m <= 150 in R-015). No per-fiber published list for 151 <= m <= 250 found. See reports/literature/2026-12-22-novelty-review-r024.md.

**Files:** [`data/census/isogeny_rank_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/isogeny_rank_m151_250.csv), [`data/census/jobs/undecided_after_r023_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r023_m151_250.csv), [`data/census/jobs/undecided_after_r024_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r024_m151_250.csv), [`src/isogeny_rank.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/isogeny_rank.py), [`src/fiber_status.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_status.py), [`src/fiber_curves.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_curves.py), [`reports/cycles/cycle-17.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/cycles/cycle-17.md)

## R-025: 5 further fibers with 101 ≤ m ≤ 150 excluded by certified L-values

The rest of the certified L-value run closes 5 more bins in 101 to 150, four of which only Magma had closed before. That makes 2,421 of 2,542 closed, with 121 open; 6 curves were too large for the method.

**Statement.** Continuing R-021 on the remaining 43 of the 125 candidate curves (data/lvalues/jobs/lcert_c15_open_jobs.csv), src/lcert evaluated 37 more (conductors up to 1.04 × 10^17); the other 6 need more than 10^9 terms, beyond what the certificate covers, and are not evaluated. L(E, 1) ≠ 0 is certified for 6 more curves: E_- and E_+ on (123, 116), E_+ on (125, 102), E_+ on (149, 18) and E_+ on (109, 30) (torsion 8; other_classes = 0), and E_UV on (140, 137) (torsion 4), so 5 more fibers are excluded (docs/math/covering-exclusions.md, docs/math/face-exclusion.md, docs/math/certified-l-values.md). For the other 31 the sum is below 10^-4, too small to certify; this does not show that L(E, 1) = 0. Together with earlier results: 2,421 of 2,542 fibers excluded, 121 undecided (data/census/open_fibers_m101_150.csv). Four of the five, (109, 30), (123, 116), (125, 102) and (149, 18), were already excluded conditionally by Magma in R-022, so the two methods agree there.

**Status:** `COMPUTATIONAL`

**Depends on:** R-020 (COMPUTATIONAL); docs/math/covering-exclusions.md (PROVED-PREPRINT); docs/math/certified-l-values.md (Gross-Zagier, Kolyvagin; modularity) (PROVED-PEER)

**Sources:** Cremona (1997), Algorithms for Modular Elliptic Curves, 2nd ed. [cremona1997]; Breuil, Conrad, Diamond, Taylor (2001), modularity [bcdt2001]; Gross, Zagier (1986) [grosszagier1986]; Kolyvagin (1988) [kolyvagin1988]

**Produced by:** Claude (Anthropic), model Claude Opus 5.5

**Checked by:** ChatGPT (OpenAI), model Luna 6, reasoning Extra High: Independent review at commit e4de306 of the first five of these six certificates (independent C sum, enclosures of L(E,1) bounded away from 0, L(E,1)/Omega close to k/t^2); the sixth, (109, 30) E_+, was found later and is not yet independently checked. Outcome: confirmed (5 of 6 curves).

**Checked by:** Claude (Anthropic), model Claude Opus 5.5: tests/test_lcert_exact_bounds.py rechecks every stored certificate with exact bounds; tests/test_r020_counts.py reproduces the counts. Outcome: consistent (not an independent review).

**Checked by:** ChatGPT (OpenAI), model Luna 6, reasoning Extra High: Independent review at commit 1e66470: the sixth certificate (E_+ on (109, 30)) and the counts confirmed; exact bounds, underflow guard and coefficient sieve checked. Found that stored binary64 bounds could round below the exact bound (fixed: stored bounds now round upward). Outcome: confirmed.

**Scope:** Certified central L-values follow [cremona1997], [bcdt2001], [grosszagier1986], [kolyvagin1988]; the covering and pair-curve arguments follow [stoll2019], [cipollini2026], [peschmann2026b]. No per-fiber results for 101 <= m <= 150 were found in the literature searched (reports/literature/2026-12-22-novelty-review-r025.md).

**Files:** [`data/lvalues/lcert_c15_open_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/lcert_c15_open_m101_150.csv), [`data/lvalues/jobs/lcert_c15_open_jobs.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/jobs/lcert_c15_open_jobs.csv), [`data/census/jobs/undecided_after_r034_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r034_m101_150.csv), [`data/census/jobs/undecided_after_r034_conditional_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r034_conditional_m101_150.csv), [`src/lcert/__init__.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/__init__.py), [`src/lcert/lcert.c`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/lcert.c), [`src/lcert_census.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert_census.py), [`src/fiber_status.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_status.py), [`docs/math/certified-l-values.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/certified-l-values.md), [`reports/cycles/cycle-17.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/cycles/cycle-17.md)

## R-026: 1,418 further fibers with 151 ≤ m ≤ 250 excluded by covering classes

The covering test that closed most of the hard bins in 101 to 150 closes 1,418 more in 151 to 250: 7,431 of 8,125 closed, 694 open.

**Statement.** On the 2,112 fibers with 151 ≤ m ≤ 250 left undecided by R-023 and R-024 (data/census/jobs/undecided_after_r024_m151_250.csv), the 5-curve coupled 2-Selmer computation with good-prime local images leaves only the identity and infinity covering classes on every fiber (other_classes = 0), and the infinity class is excluded uniformly via E_0(Q(i)) (docs/math/covering-exclusions.md). A fiber is then excluded when one of these curves has rank 0 over Q with the stated torsion: E_+ or E_- (torsion 8), or the trace curve E_tr : Y^2 = X(X + d(U-V)^2)(X - d(U+V)^2), d = sqfree(2UV) (torsion 4). Rank 0 is proved by 2-descent over the Q-isogeny class (PARI 2.19.1; 30 s limit; the run logs record no timeouts or errors) on 1,418 fibers (669 via E_+, 640 via E_-, 673 via E_tr; 322 only via E_tr; 887 also certified PARI-free by src/descent_cert.py). The (-1)-twist of E_tr settles none. A second run of the trace curves alone (data/census/covering_etr_m151_250.csv) gives the same values on every fiber. Together with R-023 and R-024: 7,431 of 8,125 fibers excluded, 694 undecided (data/census/jobs/undecided_after_r026_m151_250.csv).

**Status:** `COMPUTATIONAL`

**Depends on:** R-023 (COMPUTATIONAL); R-024 (COMPUTATIONAL); docs/math/covering-exclusions.md (PROVED-PREPRINT)

**Sources:** Stoll (2019), Diagonal genus 5 curves, elliptic curves over Q(t), and rational diophantine quintuples, Acta Arith. 190, 239-261 [stoll2019]; Cipollini (2026), Elimination of René Peschmann's 968 remaining hard fibers for the perfect cuboid problem, arXiv:2609.14526, Sec. 2 [cipollini2026]; Silverman (2009), The Arithmetic of Elliptic Curves, 2nd ed., Ch. VII & X [silverman2009]; Cremona (1997), Algorithms for Modular Elliptic Curves, 2nd ed. [cremona1997]; Breuil, Conrad, Diamond, Taylor (2001), modularity [bcdt2001]; Gross, Zagier (1986) [grosszagier1986]; Kolyvagin (1988) [kolyvagin1988]

**Produced by:** Claude (Anthropic), model Claude Opus 5.5

**Checked by:** Claude (Anthropic), model Claude Opus 5.5: Same code and combiner as R-020 (reviewed 2026-12-21 and 2026-12-22); the trace-curve columns of the two runs agree on all 2,112 fibers; tests/test_r026_counts.py reproduces the counts. Outcome: consistent (not an independent review).

**Checked by:** ChatGPT (OpenAI), model Luna 6, reasoning Extra High: Independent review at commit ebe76c3: covering-class results and counts reproduced by an independent rerun (no timeouts or errors). Unclear only on the original run logs, which are not in the repository. Outcome: unclear.

**Scope:** Method as in R-020 (covering classes after Cipollini, arXiv:2609.14526, and Stoll; Bruin-Stoll sieve). No per-fiber published list for 151 <= m <= 250 found. See reports/literature/2026-12-22-novelty-review-r026.md.

**Files:** [`data/census/covering_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_m151_250.csv), [`data/census/covering_etr_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_etr_m151_250.csv), [`data/census/jobs/undecided_after_r024_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r024_m151_250.csv), [`data/census/jobs/undecided_after_r026_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r026_m151_250.csv), [`src/covering_census.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/covering_census.py), [`src/descent_cert.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/descent_cert.py), [`src/fiber_status.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_status.py), [`docs/math/covering-exclusions.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/covering-exclusions.md), [`reports/cycles/cycle-18.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/cycles/cycle-18.md)

## R-027: 97 further fibers with 151 ≤ m ≤ 250 excluded by certified L-values (first batch)

Certified L-values on the smaller half of the in-reach curves close 97 more bins in 151 to 250: 7,528 of 8,125 closed, 597 open. The bigger half is still running.

**Statement.** On the 694 fibers with 151 ≤ m ≤ 250 left undecided by R-026, every test curve with the required torsion (E_UV and E_UW: 4; E_+ and E_-: 8; E_tr: 4) and root number +1 whose sum needs at most 10^9 terms was listed, smallest conductor first: 496 curves on 356 fibers (data/lvalues/jobs/lcert_c18_open_jobs_m151_250.csv). This first batch is the 246 curves evaluated so far with src/lcert (conductors up to 2.84 × 10^15; data/lvalues/lcert_c18_batch1_m151_250.csv). L(E, 1) ≠ 0 is certified for 101 of them (89 E_UW, 3 E_UV, 6 E_-, 3 E_+), so by modularity, Gross–Zagier and Kolyvagin they have rank 0 and 97 more fibers are excluded (docs/math/face-exclusion.md, docs/math/covering-exclusions.md with other_classes = 0, docs/math/certified-l-values.md). For the other 145 the sum is below 10^-4, too small to certify; this does not show that L(E, 1) = 0. Together with earlier results: 7,528 of 8,125 fibers excluded, 597 undecided (data/census/open_fibers_m151_250.csv). The remaining 250 curves are still running.

**Status:** `COMPUTATIONAL`

**Depends on:** R-026 (COMPUTATIONAL); R-020 (COMPUTATIONAL); docs/math/covering-exclusions.md (PROVED-PREPRINT); docs/math/certified-l-values.md (Gross-Zagier, Kolyvagin; modularity) (PROVED-PEER)

**Sources:** Cremona (1997), Algorithms for Modular Elliptic Curves, 2nd ed. [cremona1997]; Breuil, Conrad, Diamond, Taylor (2001), modularity [bcdt2001]; Gross, Zagier (1986) [grosszagier1986]; Kolyvagin (1988) [kolyvagin1988]

**Produced by:** Claude (Anthropic), model Claude Opus 5.5

**Checked by:** Claude (Anthropic), model Claude Opus 5.5: tests/test_lcert_exact_bounds.py rechecks every stored certificate with exact bounds (now including this batch); tests/test_r027_counts.py reproduces the counts. Outcome: consistent (not an independent review).

**Checked by:** ChatGPT (OpenAI), model Luna 6, reasoning Extra High: Independent review at commit ebe76c3: certificates and counts confirmed; new C and Python paths matched the previous program. Stored tail bounds of the batch are nearest-rounded (116 below the exact bound); conservative recomputation leaves all 101 certificates valid. Outcome: confirmed.

**Scope:** Certified central L-values follow [cremona1997], [bcdt2001], [grosszagier1986], [kolyvagin1988]; method as in R-016, R-021 and R-025. No per-fiber results for 151 <= m <= 250 found. See reports/literature/2026-12-22-novelty-review-r027.md.

**Files:** [`data/lvalues/lcert_c18_batch1_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/lcert_c18_batch1_m151_250.csv), [`data/lvalues/jobs/lcert_c18_open_jobs_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/jobs/lcert_c18_open_jobs_m151_250.csv), [`data/census/jobs/undecided_after_r026_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r026_m151_250.csv), [`data/census/jobs/undecided_after_r042_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r042_m151_250.csv), [`src/lcert/__init__.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/__init__.py), [`src/lcert/lcert.c`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/lcert.c), [`src/lcert_census.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert_census.py), [`src/fiber_status.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_status.py), [`docs/math/certified-l-values.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/certified-l-values.md), [`reports/cycles/cycle-18.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/cycles/cycle-18.md)

## R-028: 20 further fibers with 151 ≤ m ≤ 250 excluded by certified L-values (second batch)

More certified L-values close 20 more bins in 151 to 250: 7,548 of 8,125 closed, 577 open.

**Statement.** Continuing R-027 on the 597 fibers with 151 ≤ m ≤ 250 it left open (data/census/jobs/undecided_after_r027_m151_250.csv): the remaining curves of data/lvalues/jobs/lcert_c18_open_jobs_m151_250.csv evaluated since, and two of the 142 curves that need more than 10^9 terms (data/lvalues/jobs/lcert_c18_large_jobs_m151_250.csv), the first and the third in that list (the second stopped on a build error before its sum began, so it has no row and is run again later), 132 curves in all (conductors up to 1.13 × 10^17, up to 1.02 × 10^9 terms; data/lvalues/lcert_c18_batch2_m151_250.csv). L(E, 1) ≠ 0 is certified for 20 of them (9 E_UV, 6 E_-, 5 E_+), so by modularity, Gross–Zagier and Kolyvagin they have rank 0 and 20 more fibers are excluded (docs/math/face-exclusion.md, docs/math/covering-exclusions.md with other_classes = 0, docs/math/certified-l-values.md). For the other 112 the sum is too small to certify; this does not show that L(E, 1) = 0. The a_p came from src/lcert/apgen.c (proved by the Hasse bound, torsion congruences and an exhaustive search; several faster versions, each with the same output as PARI on the 1,405,629 test primes). Together with earlier results: 7,548 of 8,125 fibers excluded, 577 undecided (data/census/open_fibers_m151_250.csv). The rest of the 142 large curves is still running.

**Status:** `COMPUTATIONAL`

**Depends on:** R-027 (COMPUTATIONAL); R-020 (COMPUTATIONAL); docs/math/covering-exclusions.md (PROVED-PREPRINT); docs/math/certified-l-values.md (Gross-Zagier, Kolyvagin; modularity) (PROVED-PEER)

**Sources:** Cremona (1997), Algorithms for Modular Elliptic Curves, 2nd ed. [cremona1997]; Breuil, Conrad, Diamond, Taylor (2001), modularity [bcdt2001]; Gross, Zagier (1986) [grosszagier1986]; Kolyvagin (1988) [kolyvagin1988]

**Produced by:** Claude (Anthropic), model Claude Opus 5.5

**Checked by:** Claude (Anthropic), model Claude Opus 5.5: tests/test_lcert_exact_bounds.py rechecks every stored certificate with exact bounds (now including this batch); tests/test_r028_counts.py reproduces the counts. Outcome: consistent (not an independent review).

**Checked by:** ChatGPT (OpenAI), model Luna 6, reasoning Extra High: Independent review at commit 4078237: counts reproduced; 10 of the 20 certificates resummed with an independent C sum; all 22 stored margins survive larger rounding and tail allowances. Disputed for the statement's 'first two of the 142 curves' (they were the first and the third), since corrected. Outcome: disputed.

**Checked by:** ChatGPT (OpenAI), Work Mode agent, base model GPT-6 as declared (model selector and reasoning setting not shown to the reviewer): Independent review at commit 2f012c0: counts and the 20 certificates reproduced; all 20 resummed with an independent C summation (largest difference 1.91e-13); the 'first and third' correction confirmed from the data. Unclear only because the run log for the second large curve was not in the package (logs are not committed; its entries are quoted in the response). Outcome: unclear.

**Scope:** Certified central L-values follow [cremona1997], [bcdt2001], [grosszagier1986], [kolyvagin1988]; method as in R-016, R-021, R-025 and R-027. No per-fiber results for 151 <= m <= 250 found. See reports/literature/2026-12-22-novelty-review-r028.md.

**Files:** [`data/lvalues/lcert_c18_batch2_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/lcert_c18_batch2_m151_250.csv), [`data/lvalues/jobs/lcert_c18_large_jobs_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/jobs/lcert_c18_large_jobs_m151_250.csv), [`data/census/jobs/undecided_after_r027_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r027_m151_250.csv), [`data/lvalues/jobs/lcert_c18_open_jobs_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/jobs/lcert_c18_open_jobs_m151_250.csv), [`data/census/jobs/undecided_after_r042_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r042_m151_250.csv), [`src/lcert/__init__.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/__init__.py), [`src/lcert/lcert.c`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/lcert.c), [`src/lcert_census.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert_census.py), [`src/fiber_status.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_status.py), [`docs/math/certified-l-values.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/certified-l-values.md), [`reports/cycles/cycle-18.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/cycles/cycle-18.md), [`src/lcert/apgen.c`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/apgen.c)

## R-029: The six largest test curves with 101 ≤ m ≤ 150: two more fibers excluded unconditionally

The six biggest L-value sums in 101 to 150 close 2 more bins without Magma: 2,423 of 2,542 closed, 119 open (109 if Magma is trusted).

**Statement.** R-025 left six test curves on the fibers with 101 ≤ m ≤ 150 that needed more than 10^9 terms (data/lvalues/jobs/lcert_c18_large_jobs_m101_150.csv). With the term cap raised to 4 × 10^9 (docs/math/certified-l-values.md, Limits) all six were evaluated with src/lcert (conductors up to 3.24 × 10^17, up to 1.79 × 10^9 terms; data/lvalues/lcert_c18_large_m101_150.csv). L(E, 1) ≠ 0 is certified for E_- on (127, 106) and E_+ on (149, 142) (torsion 8; other_classes = 0), so by modularity, Gross–Zagier and Kolyvagin they have rank 0 and these 2 fibers are excluded (docs/math/covering-exclusions.md, docs/math/certified-l-values.md). For the other 4 the sum is too small to certify; this does not show that L(E, 1) = 0. Both fibers were already excluded if the Magma results of R-022 are accepted; they no longer depend on Magma. Together with earlier results: 2,423 of 2,542 fibers excluded, 119 undecided (data/census/open_fibers_m101_150.csv; the list after R-025 is data/census/jobs/undecided_after_r025_m101_150.csv); 109 undecided if the Magma results are accepted (data/census/open_fibers_conditional_m101_150.csv), unchanged.

**Status:** `COMPUTATIONAL`

**Depends on:** R-025 (COMPUTATIONAL); R-020 (COMPUTATIONAL); docs/math/covering-exclusions.md (PROVED-PREPRINT); docs/math/certified-l-values.md (Gross-Zagier, Kolyvagin; modularity) (PROVED-PEER)

**Sources:** Cremona (1997), Algorithms for Modular Elliptic Curves, 2nd ed. [cremona1997]; Breuil, Conrad, Diamond, Taylor (2001), modularity [bcdt2001]; Gross, Zagier (1986) [grosszagier1986]; Kolyvagin (1988) [kolyvagin1988]

**Produced by:** Claude (Anthropic), model Claude Opus 5.5

**Checked by:** Claude (Anthropic), model Claude Opus 5.5: tests/test_lcert_exact_bounds.py rechecks every stored certificate with exact bounds (now including these rows); tests/test_r029_counts.py reproduces the counts. Outcome: consistent (not an independent review).

**Checked by:** ChatGPT (OpenAI), model Luna 6, reasoning Extra High: Independent review at commit 4078237: both certificates resummed independently; 2,423 of 2,542 excluded, 119 open, 109 with Magma reproduced; (127, 106) and (149, 142) no longer depend on Magma. Outcome: confirmed.

**Scope:** Certified central L-values follow [cremona1997], [bcdt2001], [grosszagier1986], [kolyvagin1988]; method as in R-016, R-021 and R-025. No per-fiber results for 101 <= m <= 150 found beyond this project's. See reports/literature/2026-12-22-novelty-review-r029.md.

**Files:** [`data/lvalues/lcert_c18_large_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/lcert_c18_large_m101_150.csv), [`data/lvalues/jobs/lcert_c18_large_jobs_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/jobs/lcert_c18_large_jobs_m101_150.csv), [`data/census/jobs/undecided_after_r025_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r025_m101_150.csv), [`data/census/jobs/undecided_after_r025_conditional_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r025_conditional_m101_150.csv), [`data/census/jobs/undecided_after_r034_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r034_m101_150.csv), [`data/census/jobs/undecided_after_r034_conditional_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r034_conditional_m101_150.csv), [`src/lcert/__init__.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/__init__.py), [`src/lcert/lcert.c`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/lcert.c), [`src/lcert_census.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert_census.py), [`src/fiber_status.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_status.py), [`docs/math/certified-l-values.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/certified-l-values.md), [`reports/cycles/cycle-18.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/cycles/cycle-18.md), [`src/lcert/apgen.c`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/apgen.c)

## R-030: 5 more fibers with 101 ≤ m ≤ 150 excluded by certified L-values on E_2b

A curve not tried before with L-values closes 5 more bins in 101 to 150: 2,428 of 2,542 closed, 114 open (104 if Magma is trusted).

**Statement.** On the 119 fibers with 101 ≤ m ≤ 150 left open by R-029 (data/census/jobs/undecided_after_r029_m101_150.csv), the curve E_2b has root number +1 and needs at most 4 × 10^9 terms on six (data/lvalues/jobs/lcert_c18_e2b_jobs_m101_150.csv, from data/census/parity_triage_m101_150.csv). All six were evaluated with src/lcert (conductors up to 6.9 × 10^17, up to 2.66 × 10^9 terms; data/lvalues/lcert_c18_e2b_m101_150.csv). L(E_2b, 1) ≠ 0 is certified for 5 of them, with torsion Z/2 × Z/8, so by modularity, Gross–Zagier and Kolyvagin E_2b has rank 0 there, and rank 0 of E_2b alone excludes the fiber (docs/math/face-exclusion.md, docs/math/certified-l-values.md): (104, 31), (104, 81), (108, 37), (142, 65), (147, 4). For the sixth, (112, 57), the sum is too small to certify; this does not show that L(E_2b, 1) = 0. Together with earlier results: 2,428 of 2,542 fibers excluded, 114 undecided (data/census/open_fibers_m101_150.csv); 104 undecided if the Magma results of R-022 are accepted (data/census/open_fibers_conditional_m101_150.csv).

**Status:** `COMPUTATIONAL`

**Depends on:** R-029 (COMPUTATIONAL); R-014 (COMPUTATIONAL); docs/math/face-exclusion.md (PROVED-PREPRINT); docs/math/certified-l-values.md (Gross-Zagier, Kolyvagin; modularity) (PROVED-PEER)

**Sources:** Cremona (1997), Algorithms for Modular Elliptic Curves, 2nd ed. [cremona1997]; Breuil, Conrad, Diamond, Taylor (2001), modularity [bcdt2001]; Gross, Zagier (1986) [grosszagier1986]; Kolyvagin (1988) [kolyvagin1988]

**Produced by:** Claude (Anthropic), model Claude Opus 5.5

**Checked by:** Claude (Anthropic), model Claude Opus 5.5: tests/test_lcert_exact_bounds.py rechecks every stored certificate with exact bounds (now including these rows); tests/test_r030_counts.py reproduces the counts. Outcome: consistent (not an independent review).

**Checked by:** ChatGPT (OpenAI), Work Mode agent, base model GPT-6 as declared (model selector and reasoning setting not shown to the reviewer): Independent review at commit 2f012c0: the six E2b models, conductors, root numbers and torsion recomputed; all six sums resummed with an independent C summation; the exclusion argument and both census lists (2,428 / 114, and 2,438 / 104 with R-022) reproduced. Outcome: confirmed.

**Scope:** E_2b is de Grey, Gibbs and Helm's EF2 [degrey2024]; certified central L-values follow [cremona1997], [bcdt2001], [grosszagier1986], [kolyvagin1988]. No per-fiber results for 101 <= m <= 150 found beyond this project's. See reports/literature/2026-12-23-novelty-review-r030.md.

**Files:** [`data/lvalues/lcert_c18_e2b_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/lcert_c18_e2b_m101_150.csv), [`data/lvalues/jobs/lcert_c18_e2b_jobs_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/jobs/lcert_c18_e2b_jobs_m101_150.csv), [`data/census/parity_triage_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/parity_triage_m101_150.csv), [`data/census/jobs/undecided_after_r029_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r029_m101_150.csv), [`data/census/jobs/undecided_after_r029_conditional_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r029_conditional_m101_150.csv), [`data/census/jobs/undecided_after_r030_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r030_m101_150.csv), [`data/census/jobs/undecided_after_r030_conditional_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r030_conditional_m101_150.csv), [`src/lcert/__init__.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/__init__.py), [`src/lcert/lcert.c`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/lcert.c), [`src/lcert_census.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert_census.py), [`src/fiber_status.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_status.py), [`docs/math/certified-l-values.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/certified-l-values.md), [`reports/cycles/cycle-18.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/cycles/cycle-18.md), [`src/lcert/apgen.c`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/apgen.c), [`docs/math/face-exclusion.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/face-exclusion.md), [`src/parity_triage.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/parity_triage.py), [`docs/math/parity-triage.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/parity-triage.md)

## R-031: 22 further fibers with 151 ≤ m ≤ 250 excluded by certified L-values (third batch)

More certified L-values close 22 more bins in 151 to 250: 7,570 of 8,125 closed, 555 open.

**Statement.** Continuing R-028 on the 577 fibers with 151 ≤ m ≤ 250 it left open (data/census/jobs/undecided_after_r028_m151_250.csv): the rest of data/lvalues/jobs/lcert_c18_open_jobs_m151_250.csv and 4 more of the 142 curves that need more than 10^9 terms (data/lvalues/jobs/lcert_c18_large_jobs_m151_250.csv), 81 curves in all (conductors up to 1.16 × 10^17, up to 1.04 × 10^9 terms; data/lvalues/lcert_c18_batch3_m151_250.csv). The 43 curves of the open list that have no row were skipped because their fibers were already excluded. L(E, 1) ≠ 0 is certified for 22 of them (10 E_UV, 7 E_-, 5 E_+), so by modularity, Gross–Zagier and Kolyvagin they have rank 0 and 22 more fibers are excluded (docs/math/face-exclusion.md, docs/math/covering-exclusions.md with other_classes = 0, docs/math/certified-l-values.md). For the other 59 the sum is too small to certify; this does not show that L(E, 1) = 0. The a_p came from src/lcert/apgen.c, counted in chunks kept on disk (src/lcert/__init__.py). Together with earlier results: 7,570 of 8,125 fibers excluded, 555 undecided (data/census/open_fibers_m151_250.csv). The rest of the 142 large curves is still running.

**Status:** `COMPUTATIONAL`

**Depends on:** R-028 (COMPUTATIONAL); R-020 (COMPUTATIONAL); docs/math/covering-exclusions.md (PROVED-PREPRINT); docs/math/certified-l-values.md (Gross-Zagier, Kolyvagin; modularity) (PROVED-PEER)

**Sources:** Cremona (1997), Algorithms for Modular Elliptic Curves, 2nd ed. [cremona1997]; Breuil, Conrad, Diamond, Taylor (2001), modularity [bcdt2001]; Gross, Zagier (1986) [grosszagier1986]; Kolyvagin (1988) [kolyvagin1988]

**Produced by:** Claude (Anthropic), model Claude Opus 5.5

**Checked by:** Claude (Anthropic), model Claude Opus 5.5: tests/test_lcert_exact_bounds.py rechecks every stored certificate with exact bounds (now including this batch); tests/test_r031_counts.py reproduces the counts. Outcome: consistent (not an independent review).

**Checked by:** ChatGPT (OpenAI), Work Mode agent, selector "6 Luna", effort "Extra High" as declared: Independent review at commit b885938: the 81 models, conductors, root numbers and torsion recomputed; the 22 certificates re-summed with an independent C summation (a_p from apgen, 12,067 checked against PARI); census and open list reproduced. Outcome: confirmed.

**Scope:** Certified central L-values follow [cremona1997], [bcdt2001], [grosszagier1986], [kolyvagin1988]; method as in R-027 and R-028. No per-fiber results for 151 <= m <= 250 found. See reports/literature/2026-12-23-novelty-review-r031.md.

**Files:** [`data/lvalues/lcert_c18_batch3_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/lcert_c18_batch3_m151_250.csv), [`data/census/jobs/undecided_after_r028_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r028_m151_250.csv), [`data/lvalues/jobs/lcert_c18_large_jobs_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/jobs/lcert_c18_large_jobs_m151_250.csv), [`data/lvalues/jobs/lcert_c18_open_jobs_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/jobs/lcert_c18_open_jobs_m151_250.csv), [`data/census/jobs/undecided_after_r031_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r031_m151_250.csv), [`src/lcert/__init__.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/__init__.py), [`src/lcert/lcert.c`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/lcert.c), [`src/lcert_census.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert_census.py), [`src/fiber_status.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_status.py), [`docs/math/certified-l-values.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/certified-l-values.md), [`reports/cycles/cycle-18.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/cycles/cycle-18.md), [`src/lcert/apgen.c`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/apgen.c)

## R-032: 59 fibers with 101 ≤ m ≤ 150 excluded by covering-curve quadratic Chabauty (proved)

A p-adic method on curves that cover each bin closes 59 more bins in 101 to 150, now with every step proved: 2,487 of 2,542 closed, 55 open (50 if Magma is trusted).

**Statement.** On the 114 fibers with 101 ≤ m ≤ 150 left open by R-030 (data/census/jobs/undecided_after_r030_m101_150.csv), 59 had a covering-curve quadratic Chabauty exclusion in the withdrawn R-019 or in R-020's exploratory runs (data/census/covering_qc_m101_150.csv, data/census/covering_qc_r020_m101_150.csv). Each is rerun by src/covering_qc_proved.py with that row's settings (prime p, precision, saturation bound, ellrank effort with the seed fixed, sieve range), with the two steps for which R-019 was withdrawn replaced: proved root counts on every residue disk (src/covering_qc_series.py, src/bseries.py; docs/math/covering-qc-root-counts.md) and bad-prime target sets checked by complete enumeration (Theorem 2.1′, docs/math/covering-qc-local-sets.md; src/covering_qc_localsets.py, src/covering_qc_q2.py). Every fiber's covering census row has other_classes = 0 (docs/math/covering-exclusions.md), both quotients have rank 1 with generators whose index has no prime factor below the saturation bound, and the Bruin–Stoll Mordell–Weil sieve on the proved candidates leaves no survivor on any of the 59 (31 X_pm, 16 X_puv, 12 X_muv; data/census/covering_qc_proved_m101_150.csv). So X has no rational point other than its four Weierstrass points and the 59 fibers are excluded. On 55 the proved candidates equal the old ones; on (113, 58), (121, 42), (124, 41) and (131, 100) the old root finder had put k₂ ≡ 0 (mod p²) on one quotient, and only the proved candidates are used. Seven of the eight fibers on which no attached curve has root number +1 (docs/math/parity-triage.md) are among the 59; (127, 46) remains. Together with earlier results: 2,487 of 2,542 fibers excluded, 55 undecided (data/census/jobs/undecided_after_r032_m101_150.csv); 50 if the Magma results of R-022 are accepted (data/census/jobs/undecided_after_r032_conditional_m101_150.csv).

**Status:** `COMPUTATIONAL`

**Depends on:** R-030 (COMPUTATIONAL); R-020 (COMPUTATIONAL); docs/math/covering-exclusions.md (PROVED-PREPRINT); docs/math/covering-qc-root-counts.md (corrected after two reviews; confirmed in the review of R-032) (COMPUTATIONAL); docs/math/covering-qc-local-sets.md (Theorem 2.1′; corrected after two reviews; confirmed in the review of R-032) (COMPUTATIONAL); Bianchi (2020) local height tables and quadratic Chabauty for bielliptic curves (PROVED-PEER)

**Sources:** Bianchi (2020), p-adic sigma functions and heights on bielliptic curves [bianchi2020]; Bianchi, Padurariu (2022), rank 2 genus 2 bielliptic curves in the LMFDB [bianchipadurariu2022]; Bruin, Stoll (2010), the Mordell–Weil sieve [bruinstoll2010]; Cipollini (2026), covering curves on the fibers with m ≤ 100 [cipollini2026]

**Produced by:** Claude (Anthropic), model Claude Opus 5.5

**Checked by:** Claude (Anthropic), model Claude Opus 5.5: tests/test_covering_qc_proved.py (the job list, the other_classes guard, one fiber end to end); tests/test_r032_counts.py reproduces the counts and open lists; the whole batch run twice from scratch with identical rows. Outcome: consistent (not an independent review).

**Checked by:** ChatGPT (OpenAI), selector 6 Luna, effort Extra High: independent review of commit e7eacdc: corrections read and tested, local sets and all 59 rows rerun, models and sieve conditions audited, changed residues on (121, 42) lifted by a separate p-adic route, census recomputed. Outcome: confirmed.

**Scope:** Bielliptic quadratic Chabauty follows [bianchi2020] and [bianchipadurariu2022], the sieve [bruinstoll2010]; covering curves for m ≤ 100 are in [cipollini2026]. No per-fiber results for 101 ≤ m ≤ 150 found besides this project's. See reports/literature/2026-12-23-novelty-review-r032.md.

**Files:** [`data/census/covering_qc_proved_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_m101_150.csv), [`data/census/covering_qc_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_m101_150.csv), [`data/census/covering_qc_r020_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_r020_m101_150.csv), [`data/census/covering_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_m101_150.csv), [`data/census/jobs/undecided_after_r030_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r030_m101_150.csv), [`data/census/jobs/undecided_after_r032_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r032_m101_150.csv), [`data/census/jobs/undecided_after_r032_conditional_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r032_conditional_m101_150.csv), [`src/covering_qc_proved.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/covering_qc_proved.py), [`src/covering_qc_series.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/covering_qc_series.py), [`src/bseries.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/bseries.py), [`src/qc_common.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/qc_common.py), [`src/covering_qc.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/covering_qc.py), [`src/covering_qc_localsets.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/covering_qc_localsets.py), [`src/covering_qc_q2.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/covering_qc_q2.py), [`src/fiber_status.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_status.py), [`docs/math/covering-qc-root-counts.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/covering-qc-root-counts.md), [`docs/math/covering-qc-local-sets.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/covering-qc-local-sets.md), [`docs/math/covering-bielliptic-qc.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/covering-bielliptic-qc.md), [`reports/cycles/cycle-18.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/cycles/cycle-18.md)

## R-033: 4 further fibers with 151 ≤ m ≤ 250 excluded by certified L-values (fourth batch)

Certified L-values on the largest curves close 4 more bins in 151 to 250: 7,574 of 8,125 closed, 551 open.

**Statement.** Continuing R-031 on the 555 fibers with 151 ≤ m ≤ 250 it left open (data/census/jobs/undecided_after_r031_m151_250.csv): 23 more of the 142 curves that need more than 10^9 terms (data/lvalues/jobs/lcert_c18_large_jobs_m151_250.csv; conductors up to 1.73 × 10^17, up to 1.66 × 10^9 terms; data/lvalues/lcert_c18_batch4_m151_250.csv). L(E, 1) ≠ 0 is certified for 4 of them (2 E_-, 1 E_+, 1 E_UV), so by modularity, Gross–Zagier and Kolyvagin they have rank 0 and the fibers (174, 103), (248, 67), (248, 225) and (249, 248) are excluded (docs/math/face-exclusion.md, docs/math/covering-exclusions.md with other_classes = 0, docs/math/certified-l-values.md). For the other 19 the sum is too small to certify; this does not show that L(E, 1) = 0. Together with earlier results: 7,574 of 8,125 fibers excluded, 551 undecided (data/census/open_fibers_m151_250.csv at the time; kept as data/census/jobs/undecided_after_r033_m151_250.csv). The rest of the 142 large curves is still running.

**Status:** `COMPUTATIONAL`

**Depends on:** R-031 (COMPUTATIONAL); R-020 (COMPUTATIONAL); docs/math/covering-exclusions.md (PROVED-PREPRINT); docs/math/certified-l-values.md (Gross-Zagier, Kolyvagin; modularity) (PROVED-PEER)

**Sources:** Cremona (1997), Algorithms for Modular Elliptic Curves, 2nd ed. [cremona1997]; Breuil, Conrad, Diamond, Taylor (2001), modularity [bcdt2001]; Gross, Zagier (1986) [grosszagier1986]; Kolyvagin (1988) [kolyvagin1988]

**Produced by:** Claude (Anthropic), model Claude Opus 5.5

**Checked by:** Claude (Anthropic), model Claude Opus 5.5: tests/test_lcert_exact_bounds.py rechecks every stored certificate with exact bounds (now including this batch); tests/test_r033_counts.py reproduces the counts. Outcome: consistent (not an independent review).

**Scope:** Certified central L-values follow [cremona1997], [bcdt2001], [grosszagier1986], [kolyvagin1988]; method as in R-027, R-028 and R-031. No per-fiber results for 151 <= m <= 250 found. See reports/literature/2026-12-23-novelty-review-r033.md.

**Files:** [`data/lvalues/lcert_c18_batch4_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/lcert_c18_batch4_m151_250.csv), [`data/census/jobs/undecided_after_r031_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r031_m151_250.csv), [`data/lvalues/jobs/lcert_c18_large_jobs_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/jobs/lcert_c18_large_jobs_m151_250.csv), [`data/census/jobs/undecided_after_r033_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r033_m151_250.csv), [`src/lcert/__init__.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/__init__.py), [`src/lcert/lcert.c`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/lcert.c), [`src/lcert/apgen.c`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/apgen.c), [`src/lcert_census.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert_census.py), [`src/fiber_status.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_status.py), [`docs/math/certified-l-values.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/certified-l-values.md), [`reports/cycles/cycle-18.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/cycles/cycle-18.md)

## R-034: 10 more fibers with 101 ≤ m ≤ 150 excluded by covering-curve QC with new generators

A rescan, and points found by two other programs, let the proved p-adic method close 10 more bins in 101 to 150: 2,497 of 2,542 closed, 45 open (41 if Magma is trusted).

**Statement.** Of the 55 fibers with 101 ≤ m ≤ 150 left open by R-032 (data/census/jobs/undecided_after_r032_m101_150.csv), 52 had been marked no_rank1_pair and 3 had ended with sieve survivors or a timeout in the earlier covering-QC runs (data/census/covering_qc_m101_150.csv, data/census/covering_qc_r020_m101_150.csv). A rescan with ellrank at effort 1 (data/census/jobs/rank1_scan_m101_150.jsonl) and a search for the missing generators show that ten of them, (104, 3), (104, 23), (106, 3), (107, 84), (108, 89), (113, 24), (127, 46), (129, 128), (133, 118) and (139, 88), have a covering curve whose two quotients have rank 1 with generators. On (106, 3) and (133, 118) ellrank finds both; on the other eight it finds none on one or both quotients, and the points come from other routes, raced by src/generator_search.py (its working files are not kept; the points used are) (data/census/generators_m101_150.csv): 4-descent and point search on the free Magma calculator [cfoss2008], [cfoss2015], [bosma1997] (with class groups bounded under GRH where the unconditional class-group step does not finish), ratpoints 3.2.0 on a two-cover of an isogenous curve [ratpoints2026], and mwrank. Only the point is taken: src/covering_qc_proved.py --generators checks each on its curve and that it has infinite order, and saturates it with ellsaturation up to 500, so neither Magma nor GRH enters the result. The same proved run as R-032 (proved root counts on every residue disk, bad-prime target sets by Theorem 2.1′, the Bruin–Stoll sieve; settings in data/census/jobs/covering_qc_r034_m101_150.csv) leaves no survivor on any of the ten (data/census/covering_qc_proved_r034_m101_150.csv; for (129, 128) at p = 11 and (139, 88) at p = 59, data/census/covering_qc_proved_r034b_m101_150.csv, run on data/census/jobs/covering_qc_r034b_m101_150.csv, which also records the primes that left survivors), and each fiber's covering census row has other_classes = 0 (docs/math/covering-exclusions.md). So the ten fibers are excluded; (127, 46) was the last of the eight fibers on which no attached curve has root number +1. Together with earlier results: 2,497 of 2,542 fibers excluded, 45 undecided (data/census/jobs/undecided_after_r034_m101_150.csv); 41 if the Magma results of R-022 are accepted (data/census/jobs/undecided_after_r034_conditional_m101_150.csv).

**Status:** `COMPUTATIONAL`

**Depends on:** R-032 (COMPUTATIONAL); docs/math/covering-exclusions.md (PROVED-PREPRINT); docs/math/covering-qc-root-counts.md (confirmed in the review of R-032) (COMPUTATIONAL); docs/math/covering-qc-local-sets.md (Theorem 2.1′; confirmed in the review of R-032) (COMPUTATIONAL); Bianchi (2020) local height tables and quadratic Chabauty for bielliptic curves (PROVED-PEER)

**Sources:** Bianchi (2020), p-adic sigma functions and heights on bielliptic curves [bianchi2020]; Bruin, Stoll (2010), the Mordell–Weil sieve [bruinstoll2010]; Cremona, Fisher, O'Neil, Simon, Stoll (2008, 2015), explicit n-descent [cfoss2008], [cfoss2015]; Stoll, ratpoints 3.2.0 [ratpoints2026]; Bosma, Cannon, Playoust (1997), the Magma algebra system [bosma1997]

**Produced by:** Claude (Anthropic), model Claude Opus 5.5

**Checked by:** Claude (Anthropic), model Claude Opus 5.5: tests/test_r034_counts.py (counts, open lists, rows, other_classes, each generator on its curve with infinite order and its height); the first five runs repeated with identical rows; bad-prime local sets and tail checks rerun on all ten families. Outcome: consistent (not an independent review).

**Checked by:** ChatGPT (OpenAI), selector 6 Luna, effort Extra High: independent review of commit ca5ff81: root numbers of all 2,542 fibers and the rank scan recomputed, the eleven generators checked and saturated to 500, the ten proved QC rows rerun with zero survivors, the saturation index argument checked. Outcome: confirmed.

**Checked by:** Antigravity (Google), model Orchestrator Gemini Neon, reasoning High: independent review of tag v0.3.0 from the public repository: the 11 generators checked and saturated to 500, the ten excluding rows replayed identically. Outcome: confirmed.

**Scope:** Same method as R-032 [bianchi2020], [bruinstoll2010]; generators by 4-descent [cfoss2008], [cfoss2015] and ratpoints [ratpoints2026]. No per-fiber results for 101 ≤ m ≤ 150 found besides this project's. See reports/literature/2026-12-24-novelty-review-r034.md.

**Files:** [`data/census/covering_qc_proved_r034_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_r034_m101_150.csv), [`data/census/covering_qc_proved_r034_m101_150.csv.log.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_r034_m101_150.csv.log.jsonl), [`data/census/generators_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_m101_150.csv), [`data/census/jobs/covering_qc_r034_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/covering_qc_r034_m101_150.csv), [`data/census/covering_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_m101_150.csv), [`data/census/covering_qc_r020_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_r020_m101_150.csv), [`data/census/covering_qc_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_m101_150.csv), [`data/census/jobs/undecided_after_r032_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r032_m101_150.csv), [`data/census/jobs/undecided_after_r034_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r034_m101_150.csv), [`data/census/jobs/undecided_after_r034_conditional_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r034_conditional_m101_150.csv), [`src/covering_qc_proved.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/covering_qc_proved.py), [`src/covering_qc_series.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/covering_qc_series.py), [`src/bseries.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/bseries.py), [`src/covering_qc_localsets.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/covering_qc_localsets.py), [`src/fiber_status.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_status.py), [`data/census/covering_qc_proved_r034b_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_r034b_m101_150.csv), [`data/census/jobs/covering_qc_r034b_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/covering_qc_r034b_m101_150.csv), [`src/generator_search.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/generator_search.py)

## R-035: 1,134 more fibers with m ≤ 100 re-proved with this project's own tests (reproduction)

The tests used above m = 100, run on the bins below it, re-prove 1,134 more of them: 1,961 of the 2,040 bins with m ≤ 100 are now checked by the project's own code (all were already settled by others).

**Statement.** Every fiber with m ≤ 100 is settled in the literature [peschmann2026a]–[peschmann2026c], [cipollini2026]; R-008 and R-010 re-proved 827 of the 2,040 by the E3 tests. The other 1,213 (data/census/jobs/undecided_after_e3_m2_100.csv) went through the stages used for 151 ≤ m ≤ 250 (R-023, R-024, R-026), with the same programs and settings: pair curves (data/census/pair_census_m2_100.csv), E_2b (data/census/e2_census_m2_100.csv) and isogenous curves (data/census/isogeny_rank_m2_100.csv) settle 862; on the remaining 351 (data/census/jobs/undecided_after_isogeny_m2_100.csv) every covering census row has other_classes = 0 and the covering and trace curves (data/census/covering_m2_100.csv, data/census/covering_etr_m2_100.csv) settle 234 more, so 1,096 in all (docs/math/face-exclusion.md, docs/math/covering-exclusions.md). On the 117 left, certified L-values (data/lvalues/jobs/lcert_r035_jobs_m2_100.csv: 214 curves with the required torsion, root number +1 and at most 4 × 10^9 terms; first batch of 182 evaluated curves in data/lvalues/lcert_r035_batch1_m2_100.csv) give L(E, 1) ≠ 0 on 39 curves of 38 fibers, so by modularity, Gross–Zagier and Kolyvagin those curves have rank 0 and the fibers are excluded (docs/math/certified-l-values.md). For the other 143 evaluated curves the sum is too small to certify; this does not show that L(E, 1) = 0. In all 1,961 of the 2,040 fibers with m ≤ 100 are re-proved by this project; the other 79 (data/census/jobs/undecided_after_r035_m2_100.csv) rest on the literature alone. The four census stages were run on two machines with identical sorted tables. No fiber contradicts the published results.

**Status:** `COMPUTATIONAL`

**Depends on:** R-008 (COMPUTATIONAL); R-010 (COMPUTATIONAL); docs/math/face-exclusion.md (PROVED-PREPRINT); docs/math/covering-exclusions.md (PROVED-PREPRINT); docs/math/certified-l-values.md (Gross-Zagier, Kolyvagin; modularity) (PROVED-PEER)

**Sources:** Peschmann (2026), perfect cuboid fibers [peschmann2026a], [peschmann2026b], [peschmann2026c]; Cipollini (2026) [cipollini2026]; Cremona (1997), Algorithms for Modular Elliptic Curves, 2nd ed. [cremona1997]; Breuil, Conrad, Diamond, Taylor (2001), modularity [bcdt2001]; Gross, Zagier (1986) [grosszagier1986]; Kolyvagin (1988) [kolyvagin1988]; Kedlaya, Sutherland (2008); smalljac [kedlayasutherland2008], [smalljac2008]

**Produced by:** Claude (Anthropic), model Claude Opus 5.5

**Checked by:** Claude (Anthropic), model Claude Opus 5.5: the census stages were rerun on a second machine and the sorted tables compared (identical); tests/test_r035_counts.py reproduces the counts and lists; tests/test_lcert_exact_bounds.py rechecks every stored certificate with exact bounds. Outcome: consistent (not an independent review).

**Checked by:** ChatGPT (OpenAI), selector 6 Luna, effort Extra High: independent review of commit ca5ff81: the E_2b stage rerun on all 1,213 fibers (identical), the counts and the literature attribution checked; the pair, isogeny and covering stages and the second-machine runs not rerun (their logs were missing from the commit and are now tracked). Outcome: unclear.

**Checked by:** Antigravity (Google), model Orchestrator Gemini Neon, reasoning High: independent review of tag v0.3.0 from the public repository: all five census stages rerun on the 1,213 fibers (identical tables), counts reproduced, models, torsion, other_classes and all L-value rows and certified bounds checked, three sums replayed outside the project's C code. Outcome: confirmed.

**Checked by:** Claude (Anthropic), model Claude Opus 5.5 (claude-opus-5-5[1m]), effort high, a Claude Duet task thread (cross-review of the other model's package): Review of the package at 58ea256: fiber counts and lists reconciled; samples of the E_2b, pair and isogeny stages agree; 18 of 37 modelled L-values agree numerically.. Outcome: confirmed.

**Scope:** An independent reproduction: all these fibers are settled in [peschmann2026a]–[peschmann2026c] and [cipollini2026]; no code or data was taken from them or from the cite-only archive mrricky22/968-fibers. See reports/literature/2026-12-25-novelty-review-r035-r036.md.

**Files:** [`data/census/jobs/undecided_after_e3_m2_100.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_e3_m2_100.csv), [`data/census/pair_census_m2_100.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/pair_census_m2_100.csv), [`data/census/pair_census_m2_100.csv.log.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/pair_census_m2_100.csv.log.jsonl), [`data/census/e2_census_m2_100.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/e2_census_m2_100.csv), [`data/census/e2_census_m2_100.csv.log.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/e2_census_m2_100.csv.log.jsonl), [`data/census/isogeny_rank_m2_100.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/isogeny_rank_m2_100.csv), [`data/census/isogeny_rank_m2_100.csv.log.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/isogeny_rank_m2_100.csv.log.jsonl), [`data/census/jobs/undecided_after_isogeny_m2_100.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_isogeny_m2_100.csv), [`data/census/covering_m2_100.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_m2_100.csv), [`data/census/covering_m2_100.csv.log.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_m2_100.csv.log.jsonl), [`data/census/covering_etr_m2_100.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_etr_m2_100.csv), [`data/census/covering_etr_m2_100.csv.log.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_etr_m2_100.csv.log.jsonl), [`data/lvalues/jobs/lcert_r035_jobs_m2_100.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/jobs/lcert_r035_jobs_m2_100.csv), [`data/lvalues/lcert_r035_batch1_m2_100.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/lcert_r035_batch1_m2_100.csv), [`data/census/jobs/undecided_after_r035_m2_100.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r035_m2_100.csv), [`src/pair_census.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/pair_census.py), [`src/e2_census.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/e2_census.py), [`src/isogeny_rank.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/isogeny_rank.py), [`src/covering_census.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/covering_census.py), [`src/lcert_census.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert_census.py), [`src/lcert/__init__.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/__init__.py), [`src/lcert/lcert.c`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/lcert.c), [`src/lcert/apgen.c`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/apgen.c), [`src/lcert/sjgen.c`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/sjgen.c), [`src/fiber_status.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_status.py), [`docs/math/certified-l-values.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/certified-l-values.md), [`reports/cycles/cycle-20.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/cycles/cycle-20.md)

## R-036: 6 further fibers with 151 ≤ m ≤ 250 excluded by certified L-values (fifth batch)

Certified L-values on the largest curves close 6 more bins in 151 to 250: 7,580 of 8,125 closed, 545 open.

**Statement.** Continuing R-033 on the 551 fibers with 151 ≤ m ≤ 250 it left open (data/census/jobs/undecided_after_r033_m151_250.csv): 56 more of the 142 curves that need more than 10^9 terms (data/lvalues/jobs/lcert_c18_large_jobs_m151_250.csv; data/lvalues/lcert_c18_batch5_m151_250.csv; from 1.5 × 10^8 on, a_p counted by smalljac through src/lcert/sjgen.c, byte-identical to src/lcert/apgen.c). L(E, 1) ≠ 0 is certified for 6 of them (3 E_UV, 2 E_-, 1 E_+), so by modularity, Gross–Zagier and Kolyvagin they have rank 0 and the fibers (213, 68), (217, 120), (222, 203), (238, 211), (239, 20) and (244, 189) are excluded (docs/math/face-exclusion.md, docs/math/covering-exclusions.md with other_classes = 0, docs/math/certified-l-values.md). For the other 50 the sum is too small to certify; this does not show that L(E, 1) = 0. Together with earlier results: 7,580 of 8,125 fibers excluded, 545 undecided (data/census/jobs/undecided_after_r036_m151_250.csv). The rest of the 142 large curves is still running.

**Status:** `COMPUTATIONAL`

**Depends on:** R-033 (COMPUTATIONAL); R-020 (COMPUTATIONAL); docs/math/covering-exclusions.md (PROVED-PREPRINT); docs/math/certified-l-values.md (Gross-Zagier, Kolyvagin; modularity) (PROVED-PEER)

**Sources:** Cremona (1997), Algorithms for Modular Elliptic Curves, 2nd ed. [cremona1997]; Breuil, Conrad, Diamond, Taylor (2001), modularity [bcdt2001]; Gross, Zagier (1986) [grosszagier1986]; Kolyvagin (1988) [kolyvagin1988]; Kedlaya, Sutherland (2008); smalljac [kedlayasutherland2008], [smalljac2008]

**Produced by:** Claude (Anthropic), model Claude Opus 5.5

**Checked by:** Claude (Anthropic), model Claude Opus 5.5: tests/test_lcert_exact_bounds.py rechecks every stored certificate with exact bounds (now including this batch); tests/test_r036_counts.py reproduces the counts. Outcome: consistent (not an independent review).

**Checked by:** ChatGPT (OpenAI), selector 6 Luna, effort Extra High: independent review of commit ca5ff81: conductor, torsion and root number of all 238 L-value rows recomputed, each certified sum checked against a recomputed tail bound, three sums replayed with rational enclosures, counts recomputed. Outcome: confirmed.

**Checked by:** Antigravity (Google), model Orchestrator Gemini Neon, reasoning High: independent review of tag v0.3.0 from the public repository: metadata of all 56 rows, the six certified bounds and the counts checked; the large certified sums were not re-summed in full. Outcome: unclear.

**Scope:** Certified central L-values follow [cremona1997], [bcdt2001], [grosszagier1986], [kolyvagin1988]; method as in R-027 to R-033. No per-fiber results for 151 <= m <= 250 found. See reports/literature/2026-12-25-novelty-review-r035-r036.md.

**Files:** [`data/lvalues/lcert_c18_batch5_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/lcert_c18_batch5_m151_250.csv), [`data/census/jobs/undecided_after_r033_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r033_m151_250.csv), [`data/lvalues/jobs/lcert_c18_large_jobs_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/jobs/lcert_c18_large_jobs_m151_250.csv), [`data/census/jobs/undecided_after_r036_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r036_m151_250.csv), [`src/lcert/__init__.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/__init__.py), [`src/lcert/lcert.c`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/lcert.c), [`src/lcert/apgen.c`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/apgen.c), [`src/lcert/sjgen.c`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/sjgen.c), [`src/lcert_census.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert_census.py), [`src/fiber_status.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_status.py), [`docs/math/certified-l-values.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/certified-l-values.md), [`reports/cycles/cycle-20.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/cycles/cycle-20.md)

## R-037: 48 more fibers with m ≤ 100 re-proved by certified L-values and covering-curve QC (reproduction)

Two more methods re-prove 48 more of the bins with m ≤ 100: 2,009 of 2,040 are now checked by the project's own code, 31 not yet (all were already settled by others).

**Statement.** Of the 79 fibers with m ≤ 100 that R-035 left to the literature (data/census/jobs/undecided_after_r035_m2_100.csv), 48 are excluded again with this project's own code. Five, (65, 48), (69, 22), (74, 3), (86, 9) and (97, 24), by certified L(E_2b, 1) ≠ 0: the rest of the L-value job list of R-035 (data/lvalues/jobs/lcert_r035_jobs_m2_100.csv; 8 more curves, data/lvalues/lcert_r037_batch2_m2_100.csv, a_p for large primes counted by smalljac through src/lcert/sjgen.c) with the face argument of docs/math/face-exclusion.md and docs/math/certified-l-values.md. Forty-three by the covering-curve quadratic Chabauty of R-032 and R-034 with proved root counts and bad-prime target sets by Theorem 2.1′ (src/covering_qc_proved.py --candidates; jobs in data/census/jobs/covering_qc_r037_m2_100.csv from the rank scan data/census/jobs/rank1_scan_m2_100.jsonl; data/census/covering_qc_proved_m2_100.csv): on each, both quotients of one covering curve have rank 1 with generators saturated up to 500, taken from ellrank or, where it finds none, from 4-descent on the free Magma calculator [cfoss2008], [cfoss2015], [bosma1997] (data/census/generators_m2_100.csv; only the point is used, checked on its curve, of infinite order and saturated in PARI, so neither Magma nor GRH enters the result), the Bruin–Stoll sieve leaves no survivor, the bad-prime local sets hold with nothing outside them (data/census/covering_qc_localsets_m2_100.jsonl), and the covering census row has other_classes = 0 (docs/math/covering-exclusions.md). Nine of the 43 were first found on a second machine with points from ratpoints and rerun here with identical rows. Every one of these fibers is already settled in [peschmann2026a]–[peschmann2026c] and [cipollini2026]; this is an independent reproduction. Together with R-008, R-010 and R-035: 2,009 of the 2,040 fibers with m ≤ 100 re-proved by the project's own code, 31 not yet (data/census/not_reproved_m2_100.csv).

**Status:** `COMPUTATIONAL`

**Depends on:** R-035 (COMPUTATIONAL); R-034 (COMPUTATIONAL); docs/math/covering-exclusions.md (PROVED-PREPRINT); docs/math/covering-qc-root-counts.md (confirmed in the review of R-032) (COMPUTATIONAL); docs/math/covering-qc-local-sets.md (Theorem 2.1′; confirmed in the review of R-032) (COMPUTATIONAL); docs/math/face-exclusion.md (PROVED-PREPRINT); docs/math/certified-l-values.md (Gross-Zagier, Kolyvagin; modularity) (PROVED-PEER)

**Sources:** Peschmann (2026), perfect cuboid fibers [peschmann2026a], [peschmann2026b], [peschmann2026c]; Cipollini (2026) [cipollini2026]; Cremona (1997), Algorithms for Modular Elliptic Curves, 2nd ed. [cremona1997]; Breuil, Conrad, Diamond, Taylor (2001), modularity [bcdt2001]; Gross, Zagier (1986) [grosszagier1986]; Kolyvagin (1988) [kolyvagin1988]; Kedlaya, Sutherland (2008); smalljac [kedlayasutherland2008], [smalljac2008]; Bianchi (2020), p-adic sigma functions and heights on bielliptic curves [bianchi2020]; Bruin, Stoll (2010), the Mordell–Weil sieve [bruinstoll2010]; Cremona, Fisher, O'Neil, Simon, Stoll (2008, 2015), explicit n-descent [cfoss2008], [cfoss2015]; Bosma, Cannon, Playoust (1997), the Magma algebra system [bosma1997]

**Produced by:** Claude (Anthropic), model Claude Opus 5.5

**Checked by:** Claude (Anthropic), model Claude Opus 5.5: tests/test_r037_counts.py (counts, lists, rows, other_classes, local sets, generators on their curves with infinite order); nine exclusions found on a second machine rerun here with identical rows; tests/test_lcert_exact_bounds.py rechecks the new certificates with exact bounds. Outcome: consistent (not an independent review).

**Checked by:** ChatGPT (OpenAI), model 6 Luna, reasoning Extra High: Independent review of the v0.6.0 snapshot (045a7a2): count tests and CSV joins reproduced, QC rows and local sets checked; the multi-billion-term L-value sums and the 43 QC runs were not re-run.. Outcome: unclear.

**Checked by:** Claude (Anthropic), model Claude Opus 5.5 (claude-opus-5-5[1m]), effort high, a Claude Duet task thread (cross-review of the other model's package): Review of the package at 58ea256: the 48 removed fibers match; all 43 QC rows reproduce identically; all 39 generators on their curves with infinite order.. Outcome: confirmed.

**Scope:** An independent reproduction: all these fibers are settled in [peschmann2026a]–[peschmann2026c] and [cipollini2026]; no code or data was taken from them or from the cite-only archive mrricky22/968-fibers. See reports/literature/2026-12-25-novelty-review-r037-r038.md.

**Files:** [`data/lvalues/lcert_r037_batch2_m2_100.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/lcert_r037_batch2_m2_100.csv), [`data/lvalues/jobs/lcert_r035_jobs_m2_100.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/jobs/lcert_r035_jobs_m2_100.csv), [`data/census/jobs/undecided_after_r035_m2_100.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r035_m2_100.csv), [`data/census/jobs/rank1_scan_m2_100.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/rank1_scan_m2_100.jsonl), [`data/census/jobs/covering_qc_r037_m2_100.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/covering_qc_r037_m2_100.csv), [`data/census/covering_qc_proved_m2_100.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_m2_100.csv), [`data/census/covering_qc_proved_m2_100.csv.log.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_m2_100.csv.log.jsonl), [`data/census/generators_m2_100.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_m2_100.csv), [`data/census/covering_qc_localsets_m2_100.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_localsets_m2_100.jsonl), [`data/census/jobs/undecided_after_r037_m2_100.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r037_m2_100.csv), [`src/covering_qc_proved.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/covering_qc_proved.py), [`src/generator_search.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/generator_search.py), [`src/covering_qc_localsets.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/covering_qc_localsets.py), [`src/lcert/sjgen.c`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/sjgen.c), [`src/fiber_status.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_status.py), [`tests/test_r037_counts.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tests/test_r037_counts.py)

## R-038: 3 further fibers with 151 ≤ m ≤ 250 excluded by certified L-values (sixth batch)

Certified L-values on the largest curves close 3 more bins in 151 to 250: 7,583 of 8,125 closed, 542 open.

**Statement.** Continuing R-036 on the 545 fibers with 151 ≤ m ≤ 250 it left open (data/census/jobs/undecided_after_r036_m151_250.csv): 9 more of the curves that need more than 10^9 terms (data/lvalues/jobs/lcert_c18_large_jobs_m151_250.csv; data/lvalues/lcert_c18_batch6_m151_250.csv; a_p for large primes counted by smalljac through src/lcert/sjgen.c). L(E, 1) ≠ 0 is certified for 3 of them (1 E_UV, 1 E_+, 1 E_-), so by modularity, Gross–Zagier and Kolyvagin they have rank 0 and the fibers (228, 109), (249, 100) and (197, 166) are excluded (docs/math/face-exclusion.md, docs/math/covering-exclusions.md with other_classes = 0, docs/math/certified-l-values.md). For the other 6 the sum is too small to certify; this does not show that L(E, 1) = 0. Together with earlier results: 7,583 of 8,125 fibers excluded, 542 undecided (data/census/open_fibers_m151_250.csv). The rest of the large curves is still running.

**Status:** `COMPUTATIONAL`

**Depends on:** R-036 (COMPUTATIONAL); R-020 (COMPUTATIONAL); docs/math/covering-exclusions.md (PROVED-PREPRINT); docs/math/certified-l-values.md (Gross-Zagier, Kolyvagin; modularity) (PROVED-PEER)

**Sources:** Cremona (1997), Algorithms for Modular Elliptic Curves, 2nd ed. [cremona1997]; Breuil, Conrad, Diamond, Taylor (2001), modularity [bcdt2001]; Gross, Zagier (1986) [grosszagier1986]; Kolyvagin (1988) [kolyvagin1988]; Kedlaya, Sutherland (2008); smalljac [kedlayasutherland2008], [smalljac2008]

**Produced by:** Claude (Anthropic), model Claude Opus 5.5

**Checked by:** Claude (Anthropic), model Claude Opus 5.5: tests/test_lcert_exact_bounds.py rechecks every stored certificate with exact bounds (now including this batch); tests/test_r038_counts.py reproduces the counts. Outcome: consistent (not an independent review).

**Checked by:** ChatGPT (OpenAI), model 6 Luna, reasoning Extra High: Review of 045a7a2: the three certified rows, the count 7,583 / 8,125 and the exact bounds checked; the three sums of over 2 x 10^9 terms were not re-summed.. Outcome: unclear.

**Scope:** Certified central L-values follow [cremona1997], [bcdt2001], [grosszagier1986], [kolyvagin1988]; method as in R-027 to R-036. No per-fiber results for 151 <= m <= 250 found. See reports/literature/2026-12-25-novelty-review-r037-r038.md.

**Files:** [`data/lvalues/lcert_c18_batch6_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/lcert_c18_batch6_m151_250.csv), [`data/census/jobs/undecided_after_r036_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r036_m151_250.csv), [`data/lvalues/jobs/lcert_c18_large_jobs_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/jobs/lcert_c18_large_jobs_m151_250.csv), [`data/census/jobs/undecided_after_r038_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r038_m151_250.csv), [`src/lcert/__init__.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/__init__.py), [`src/lcert/lcert.c`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/lcert.c), [`src/lcert/apgen.c`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/apgen.c), [`src/lcert/sjgen.c`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/sjgen.c), [`src/lcert_census.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert_census.py), [`src/fiber_status.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fiber_status.py), [`tests/test_r038_counts.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tests/test_r038_counts.py)

## R-039: Master-tuple reduction for primitive Euler bricks and perfect cuboids (Theorem 2.4)

A computer-checked proof in Lean 4 shows that every perfect cuboid scales to a primitive one whose edges fall into one of the numbered fiber bins (m, n), removing the reliance on an unformalized preprint for the census sorting.

**Statement.** Every primitive Euler brick (X, Y, Z) has exactly one odd edge. With X odd, there exists a unique master tuple (a, b, m, n) of admissible fibers (0 < b < a, gcd(a, b) = 1, a - b odd, and similarly for m, n) such that, with U_1 = a^2 - b^2, V_1 = 2ab, U_2 = m^2 - n^2, V_2 = 2mn, and g = gcd(U_1, U_2), we have X = U_1 U_2 / g, Y = V_1 U_2 / g, Z = U_1 V_2 / g, and (V_1 U_2)^2 + (U_1 V_2)^2 = (g f)^2. Every perfect cuboid scales by gcd(gcd(X, Y), Z) to a primitive perfect cuboid and therefore has two edges in ratio (m^2 - n^2) : 2mn for some admissible fiber (m, n). Formalized in Lean 4 (lean/PerfectCuboid/MasterTupleReduction.lean) using only Lean's standard axioms, with a non-degenerate anti-vacuity witness on Halcke's brick (117, 44, 240) -> (11, 2, 8, 5).

**Status:** `PROVED-LEAN`

**Sources:** R. Peschmann, arXiv:2604.28072v1 (2026), Theorem 2.4 & Lemma 2.5 [peschmann2026b]

**Produced by:** Google Antigravity, model Orchestrator Gemini Neon, reasoning High

**Checked by:** Google Antigravity, model Orchestrator Gemini Neon, reasoning High: Lean 4.37.0 lake build and standalone lake env lean (#print axioms: only propext, Classical.choice, Quot.sound); tests/test_golden_library_pilots.py (all 416 primitive Euler bricks, non-primitive brick mutation test, static Lean auditor hygiene check). Outcome: consistent (not an independent review).

**Checked by:** ChatGPT (OpenAI), model 6 Luna, reasoning Extra High: Review of 045a7a2: MasterTupleReduction.lean built with the pinned Lean and Mathlib; only standard axioms.. Outcome: confirmed.

**Checked by:** Lean 4.37.0 kernel with the pinned Mathlib (lake build): After the port to the Lean module system (35ff6b2), which changed only file headers, the project was rebuilt and every #print axioms report compared with the one before the port: identical, standard axioms only.. Outcome: confirmed.

**Scope:** Classical parametrization of primitive Pythagorean triples sharing an odd leg, stated as Theorem 2.4 and Lemma 2.5 in [peschmann2026b]. Formalized here in Lean 4.37.0 (Mathlib 863b4fa) with zero sorry and standard axioms only; cross-checked on all 416 primitive Euler bricks with odd edge below 10^6.

**Files:** [`lean/PerfectCuboid/MasterTupleReduction.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/MasterTupleReduction.lean), [`tests/test_golden_library_pilots.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tests/test_golden_library_pilots.py), [`reports/literature/2026-12-25-peschmann-2604-28072-audit.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/literature/2026-12-25-peschmann-2604-28072-audit.md), [`reports/cycles/cycle-22.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/cycles/cycle-22.md)

## R-040: Algebraic face-exclusion reduction and curve equivalences (Q_AB ↔ E_AB, E_3 ≅ Q_VW, E_uV ~_2 E_2b)

Computer-checked Lean 4 proofs establish the exact algebraic maps linking a perfect cuboid in a fiber to points on the pair curves and E_2b, and prove symbolically that Peschmann's E_3 and E_uV match the project's curves on every fiber.

**Statement.** For positive rationals U, V, W with U^2 + V^2 = W^2 and U != V, the explicit rational maps phi(t, z) = (2t^2 + A^2 + B^2 - 2z, -2t x) and psi(x, y) = (-y/(2x), (y/(2x))^2 + (A^2+B^2-x)/2) give a bijection over Q between Q_AB : z^2 = (t^2+A^2)(t^2+B^2) and {(x, y) in E_AB(Q) | x != 0} where E_AB : y^2 = x(x - (A+B)^2)(x - (A-B)^2). Any perfect cuboid with edges in ratio U : V yields an affine point (x, y) on E_AB with y != 0 (distinct from the three pairwise distinct 2-torsion points); hence if every affine point on E_UV, E_UW, or E_VW has y = 0, no such cuboid exists. In addition, Q_VW is birationally equivalent over Q to Peschmann's E_3 via w = 2U/t, Y = 4U^2 z / t^2; Peschmann's E_uV is 2-isogenous over Q to E_2b; a cuboid yields a point on E_2b with four rational squares whose X-coordinate cannot equal 0 or -U^2 V^2; and E_uV carries six distinct finite rational points (+-2, +-4U^2) and (+-2V/W, 0) with (+-2V/W)^2 - 4 = -4U^2/W^2 < 0 never a rational square. Formalized in Lean 4 (lean/PerfectCuboid/FaceExclusion.lean and lean/PerfectCuboid/CurveEquivalences.lean) using only Lean's standard axioms.

**Status:** `PROVED-LEAN`

**Sources:** A. de Grey, P. Gibbs, L. Helm, Geombinatorics 33(3) (2024) 107-131, arXiv:2401.06784 [degrey2024]; R. Peschmann, arXiv:2604.28072v1 (2026) [peschmann2026b]

**Produced by:** Google Antigravity, model Orchestrator Gemini Neon, reasoning High

**Checked by:** Google Antigravity, model Orchestrator Gemini Neon, reasoning High: Lean 4.37.0 lake build and standalone lake env lean (#print axioms: only propext, Classical.choice, Quot.sound); tests/test_golden_library_pilots.py (PARI exact minimal-model & quadratic-twist match against src/fiber_curves.py, ellisomat 2-isogeny E_uV ~_2 E_2b, Halcke witness, 4 planted-mistake tests, static Lean auditor). Outcome: consistent (not an independent review).

**Checked by:** ChatGPT (OpenAI), model 6 Luna, reasoning Extra High: Review of 045a7a2: FaceExclusion.lean and CurveEquivalences.lean built; only standard axioms.. Outcome: confirmed.

**Checked by:** Lean 4.37.0 kernel with the pinned Mathlib (lake build): After the port to the Lean module system (35ff6b2), which changed only file headers, the project was rebuilt and every #print axioms report compared with the one before the port: identical, standard axioms only.. Outcome: confirmed.

**Scope:** Classical algebraic reductions of docs/math/face-exclusion.md and [degrey2024] §7.1.3, plus exact symbolic equivalences with [peschmann2026b]'s E_3 and E_uV. Per-fiber rank/torsion certifications (PARI 2-descent, L(E, 1) != 0, Mazur's theorem) remain outside the Lean kernel.

**Files:** [`lean/PerfectCuboid/FaceExclusion.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/FaceExclusion.lean), [`lean/PerfectCuboid/CurveEquivalences.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/CurveEquivalences.lean), [`tests/test_golden_library_pilots.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tests/test_golden_library_pilots.py), [`docs/math/face-exclusion.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/face-exclusion.md), [`reports/cycles/cycle-22.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/cycles/cycle-22.md)

## R-041: Algebraic covering-class exclusions in Lean 4 (E_0(Q(i)) infinity class and E_pm -> C_pm)

A computer-checked Lean 4 proof verifies the Gaussian-rational identity that rules out the infinity covering class uniformly on every fiber, and verifies the covering map and torsion degeneracy of the cross-cover elliptic curves E_+ and E_-.

**Statement.** Formalizes the algebraic core of Sections 3 and 4.1 of docs/math/covering-exclusions.md in Lean 4 (lean/PerfectCuboid/CoveringExclusions.lean) over a self-contained Gaussian-rational CommRing Qi: (1) proves S^2 = 2(W y_U + U y_W)(W y_V + V y_W) W^4 ((y_W + T)^4 - (U + iV)^4) on the genus-5 cuboid fiber curve C_{U,V,W} via three factored lemmas, proves mu = (y_W + T)/(U + iV) is never in {0, +-1, +-i} for U, V > 0 and y_W + T != 0, and deduces uniform exclusion of the infinity covering class d_infty(P) = 1 assuming w^2 = mu^4 - 1 has only the degenerate Q(i)-solutions (from rk E_0(Q(i)) = 0, |E_0(Q(i))| = 8); (2) proves the Section 4.1 cross-cover identity R^2 = 2(y_U + y_W)(y_V + y_W)(y_U y_V - UV)(T^2 - UV + y_U y_V), the rational covering map E_pm -> C_pm away from X^2 = (2 W R_pm)^2, and that all seven finite visible torsion points of E_pm map exclusively to poles or degenerate values s in {0, +-1, +-R_pm/W}, with an anti-vacuity witness on (U, V, W) = (3, 4, 5).

**Status:** `PROVED-LEAN`

**Sources:** M. Stoll, Acta Arith. 190 (2019), 239-261 [stoll2019]; R. Cipollini, arXiv:2609.14526 (2026), Sec. 2 [cipollini2026]

**Produced by:** Google Antigravity, model Orchestrator Gemini Neon, reasoning High

**Checked by:** Google Antigravity, model Orchestrator Gemini Neon, reasoning High: Lean 4.37.0 lake build and standalone lake env lean (#print axioms: only propext, Classical.choice, Quot.sound); tests/test_golden_library_pilots.py (E_pm -> C_pm and torsion checks across 4 fibers, Mutation 6 dropping V > 0, static Lean auditor hygiene check). Outcome: consistent (not an independent review).

**Checked by:** ChatGPT (OpenAI), model 6 Luna, reasoning Extra High: Review of 045a7a2: CoveringExclusions.lean built; seven axiom reports, standard axioms only.. Outcome: confirmed.

**Checked by:** Lean 4.37.0 kernel with the pinned Mathlib (lake build): After the port to the Lean module system (35ff6b2), which changed only file headers, the project was rebuilt and every #print axioms report compared with the one before the port: identical, standard axioms only.. Outcome: confirmed.

**Scope:** Algebraic core of docs/math/covering-exclusions.md Sections 3 and 4.1. Kernel-checked in Lean 4.37.0 (Mathlib 863b4fa) with zero sorry and standard axioms only. The classical rank-0 structure of E_0(Q(i)) and per-fiber 2-Selmer/rank-0 certifications remain outside the Lean kernel.

**Files:** [`lean/PerfectCuboid/CoveringExclusions.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/CoveringExclusions.lean), [`tests/test_golden_library_pilots.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tests/test_golden_library_pilots.py), [`docs/math/covering-exclusions.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/covering-exclusions.md), [`reports/cycles/cycle-23.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/cycles/cycle-23.md)

## R-042: 49 further fibers with 151 <= m <= 250 excluded by proved covering-curve QC

Proved quadratic Chabauty on covering curves closes 49 more bins in 151 to 250 (28 in 151-200 and 21 in 201-250): 7,632 of 8,125 closed, 493 open.

**Statement.** Continuing R-038 on the 542 fibers with 151 <= m <= 250 it left open (data/census/jobs/undecided_after_r038_m151_250.csv): Cycle 23 rank-1 scans identified 56 generator-ready fibers (32 in 151-200, 24 in 201-250). Running src/covering_qc_proved.py --candidates with proved root counts and bad-prime target sets by Theorem 2.1 prime (data/census/covering_qc_proved_m151_200.csv and data/census/covering_qc_proved_m201_250.csv) excludes 49 new fibers (28 in 151-200, 21 in 201-250; 50 covering-curve specs total), each with final_surv == 0, other_classes == 0 (docs/math/covering-exclusions.md), and zero bad-prime local-set exceptions (data/census/covering_qc_localsets_m151_200.jsonl: 696 rows, 0 outside; data/census/covering_qc_localsets_m201_250.jsonl: 572 rows, 0 outside). Seven of the 56 ready fibers remain open ((166,133), (177,64), (183,130), (198,107), (202,121), (240,169), (242,39)). Together with earlier results: 7,632 of 8,125 fibers in 151 <= m <= 250 excluded, 493 undecided (210 in 151-200, 283 in 201-250; data/census/jobs/undecided_after_r042_m151_250.csv).

**Status:** `COMPUTATIONAL`

**Depends on:** R-038 (COMPUTATIONAL); R-034 (COMPUTATIONAL); docs/math/covering-exclusions.md (PROVED-PREPRINT); docs/math/covering-qc-root-counts.md (COMPUTATIONAL); docs/math/covering-qc-local-sets.md (COMPUTATIONAL)

**Sources:** Bianchi (2020), p-adic sigma functions and heights on bielliptic curves [bianchi2020]; Bruin, Stoll (2010), the Mordell-Weil sieve [bruinstoll2010]; Stoll (2019), diagonal genus-5 two-coverings [stoll2019]; Cipollini (2026) [cipollini2026]

**Produced by:** Google Antigravity, model Orchestrator Gemini Neon, reasoning High

**Checked by:** Google Antigravity, model Orchestrator Gemini Neon, reasoning High: tests/test_r042_counts.py (fiber_status.collect replay, final_surv == 0, other_classes == 0, bad-prime local sets 696 + 572 rows with 0 outside and 0 errors). Outcome: consistent (not an independent review).

**Checked by:** ChatGPT (OpenAI), model 6 Luna, reasoning Extra High: Review of 045a7a2: row and open-list tests and the saved local sets checked; the 50 QC runs were not re-run.. Outcome: unclear.

**Scope:** Uses the proved covering-curve QC pipeline of R-032 and R-034 unchanged on Cycle 23 ellrank-ready candidates. One timeout occurred on the non-excluded fiber (202, 121) at p=67; zero errors across both runs.

**Files:** [`data/census/covering_qc_proved_m151_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_m151_200.csv), [`data/census/covering_qc_proved_m151_200.csv.log.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_m151_200.csv.log.jsonl), [`data/census/covering_qc_localsets_m151_200.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_localsets_m151_200.jsonl), [`data/census/jobs/covering_qc_c24_m151_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/covering_qc_c24_m151_200.csv), [`data/census/covering_qc_proved_m201_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_m201_250.csv), [`data/census/covering_qc_proved_m201_250.csv.log.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_m201_250.csv.log.jsonl), [`data/census/covering_qc_localsets_m201_250.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_localsets_m201_250.jsonl), [`data/census/jobs/covering_qc_c24_m201_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/covering_qc_c24_m201_250.csv), [`data/census/jobs/undecided_after_r038_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r038_m151_250.csv), [`data/census/jobs/undecided_after_r042_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r042_m151_250.csv), [`src/covering_qc_proved.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/covering_qc_proved.py), [`src/covering_qc_localsets.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/covering_qc_localsets.py), [`tests/test_r042_counts.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tests/test_r042_counts.py), [`reports/cycles/cycle-24.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/cycles/cycle-24.md)

## R-043: Algebraic Q(i)-trace curve reduction E_tr formalized in Lean 4

A computer-checked Lean 4 proof verifies the algebraic trace-curve equations, the twist-scaling correction, the (-1)-twist map, and the four 2-torsion elimination cases in covering-exclusions Section 4.2.

**Statement.** Formalizes the algebraic core of Section 4.2 of docs/math/covering-exclusions.md in Lean 4 (lean/PerfectCuboid/TraceCurve.lean, 14 public theorems, zero sorry, zero native_decide, standard axioms [propext, Classical.choice, Quot.sound] only), reusing CoveringExclusions.Qi: k = W^2/(UV) > 2; Q(i) quartic factorization; (alpha, beta) system and beta quartic; explicit Mordell map (x_tr, y_tr) on E_tr; bidirectional twisted Weierstrass equivalence with Y^2 = X(X + d(U-V)^2)(X - d(U+V)^2) for 2UV = d s^2; twist-scaling invariance under (d, s) -> (d t^2, s/t); anti-trace (-1)-twist isomorphism preserving finite 2-torsion; all four 2-torsion degeneracy cases (O, (-8,0), (8+8k,0), (8-8k,0) yielding (2UV(lam - 1/lam))^2 = 2UV(W^2 - 4UV)); and (3,4,5) anti-vacuity witness.

**Status:** `PROVED-LEAN`

**Sources:** R. Cipollini, arXiv:2609.14526 (2026), Sec. 2 [cipollini2026]; M. Stoll, Acta Arith. 190 (2019), 239-261 [stoll2019]

**Produced by:** Google Antigravity, model Orchestrator Gemini Neon, reasoning High

**Checked by:** Google Antigravity, model Orchestrator Gemini Neon, reasoning High: Lean 4.37.0 lake build (4,225 jobs) and #print axioms on all 14 public theorems (only propext, Classical.choice, Quot.sound); tests/test_golden_library_pilots.py (exact PARI twist match on E_tr and E_tr^{(-1)}, Mutation 7 catching untwisted R-017..R-019 model, 5-file Lean auditor check). Outcome: consistent (not an independent review).

**Checked by:** ChatGPT (OpenAI), model 6 Luna, reasoning Extra High: Review of 045a7a2: TraceCurve.lean built; 21 axiom printouts, standard axioms only.. Outcome: confirmed.

**Checked by:** Lean 4.37.0 kernel with the pinned Mathlib (lake build): After the port to the Lean module system (35ff6b2), which changed only file headers, the project was rebuilt and every #print axioms report compared with the one before the port: identical, standard axioms only.. Outcome: confirmed.

**Scope:** Algebraic core of docs/math/covering-exclusions.md Section 4.2. Kernel-checked in Lean 4.37.0 (Mathlib 863b4fa) with zero sorry and standard axioms only. Fermat right-triangle theorem (Case 4 final step) and per-fiber 2-Selmer/rank-0 certifications remain outside the Lean kernel.

**Files:** [`lean/PerfectCuboid/TraceCurve.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/TraceCurve.lean), [`tests/test_golden_library_pilots.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tests/test_golden_library_pilots.py), [`docs/math/covering-exclusions.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/math/covering-exclusions.md), [`reports/cycles/cycle-24.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/cycles/cycle-24.md)

## R-044: 2 further fibers with m <= 100 re-proved by deeper primes in covering-curve QC (reproduction)

Deeper primes in proved covering-curve quadratic Chabauty re-prove 2 more bins with m <= 100: 2,011 of 2,040 are now checked by this project code, 29 left.

**Statement.** Continuing R-037 on the 31 fibers with m <= 100 left to the literature (data/census/jobs/undecided_after_r037_m2_100.csv): running the 4th through 6th good ordinary primes (data/census/jobs/covering_qc_c24_m2_100_deeper.csv) in src/covering_qc_proved.py --candidates on the 4 generator-ready fibers ((28,27), (64,49), (67,66), (83,54)) excludes (64, 49) (X_puv, p = 59, final_surv = 0, 205.5 s) and (67, 66) (X_muv, p = 107, final_surv = 0, 600.2 s) with other_classes == 0 and verified bad-prime local sets (data/census/covering_qc_localsets_c24_m2_100.jsonl: 48 rows, 0 outside, 0 errors). Both fibers were already settled in [cipollini2026]; this is an independent reproduction. Together with R-008, R-010, R-035, and R-037: 2,011 of 2,040 fibers with m <= 100 re-proved by the project code, 29 remaining (data/census/not_reproved_m2_100.csv).

**Status:** `COMPUTATIONAL`

**Depends on:** R-037 (COMPUTATIONAL); R-034 (COMPUTATIONAL); docs/math/covering-exclusions.md (PROVED-PREPRINT); docs/math/covering-qc-root-counts.md (COMPUTATIONAL); docs/math/covering-qc-local-sets.md (COMPUTATIONAL)

**Sources:** Cipollini (2026) [cipollini2026]; Bianchi (2020), p-adic sigma functions and heights on bielliptic curves [bianchi2020]; Bruin, Stoll (2010), the Mordell-Weil sieve [bruinstoll2010]

**Produced by:** Google Antigravity, model Orchestrator Gemini Neon, reasoning High

**Checked by:** Google Antigravity, model Orchestrator Gemini Neon, reasoning High: tests/test_r044_counts.py (fiber_status.collect replay, final_surv == 0, other_classes == 0, 48 local-set rows with 0 outside and 0 errors). Outcome: consistent (not an independent review).

**Checked by:** ChatGPT (OpenAI), model 6 Luna, reasoning Extra High: Review of 045a7a2: both fibers replayed with zero survivors; all 48 local-set rows identical.. Outcome: confirmed.

**Checked by:** ChatGPT (OpenAI), model 6 Luna, reasoning Extra High: Review of 77d93a0: both excluding rows reproduced in old and new comparison modes; 48 local-set rows identical.. Outcome: confirmed.

**Checked by:** Claude (Anthropic), model Claude Opus 5.5 (claude-opus-5-5[1m]), effort high, a Claude Duet task thread (cross-review of the other model's package): Review of the package at 58ea256: both excluding rows reproduce identically.. Outcome: confirmed.

**Scope:** Independent reproduction of two fibers already settled in [cipollini2026]. (28,27) left final_surv=4 at p=67,83 (p=107 timeout) and (83,54) left final_surv=44 at p=59 (p=67,107 timeout).

**Files:** [`data/census/covering_qc_proved_c24_m2_100.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c24_m2_100.csv), [`data/census/covering_qc_proved_c24_m2_100.csv.log.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c24_m2_100.csv.log.jsonl), [`data/census/covering_qc_localsets_c24_m2_100.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_localsets_c24_m2_100.jsonl), [`data/census/jobs/covering_qc_c24_m2_100_deeper.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/covering_qc_c24_m2_100_deeper.csv), [`data/census/jobs/undecided_after_r037_m2_100.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r037_m2_100.csv), [`data/census/jobs/undecided_after_r044_m2_100.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r044_m2_100.csv), [`src/covering_qc_proved.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/covering_qc_proved.py), [`src/covering_qc_localsets.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/covering_qc_localsets.py), [`tests/test_r044_counts.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tests/test_r044_counts.py), [`reports/cycles/cycle-24.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/cycles/cycle-24.md)

## R-045: 5 further fibers with m <= 100 re-proved by covering-curve QC (reproduction)

Isogeny-class rank-1 discovery, alternate primes, and Magma 2+4 descent on 2-isogenous curves re-prove 5 more bins with m <= 100: 2,016 of 2,040 are now checked by this project code, 24 left.

**Statement.** Continuing R-044 on the 29 fibers with m <= 100 left to the literature (data/census/jobs/undecided_after_r044_m2_100.csv): 5 more are excluded with src/covering_qc_proved.py --candidates (data/census/jobs/covering_qc_c25_m2_100.csv): (40, 1) (X_muv, p = 11, 5.5 s) and (87, 28) (X_pm, p = 19, 4.2 s) unlocked via ellisomat isogeny-class rank-(1, 1) discovery with PARI generators; (83, 54) (X_puv, p = 19, ell_max = 20001, 238.9 s) after p = 11 at ell_max = 50001 left final_surv = 2; and (61, 14) (X_puv, p = 11, 4.2 s) and (79, 58) (X_puv, p = 11, 13.2 s) unlocked via Magma 2.30-1 TwoDescent+FourDescent on 2-isogenous curves [bosma1997], [cfoss2008], [cfoss2015] (data/census/generators_c25_m2_100.csv; all three points mapped back, verified on-curve with infinite order, and 500-saturated in PARI, so neither Magma nor GRH enters the result). All 5 have other_classes == 0, final_surv == 0, same_as_old == True, verified bad-prime local sets (data/census/covering_qc_localsets_c25_m2_100.jsonl: 108 rows, 0 outside, 0 errors), and Claim E q = 2 checks verified with outside = [] and unresolved = 0. All five fibers were already settled in [cipollini2026]; this is an independent reproduction. Together with R-008, R-010, R-035, R-037, and R-044: 2,016 of 2,040 fibers with m <= 100 re-proved by the project code, 24 remaining (data/census/jobs/undecided_after_r045_m2_100.csv).

**Status:** `COMPUTATIONAL`

**Depends on:** R-044 (COMPUTATIONAL); R-037 (COMPUTATIONAL); R-034 (COMPUTATIONAL); docs/math/covering-exclusions.md (PROVED-PREPRINT); docs/math/covering-qc-root-counts.md (COMPUTATIONAL); docs/math/covering-qc-local-sets.md (COMPUTATIONAL)

**Sources:** Cipollini (2026) [cipollini2026]; Bianchi (2020), p-adic sigma functions and heights on bielliptic curves [bianchi2020]; Bruin, Stoll (2010), the Mordell-Weil sieve [bruinstoll2010]; Bosma, Cannon, Playoust (1997), the Magma algebra system [bosma1997]; Creutz, Stoll / Fisher (2008, 2015), four-descent on elliptic curves [cfoss2008], [cfoss2015]

**Produced by:** Google Antigravity, model Orchestrator Gemini Neon, reasoning High

**Checked by:** Google Antigravity, model Orchestrator Gemini Neon, reasoning High: tests/test_r045_counts.py (fiber_status.collect replay, final_surv == 0, other_classes == 0, 108 local-set rows with 0 outside and 0 errors) and src/covering_qc_q2.py:q2_classes Claim E q = 2 check on all 5 curves. Outcome: consistent (not an independent review).

**Checked by:** ChatGPT (OpenAI), model 6 Luna, reasoning Extra High: Review of 045a7a2: five fibers replayed with zero survivors; 108 local-set rows and the q = 2 checks identical.. Outcome: confirmed.

**Checked by:** ChatGPT (OpenAI), model 6 Luna, reasoning Extra High: Review of 77d93a0: five rows reproduced; 108 local-set rows identical; the three generators checked on their curves, of infinite order and 500-saturated in PARI.. Outcome: confirmed.

**Checked by:** Claude (Anthropic), model Claude Opus 5.5 (claude-opus-5-5[1m]), effort high, a Claude Duet task thread (cross-review of the other model's package): Review of the package at 58ea256: all five excluding rows reproduce identically.. Outcome: confirmed.

**Scope:** Independent reproduction of five fibers already settled in [cipollini2026]. (28, 27) X_pm leaves final_surv = 4 because x = +-48577/17 gives four genuine non-cuboid rational points; (84, 47) remains inconclusive (rank (0, 2), L ~ 0).

**Files:** [`data/census/covering_qc_proved_c25_m2_100.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c25_m2_100.csv), [`data/census/covering_qc_proved_c25_m2_100.csv.log.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c25_m2_100.csv.log.jsonl), [`data/census/covering_qc_localsets_c25_m2_100.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_localsets_c25_m2_100.jsonl), [`data/census/generators_c25_m2_100.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_c25_m2_100.csv), [`data/census/jobs/covering_qc_c25_m2_100.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/covering_qc_c25_m2_100.csv), [`data/census/jobs/undecided_after_r044_m2_100.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r044_m2_100.csv), [`data/census/jobs/undecided_after_r045_m2_100.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/undecided_after_r045_m2_100.csv), [`src/covering_qc_proved.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/covering_qc_proved.py), [`src/covering_qc_localsets.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/covering_qc_localsets.py), [`tests/test_r045_counts.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tests/test_r045_counts.py), [`reports/cycles/cycle-25.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/cycles/cycle-25.md)

## R-046: Eight opposite-edge ratios c:d:g excluded by PARI-free 2-Selmer descent

An independent check using a different way of slicing the cuboid equations proves that no perfect cuboid can have the ratio of an edge, its opposite face diagonal, and the space diagonal equal to 3:4:5, 4:3:5, 5:12:13, 12:5:13, 8:15:17, 16:63:65, 64:1023:1025, or 128:4095:4097. This does not close any whole master-tuple bin.

**Statement.** Under the opposite-edge projection c:d:g = H:K:L (H^2 + K^2 = L^2, primitive positive integers), a positive perfect cuboid requires a rational point with 0 < Z < H^2 (and Z/H^2 a rational square) on E_{H,K,L} : R^2 = Z(Z + (L - K)^2)(Z + (L + K)^2) = Z(Z^2 + (4K^2 + 2H^2)Z + H^4). Positive-witness full 2-Selmer descent along split 2-isogeny graphs (src/ratio_descent.py, zero PARI pairing), independently verified by src/descent_cert.py:verify_isogeny_graph_certificate, proves rank 0 for the 8 ratios 3:4:5, 4:3:5, 5:12:13, 12:5:13, 8:15:17, 16:63:65, 64:1023:1025, and 128:4095:4097 (the last via 2-isogeny path [2]). Two good-reduction F_p point counts bound rational torsion by 8 on each model, exhausted by infinity, the three 2-torsion points, and (H^2, +-2H^2L), (-H^2, +-2H^2K), none with 0 < Z < H^2; hence no positive perfect cuboid has c:d:g equal to any of these 8 ratios. Separately, 32:255:257 and 15:8:17 have exact rank 1 with saturated mwrank 20250122 generators verified in PARI/GP 2.19.1, and 256:16383:16385 has Selmer rank upper bound 1 (inconclusive). The polynomial identities and generator substitutions are kernel-checked in lean/PerfectCuboid/OppositeEdgeCertificates.lean. This transverse exclusion closes 0 entire canonical master-tuple (m, n) fibers.

**Status:** `COMPUTATIONAL`

**Depends on:** silverman2009 (VII.6.3, X.1 full 2-descent with rational 2-torsion) (PROVED-PEER); stolltesta2010 (Sec. 5 rank-3 quadric fibration) (PROVED-PEER)

**Sources:** Stoll and Testa (2026), Curves on the surface of cuboids, Math. Comp. [stolltesta2010]; Silverman (2009), The Arithmetic of Elliptic Curves, 2nd ed., Ch. VII & X [silverman2009]; Kloosterman (2007), Elliptic K3 Surfaces with Geometric Mordell-Weil Rank 15, Canad. Math. Bull. 50(2), 215-226 [kloosterman2007]; Cremona (2025), eclib and mwrank 20250122 [cremona2025]

**Produced by:** Codex (OpenAI), GPT-6 Luna (selector 6 Luna, Extra High)

**Checked by:** Google Antigravity, model Orchestrator Gemini Neon, reasoning High: Replayed all 11/11 certificates via src/descent_cert.py:verify_isogeny_graph_certificate, recomputed F_p torsion bounds for all 10 ratios, verified both rank-1 generators and torsion 8 in PARI/GP 2.19.1, verified K3 invariants and positive-rank family in SymPy 1.14.0 and PARI/GP 2.19.1, and compiled lean/PerfectCuboid/OppositeEdgeCertificates.lean under Lean 4.37.0 (standard axioms only).. Outcome: confirmed.

**Checked by:** ChatGPT (OpenAI), model 6 Luna, reasoning Extra High: Review of 045a7a2: the 11 certificates and the eight rank-zero ratios checked independently; the mwrank full-basis statement for two ratios was not independently proved.. Outcome: unclear.

**Checked by:** ChatGPT (OpenAI), model 6 Luna, reasoning Extra High: Review of 77d93a0: the eight rank-zero certificates and finite-field point counts checked; the two rank-1 generators confirmed by mwrank (eclib 20250627) and PARI.. Outcome: confirmed.

**Checked by:** ChatGPT (OpenAI), model 6 Luna, reasoning Extra High: Review of the corrections at a6723e3: the 11 certificates replayed by a separate integer implementation, PARI rank [0,0] and torsion 8 on the eight ratios, the two generators confirmed as a full basis by mwrank 20250122, OppositeEdgeCertificates.lean built.. Outcome: confirmed.

**Checked by:** Claude (Anthropic), model Claude Opus 5.5 (claude-opus-5-5[1m]), effort high, a Claude Duet task thread (cross-review of the other model's package): Review of the package at 58ea256: rank 0 and torsion 8 recomputed independently on the eight ratios; the reduction checked symbolically.. Outcome: confirmed.

**Checked by:** Lean 4.37.0 kernel with the pinned Mathlib (lake build): After the port to the Lean module system (35ff6b2), which changed only file headers, the project was rebuilt and every #print axioms report compared with the one before the port: identical, standard axioms only.. Outcome: confirmed.

**Scope:** The projection c^2+d^2=g^2 is classified in [stolltesta2010, Sec. 5]; E_{H,K,L} is the negative quadratic twist of the pair curve E_{KL} (R-040), isomorphic over Q to E_{UW}^{(-1)} on 6 of the 8 ratios and 2-isogenous to E_{UW} on 3:4:5 and 5:12:13. The 8 explicit opposite-edge ratio exclusions were not found in the literature searched (reports/literature/2026-12-26-novelty-review-r046.md); no priority is claimed. Closes 0 canonical master-tuple (m, n) fibers.

**Files:** [`data/opposite_edge/ratio_3_4_5.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/opposite_edge/ratio_3_4_5.json), [`data/opposite_edge/ratio_4_3_5.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/opposite_edge/ratio_4_3_5.json), [`data/opposite_edge/ratio_5_12_13.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/opposite_edge/ratio_5_12_13.json), [`data/opposite_edge/ratio_12_5_13.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/opposite_edge/ratio_12_5_13.json), [`data/opposite_edge/ratio_8_15_17.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/opposite_edge/ratio_8_15_17.json), [`data/opposite_edge/ratio_16_63_65.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/opposite_edge/ratio_16_63_65.json), [`data/opposite_edge/ratio_64_1023_1025.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/opposite_edge/ratio_64_1023_1025.json), [`data/opposite_edge/ratio_128_4095_4097.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/opposite_edge/ratio_128_4095_4097.json), [`data/opposite_edge/ratio_15_8_17.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/opposite_edge/ratio_15_8_17.json), [`data/opposite_edge/ratio_32_255_257.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/opposite_edge/ratio_32_255_257.json), [`data/opposite_edge/ratio_256_16383_16385.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/opposite_edge/ratio_256_16383_16385.json), [`data/opposite_edge/generator_15_8_17.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/opposite_edge/generator_15_8_17.json), [`data/opposite_edge/generator_32_255_257.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/opposite_edge/generator_32_255_257.json), [`data/opposite_edge/verifier_summary.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/opposite_edge/verifier_summary.json), [`src/opposite_edge_curve.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/opposite_edge_curve.py), [`src/local_square_classes.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/local_square_classes.py), [`src/ratio_descent.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/ratio_descent.py), [`src/verify_ratio_certificates.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/verify_ratio_certificates.py), [`src/descent_cert.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/descent_cert.py), [`tests/test_opposite_edge_certificates.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tests/test_opposite_edge_certificates.py), [`lean/PerfectCuboid/OppositeEdgeCertificates.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/OppositeEdgeCertificates.lean), [`reports/literature/2026-12-26-opposite-edge-certificates.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/literature/2026-12-26-opposite-edge-certificates.md)

## R-047: All 2,040 fibers with m <= 100 re-proved, none depending on Magma (reproduction)

The project's own code now independently rules out a perfect cuboid in every one of the 2,040 bins with m up to 100, all of which were settled earlier by other authors; the last two bins needed new methods.

**Statement.** All 2,040 canonical master-tuple fibers (m, n) with m <= 100 are shown empty with this project's own code; no step depends on a Magma computation (one generator of E_2b at (32, 15) was first found with Magma's TwoDescent and is used only after it is checked on its curve and saturated in PARI, docs/math/h-quotient-qc.md). (32, 15) is excluded by bielliptic quadratic Chabauty on the genus-2 quotient H : w^2 = (T^2+U^2)(T^2+V^2)(T^2+W^2) of the fiber curve, with Jac(H) ~ E_2a x E_2b both of rank 1 (src/h_qc.py, docs/math/h-quotient-qc.md), separately at p = 19, 43 and 59: every target has a proved root count and the Mordell-Weil sieve leaves no label. (65, 12) is settled by rank E_tr(Q) = 0 from a nontrivial Fisher Theta_4 pairing, checked exactly from a certificate and replayed with a second 4-covering (src/fisher_theta4.py [fisher2015]), replacing the earlier Magma-conditional re-proof. The 22 fibers with m <= 100 that the census had counted only through src/t2_qc.py / src/cross_qc.py (cycles 26-29, unproved root counts) are excluded by the same QC functionals with proved root counts (src/t2_qc_proved.py, src/cross_qc_proved.py; t2 target sets corrected in src/t2_targets.py).

**Status:** `COMPUTATIONAL`

**Depends on:** R-045 (COMPUTATIONAL); docs/math/h-quotient-qc.md (COMPUTATIONAL); docs/math/t2-qc-root-counts.md (COMPUTATIONAL); docs/math/cross-qc-root-counts.md (COMPUTATIONAL); docs/math/covering-qc-root-counts.md (COMPUTATIONAL); fisher2015 (Thm 2.1, Lemma 2.2, Sections 5, 7, 9) (PROVED-PEER); bianchi2020 (Thm 6.1, Rem. 6.2) (PROVED-PEER)

**Sources:** Peschmann (2026) [peschmann2026b]; Cipollini (2026) [cipollini2026]; Bianchi (2020), p-adic sigma functions and heights on bielliptic curves [bianchi2020]; Bruin, Stoll (2010), the Mordell-Weil sieve [bruinstoll2010]; Fisher (2016), Higher descents on an elliptic curve with a rational 2-torsion point [fisher2015]

**Produced by:** Claude (Anthropic), model Claude Opus 5.5 (claude-opus-5-5), cycle-30 sessions: main (gating, reruns, census), worker C (H-quotient QC), worker G (proved t2 and cross root counts, Theta_4 speed-up)

**Checked by:** Claude (Anthropic), model Claude Opus 5.5 (claude-opus-5-5), cycle-30 main session (gate): Sampled q-adic points of C_{U,V,W} at every bad prime, local heights computed directly: all values inside the target sets of h_qc (32, 15), of t2 (after the src/t2_targets.py fix) and of cross_qc; t2 sets compared row by row with the old ones; tests/test_r047_r048_counts.py replays the census tags.. Outcome: consistent (not an independent review).

**Checked by:** ChatGPT (OpenAI), model 6 Luna, reasoning Extra High: Review of the cycle-30 handoff package at 231d5d3: all 303 t2, 30 cross and the H-QC jobs at (32, 15) and (246, 161) replayed with matching fields and zero survivors; both Fisher Theta_4 certificates for (65, 12) evaluated exactly; disputed only the wording 'no Magma computation', since one generator for (32, 15) was first found with Magma (the statement now says so).. Outcome: disputed.

**Checked by:** ChatGPT (OpenAI), model 6 Luna, reasoning Extra High: Review at 23acb70: Rebuilt census counts, replayed the 22 formerly unproved-root-count fibers, three H primes and both Fisher certificates.. Outcome: confirmed.

**Scope:** Independent reproduction of fibers already settled in [peschmann2026b] and [cipollini2026]. Cycle 30, interim: labelled interim until the cycle report is promoted. The t2/cross reruns cover every t2/cross row counted in cycles 26-29 (reports/literature/2026-12-28-cycle-26-29-governance.md).

**Files:** [`data/census/h_qc_c30c_32_15_m2_100.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/h_qc_c30c_32_15_m2_100.csv), [`data/census/h_qc_c30c_32_15_m2_100.csv.log.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/h_qc_c30c_32_15_m2_100.csv.log.jsonl), [`data/census/jobs/h_qc_c30c_32_15_m2_100.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/h_qc_c30c_32_15_m2_100.csv), [`data/census/generators_c30_32_15_m2_100.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_c30_32_15_m2_100.csv), [`data/census/fisher_theta4_c30_65_12.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/fisher_theta4_c30_65_12.json), [`data/census/fisher_theta4_c30_65_12_replay.json`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/fisher_theta4_c30_65_12_replay.json), [`data/census/fisher_theta4_c30_m2_100.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/fisher_theta4_c30_m2_100.csv), [`data/census/fisher_theta4_c30_replay_m2_100.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/fisher_theta4_c30_replay_m2_100.csv), [`data/census/t2_qc_proved_c30_m2_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/t2_qc_proved_c30_m2_300.csv), [`data/census/t2_qc_proved_c30fix_m2_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/t2_qc_proved_c30fix_m2_300.csv), [`data/census/cross_qc_proved_c30_m2_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/cross_qc_proved_c30_m2_300.csv), [`data/census/cross_qc_proved_c30_m2_300.csv.log.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/cross_qc_proved_c30_m2_300.csv.log.jsonl), [`data/census/generators_t2_c30_m2_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_t2_c30_m2_300.csv), [`data/census/generators_cross_c30_m2_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_cross_c30_m2_300.csv), [`src/t2_qc_proved.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/t2_qc_proved.py), [`src/t2_qc_series.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/t2_qc_series.py), [`src/t2_targets.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/t2_targets.py), [`src/cross_qc_proved.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/cross_qc_proved.py), [`src/cross_qc_series.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/cross_qc_series.py), [`src/h_qc.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/h_qc.py), [`src/h_qc_localsets.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/h_qc_localsets.py), [`src/fisher_theta4.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/fisher_theta4.py), [`tests/test_h_qc.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tests/test_h_qc.py), [`tests/test_fisher_theta4.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tests/test_fisher_theta4.py), [`tests/test_c30_t2_proved.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tests/test_c30_t2_proved.py), [`tests/test_c30_h_qc_cross.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tests/test_c30_h_qc_cross.py), [`tests/test_r047_r048_counts.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tests/test_r047_r048_counts.py), [`reports/literature/2026-12-28-root-count-reruns.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/literature/2026-12-28-root-count-reruns.md), [`reports/literature/2026-12-28-novelty-review-r047-r048.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/literature/2026-12-28-novelty-review-r047-r048.md)

## R-048: 311 fibers with 101 <= m <= 300 excluded by proved t2, cross and H-quotient QC

A careful rerun, with error bounds that are now proved, confirms 310 exclusions that earlier cycles had counted without proof, and one new method rules out one more bin.

**Statement.** For 311 canonical master-tuple fibers (m, n) with 101 <= m <= 300, quadratic Chabauty with proved root counts and the Mordell-Weil sieve leave no rational point on the relevant quotient of the fiber curve, so no perfect cuboid lies in them: 293 by the X = T^2 functional (src/t2_qc_proved.py, target sets of src/t2_targets.py), 17 by the cross / dual functionals (src/cross_qc_proved.py; (131, 96) with --ell-max 60000), and (246, 161) by QC on the genus-2 quotient H with Jac(H) ~ E_2a x E_2b (src/h_qc.py) at p = 43. 310 of them were counted by the census in cycles 26-29 through the unproved root counts of src/t2_qc.py and src/cross_qc.py; this result replaces those counts. At commit 4422551, 290 of the 311 fibers are settled by no other test in the census.

**Status:** `COMPUTATIONAL`

**Depends on:** docs/math/t2-qc-root-counts.md (COMPUTATIONAL); docs/math/cross-qc-root-counts.md (COMPUTATIONAL); docs/math/h-quotient-qc.md (COMPUTATIONAL); docs/math/covering-qc-root-counts.md (COMPUTATIONAL); bianchi2020 (Thm 6.1, Rem. 6.2) (PROVED-PEER)

**Sources:** Bianchi (2020), p-adic sigma functions and heights on bielliptic curves [bianchi2020]; Bruin, Stoll (2010), the Mordell-Weil sieve [bruinstoll2010]

**Produced by:** Claude (Anthropic), model Claude Opus 5.5 (claude-opus-5-5), cycle-30 sessions: main (gating, reruns, census), worker C (H-quotient QC), worker G (proved t2 and cross root counts, Theta_4 speed-up)

**Checked by:** Claude (Anthropic), model Claude Opus 5.5 (claude-opus-5-5), cycle-30 main session (gate): Sampled q-adic points at every bad prime (3,711 (row, prime) pairs for t2, 353 for cross, 15 primes for (246, 161) h_qc): all inside the claimed target sets after the src/t2_targets.py fix; t2 sets compared row by row; tests/test_r047_r048_counts.py replays the census tags.. Outcome: consistent (not an independent review).

**Checked by:** ChatGPT (OpenAI), model 6 Luna, reasoning Extra High: Review of the cycle-30 handoff package at 231d5d3: all 303 t2 and 30 cross rows and the (246, 161) H-QC row replayed with matching fields and zero survivors; the series envelopes, target sets and sieve code inspected.. Outcome: confirmed.

**Checked by:** ChatGPT (OpenAI), model 6 Luna, reasoning Extra High: Review at 23acb70: Rebuilt census at 4422551 and replayed a seeded 30-fiber sample, the H case and the special 60000-prime-limit case.. Outcome: confirmed.

**Scope:** Per-fiber exclusions with m > 100 were not found in the literature searched (reports/literature/2026-12-28-novelty-review-r047-r048.md); no priority is claimed. Methods are known [bianchi2020], [bruinstoll2010]. Cycle 30, interim.

**Files:** [`data/census/t2_qc_proved_c30_m2_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/t2_qc_proved_c30_m2_300.csv), [`data/census/t2_qc_proved_c30fix_m2_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/t2_qc_proved_c30fix_m2_300.csv), [`data/census/cross_qc_proved_c30_m2_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/cross_qc_proved_c30_m2_300.csv), [`data/census/cross_qc_proved_c30_m2_300.csv.log.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/cross_qc_proved_c30_m2_300.csv.log.jsonl), [`data/census/cross_qc_proved_c30_131_96_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/cross_qc_proved_c30_131_96_m101_150.csv), [`data/census/cross_qc_proved_c30_131_96_m101_150.csv.log.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/cross_qc_proved_c30_131_96_m101_150.csv.log.jsonl), [`data/census/h_qc_c30c_m201_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/h_qc_c30c_m201_250.csv), [`data/census/h_qc_c30c_m201_250.csv.log.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/h_qc_c30c_m201_250.csv.log.jsonl), [`data/census/jobs/h_qc_c30c_m201_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/h_qc_c30c_m201_250.csv), [`data/census/generators_h_qc_c30_m201_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_h_qc_c30_m201_250.csv), [`data/census/generators_t2_c30_m2_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_t2_c30_m2_300.csv), [`data/census/generators_cross_c30_m2_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_cross_c30_m2_300.csv), [`src/t2_qc_proved.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/t2_qc_proved.py), [`src/t2_qc_series.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/t2_qc_series.py), [`src/t2_targets.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/t2_targets.py), [`src/cross_qc_proved.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/cross_qc_proved.py), [`src/cross_qc_series.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/cross_qc_series.py), [`src/h_qc.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/h_qc.py), [`src/h_qc_localsets.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/h_qc_localsets.py), [`tests/test_t2_targets.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tests/test_t2_targets.py), [`tests/test_t2_qc_series.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tests/test_t2_qc_series.py), [`tests/test_cross_qc_series.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tests/test_cross_qc_series.py), [`tests/test_h_qc.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tests/test_h_qc.py), [`tests/test_c30_t2_proved.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tests/test_c30_t2_proved.py), [`tests/test_c30_h_qc_cross.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tests/test_c30_h_qc_cross.py), [`tests/test_r047_r048_counts.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tests/test_r047_r048_counts.py), [`reports/literature/2026-12-28-root-count-reruns.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/literature/2026-12-28-root-count-reruns.md), [`reports/literature/2026-12-28-cycle-26-29-governance.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/literature/2026-12-28-cycle-26-29-governance.md), [`reports/literature/2026-12-28-novelty-review-r047-r048.md`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/literature/2026-12-28-novelty-review-r047-r048.md)

## R-049: 269 fibers with 101 <= m <= 300 excluded by cycle-30 covering-curve QC with proved root counts

The method that rules out a bin through two rank-1 curves, with its error bounds proved, rules out 269 more bins between 101 and 300.

**Statement.** The covering-curve quadratic Chabauty of R-032 and R-034 with proved root counts (src/covering_qc_proved.py --candidates) excludes 269 canonical master-tuple fibers (m, n) with 101 <= m <= 300 in the cycle-30 batches data/census/covering_qc_proved_c30*_m*.csv: 2 with 101 <= m <= 150, 51 with 151 <= m <= 200, 83 with 201 <= m <= 250 and 133 with 251 <= m <= 300. On each, both quotients of one covering curve have rank 1 with generators saturated in PARI (data/census/generators_c30*_m*.csv; points found by ratpoints on 2-covers, by second 2-isogeny descent quartics or by Magma's FourDescent are used only after they are checked on their curve, shown to have infinite order and saturated in PARI, so neither Magma nor GRH enters the result), every target has a proved root count (docs/math/covering-qc-root-counts.md), the Mordell-Weil sieve leaves no survivor, the bad-prime local sets hold with nothing outside them (data/census/covering_qc_localsets_c30*.jsonl), Claim E holds at q = 2 (data/census/covering_qc_q2_c30*.jsonl), and the covering census row has other_classes = 0 (docs/math/covering-exclusions.md). 268 of the 269 are settled by no other test in the census; (131, 96) is also settled by cross QC (R-048).

**Status:** `COMPUTATIONAL`

**Depends on:** R-034 (COMPUTATIONAL); docs/math/covering-qc-root-counts.md (COMPUTATIONAL); docs/math/covering-exclusions.md (PROVED-PREPRINT); bianchi2020 (Thm 6.1, Rem. 6.2) (PROVED-PEER)

**Sources:** Bianchi (2020), p-adic sigma functions and heights on bielliptic curves [bianchi2020]; Bruin, Stoll (2010), the Mordell-Weil sieve [bruinstoll2010]; Cremona, Fisher, O'Neil, Simon, Stoll (2008, 2015), explicit n-descent [cfoss2008], [cfoss2015]; Bosma, Cannon, Playoust (1997), Magma (point search only) [bosma1997]

**Produced by:** Claude (Anthropic), model Claude Opus 5.5 (claude-opus-5-5), cycle-30 sessions in the project channel (main run: gating and census; workers A, B, D, E, F, G: generator search and covering QC)

**Checked by:** Claude (Anthropic), model Claude Opus 5.5 (claude-opus-5-5), cycle-30 main session (gate): tests/test_c30_covering_qc_gate.py: final_surv = 0 and other_classes = 0 on every excluding row, a clean local-set check and a clean Claim E check at q = 2 for every excluded spec, no overlap between batches; tests/test_r049_r051_counts.py replays the census tags. Outcome: consistent (not an independent review).

**Checked by:** ChatGPT (OpenAI), model 6 Luna, reasoning Extra High: Review at 23acb70: Recomputed the counts and 31 covering rows spanning 30 distinct fibers, comparing moduli and final survivors.. Outcome: confirmed.

**Scope:** Per-fiber exclusions with m > 100 were not found in the literature searched (reports/literature/2026-12-30-novelty-review-r049-r051.md); no priority is claimed. Methods are known [bianchi2020], [bruinstoll2010]. Cycle 30, interim.

**Files:** [`data/census/covering_qc_proved_c30_m151_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c30_m151_200.csv), [`data/census/covering_qc_proved_c30_m201_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c30_m201_250.csv), [`data/census/covering_qc_proved_c30_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c30_m251_300.csv), [`data/census/covering_qc_proved_c30b_m201_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c30b_m201_250.csv), [`data/census/covering_qc_proved_c30b_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c30b_m251_300.csv), [`data/census/covering_qc_proved_c30c_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c30c_m101_150.csv), [`data/census/covering_qc_proved_c30c_m151_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c30c_m151_200.csv), [`data/census/covering_qc_proved_c30c_m201_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c30c_m201_250.csv), [`data/census/covering_qc_proved_c30c_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c30c_m251_300.csv), [`data/census/covering_qc_proved_c30d_m151_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c30d_m151_200.csv), [`data/census/covering_qc_proved_c30d_m201_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c30d_m201_250.csv), [`data/census/covering_qc_proved_c30d_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c30d_m251_300.csv), [`data/census/covering_qc_proved_c30e_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c30e_m101_150.csv), [`data/census/covering_qc_proved_c30e_m151_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c30e_m151_200.csv), [`data/census/covering_qc_proved_c30e_m201_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c30e_m201_250.csv), [`data/census/covering_qc_proved_c30e_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c30e_m251_300.csv), [`data/census/covering_qc_proved_c30f_m201_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c30f_m201_250.csv), [`data/census/covering_qc_proved_c30f_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c30f_m251_300.csv), [`data/census/covering_qc_proved_c30g_m151_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c30g_m151_200.csv), [`data/census/covering_qc_proved_c30g_m201_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c30g_m201_250.csv), [`data/census/covering_qc_proved_c30_m151_200.csv.log.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c30_m151_200.csv.log.jsonl), [`data/census/covering_qc_proved_c30_m201_250.csv.log.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c30_m201_250.csv.log.jsonl), [`data/census/covering_qc_proved_c30_m251_300.csv.log.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c30_m251_300.csv.log.jsonl), [`data/census/covering_qc_localsets_c30_m151_200.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_localsets_c30_m151_200.jsonl), [`data/census/covering_qc_localsets_c30_m201_250.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_localsets_c30_m201_250.jsonl), [`data/census/covering_qc_localsets_c30_m251_300.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_localsets_c30_m251_300.jsonl), [`data/census/covering_qc_localsets_c30b_m201_250.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_localsets_c30b_m201_250.jsonl), [`data/census/covering_qc_localsets_c30b_m251_300.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_localsets_c30b_m251_300.jsonl), [`data/census/covering_qc_localsets_c30c_m101_150.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_localsets_c30c_m101_150.jsonl), [`data/census/covering_qc_localsets_c30c_m151_200.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_localsets_c30c_m151_200.jsonl), [`data/census/covering_qc_localsets_c30c_m201_250.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_localsets_c30c_m201_250.jsonl), [`data/census/covering_qc_localsets_c30c_m251_300.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_localsets_c30c_m251_300.jsonl), [`data/census/covering_qc_localsets_c30d_m151_200.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_localsets_c30d_m151_200.jsonl), [`data/census/covering_qc_localsets_c30d_m201_250.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_localsets_c30d_m201_250.jsonl), [`data/census/covering_qc_localsets_c30d_m251_300.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_localsets_c30d_m251_300.jsonl), [`data/census/covering_qc_localsets_c30e_m101_150.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_localsets_c30e_m101_150.jsonl), [`data/census/covering_qc_localsets_c30e_m151_200.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_localsets_c30e_m151_200.jsonl), [`data/census/covering_qc_localsets_c30e_m201_250.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_localsets_c30e_m201_250.jsonl), [`data/census/covering_qc_localsets_c30e_m251_300.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_localsets_c30e_m251_300.jsonl), [`data/census/covering_qc_localsets_c30f_m201_250.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_localsets_c30f_m201_250.jsonl), [`data/census/covering_qc_localsets_c30f_m251_300.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_localsets_c30f_m251_300.jsonl), [`data/census/covering_qc_localsets_c30g_m151_200.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_localsets_c30g_m151_200.jsonl), [`data/census/covering_qc_localsets_c30g_m201_250.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_localsets_c30g_m201_250.jsonl), [`data/census/covering_qc_q2_c30_m151_200.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_q2_c30_m151_200.jsonl), [`data/census/covering_qc_q2_c30_m201_250.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_q2_c30_m201_250.jsonl), [`data/census/covering_qc_q2_c30_m251_300.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_q2_c30_m251_300.jsonl), [`data/census/covering_qc_q2_c30b_m201_250.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_q2_c30b_m201_250.jsonl), [`data/census/covering_qc_q2_c30b_m251_300.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_q2_c30b_m251_300.jsonl), [`data/census/covering_qc_q2_c30c_m101_150.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_q2_c30c_m101_150.jsonl), [`data/census/covering_qc_q2_c30c_m151_200.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_q2_c30c_m151_200.jsonl), [`data/census/covering_qc_q2_c30c_m201_250.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_q2_c30c_m201_250.jsonl), [`data/census/covering_qc_q2_c30c_m251_300.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_q2_c30c_m251_300.jsonl), [`data/census/covering_qc_q2_c30d_m151_200.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_q2_c30d_m151_200.jsonl), [`data/census/covering_qc_q2_c30d_m201_250.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_q2_c30d_m201_250.jsonl), [`data/census/covering_qc_q2_c30d_m251_300.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_q2_c30d_m251_300.jsonl), [`data/census/covering_qc_q2_c30e_m101_150.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_q2_c30e_m101_150.jsonl), [`data/census/covering_qc_q2_c30e_m151_200.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_q2_c30e_m151_200.jsonl), [`data/census/covering_qc_q2_c30e_m201_250.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_q2_c30e_m201_250.jsonl), [`data/census/covering_qc_q2_c30e_m251_300.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_q2_c30e_m251_300.jsonl), [`data/census/covering_qc_q2_c30f_m201_250.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_q2_c30f_m201_250.jsonl), [`data/census/covering_qc_q2_c30f_m251_300.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_q2_c30f_m251_300.jsonl), [`data/census/covering_qc_q2_c30g_m151_200.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_q2_c30g_m151_200.jsonl), [`data/census/covering_qc_q2_c30g_m201_250.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_q2_c30g_m201_250.jsonl), [`data/census/generators_c30b_m201_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_c30b_m201_250.csv), [`data/census/generators_c30b_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_c30b_m251_300.csv), [`data/census/generators_c30c_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_c30c_m101_150.csv), [`data/census/generators_c30c_m151_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_c30c_m151_200.csv), [`data/census/generators_c30c_m201_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_c30c_m201_250.csv), [`data/census/generators_c30c_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_c30c_m251_300.csv), [`data/census/generators_c30d_m151_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_c30d_m151_200.csv), [`data/census/generators_c30d_m201_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_c30d_m201_250.csv), [`data/census/generators_c30d_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_c30d_m251_300.csv), [`data/census/generators_c30e_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_c30e_m101_150.csv), [`data/census/generators_c30e_m151_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_c30e_m151_200.csv), [`data/census/generators_c30e_m201_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_c30e_m201_250.csv), [`data/census/generators_c30e_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_c30e_m251_300.csv), [`data/census/generators_c30f_m201_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_c30f_m201_250.csv), [`data/census/generators_c30f_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_c30f_m251_300.csv), [`data/census/generators_c30g_m151_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_c30g_m151_200.csv), [`data/census/generators_c30g_m201_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_c30g_m201_250.csv), [`data/census/generators_c30_m151_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_c30_m151_200.csv), [`data/census/generators_c30_m201_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_c30_m201_250.csv), [`data/census/generators_c30_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_c30_m251_300.csv), [`data/census/jobs/covering_qc_c30_m151_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/covering_qc_c30_m151_200.csv), [`data/census/jobs/covering_qc_c30_m201_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/covering_qc_c30_m201_250.csv), [`data/census/jobs/covering_qc_c30_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/covering_qc_c30_m251_300.csv), [`data/census/covering_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_m101_150.csv), [`data/census/covering_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_m151_250.csv), [`data/census/covering_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_m251_300.csv), [`src/covering_qc_proved.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/covering_qc_proved.py), [`src/covering_qc_localsets.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/covering_qc_localsets.py), [`src/generator_search.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/generator_search.py), [`tests/test_c30_covering_qc_gate.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tests/test_c30_covering_qc_gate.py), [`tests/test_r049_r051_counts.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tests/test_r049_r051_counts.py)

## R-050: 113 fibers with 101 <= m <= 300 excluded by rank 0 of E_VW through its isogeny class

A face curve the earlier census never tested through its related curves turns out to have no points of infinite order on 113 more bins, which rules them out.

**Statement.** For 113 canonical master-tuple fibers (m, n) with 101 <= m <= 300 the face curve E_VW of the fiber (docs/math/face-exclusion.md, the pair (V, W)) has rank 0 and torsion order 4, so no perfect cuboid lies in them. For 109, PARI's ellrank gives rank upper bound 0 on a curve isogenous to E_VW with three rational 2-torsion points (src/isogeny_rank.py, which before cycle 30 never tried E_VW; data/census/isogeny_rank_vw_c30a_m101_150.csv, _m151_250.csv, _m251_300.csv), and rank is an isogeny invariant. For the other 4, (214, 13), (250, 167), (269, 2) and (293, 24), the bound came from a curve with one rational 2-torsion point, and L(E_VW, 1) != 0 is certified instead (src/lcert_census.py; data/lvalues/lcert_vw_c30_m151_250.csv, _m251_300.csv), so rank 0 by modularity, Gross-Zagier and Kolyvagin (docs/math/certified-l-values.md). By band: 29 with 101 <= m <= 200 and 84 with 201 <= m <= 300. None of the 113 is settled by another test in the census.

**Status:** `COMPUTATIONAL`

**Depends on:** docs/math/face-exclusion.md (PROVED-PEER); docs/math/certified-l-values.md (Gross-Zagier, Kolyvagin; modularity) (PROVED-PEER)

**Sources:** Silverman (2009), The Arithmetic of Elliptic Curves, 2nd ed. [silverman2009]; Cremona (1997), Algorithms for Modular Elliptic Curves, 2nd ed. [cremona1997]; Breuil, Conrad, Diamond, Taylor (2001), modularity [bcdt2001]; Gross, Zagier (1986) [grosszagier1986]; Kolyvagin (1988) [kolyvagin1988]

**Produced by:** Claude (Anthropic), model Claude Opus 5.5 (claude-opus-5-5), cycle-30 sessions in the project channel (worker A: E_VW isogeny run; workers B, C, D: certificates; main run: independent recomputation in its gate)

**Checked by:** Claude (Anthropic), model Claude Opus 5.5 (claude-opus-5-5), cycle-30 main session (gate): Independent recomputation of every E_VW isogeny class and ellrank bound in the main run's gate; tests/test_c30_vw_iso.py checks the rows, the full two-torsion of the bound-zero curve on a sample and the four certified L-values; tests/test_lcert_exact_bounds.py rechecks the stored certificates with exact bounds. Outcome: consistent (not an independent review).

**Checked by:** ChatGPT (OpenAI), model 6 Luna, reasoning Extra High: Review at 23acb70: Replayed all 110 rank-tagged rows and all four certified L-value sums, and recomputed exact bounds and torsion.. Outcome: confirmed.

**Scope:** Per-fiber exclusions with m > 100 were not found in the literature searched (reports/literature/2026-12-30-novelty-review-r049-r051.md); no priority is claimed. The method (rank 0 of a face curve, through its isogeny class) is the project's own rank-zero test of earlier cycles applied to E_VW. Cycle 30, interim.

**Files:** [`data/census/isogeny_rank_vw_c30a_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/isogeny_rank_vw_c30a_m101_150.csv), [`data/census/isogeny_rank_vw_c30a_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/isogeny_rank_vw_c30a_m151_250.csv), [`data/census/isogeny_rank_vw_c30a_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/isogeny_rank_vw_c30a_m251_300.csv), [`data/lvalues/lcert_vw_c30_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/lcert_vw_c30_m151_250.csv), [`data/lvalues/lcert_vw_c30_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/lcert_vw_c30_m251_300.csv), [`data/census/pair_census_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/pair_census_m101_150.csv), [`data/census/pair_census_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/pair_census_m151_250.csv), [`data/census/pair_census_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/pair_census_m251_300.csv), [`src/isogeny_rank.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/isogeny_rank.py), [`src/lcert_census.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert_census.py), [`src/lcert/__init__.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/__init__.py), [`tests/test_c30_vw_iso.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tests/test_c30_vw_iso.py), [`tests/test_lcert_exact_bounds.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tests/test_lcert_exact_bounds.py), [`tests/test_r049_r051_counts.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tests/test_r049_r051_counts.py)

## R-051: (248, 153) excluded by certified L(E_UV, 1) and (199, 44) by QC on the genus-2 quotient H

A long L-value sum rules out one more bin, and the quotient-curve method of R-048 rules out another.

**Statement.** Two more fibers with 151 <= m <= 250 are excluded. (248, 153): the seventh batch of the large L-value run of R-036 and R-038 (data/lvalues/lcert_c18_large_m151_250.csv; data/lvalues/lcert_c18_batch7_m151_250.csv, 8 curves, a_p for large primes counted by smalljac through src/lcert/sjgen.c) certifies L(E_UV, 1) != 0 on its face curve E_UV, which has torsion order 4 (data/census/pair_census_m151_250.csv), so rank 0 by modularity, Gross-Zagier and Kolyvagin, and the face argument applies (docs/math/face-exclusion.md, docs/math/certified-l-values.md). The same batch certifies L(E_-, 1) != 0 on (179, 146), with other_classes = 0 in its covering census row: a second proof of a fiber already settled by R-048. For the other 6 curves the sum is too small to certify; this does not show that L(E, 1) = 0. (199, 44): quadratic Chabauty on the genus-2 quotient H of the fiber curve with Jac(H) ~ E_2a x E_2b, both of rank 1 (src/h_qc.py, docs/math/h-quotient-qc.md), at p = 19 and p = 43 separately: every target has a proved root count and the Mordell-Weil sieve leaves no label (data/census/h_qc_c30c_m151_200.csv). One generator was found by Magma's FourDescent and is used only after it is checked on its curve and saturated in PARI (data/census/generators_h_qc_c30_m151_200.csv). Neither fiber is settled by another test.

**Status:** `COMPUTATIONAL`

**Depends on:** R-038 (COMPUTATIONAL); R-048 (COMPUTATIONAL); docs/math/certified-l-values.md (Gross-Zagier, Kolyvagin; modularity) (PROVED-PEER); docs/math/h-quotient-qc.md (COMPUTATIONAL)

**Sources:** Cremona (1997), Algorithms for Modular Elliptic Curves, 2nd ed. [cremona1997]; Breuil, Conrad, Diamond, Taylor (2001), modularity [bcdt2001]; Gross, Zagier (1986) [grosszagier1986]; Kolyvagin (1988) [kolyvagin1988]; Kedlaya, Sutherland (2008); smalljac [kedlayasutherland2008], [smalljac2008]; Bianchi (2020), p-adic sigma functions and heights on bielliptic curves [bianchi2020]; Bruin, Stoll (2010), the Mordell-Weil sieve [bruinstoll2010]

**Produced by:** Claude (Anthropic), model Claude Opus 5.5 (claude-opus-5-5): the large L-value run (2026-12-25, project chat) and, for (199, 44), cycle-30 worker C with the main run's gate

**Checked by:** Claude (Anthropic), model Claude Opus 5.5 (claude-opus-5-5), reconciliation session 2026-12-30: tests/test_lcert_exact_bounds.py rechecks the batch-7 certificates with exact bounds; the E_UV conductor and torsion of (248, 153) and other_classes = 0 of (179, 146) are checked against the census in tests/test_r049_r051_counts.py; tests/test_c30_h_qc_cross.py checks the (199, 44) rows. Outcome: consistent (not an independent review); the long sums themselves were not re-summed.

**Checked by:** ChatGPT (OpenAI), model 6 Luna, reasoning Extra High: Review at 23acb70: Replayed the eight L-value rows and both H primes. Compared conductors, torsion, root numbers, sums and bounds.. Outcome: confirmed.

**Scope:** Per-fiber exclusions with m > 100 were not found in the literature searched (reports/literature/2026-12-30-novelty-review-r049-r051.md); no priority is claimed. Methods as in R-038 and R-048. Cycle 30, interim.

**Files:** [`data/lvalues/lcert_c18_batch7_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/lcert_c18_batch7_m151_250.csv), [`data/lvalues/lcert_c18_large_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/lcert_c18_large_m151_250.csv), [`data/lvalues/jobs/lcert_c18_large_jobs_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/jobs/lcert_c18_large_jobs_m151_250.csv), [`data/census/pair_census_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/pair_census_m151_250.csv), [`data/census/h_qc_c30c_m151_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/h_qc_c30c_m151_200.csv), [`data/census/jobs/h_qc_c30c_m151_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/h_qc_c30c_m151_200.csv), [`data/census/generators_h_qc_c30_m151_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_h_qc_c30_m151_200.csv), [`src/lcert/__init__.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/__init__.py), [`src/lcert/lcert.c`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/lcert.c), [`src/lcert/sjgen.c`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert/sjgen.c), [`src/lcert_census.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/lcert_census.py), [`src/h_qc.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/h_qc.py), [`tests/test_lcert_exact_bounds.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tests/test_lcert_exact_bounds.py), [`tests/test_c30_h_qc_cross.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tests/test_c30_h_qc_cross.py), [`tests/test_r049_r051_counts.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tests/test_r049_r051_counts.py)

## R-052: 56 fibers with 151 <= m <= 300 excluded by proved covering and cross QC with Magma-found generators

The same two methods that ruled out most of this cycle's bins rule out 56 more, now that points on the needed curves were found with an outside calculator and then checked here.

**Statement.** The covering-curve quadratic Chabauty with proved root counts of R-049 (src/covering_qc_proved.py) excludes 53 canonical master-tuple fibers (m, n) with 151 <= m <= 300 (data/census/covering_qc_proved_c30h_186_29_m151_200.csv, covering_qc_proved_c30i_m151_200.csv, covering_qc_proved_c30j_m151_200.csv and covering_qc_proved_c30k_m*.csv: 26 with 151 <= m <= 200, 22 with 201 <= m <= 250 and 5 with 251 <= m <= 300), and the pole-at-T=0 quadratic Chabauty with proved root counts of R-048 (src/cross_qc_proved.py) excludes 3 more, (210, 149), (289, 276) and (298, 277) (data/census/cross_qc_proved_c30k_m201_300.csv). On each, the curves used have rank 1 by PARI's ellrank; for 37 of them PARI found no point, and the point used (data/census/generators_c30k_m151_300.csv) was first found by 4-descent or by ratpoints run through the Magma calculator; it is used only after it is checked on its curve, shown to have infinite order and saturated in PARI, so neither Magma nor GRH enters the result. Every target has a proved root count, the Mordell-Weil sieve leaves no survivor, the bad-prime local sets hold with nothing outside them and Claim E holds at q = 2 for each excluding covering family (data/census/covering_qc_localsets_c30[hijk]*.jsonl, covering_qc_q2_c30[hijk]*.jsonl), and each fiber's covering census row has other_classes = 0. All 56 were rerun from the committed job rows and generators alone with the same verdicts (data/census/jobs/rerun_c30k_*.csv). None of the 56 is settled by another test in the census; after R-052, 222 of the 18,281 fibers with 2 <= m <= 300 are open.

**Status:** `COMPUTATIONAL`

**Depends on:** R-049 (COMPUTATIONAL); R-048 (COMPUTATIONAL); docs/math/covering-qc-root-counts.md (COMPUTATIONAL); docs/math/covering-exclusions.md (PROVED-PREPRINT); bianchi2020 (Thm 6.1, Rem. 6.2) (PROVED-PEER)

**Sources:** Bianchi (2020), p-adic sigma functions and heights on bielliptic curves [bianchi2020]; Bruin, Stoll (2010), the Mordell-Weil sieve [bruinstoll2010]; Cremona, Fisher, O'Neil, Simon, Stoll (2008, 2015), explicit n-descent [cfoss2008], [cfoss2015]; Bosma, Cannon, Playoust (1997), Magma (point search only) [bosma1997]

**Produced by:** Google Antigravity, model orchestrator-gemini-neon (Gemini), cycle-30 branch b265f9f: generator search through the Magma calculator and the proved QC runs, Claude (Anthropic), model Claude Opus 5.5 (claude-opus-5-5), reconciliation of 2026-12-30: the rerun from committed inputs, the local-set and q = 2 checks, and the record

**Checked by:** ChatGPT (OpenAI), model 6 Luna, reasoning Extra High: Review at 23acb70: Replayed every covering and cross row, the 53 local and q=2 tables, and all 37 points using PARI.. Outcome: confirmed.

**Scope:** Per-fiber exclusions with m > 100 were not found in the literature searched (reports/literature/2026-12-30-novelty-review-r052.md); no priority is claimed. Methods are known [bianchi2020], [bruinstoll2010]; Magma is cited for the point search only [bosma1997]. Cycle 30, interim.

**Files:** [`data/census/covering_qc_proved_c30h_186_29_m151_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c30h_186_29_m151_200.csv), [`data/census/covering_qc_proved_c30i_m151_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c30i_m151_200.csv), [`data/census/covering_qc_proved_c30j_m151_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c30j_m151_200.csv), [`data/census/covering_qc_proved_c30k_m151_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c30k_m151_200.csv), [`data/census/covering_qc_proved_c30k_m201_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c30k_m201_250.csv), [`data/census/covering_qc_proved_c30k_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c30k_m251_300.csv), [`data/census/cross_qc_proved_c30k_m201_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/cross_qc_proved_c30k_m201_300.csv), [`data/census/covering_qc_localsets_c30h_186_29_m151_200.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_localsets_c30h_186_29_m151_200.jsonl), [`data/census/covering_qc_q2_c30h_186_29_m151_200.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_q2_c30h_186_29_m151_200.jsonl), [`data/census/covering_qc_localsets_c30i_m151_200.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_localsets_c30i_m151_200.jsonl), [`data/census/covering_qc_q2_c30i_m151_200.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_q2_c30i_m151_200.jsonl), [`data/census/covering_qc_localsets_c30j_m151_200.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_localsets_c30j_m151_200.jsonl), [`data/census/covering_qc_q2_c30j_m151_200.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_q2_c30j_m151_200.jsonl), [`data/census/covering_qc_localsets_c30k_m151_200.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_localsets_c30k_m151_200.jsonl), [`data/census/covering_qc_q2_c30k_m151_200.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_q2_c30k_m151_200.jsonl), [`data/census/covering_qc_localsets_c30k_m201_250.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_localsets_c30k_m201_250.jsonl), [`data/census/covering_qc_q2_c30k_m201_250.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_q2_c30k_m201_250.jsonl), [`data/census/covering_qc_localsets_c30k_m251_300.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_localsets_c30k_m251_300.jsonl), [`data/census/covering_qc_q2_c30k_m251_300.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_q2_c30k_m251_300.jsonl), [`data/census/generators_c30k_m151_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_c30k_m151_300.csv), [`data/census/jobs/covering_qc_c30k_jobs_m151_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/covering_qc_c30k_jobs_m151_300.csv), [`data/census/jobs/rerun_c30k_covering_m151_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/rerun_c30k_covering_m151_300.csv), [`data/census/jobs/rerun_c30k_cross_m201_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/rerun_c30k_cross_m201_300.csv), [`src/covering_qc_proved.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/covering_qc_proved.py), [`src/cross_qc_proved.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/cross_qc_proved.py), [`src/covering_qc_localsets.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/covering_qc_localsets.py), [`src/covering_qc_q2.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/src/covering_qc_q2.py), [`tools/build_status.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tools/build_status.py), [`tests/test_r052_counts.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tests/test_r052_counts.py)

## R-053: Plick's constraint: a length divisible by 25 in every perfect cuboid

A computer-checked proof in Lean 4 of a published result: in any perfect cuboid one of the seven lengths is divisible by 25, and either another is too or two others are divisible by 5.

**Statement.** Let a, b, c, d, e, f, g be natural numbers with a^2 + b^2 = d^2, a^2 + c^2 = e^2, b^2 + c^2 = f^2 and a^2 + b^2 + c^2 = g^2. Then at least one of the seven lengths is divisible by 25, and either a second one is divisible by 25 or at least three of them are divisible by 5. Lengths are counted by position, so equal lengths in different positions count separately. This is Theorem 1 of [plick2017], which assumes positive lengths; the formal statement needs no positivity. Formalized in Lean 4 (lean/PerfectCuboid/Div25.lean) with standard axioms only.

**Status:** `PROVED-LEAN`

**Sources:** T. A. Plick, A new constraint on perfect cuboids, Integers 17 (2017), A3, Theorem 1 [plick2017]

**Produced by:** Google Antigravity (model not recorded in its handoff), first draft for formal-conjectures, Claude (Anthropic), model Claude Opus 5.5 (claude-opus-5-5), port to this project's Lean and Mathlib pins

**Checked by:** Lean 4.37.0 kernel with the pinned Mathlib (lake build): Built with the project's pins; #print axioms reports propext, Classical.choice and Quot.sound only; the statement was compared with Theorem 1 of [plick2017].. Outcome: confirmed.

**Checked by:** ChatGPT (OpenAI), model 6 Luna, reasoning Extra High: Compiled lean/PerfectCuboid/Div25.lean with Lean 4.37.0 and the pinned Mathlib; #print axioms gives only propext, Classical.choice and Quot.sound; statement compared with Plick's Theorem 1.. Outcome: confirmed.

**Checked by:** Google Antigravity, model Gemini Helium, reasoning Medium Effort: Type-checked lean/PerfectCuboid/Div25.lean with the pinned Lean; only the standard axioms.. Outcome: confirmed.

**Files:** [`lean/PerfectCuboid/Div25.lean`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/lean/PerfectCuboid/Div25.lean)

## R-054: 117 fibers with 101 <= m <= 300 excluded in Cycle 31 by proved QC and certified L-values

Four methods already used in the project rule out 117 more bins in Cycle 31, leaving 105 of the 16,241 bins with 101 ≤ m ≤ 300 open.

**Statement.** Of the 222 fibers (m, n) with 101 <= m <= 300 that were open after R-052 (data/census/jobs/undecided_after_r052_m*.csv), 117 are excluded by committed Cycle 31 rows: 29 with 101 <= m <= 200 and 88 with 201 <= m <= 300. Proved t2 QC (src/t2_qc_proved.py, data/census/t2_qc_proved_c31*.csv) excludes 42, proved cross QC (src/cross_qc_proved.py, data/census/cross_qc_proved_c31*.csv) excludes 42, proved covering-curve QC (src/covering_qc_proved.py, data/census/covering_qc_proved_c31*.csv) excludes 13, and certified L-values (src/lcert, data/lvalues/lcert*_c31*.csv) settle 22: 16 by L(E_VW, 1) != 0, 3 by L(E_UV, 1) != 0 and 3 on covering curves; two fibers are settled by two of these. Every excluding QC row has a proved root count and no Mordell-Weil sieve survivor (final_surv = 0), each covering exclusion has other_classes = 0 in the covering census, and the bad-prime local sets and the q = 2 check of each covering family are recorded (covering_qc_localsets_c31*.jsonl, covering_qc_q2_c31*.jsonl; for (197, 94) added after review); all 13 covering exclusions were rerun from committed job rows and generators alone with the same verdicts (data/census/jobs/rerun_c31_covering_m151_300.csv). Generators used (data/census/generators_c31*.csv, extra_generators_c31d_*.csv) were found by PARI's ellrank, the project's clean-room C4 descent, ratpoints on 2-covers or 2-isogeny quartics, or 4-descent through the Magma calculator; each is checked on its curve, shown to have infinite order and saturated in PARI before use, so neither Magma nor GRH enters the result. After R-054, 105 of the 18,281 fibers with 2 <= m <= 300 are open: 12 with 101 <= m <= 200 and 93 with 201 <= m <= 300 (data/census/open_fibers_m*.csv).

**Status:** `COMPUTATIONAL`

**Depends on:** R-049 (COMPUTATIONAL); R-048 (COMPUTATIONAL); R-051 (COMPUTATIONAL); docs/math/covering-qc-root-counts.md (COMPUTATIONAL); docs/math/certified-l-values.md (COMPUTATIONAL); docs/math/covering-exclusions.md (PROVED-PREPRINT); bianchi2020 (Thm 6.1, Rem. 6.2) (PROVED-PEER)

**Sources:** Bianchi (2020), p-adic sigma functions and heights on bielliptic curves [bianchi2020]; Bruin, Stoll (2010), the Mordell-Weil sieve [bruinstoll2010]; Cremona, Fisher, O'Neil, Simon, Stoll (2008, 2015), explicit n-descent [cfoss2008], [cfoss2015]; Bosma, Cannon, Playoust (1997), Magma (point search only) [bosma1997]

**Produced by:** Claude (Anthropic), model Claude Opus 5.5 (claude-opus-5-5), Cycle 31 reconciliation of 2026-12-31 to 2027-01-01: gating, proved reruns, the certified L-value extension to 8e9 terms and the record, ChatGPT (OpenAI), model 6 Luna, reasoning Extra High: generator searches and the certified-sum extension, Google Antigravity, model Gemini Helium (Gemini), reasoning Medium Effort: generator searches, clean-room C4 to C8 descent and proved QC runs, Claude Duet (Anthropic), model Claude Opus 5.5 (claude-opus-5-5): proved cross and t2 QC runs

**Checked by:** ChatGPT (OpenAI), model 6 Luna, reasoning Extra High: Review at 3d97d76 and 3d6ce8b: independent union of the Cycle 31 rows (117 fibers, 29 and 88), rerun of all 15 covering rows and of one t2 and one cross row, and local-set and q = 2 runs for (197, 94, X_muv).. Outcome: disputed on the missing (197, 94) local-set record, since added; counts and exclusions confirmed.

**Checked by:** Google Antigravity, model Gemini Helium, reasoning Medium Effort: All file checksums of the request, independent counts from the committed rows (117 closed, 105 open, method counts and overlaps), the count test, check_all and release_check at 3d97d76 and 31b982b, and an area-by-area compliance review at 3d6ce8b.. Outcome: confirmed.

**Scope:** Per-fiber exclusions with m > 100 were not found in the literature searched (reports/literature/2027-01-01-novelty-review-r054.md); no priority is claimed. Methods are known [bianchi2020], [bruinstoll2010]; Magma is cited for the point search only [bosma1997]. Two independent reviews confirmed the counts and reran all 13 covering exclusions and a sample of the others.

**Files:** [`data/census/covering_qc_localsets_c31a_m201_250.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_localsets_c31a_m201_250.jsonl), [`data/census/covering_qc_localsets_c31c_m251_300.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_localsets_c31c_m251_300.jsonl), [`data/census/covering_qc_localsets_c31e_m251_300.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_localsets_c31e_m251_300.jsonl), [`data/census/covering_qc_proved_c31a_m201_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c31a_m201_250.csv), [`data/census/covering_qc_proved_c31c_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c31c_m251_300.csv), [`data/census/covering_qc_proved_c31e_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c31e_m251_300.csv), [`data/census/covering_qc_proved_c31i_m151_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_proved_c31i_m151_200.csv), [`data/census/covering_qc_q2_c31a_m201_250.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_q2_c31a_m201_250.jsonl), [`data/census/covering_qc_q2_c31c_m251_300.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_q2_c31c_m251_300.jsonl), [`data/census/covering_qc_q2_c31e_m251_300.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_q2_c31e_m251_300.jsonl), [`data/census/cross_qc_c31_3h_m251_290.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/cross_qc_c31_3h_m251_290.csv), [`data/census/cross_qc_c31_e3_m101_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/cross_qc_c31_e3_m101_200.csv), [`data/census/cross_qc_c31_e3_m251_290.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/cross_qc_c31_e3_m251_290.csv), [`data/census/cross_qc_c31_e3_m291_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/cross_qc_c31_e3_m291_300.csv), [`data/census/cross_qc_c31_retry_m101_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/cross_qc_c31_retry_m101_250.csv), [`data/census/cross_qc_c31d_m151_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/cross_qc_c31d_m151_200.csv), [`data/census/cross_qc_c31d_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/cross_qc_c31d_m251_300.csv), [`data/census/cross_qc_c31e_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/cross_qc_c31e_m251_300.csv), [`data/census/cross_qc_c31h_m101_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/cross_qc_c31h_m101_200.csv), [`data/census/cross_qc_proved_c31_m101_150.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/cross_qc_proved_c31_m101_150.csv), [`data/census/cross_qc_proved_c31_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/cross_qc_proved_c31_m151_250.csv), [`data/census/cross_qc_proved_c31_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/cross_qc_proved_c31_m251_300.csv), [`data/census/cross_qc_proved_c31d_m151_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/cross_qc_proved_c31d_m151_200.csv), [`data/census/cross_qc_proved_c31d_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/cross_qc_proved_c31d_m251_300.csv), [`data/census/cross_qc_proved_c31e_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/cross_qc_proved_c31e_m251_300.csv), [`data/census/cross_qc_proved_c31f_m101_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/cross_qc_proved_c31f_m101_200.csv), [`data/census/cross_qc_proved_c31h_m101_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/cross_qc_proved_c31h_m101_200.csv), [`data/census/cross_target_sample_c31d_m151_200.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/cross_target_sample_c31d_m151_200.jsonl), [`data/census/cross_target_sample_c31d_m251_300.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/cross_target_sample_c31d_m251_300.jsonl), [`data/census/cross_target_sample_c31e_m251_300.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/cross_target_sample_c31e_m251_300.jsonl), [`data/census/extra_generators_c31d_m151_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/extra_generators_c31d_m151_200.csv), [`data/census/extra_generators_c31d_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/extra_generators_c31d_m251_300.csv), [`data/census/generators_c31a_m201_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_c31a_m201_250.csv), [`data/census/generators_c31c_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_c31c_m251_300.csv), [`data/census/generators_c31d_m101_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_c31d_m101_200.csv), [`data/census/generators_c31e_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_c31e_m251_300.csv), [`data/census/generators_c31h_m101_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/generators_c31h_m101_200.csv), [`data/census/t2_qc_c31_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/t2_qc_c31_m251_300.csv), [`data/census/t2_qc_c31c_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/t2_qc_c31c_m251_300.csv), [`data/census/t2_qc_c31d_m101_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/t2_qc_c31d_m101_200.csv), [`data/census/t2_qc_c31d_m151_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/t2_qc_c31d_m151_200.csv), [`data/census/t2_qc_c31d_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/t2_qc_c31d_m251_300.csv), [`data/census/t2_qc_c31e_m276_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/t2_qc_c31e_m276_300.csv), [`data/census/t2_qc_c31g_m201_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/t2_qc_c31g_m201_250.csv), [`data/census/t2_qc_c31h_m101_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/t2_qc_c31h_m101_200.csv), [`data/census/t2_qc_proved_c31_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/t2_qc_proved_c31_m251_300.csv), [`data/census/t2_qc_proved_c31c_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/t2_qc_proved_c31c_m251_300.csv), [`data/census/t2_qc_proved_c31d_m101_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/t2_qc_proved_c31d_m101_200.csv), [`data/census/t2_qc_proved_c31d_m151_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/t2_qc_proved_c31d_m151_200.csv), [`data/census/t2_qc_proved_c31d_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/t2_qc_proved_c31d_m251_300.csv), [`data/census/t2_qc_proved_c31e_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/t2_qc_proved_c31e_m251_300.csv), [`data/census/t2_qc_proved_c31g_m201_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/t2_qc_proved_c31g_m201_250.csv), [`data/census/t2_qc_proved_c31h_m101_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/t2_qc_proved_c31h_m101_200.csv), [`data/census/t2_qc_proved_not_excluded_c31c_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/t2_qc_proved_not_excluded_c31c_m251_300.csv), [`data/census/t2_target_sample_c31_m251_300.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/t2_target_sample_c31_m251_300.jsonl), [`data/census/t2_target_sample_c31c_m251_300.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/t2_target_sample_c31c_m251_300.jsonl), [`data/census/t2_target_sample_c31d_m151_200.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/t2_target_sample_c31d_m151_200.jsonl), [`data/census/t2_target_sample_c31d_m251_300.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/t2_target_sample_c31d_m251_300.jsonl), [`data/lvalues/lcert_c31_crosscheck_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/lcert_c31_crosscheck_m251_300.csv), [`data/lvalues/lcert_c31_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/lcert_c31_m251_300.csv), [`data/lvalues/lcert_c31b_crosscheck_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/lcert_c31b_crosscheck_m251_300.csv), [`data/lvalues/lcert_c31b_m251_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/lcert_c31b_m251_300.csv), [`data/lvalues/lcert_c31d_m151_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/lcert_c31d_m151_200.csv), [`data/lvalues/lcert_vw_c31_m151_250.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/lvalues/lcert_vw_c31_m151_250.csv), [`tests/test_r054_counts.py`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/tests/test_r054_counts.py), [`data/census/jobs/rerun_c31_covering_jobs_m151_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/rerun_c31_covering_jobs_m151_300.csv), [`data/census/jobs/rerun_c31_covering_m151_300.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/rerun_c31_covering_m151_300.csv), [`data/census/jobs/rerun_c31_extra_generators_m101_200.csv`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/jobs/rerun_c31_extra_generators_m101_200.csv), [`data/census/covering_qc_localsets_c31i_m151_200.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_localsets_c31i_m151_200.jsonl), [`data/census/covering_qc_q2_c31i_m151_200.jsonl`](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_qc_q2_c31i_m151_200.jsonl)
