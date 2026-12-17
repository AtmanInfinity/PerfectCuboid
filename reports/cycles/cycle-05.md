# PerfectCuboid program — Cycle 5 Report

Cycle 5 | 2026-12-16 | cloud only | Lean 4.37.0 + Mathlib (master, toolchain v4.37.0) | PARI/GP via cypari2 2.2.9

## 1. Status
Perfect cuboid problem: **OPEN**.

## 2. New results
### 2a. Korec's space-diagonal condition — kernel-checked (Mathlib)
`korec_space_diagonal`: in a primitive perfect cuboid, no prime p ≡ 3 (mod 4) divides the space diagonal.
Axioms: propext, Classical.choice, Quot.sound only. (Classical: Korec 1992; proof follows Roberts 2010.)
File: `Korec.lean`. Remaining Korec parts (g not a prime power, not a product of two primes) not yet formalized.

### 2b. Fiber census — reproduction (m ≤ 100) and extension (101 ≤ m ≤ 150)  [COMPUTATIONAL, PROVED-PREPRINT-dependent]
Method (independent reimplementation of Peschmann arXiv:2604.28072, case (a)):
- Fiber (m,n): coprime, m > n, m − n odd. U2 = m²−n², V2 = 2mn, W2 = m²+n².
- A perfect cuboid on the fiber with t = a/b gives a rational point on
  E3: V² = (V2²w² + 4U2²)(W2²w² + 4U2²), w = t − 1/t.
  Identity checked symbolically here: (P(t²)/t²)(Q(t²)/t²) = E3(w) for test fibers.
- E3 always has 4 trivial points (w = 0 → t = ±1; w = ∞ → t = 0, ∞), all degenerate.
  If E3(Q) has rank 0 (PARI `ellrank`, 2-descent: lower = upper = 0) and torsion of order 4,
  those are all its points, so the fiber holds no perfect cuboid. (This replaces the paper's
  fixed-point lemma by a direct point count on the curve.)
- Reproduction, m ≤ 100: 2040 admissible fibers, **359 excluded** — identical to Peschmann's
  ellrank count for E3 (359).
- **101 ≤ m ≤ 150: 2542 admissible fibers, 370 excluded.** (A later literature review found closely related earlier work; see the results page.)
  List: `excluded_fibers_m101_150.csv`. Unsettled: 831 with ambiguous rank bounds, 1,341 with rank ≥ 1.
Dependencies / trust boundary: Peschmann's master-tuple reduction (Thm 2.4; preprint, not yet formalized);
PARI's 2-descent (software, unconditional mathematics); quartic-with-rational-point ≅ its Jacobian (standard).
No conjecture (BSD, GRH, abc…) is used.

## 3. Conditional track
AI-assisted abc / Vojta / Bombieri–Lang claims (Alpöge et al.; OpenAI) not used as premises. At most they
imply finitely many cuboids below ~2↑↑9; they cannot give nonexistence.

## 4. Failures and pivots
- FR-010: cloud service restart killed the L-function stage (analytic rank of 524 + 831 ambiguous fibers); rerun next.
- FR-011: two `field_simp`/`linear_combination` attempts failed in Korec.lean; replaced by an explicit rewrite.

## 5. Next cycle
1. Rerun analytic-rank stage; certify rank 0 exactly (modular symbols) where possible.
2. Second exclusion route (quotient E_uV, case (c)) for fibers where E3 fails.
3. Formalize the master-tuple reduction in Lean/Mathlib, removing the main preprint dependency.
4. Independent replication of the 370 new exclusions (Sage/Magma or a second PARI version).
