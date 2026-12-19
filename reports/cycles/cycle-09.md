# Cycle 9 Report

Cycle 9 | 2026-12-18 | cloud | Python 3.13.18, PARI/GP 2.19.1 via cypari2 2.2.9, gcc 13.3.0 | agents: Google Antigravity (Gemini Neon High)

## 1. Status

Perfect cuboid problem: **OPEN**.

Fibers with 101 ≤ m ≤ 150: 2,119 of 2,542 excluded, 423 undecided (counts from
`src/fiber_status.py`). The `R-015` omission identified by the 2026-12-18 independent review was
reconciled before starting the cycle: the complete 640-fiber isogeny-rank table
(`data/census/isogeny_rank_m101_150_complete.csv`, 1,920 rows, 180 excluded fibers; commit
`0738f6d`) gives 2,082 settled / 460 open before `R-016` and confirms 88 of `R-016`'s 125
certified fibers by a second independent method, leaving the combined total unchanged at 2,119
settled / 423 undecided.

## 2. Prior-art triage of candidate methods

Before testing exploratory methods from the 2026-12-18 research notes, a targeted literature
search (logged in `reports/literature/search-log.md`; sources added to
`reports/literature/references.bib`) prioritized four concrete, falsifiable workstreams:

1. **Modular / local obstructions (`mod 49` and $p$-adic solubility):** checked against Roberts
   [roberts2010], van Luijk [vanluijk2000], and `lean/PerfectCuboid/Div7.lean` (`R-003`).
2. **Compact, PARI-free rank-zero certificates (`N05`):** checked against Silverman
   [silverman2009], `R-012`, and Stoll's Lean 4 elliptic-curve work [stolllean2026].
3. **2-Selmer / $\mathbb{F}_2$-matrix infinite-family search (`N08`, Direction 2):** checked
   against Das, De and Mondal [das2026], Peschmann [peschmann2026c], and `weiqi-kids`
   [weiqikids2026].
4. **Diagonal genus-5 covering curves and remaining `E_UV` L-values (Direction 1):** checked
   against Stoll [stoll2019] and Cipollini [cipollini2026, Sec. 2] (`E_+`, `E_-`, `E_tr`).

## 3. Results and closed checks

### 3a. Local obstructions and the modulo-49 count (closed)

Implemented in `src/local_obstructions.py`, tested in `tests/test_local_obstructions.py`, and
documented in `docs/math/local-obstructions.md`:

- **Modulo 49 adds no obstruction beyond modulo 7.** Exact enumeration of locally primitive
  ordered triples gives 78 face-compatible and 54 fully compatible triples modulo 7 (reduction
  $24/78 = 4/13 \approx 30.77\%$, all 54 having $7 \mid abc$, i.e. `R-003` / `Div7.lean`), and
  $26{,}754 = 78 \cdot 7^3$ face-compatible vs. $18{,}522 = 54 \cdot 7^3$ fully compatible triples
  modulo 49 (the exact same $4/13$ ratio; whenever $7 \mid a$, $a^2 \equiv 0 \pmod{49}$ forces
  $a^2 + b^2 + c^2 \equiv b^2 + c^2 \pmod{49}$). Modulo 19 shows the analogous $8/17$ drop from
  $19 \mid abc$ (`Div19.lean`).
- **Everywhere local solubility.** Explicit Hensel-liftable positive primitive triples—`(16, 4, 3)`
  for $p = 2$, `(9, 3, 4)` for $p = 3$, `(25, 20, 21)` for $p = 5$, and `(p, 3, 4)` for every
  prime $p \ge 7$—show that nonzero primitive perfect cuboids exist in $\mathbb{Z}_p^7$ for every
  prime $p$ (and in $\mathbb{R}_{>0}^7$). Pure $p$-adic / modular obstructions can only yield
  divisibility constraints, never a global nonexistence proof.

### 3b. Compact PARI-free positive-witness full 2-Selmer certificates (`N05`, `M3`)

Implemented in `src/descent_cert.py`, tested in `tests/test_descent_cert.py`, and documented in
`docs/math/isogeny-descent-certificates.md`. For any split cubic
$E : y^2 = (x - e_1)(x - e_2)(x - e_3)$, exhibiting $d_v$ explicit local points in $E(\mathbb{Q}_v)$
($d_\infty = 1$, $d_2 = 3$, $d_p = 2$ for odd $p \mid \Delta$) whose 2-descent images are
$\mathbb{F}_2$-linearly independent certifies the exact local image $L_v$ via Tate's local order
formula [silverman2009, VII.6.3], reducing $\mathrm{Sel}^{(2)}(E)$ to an $\mathbb{F}_2$-matrix
rank check verifiable with Python standard-library arithmetic only (no PARI). Walking the
pure-algebraic full-2-torsion 2-isogeny graph certifies rank 0 across split isogenous neighbors.

Applied to all 1,983 descent-excluded curves (1,685 unique fibers) from `R-009`, `R-013`, and
complete `R-015` (`data/census/pari_free_2selmer_m101_150.csv`; every certificate independently
checked by `verify_isogeny_graph_certificate`):

