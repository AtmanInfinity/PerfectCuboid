# Cycle 8 Report

Cycle 8 | 2026-12-17 | cloud | PARI/GP via cypari2, gcc | agents: Claude (Anthropic); ChatGPT (OpenAI), external review

## 1. Status

Perfect cuboid problem: **OPEN**.

Fibers with 101 ≤ m ≤ 150: 2,119 of 2,542 excluded by the tests below, 423 undecided
(counts from `src/fiber_status.py`).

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

### 2b. Rank zero through the isogeny class (R-015)

Rank is the same on isogenous curves, so a 2-descent bound of 0 on any isogenous curve gives
rank 0. This takes about a second per curve. Applied to the 640 fibers left by R-013, it
excludes 92 more (1,994 of 2,542; 548 undecided).

### 2c. Certified L-values (R-016)

A direct sum for L(E, 1) with explicit tail and rounding bounds (`src/lcert`,
`docs/math/certified-l-values.md`) takes seconds on E_UW and one to ten minutes on E_UV, where
PARI's `ellL1` did not finish within ten minutes. L(E, 1) ≠ 0 is certified for 123 E_UW and
10 E_UV curves: 125 further fibers excluded (2,119 of 2,542; 423 undecided). 77 E_UV curves are
not yet tested. The 62 E_VW curves tested all have L(E, 1) numerically zero.

The same sum now also certifies the E3 L-values behind R-010 and R-011 (section 2e).

### 2d. E3 rank zero for 151 ≤ m ≤ 250 (R-012)

An external review (ChatGPT, in `reports/reviews/2026-12-17-chatgpt-abc-and-descent/`)
supplied exact 2-isogeny descent certificates for 127 fibers with 151 ≤ m ≤ 250. Each
certificate passes the review's verifier (rerun here) and agrees with PARI's `ellrank`
(`data/census/e3_rank0_m151_250_pari_check.csv`).

### 2e. Certified E3 L-values (R-010, R-011)

The E3 L-values behind R-010 (468 fibers, m ≤ 100) and R-011 (682 fibers, 101 ≤ m ≤ 150) were
numerical. The certified sum now confirms L(E3, 1) ≠ 0 on all 1,150 curves
(`data/lvalues/e3_lcert_m2_150.csv`); the sums agree with the earlier values within the stated
bounds.

### 2f. A search for congruence families (G2)

No residue class (m mod q, n mod q) with 3 ≤ q ≤ 32 and at least 20 fibers has a pair curve of
rank 0 in 95% or more of its fibers. No simple congruence family is visible in this range.

## 3. Methods built this cycle (no results yet)

- **p-adic heights.** In PARI 2.19, the combination f − s₂·g of `ellpadicheight` and
  `ellpadics2` changes when the curve's equation is translated (x → x + r); on reduced minimal
  models it agrees with a published value (Harvey 2008, 37a, p = 5). `padic_height` therefore
  works on the minimal model; tests cover the published value and invariance under three
  changes of model.
- **Bielliptic quadratic Chabauty** (Balakrishnan–Dogra; Bianchi 2019) for the genus-2 curve
  w² = (t² + U²)(t² + V²)(t² + W²) when E_2a and E_2b both have rank 1 (98 of the undecided
  fibers). The code reproduces Bianchi's Example 6.3. On bin (100,49) the local images, sampled
  q-adically, give a target set of about 4,600 values. Sampling is not a proof that the images
  are complete, and no fiber has been settled this way yet.

## 4. Literature

Searches are logged in `reports/literature/search-log.md`; novelty reviews:
`2026-12-17-novelty-review-r012-r014.md`, `-r015.md`, `-r016.md`. All methods used this cycle
are known; Cipollini (arXiv:2609.14526) uses stronger forms of them and settles m ≤ 100.
carrotRakko/perfect-cuboid-playground reports aggregate 2-descent on the five factor curves for
faces with p ≤ 200; the per-fiber lists here were not found elsewhere in the literature
searched.

## 5. Limits

- All rank statements are computational. 2-descent bounds come from PARI's `ellrank`; the
  certified L-value sums take the a_p from PARI's `ellap`, which are not checked independently.
- 67 of the 258 E_2b exclusions have one method so far.
- 423 fibers with 101 ≤ m ≤ 150 remain: about 220 have no curve left that could have rank 0
  (they need Chabauty-type methods), and most others need a higher 2-descent on E_2b, which
  PARI does not provide.
