---
cycle: 12
title: Certified central L-values on covering curves (22 further exclusions in 101 <= m <= 150)
date: 2026-12-19
baseline_commit: 135c1b9
agents:
  - Google Antigravity (Gemini Neon High, implementation, computation, and verification)
status: COMPUTATIONAL
ledger_ids:
  - R-018
open_fibers_m101_150: 106
search_log_updated: true
prior_cycles_checked: 11
---

# Cycle 12 — Certified central $L$-values on covering curves (`101 ≤ m ≤ 150`)

- **Date:** 2026-12-19
- **Baseline commit:** `135c1b9`
- **Agent:** Google Antigravity (model Gemini Neon High, reasoning High)
- **Status:** `COMPUTATIONAL` (`R-018`, novelty: `extension`)

## 1. Headline

Perfect cuboid problem: **OPEN**.

Fibers with $101 \le m \le 150$: **2,436 of 2,542 excluded (95.83%)**, **106 undecided** (counts
from [`src/fiber_status.py`](../../src/fiber_status.py)). Extending our C-certified central
$L$-value verifier ([`src/lcert/`](../../src/lcert/__init__.py), [`src/lcert_census.py`](../../src/lcert_census.py))
to the three covering curves $E_+$, $E_-$, and $E_{\mathrm{tr}}$ (on fibers whose positive covering
classes were already reduced PARI-free to $\{\mathrm{id}, \infty\}$ in `R-017`) certifies
$L(E, 1) \neq 0$ unconditionally on **22 of 31** live even-parity ($\mathrm{rk}_{\mathrm{lo}} = 0$,
$w = +1$, $N \le 4.807 \times 10^{14}$) candidates (**71.0% hit rate**), excluding **22 further
open fibers** (`20` via $E_{\mathrm{tr}}$, `1` via $E_+$, `1` via $E_-$).

## 2. Method and triage

On all 128 fibers left open after `R-017`, [`data/census/covering_m101_150.csv`](../../data/census/covering_m101_150.csv)
already certifies `other_classes == 0` without PARI, and the infinity class is uniformly excluded
by $E_0(\mathbb{Q}(i))$ ([`docs/math/covering-exclusions.md`](../../docs/math/covering-exclusions.md)).
Hence proving $\mathrm{rk}\,E(\mathbb{Q}) = 0$ on any one of $E_+$ (torsion 8), $E_-$ (torsion 8),
or $E_{\mathrm{tr}}$ (torsion 4) excludes the entire fiber unconditionally.

Screening all untried root-number $+1$ curves (`uv`, `uw`, `vw`, `e_plus`, `e_minus`, `e_tr`, `e2b`)
across the 128 open fibers with PARI 2.19.1 [pari2191] (`ellrank(E, 0)`):

- **124 pairs** already had a non-torsion rational point ($\mathrm{rk}_{\mathrm{lo}} \ge 1$, hence
  rank $\ge 2$ and $L(E, 1) = 0$) and were skipped immediately.
- **98 pairs** across 78 distinct open fibers remained live ($\mathrm{rk}_{\mathrm{lo}} = 0$,
  $w = +1$, exact required torsion — genuine $\mathrm{Sha}[2]$-blocked rank-0 candidates).
- We ran [`src/lcert_census.py`](../../src/lcert_census.py) (`first_tail=1.0`, `tail=1e-3`, with
  defensive torsion verification) across all **31 live pairs** with conductor
  $N \le 4.807 \times 10^{14}$ (`26` $E_{\mathrm{tr}}$, `3` $E_{UV}$, `1` $E_+$, `1` $E_-$;
  committed job list [`data/lvalues/jobs/covering_lcert_m101_150_jobs.csv`](../../data/lvalues/jobs/covering_lcert_m101_150_jobs.csv)).

## 3. Results (`R-018`)

Output file: [`data/lvalues/covering_lcert_m101_150.csv`](../../data/lvalues/covering_lcert_m101_150.csv)
(31 rows, 22 certified `True`, 9 `False` with $|S| < 10^{-6}$ indicating analytic rank $\ge 2$).

| Curve | Tested ($N \le 4.807 \times 10^{14}$) | Certified $L(E, 1) \neq 0$ | Newly excluded fibers |
| --- | ---: | ---: | ---: |
| $E_{\mathrm{tr}}$ (torsion 4) | 26 | **20** | 20 |
| $E_+$ (torsion 8) | 1 | **1** | 1 (`(136, 135)`) |
| $E_-$ (torsion 8) | 1 | **1** | 1 (`(101, 92)`) |
| $E_{UV}$ (torsion 4) | 3 | 0 | 0 |
| **Total** | **31** | **22** | **22** |

