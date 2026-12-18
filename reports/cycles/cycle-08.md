# Cycle 8 Report

Cycle 8 | 2026-12-17 | cloud | PARI/GP via cypari2 | agents: Claude (Anthropic)

## 1. Status

Perfect cuboid problem: **OPEN**.

## 2. Results

### 2a. Five factor curves on every fiber with 101 ≤ m ≤ 150 (R-013)

| Test | Fibers newly excluded | Running total of 2,542 |
| --- | --- | --- |
| E3 (2-descent or L(E3, 1) ≠ 0), earlier cycles | 1,052 | 1,052 |
| Pair curves E_UV, E_UW: 2-descent, rank 0 and torsion 4 | 592 | 1,644 |
| E_2b: 2-descent, rank 0, no torsion point with square X | 258 | 1,902 |

- The (V, W) pair curve reproduces the 370 E3 exclusions exactly.
- E_2a never excludes: its torsion has order 4 on every fiber checked, so the point (0, UVW)
  has infinite order.
- The argument behind each exclusion is in `docs/math/face-exclusion.md`.
- Second check of the 258 E_2b exclusions: rank is the same on 2-isogenous curves, so each
  excluding E_2b was compared with its three 2-isogenous curves. For 191 of the 258, at least one
  of them also has rank upper bound 0. For the other 67 all three have upper bound 2, which does
  not contradict rank 0 but gives no second confirmation.

### 2b. L-values on the pair curves

`src/pair_lvalues.py` computed L(E, 1) for the E_UW curves of the fibers still undecided. For E_UV
(conductors near 10^14) single L-values did not finish within 10 minutes, so that route was set
aside. The L-values are numerical and not certified; no counts from them are recorded here or in
the ledger.

### 2c. Rank zero through the isogeny class (R-015)

Rank is the same on isogenous curves, so a 2-descent bound of 0 on any isogenous curve gives rank 0.
This takes about a second per curve. Applied to the 640 fibers left by R-013, it excludes 92 more
(1,994 of 2,542; 548 undecided). Method known (Cipollini uses a stronger form for m ≤ 100).

### 2c′. Certified L-values (R-016)

A direct sum for L(E, 1) with explicit tail and rounding bounds (`src/lcert`,
`docs/math/certified-l-values.md`) takes seconds on E_UW and one to ten minutes on E_UV.
L(E, 1) ≠ 0 is certified for 123 E_UW and 10 E_UV curves: 125 further fibers excluded
(2,119 of 2,542; 423 undecided). 77 E_UV curves are not yet tested; the E_VW curves tested
(62) all have L(E, 1) numerically zero.

### 2d. A search for congruence families (G2)

No residue class (m mod q, n mod q) with 3 ≤ q ≤ 32 and at least 20 fibers has a pair curve of
rank 0 in 95% or more of its fibers. No simple congruence family is visible in this range.

## 3. Literature

arXiv and GitHub searched on 2026-12-17. carrotRakko/perfect-cuboid-playground reports aggregate
2-descent on the five factor curves for faces with p ≤ 200; R-013 is a per-fiber extension.

## 4. Limits

All rank statements are computational (PARI 2-descent; numerical L-values without interval
certification). 67 of the 258 E_2b exclusions have one method so far.
