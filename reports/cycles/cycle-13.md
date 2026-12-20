---
cycle: 13
title: Quadratic Chabauty, Mordell-Weil sieving, and covering L-values (84 further exclusions in 101 <= m <= 150)
date: 2026-12-19
baseline_commit: 5c51348
agents:
  - Google Antigravity (Gemini Neon High, implementation, computation, and verification)
status: COMPUTATIONAL
ledger_ids:
  - R-019
open_fibers_m101_150: 22
search_log_updated: true
prior_cycles_checked: 12
---

# Cycle 13 — Quadratic Chabauty, Mordell–Weil sieving, and covering $L$-values (`101 ≤ m ≤ 150`)

- **Date:** 2026-12-19
- **Baseline commit:** `5c51348`
- **Agent:** Google Antigravity (model Gemini Neon High, reasoning High)
- **Status:** `COMPUTATIONAL` (`R-019`, novelty: `extension`)

## 1. Headline

Perfect cuboid problem: **OPEN**.

Fibers with $101 \le m \le 150$: **2,520 of 2,542 excluded (99.13%)**, **22 undecided** (counts
from [`src/fiber_status.py`](../../src/fiber_status.py)). Combining three clean-room methods across
the 106 fibers left open after `R-018` excludes **84 further fibers**:

| Method | Script & proof note | Tested | Newly excluded | Breakdown |
| --- | --- | ---: | ---: | --- |
| Certified covering $L$-values ($N \le 1.83 \times 10^{15}$) | [`src/lcert_census.py`](../../src/lcert_census.py), [`docs/math/certified-l-values.md`](../../docs/math/certified-l-values.md) | 8 | **5** | 4 $E_{\mathrm{tr}}$, 1 $E_-$ |
| 2-torsion translated covering bielliptic QC + MW sieve | [`src/covering_qc.py`](../../src/covering_qc.py), [`docs/math/covering-bielliptic-qc.md`](../../docs/math/covering-bielliptic-qc.md) | 101 | **53** | 29 $X_\pm$, 14 $X_{-,uv}$, 10 $X_{+,uv}$ |
| Unified $X = T^2$ QC + $C_{U,V,W}(\mathbb{F}_\ell)$ MW sieve | [`src/t2_qc.py`](../../src/t2_qc.py), [`docs/math/covering-bielliptic-qc.md`](../../docs/math/covering-bielliptic-qc.md) | 48 | **26** | 12 `(uw, vw)`, 5 `(vw, e2a)`, 4 `(uv, vw)`, 2 `(uv, uw)`, 2 `(uw, e2a)`, 1 `(uv, e2a)` |
| **Total (disjoint)** | [`src/fiber_status.py`](../../src/fiber_status.py) | — | **84** | **2,520 / 2,542 settled (99.13%); 22 open** |

## 2. Methods

1. **Certified central $L$-values on higher-conductor covering curves ($4.807 \times 10^{14} < N \le 1.83 \times 10^{15}$):**
   Extending `R-018` to the next 8 live even-parity candidates (`4` $E_{\mathrm{tr}}$, `2` $E_{UV}$,
   `1` $E_-$; job list [`data/lvalues/jobs/covering_lcert_r019_m101_150_jobs.csv`](../../data/lvalues/jobs/covering_lcert_r019_m101_150_jobs.csv))
   certifies $L(E, 1) \neq 0$ unconditionally on **5 curves**: `(119, 104)` $E_{\mathrm{tr}}$,
   `(123, 116)` $E_{\mathrm{tr}}$, `(128, 115)` $E_{\mathrm{tr}}$, `(144, 113)` $E_{\mathrm{tr}}$,
   and `(145, 48)` $E_-$ (with `(125, 102)` $E_{\mathrm{tr}}$, `(136, 37)` $E_{UV}$, and
   `(148, 81)` $E_{UV}$ having $|S| < 10^{-8}$). Output:
   [`data/lvalues/covering_lcert_r019_m101_150.csv`](../../data/lvalues/covering_lcert_r019_m101_150.csv).

