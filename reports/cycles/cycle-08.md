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

### 2b. L-values on the pair curves (in progress)

`src/pair_lvalues.py` is computing L(E, 1) for the pair curves of the fibers still undecided
(2-descent lower bound 0, torsion 4, root number +1). The run is not finished, so no counts from it
are recorded here or in the ledger.

### 2c. A search for congruence families (G2)

No residue class (m mod q, n mod q) with 3 ≤ q ≤ 32 and at least 20 fibers has a pair curve of
rank 0 in 95% or more of its fibers. No simple congruence family is visible in this range.

## 3. Literature

arXiv and GitHub searched on 2026-12-17. carrotRakko/perfect-cuboid-playground reports aggregate
2-descent on the five factor curves for faces with p ≤ 200; R-013 is a per-fiber extension.

## 4. Limits

All rank statements are computational (PARI 2-descent; numerical L-values without interval
certification). 67 of the 258 E_2b exclusions have one method so far.
