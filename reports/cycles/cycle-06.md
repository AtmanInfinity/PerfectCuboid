# PerfectCuboid program — Cycle 6 Report

Cycle 6 | 2026-12-17 | cloud | PARI/GP via cypari2 2.2.9 | agents: Claude (Anthropic); outside audit by ChatGPT (OpenAI)

## 1. Status

Perfect cuboid problem: **OPEN**.

## 2. Results

### 2a. Work item M1: the 1,355 fibers that 2-descent could not decide — done

For each admissible fiber with torsion 4 where PARI's `ellrank` gave rank bounds 0 and > 0,
L(E3, 1) was computed (`src/e3_lvalues.py`). If L(E, 1) ≠ 0 the rank is 0
(Gross–Zagier, Kolyvagin, modularity; no use of BSD or GRH), and the fiber holds no perfect cuboid.

| Range | Undecided | L ≠ 0 (ruled out) | L = 0 (open) |
| --- | --- | --- | --- |
| m ≤ 100 | 524 | 468 | 56 |
| 101 ≤ m ≤ 150 | 831 | 682 | 149 |

- The 468 for m ≤ 100 equals the number of fibers Peschmann certifies through E3 in
  arXiv:2604.28072. (R-010)
- For 101 ≤ m ≤ 150 the E3 test now rules out 370 + 682 = 1,052 of 2,542 fibers. (R-011)
- Every nonzero case has root number +1, torsion 4, a conductor matching the census, and an
  analytic order of Sha that is an exact perfect square (16 to 9,216).
- The 205 fibers with L = 0 (numerically below 1.2 × 10⁻³⁸) have analytic rank at least 2;
  E3 cannot rule them out.

Data: `data/lvalues/e3_lvalues_ambiguous_m2_150.csv`.

### 2b. Independent confirmation of the 729 fibers ruled out by 2-descent (part of M3)

L(E3, 1) was computed for all 359 + 370 fibers ruled out by `ellrank`. All are nonzero
(smallest 0.031), so rank 0 is confirmed by a second method; analytic Sha is a perfect square
in every case. Data: `data/lvalues/e3_lvalues_rank0_by_descent_m2_150.csv`.

### 2c. Census reproduced from the public script

`src/e3_census.py` was rerun on all 4,582 fibers. It reproduces the published data except
for 6 rank lower bounds, which come from a randomized point search (the script now fixes the
seed). None of the 6 changes which fibers are ruled out, and the 5 of them that the L-value run
covered have L = 0, as rank 2 requires.

## 3. Outside audit (ChatGPT, OpenAI)

Reviewed point by point in `reports/reviews/2026-12-16-chatgpt-novelty-audit/response.md`. Its 52
2-descent certificates verify; its model of E3 as Y² = X(X − (m−n)⁴)(X − (m+n)⁴) agrees with
ours on 300 of 300 fibers tested. Corrections adopted: generating scripts published; R-008
restated (359 is the E3/ellrank part of Peschmann's 1,072); R-009 and R-011 labelled
`extension` with a scope note; open pull requests listed as `submitted_in`.

## 4. Literature checked this cycle

- Peschmann, arXiv:2604.28072: 1,072 fibers with m ≤ 100 (359 E3/ellrank, 468 E3 certified,
  245 E_uV lift refinement).
- Cipollini, arXiv:2609.14526: claims the remaining 968 fibers with m ≤ 100 (preprint; not
  checked here).
- Closely related work covering m > 100 exists: de Grey, Gibbs and Helm (2024) and an unreviewed 2026 GitHub audit; see the results page.

## 5. Failures and fixes

- FR-012: the first tally of the L-value run read values like `5.2 E-39` as nonzero. Caught
  before publication; zero and nonzero are now separated by magnitude, and the script records
  an explicit `L1_zero` column.

## 6. Next cycle

1. M2: the E_uV test with lift refinement for the 205 fibers with L = 0 and the rank ≥ 1 fibers,
   first reproducing Peschmann's 245 for m ≤ 100.
2. F-A: one Lean library with shared definitions; scripts for the Euler-brick enumeration.
3. Review Cipollini's methods for use beyond m = 100.