2. **2-Torsion translated covering bielliptic quadratic Chabauty + full-group Mordell–Weil sieve:**
   On all 101 remaining fibers (every one already certified PARI-free to satisfy `other_classes == 0`
   in [`data/census/covering_m101_150.csv`](../../data/census/covering_m101_150.csv)), any positive
   perfect cuboid maps to a non-Weierstrass rational point ($Y \neq 0$) on all three bielliptic
   genus-2 covering curves $X_\pm$ (quotients $\sim E_+, E_-$), $X_{+,uv}$ ($\sim E_+, E_{UV}$),
   and $X_{-,uv}$ ($\sim E_-, E_{UV}$) ([`docs/math/covering-bielliptic-qc.md`](../../docs/math/covering-bielliptic-qc.md),
   Prop. 1.1). Translating the quotient maps by matched 2-torsion points cancels all good-prime
   poles ($x = 0$, $x = \infty$, $x^2 = r_k$) and all shared odd bad primes identically (Theorem 2.1),
   giving a small closed-form target set $W$ derived solely from Bianchi's minimal-model tables
   [bianchi2020, Prop. 2.4 & Table 1] without $q$-adic sampling. At good ordinary primes
   $p \equiv 3 \pmod 8$, $X(\mathbb{Q}_p)$ has no $x = 0$, $x = \infty$, or non-rational
   Weierstrass disks. Combining the $p$-adic roots modulo $p^2$ with reduction modulo $p$ in
   $E_{im}(\mathbb{F}_p)$ and a Bruin–Stoll Mordell–Weil sieve [bruinstoll2009] over the
   $B$-saturated Mordell–Weil group $E_{im}(\mathbb{Q}) = \mathbb{Z} G_i \oplus E_{im}(\mathbb{Q})_{\mathrm{tors}}$
   (`ellsaturation`, $B = 500$) via homomorphisms factoring through $E_{im}(\mathbb{F}_\ell) / M_i$
   rigorously proves $X(\mathbb{Q})$ consists solely of the four trivial Weierstrass points on
   **53 fibers** ([`data/census/covering_qc_m101_150.csv`](../../data/census/covering_qc_m101_150.csv)).

3. **Unified $X = T^2$ quadratic Chabauty + $C_{U,V,W}(\mathbb{F}_\ell)$ Mordell–Weil sieve:**
   On the 48 fibers still undecided, we exploit the common $X$-coordinate $X = T^2$ shared by the
   four split elliptic quotients $E_{UV}, E_{UW}, E_{VW}, E_{2a}$ of $C_{U,V,W}$ (unconditionally,
   requiring no covering-class assumption): $R_{ij} = (T^2, T y_i y_j) = 2 Q_{ij} + (0, 0)$ and
   $R_{2a} = (T^2, y_U y_V y_W) = 2 Q_A$ ([`docs/math/covering-bielliptic-qc.md`](../../docs/math/covering-bielliptic-qc.md),
   Theorem 3.1). All good primes, all odd primes $q \mid (U^2 - V^2)$ (via $R \in E^0(\mathbb{Q}_q)$),
   and all shared colliding-root primes $q \mid U V W$ cancel identically. At good ordinary primes
   $p \equiv 3 \pmod 4$, $C_{U,V,W}(\mathbb{Q}_p)$ has no branch disks; sieving the $p$-adic roots
   against the full image of $C_{U,V,W}(\mathbb{F}_\ell)$ in $E_{Am}(\mathbb{F}_\ell) \times E_{Bm}(\mathbb{F}_\ell)$
   excludes **26 further fibers** ([`data/census/t2_qc_m101_150.csv`](../../data/census/t2_qc_m101_150.csv)).

Note on algebraic 4-descent / Cassels–Tate screening: prior to running quadratic Chabauty, we also
tested the Cassels–Tate pairing on $\mathrm{Sel}^{(2)}(E/\mathbb{Q})$ across all 60 live even-parity
curves on the 106 open fibers (calibrated against congruent-number curves $n = 17, 73, 89, 97, 193$
with $\mathrm{Sha} = (\mathbb{Z}/2)^2$). None dropped to $\mathrm{rk}_4 = 0$, consistent with
`R-015`/`R-017` isogeny 2-descent having already cleared every $\mathrm{Sha}[2] \cong (\mathbb{Z}/2)^2$
obstruction and leaving only higher-order $\mathrm{Sha}$ (order $\ge 16$).