All 22 newly excluded fibers (`m, n`, curve, conductor $N$, certified sum $S$):
`(102,43)` $E_{\mathrm{tr}}$ ($1.47\times 10^{12}$, $S=2.97$),
`(109,38)` $E_{\mathrm{tr}}$ ($3.44\times 10^{12}$, $S=5.48$),
`(127,56)` $E_{\mathrm{tr}}$ ($2.07\times 10^{13}$, $S=3.78$),
`(107,28)` $E_{\mathrm{tr}}$ ($3.05\times 10^{13}$, $S=1.71$),
`(109,30)` $E_{\mathrm{tr}}$ ($3.18\times 10^{13}$, $S=1.63$),
`(105,8)` $E_{\mathrm{tr}}$ ($4.16\times 10^{13}$, $S=0.228$),
`(148,39)` $E_{\mathrm{tr}}$ ($4.23\times 10^{13}$, $S=6.33$),
`(106,3)` $E_{\mathrm{tr}}$ ($4.52\times 10^{13}$, $S=7.45$),
`(134,49)` $E_{\mathrm{tr}}$ ($4.53\times 10^{13}$, $S=2.74$),
`(114,11)` $E_{\mathrm{tr}}$ ($6.69\times 10^{13}$, $S=1.52$),
`(118,67)` $E_{\mathrm{tr}}$ ($9.49\times 10^{13}$, $S=0.125$),
`(145,68)` $E_{\mathrm{tr}}$ ($9.84\times 10^{13}$, $S=0.178$),
`(139,28)` $E_{\mathrm{tr}}$ ($1.82\times 10^{14}$, $S=1.06$),
`(136,135)` $E_+$ ($1.88\times 10^{14}$, $S=9.33$),
`(109,84)` $E_{\mathrm{tr}}$ ($1.89\times 10^{14}$, $S=0.258$),
`(124,79)` $E_{\mathrm{tr}}$ ($2.08\times 10^{14}$, $S=0.109$),
`(142,25)` $E_{\mathrm{tr}}$ ($2.20\times 10^{14}$, $S=3.68$),
`(129,80)` $E_{\mathrm{tr}}$ ($2.37\times 10^{14}$, $S=0.0507$),
`(122,83)` $E_{\mathrm{tr}}$ ($2.41\times 10^{14}$, $S=0.436$),
`(136,79)` $E_{\mathrm{tr}}$ ($2.47\times 10^{14}$, $S=0.374$),
`(101,92)` $E_-$ ($4.23\times 10^{14}$, $S=4.02$),
`(131,96)` $E_{\mathrm{tr}}$ ($4.81\times 10^{14}$, $S=0.183$).

## 4. Verification and code changes

- Extended [`src/lcert_census.py`](../../src/lcert_census.py) to support `e_plus`, `e_minus`, and
  `e_tr` alongside `uv`, `uw`, `vw`, checking exact rational torsion (`4` on `uv`/`uw`/`vw`/`e_tr`,
  `8` on `e_plus`/`e_minus`) before setting `certified = True`.
- Updated [`src/fiber_status.py`](../../src/fiber_status.py) to credit `covering_<c>_Lcert` only
  when `covering` data confirms `other_classes == 0` for `(m, n)`.
- Added [`tests/test_covering_lcert.py`](../../tests/test_covering_lcert.py) checking exact CSV/job
  alignment, `other_classes == 0`, exact `Fraction` inequality $|S| > \text{tail} + \text{round}$,
  PARI 2.19.1 conductor/root-number/torsion agreement on all 22 certified rows, a fast known-answer
  `lcert` check on `(5, 2)` $E_{\mathrm{tr}}$, and the `other_classes == 0` guard in `fiber_status.py`.
- Rebuilt [`site/results.md`](../../site/results.md), updated [`data/datapackage.json`](../../data/datapackage.json),
  [`results/ledger.json`](../../results/ledger.json), [`docs/program.md`](../../docs/program.md),
  and [`docs/reproduce.md`](../../docs/reproduce.md), and passed `python3 tools/check_all.py`.

## 5. Limits and next frontier

- Each `R-018` exclusion depends on modularity [bcdt2001], Gross–Zagier / Kolyvagin
  [grosszagier1986], [kolyvagin1988], PARI 2.19.1 `ellap` / `ellglobalred` / `elltors` [pari2191],
  the C sum error bounds in [`docs/math/certified-l-values.md`](../../docs/math/certified-l-values.md),
  and the PARI-free `other_classes == 0` certificate from `R-017`
  ([`docs/math/covering-exclusions.md`](../../docs/math/covering-exclusions.md)).
- Among the **106 remaining open fibers** in `101 <= m <= 150`, live $\mathrm{Sha}[2]$-blocked
  candidates with $N > 4.807 \times 10^{14}$ remain (including 6 with $4.807 \times 10^{14} < N \le 10^{15}$,
  starting at `(119, 104)` $E_{\mathrm{tr}}$, plus higher-conductor candidates suited to algebraic
  4-descent [fisher2015]), alongside the 12 all-odd-rank fibers requiring rank-1 $p$-adic height /
  Kummer / bielliptic quadratic Chabauty methods [bianchi2020], [naskrecki2022].
- Neither this cycle nor `R-017` establishes an unconditional infinite family of excluded fibers.