| Source | Curves certified PARI-free | Coverage | Notes |
| --- | --- | --- | --- |
| `R-009` (`E3` = `E_VW`) | 334 / 370 | 90.3% | Up from 42 / 370 (11.4%) via 2-isogeny descent in `R-012` |
| `R-013` (`E_UV`, `E_UW`, `E_2b`) | 1,081 / 1,419 | 76.2% | 992 / 1,161 pair curves (`E_UV`, `E_UW`) and 89 / 258 `E_2b` curves |
| `R-015` (complete isogeny class) | 24 / 194 | 12.4% | Remaining 170 rely on non-split isogenous curves or Cassels–Tate in PARI |
| **Total (1,685 unique fibers)** | **1,439 / 1,983 curves (1,191 / 1,685 fibers)** | **70.7% of fibers** | Mean certificate size: 663.6 bytes (JSON) |

This is an independent verification of existing ledger results (`M3`), not a new fiber exclusion
claim.

### 3c. Certified `E_UV` L-values on the 11 smallest untested curves (`N <= 2e14`)

Ran `src/lcert_census.py` on the 11 smallest untested LIVE `E_UV` curves on the 423 open fibers
(`data/lvalues/jobs/lcert_uv_cycle9_jobs.csv` -> `data/lvalues/lcert_uv_cycle9_m101_150.csv`,
conductors $3.36 \times 10^{12}$ to $1.86 \times 10^{14}$, 0 timeouts, 0 errors). **None of the 11
certified:** every partial sum satisfied $|S| < 2 \times 10^{-7}$, indicating analytic rank
$\ge 2$. Because complete `R-015` already captured most rank-0 `E_UV` curves, continuing `lcert`
on the remaining 43 larger untested `E_UV` curves (up to $N \approx 10^{16}$) has low expected
yield compared with covering-curve methods below.

### 3d. Prime-structure probe for infinite families (`N08`, Direction 2)

Tested the one-parameter prime family $U = m^2 - n^2 = p$ prime ($m = (p+1)/2$, $n = (p-1)/2$)
with $W = (p^2+1)/2$ prime for $p < 400$ (17 fibers): 9 of 17 are excluded by 2-descent on the
pair curves, while the other 8 have positive rank or 2-Selmer rank $\ge 2$ as the number of prime
factors of $V = (p^2-1)/2$ grows (and for $p \equiv 5 \pmod{16}$ alone, $p = 149, 181, 197, 277,
421$ have root number $-1$ on $E_3$). No simple one-parameter prime family with uniformly trivial
2-Selmer group appeared; an infinite-family theorem via $\mathbb{F}_2$-Selmer matrices (as in
[das2026]) will need explicit Legendre-symbol conditions controlling all prime factors of
$U V W$.

## 4. Methods screened this cycle (no ledger results yet)

- **Cipollini covering curves `E_+`, `E_-`, and `E_tr` ([cipollini2026, Sec. 2]).**
  Symbolic verification confirmed that eliminating $Z^2$ from the projective fiber curve
  $A^2 = B^2 + 4Z^2$, $P^2 = B^2 + 4u^2 Z^2$, $Q^2 = B^2 + 4v^2 Z^2$ ($u = U/W$, $v = V/W$,
  $D = u^2 - v^2$) yields two unconditional quartics in $s = (uQ - vP)/B$ whose Jacobians are
  $E_{2b}$ and $E_{UV}$, whereas the cross-covers $C_\pm : Y^2 = (s^2 - 1)(s^2 - (u \pm v)^2)$
  (Jacobians $E_\pm$) and the trace curve $E_{\mathrm{tr}}$ apply specifically to the identity
  covering class after a full-five 2-descent on $C_{U,V,W}$ (together with the uniform
  $\mathbb{Q}(i)$ CM curve $E_0 : y^2 = x^3 - x$ for the infinity class).
  Screening all 423 open fibers of $101 \le m \le 150$ with PARI `ellrank` (5 s limit) found:
  - `E_+` rank 0 and torsion 8: **137** fibers;
  - `E_-` rank 0 and torsion 8: **117** fibers (`E_+` or `E_-`: **208** fibers);
  - `E_tr` rank 0 and torsion 4: **137** fibers;
  - **Combined (`E_+`, `E_-`, or `E_tr`):** **276 of the 423 open fibers (65.2%)**, with zero
    torsion exceptions.
  No fiber is marked settled yet because the full-five 2-descent class-splitting step (verifying
  per fiber that only the identity and infinity covering classes survive on $C_{U,V,W}$) has not
  yet been independently implemented and proved in this repository. Implementing that self-contained
  covering-class verifier (following Stoll [stoll2019] and [cipollini2026]) is the highest-leverage
  target for Cycle 10.

## 5. Limits

- The positive-witness 2-Selmer verifier (`src/descent_cert.py`) covers split cubics (full
  rational 2-torsion) only; it does not yet perform 2-descent on non-split 2-isogenous curves or
  Cassels–Tate pairings, which accounts for the 29.3% of PARI-excluded fibers not certified
  PARI-free.
- The 11 tested `E_UV` sums in `data/lvalues/lcert_uv_cycle9_m101_150.csv` did not certify; a
  non-certifying sum does not prove $L(E, 1) = 0$.
- The 276 screening hits on `E_+`, `E_-`, and `E_tr` are provisional until the full-five
  2-descent covering-class reduction is implemented and verified independently in `src/` and
  `docs/math/`.