## 3. Verification and code changes

- Added clean-room implementations [`src/covering_qc.py`](../../src/covering_qc.py) and
  [`src/t2_qc.py`](../../src/t2_qc.py), mathematical proof note
  [`docs/math/covering-bielliptic-qc.md`](../../docs/math/covering-bielliptic-qc.md), and test suite
  [`tests/test_covering_qc.py`](../../tests/test_covering_qc.py).
- Positive control tests confirm that genuine non-trivial rational points are found by QC and
  survive the full Mordell–Weil sieve: `(10, 1)` $X_{+,uv}$ ($x = 707/13$), `(16, 11)` $X_\pm$
  ($x = 3409/17$), and $C_{5,9,16}$ ($T_* = 12$, pair `uv_uw`).
- Symmetry invariance (`use_symmetry=True` equals full disk enumeration) is verified across all
  three covering families, and fiber `(101, 84)` is independently excluded by both `CoveringQC`
  (`X_pm`) and `T2QC` (`uw_vw`) during pytest.
- Updated [`src/fiber_status.py`](../../src/fiber_status.py) (enforcing the `other_classes == 0`
  guard on `--covering-qc`), [`tools/make_site_figures.py`](../../tools/make_site_figures.py),
  [`data/datapackage.json`](../../data/datapackage.json), [`results/ledger.json`](../../results/ledger.json),
  [`site/results.md`](../../site/results.md), [`site/assets/img/fibers-101-150.svg`](../../site/assets/img/fibers-101-150.svg),
  and discovery surfaces via [`tools/build_discovery.py`](../../tools/build_discovery.py).
- Full verification suite `python3 tools/check_all.py` passes (all 12 checks and pytest).

## 4. Remaining 22 open fibers and next frontier

The **22 fibers** still open in $101 \le m \le 150$ (out of 2,542) are:

`(101,42)`, `(108,89)`, `(113,24)`, `(113,112)`, `(119,88)`, `(120,23)`, `(123,76)`, `(125,56)`,
`(129,16)`, `(129,58)`, `(130,77)`, `(132,101)`, `(135,118)`, `(136,37)`, `(136,105)`, `(138,113)`,
`(139,90)`, `(140,27)`, `(144,5)`, `(147,4)`, `(148,19)`, `(149,18)`.

Eleven of these 22 fibers already have `effort = 0` generators on both a covering curve ($E_+$ or
$E_-$) and a pair curve ($E_{VW}$ or $E_{UW}$), where the 4-translate sum
$\sum_{T \in E_\pm(\mathbb{Q})[2]} \lambda_q(P_\pm + T) - \lambda_q(P_{ij})$ cancels good-prime
poles at $T = 0$ identically; several others (`(108, 89)`, `(120, 23)`, `(139, 90)`, `(140, 27)`)
have small-conductor rank-1 pair curves ($N \in [3.9 \times 10^{10}, 1.5 \times 10^{12}]$) amenable
to higher-height generator search or Heegner-point computation.

## 5. Limits and dependencies

- The 5 `lcert` exclusions depend on modularity [bcdt2001], Gross–Zagier / Kolyvagin
  [grosszagier1986], [kolyvagin1988], PARI 2.19.1 [pari2191], the C sum error bounds in
  [`docs/math/certified-l-values.md`](../../docs/math/certified-l-values.md), and the PARI-free
  `other_classes == 0` certificate from `R-017`.
- The 53 covering QC exclusions depend on the PARI-free `other_classes == 0` certificate from
  `R-017`, PARI 2.19.1 `ellrank` / `ellisomat` / `ellsaturation` / $p$-adic height and formal-group
  routines [pari2191], Bianchi's minimal-model local-height tables [bianchi2020], and the
  Bruin–Stoll Mordell–Weil sieve [bruinstoll2009].
- The 26 unified $X = T^2$ QC exclusions are unconditional on $C_{U,V,W}$ (independent of `R-017`)
  and depend on PARI 2.19.1 `ellrank` / `ellisomat` / `ellsaturation` / $p$-adic routines,
  Bianchi's local-height tables, and the Bruin–Stoll Mordell–Weil sieve.
- Neither this cycle nor prior cycles establish an unconditional infinite family of excluded fibers.
