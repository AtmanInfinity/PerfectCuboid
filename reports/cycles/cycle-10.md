# Cycle 10 — Covering-class exclusions on the 423 open fibers (`101 ≤ m ≤ 150`)

- **Date:** 2026-12-18
- **Agent:** Google Antigravity, model Gemini Neon High, reasoning High (Turbo mode)
- **Status:** `COMPUTATIONAL` (`R-017`, novelty: `extension`)

## Headline

Fibers with $101 \le m \le 150$: **2,414 of 2,542 excluded (94.96%)**, **128 undecided** (counts
from [`src/fiber_status.py`](../../src/fiber_status.py)). Applying a self-contained, PARI-free
5-curve 2-Selmer + good-prime covering-class sieve together with rank-zero descent on the three
covering curves $E_+$, $E_-$, and $E_{\mathrm{tr}}$ excludes **295 of the 423 fibers** left open
after `R-013`, `R-015`, and `R-016` (`R-017`).

## 1. Self-contained algebraic derivation (`docs/math/covering-exclusions.md`)

Rather than treating `arXiv:2609.14526` (`cipollini2026`) as a black box, every algebraic link in
the covering-class pipeline was independently derived and checked to exact zero remainder in SymPy
([`tests/test_covering_census.py`](../../tests/test_covering_census.py)):

1. **Five-curve coupled 2-Selmer + good-prime sieve (PARI-free):** Every positive nondegenerate
   point $(T, y_U, y_V, y_W)$ on $C_{U,V,W}$ induces correlated positive rational half-points
   $Q_{UV}, Q_{UW}, Q_{VW}, Q_A, Q_B$ on the five split elliptic quotients ($E_{UV}, E_{UW}, E_{VW},
   E_A, E_B$). Using the 4-torsion shifts $Q'_{ij} = Q_{ij} - T_4^{(ij)}$ yields five exact
   $\mathbb{F}_2$-affine cross-curve relations linking all ten 2-descent coordinates. Intersecting
   the five positive-witness 2-Selmer groups (`src/descent_cert.py`) with those relations and with
   the exact local images $\delta_p(C_{U,V,W}(\mathbb{Q}_p)) \subset \mathbb{F}_2^{10}$ at good odd
   primes $p \nmid 2 U V W (U^2 - V^2)$ (handling $v_p(T) = 0$, $v_p(T) > 0$, and $v_p(T) < 0$
   exhaustively) yields a provably conservative survivor set.
2. **Uniform infinity-class elimination via $E_0(\mathbb{Q}(i))$:** An exact $\mathbb{Z}[i]$
   polynomial identity proves that whenever $d_\infty = \mathrm{sqfree}(2 U V \delta_1(Q_B)) = 1$,
   $\mu = (y_W + T)/(U + i V)$ gives a $\mathbb{Q}(i)$-point on $w^2 = \mu^4 - 1 \cong E_0: y^2 = x^3 - x$.
   Since $\mathrm{rk}\,E_0(\mathbb{Q}(i)) = 0$ and $|E_0(\mathbb{Q}(i))| = 8$ with
   $\mu \in \{0, \infty, \pm 1, \pm i\}$, no finite real $T$ can lie in this class.
3. **Identity-class elimination via $E_+$, $E_-$, and $E_{\mathrm{tr}}$:**
   - When $d_+ = \mathrm{sqfree}(2\delta_3(Q_A)) = 1$, exact polynomial identities map $P$ to both
     $C_\pm \cong E_\pm$; when $\mathrm{rk}\,E_\pm(\mathbb{Q}) = 0$ and $|E_\pm(\mathbb{Q})_{\mathrm{tors}}| = 8$,
     all 8 torsion points map to degenerate $s$-values.
   - When $\delta_1(Q_B) = 1$, an exact $\mathbb{Q}(i)$-isomorphism maps $P$ to $P_{\mathrm{tr}} \in E_{\mathrm{tr}}(\mathbb{Q}(i))$.
     When $\mathrm{rk}\,E_{\mathrm{tr}}(\mathbb{Q}) = 0$ and $|E_{\mathrm{tr}}(\mathbb{Q})_{\mathrm{tors}}| = 4$,
     exact SymPy resultants eliminate all four cases for the Galois trace
     $P_{\mathrm{tr}} + \overline{P_{\mathrm{tr}}} \in E_{\mathrm{tr}}(\mathbb{Q})[2]$, ending in
     Fermat's square-area theorem ($m n (m^2 - n^2) \neq \square$) for $(8 - 8k, 0)$.

## 2. Computational results (`data/census/covering_m101_150.csv`)

Ran [`src/covering_census.py`](../../src/covering_census.py) across all 423 fibers open after
`R-013`, `R-015`, and `R-016` (4 parallel workers, 30 s PARI `ellrank` per-curve timeout; 108 s
wall time, **0 timeouts**, **0 errors**):

| Metric | Count (of 423 open fibers) | Notes |
| --- | ---: | --- |
| 5-curve Selmer + good-prime sieve collapses to `{id, inf}` | **423 / 423** | `other_classes == 0` everywhere; max affine dim 9, max 15 good primes |
| Exact torsion verified (`E_+`: 8, `E_-`: 8, `E_tr`: 4) | **423 / 423** | Zero torsion exceptions on any curve |
| `E_+` rank 0 (full $\mathbb{Q}$-isogeny class) | **139** | 84 certified PARI-free (`src/descent_cert.py`) |
| `E_-` rank 0 (full $\mathbb{Q}$-isogeny class) | **117** | 64 certified PARI-free (`src/descent_cert.py`) |
| `E_+` or `E_-` rank 0 | **210** | Cross-cover `C_±` exclusions |
| `E_tr` rank 0 (full $\mathbb{Q}$-isogeny class) | **177** | 95 certified PARI-free; **85** fibers excluded uniquely by `E_tr` |
| **Total newly excluded fibers (`R-017`)** | **295 / 423 (69.7%)** | **187** certified PARI-free end-to-end; 100% PARI/PARI-free agreement |

### Combined `101 ≤ m ≤ 150` status (`src/fiber_status.py`)

- Before `R-017` (`R-013` + complete `R-015` + `R-016`): **2,119** excluded, **423** undecided.
- After `R-017`: **2,414** excluded (**94.96%**), **128** undecided.

## 3. Verification and governance

- **Unit & known-answer tests (`tests/test_covering_census.py`):** Verified all symbolic polynomial
  and resultant identities, boundary-signature soundness of `good_prime_image`, positive exclusions
  on `(2,1)`, `(3,2)`, `(5,2)`, `(7,4)`, non-exclusion on rank-1 `(7,2)`, and non-exclusion on
  `Sha[2]`-blocked `(88,83)` (Cipollini 2026, Sec. 3).
- **Cross-check:** Every single one of the 243 PARI-free rank-0 covering curves (187 fibers) is
  independently confirmed by PARI 2.19.1 `ellrank` with zero contradictions.
- **Novelty review:** Filed [`reports/literature/2026-12-18-novelty-review-r017.md`](../literature/2026-12-18-novelty-review-r017.md)
  (verdict: `extension`; logged in [`reports/literature/search-log.md`](../literature/search-log.md)).
- **Next:** Cycle 11 executes the systematic prior-art and mathematical kill-test sweep across all
  20 proposed directions (`N01`–`N20`). For the 128 remaining open fibers of `101 ≤ m ≤ 150`, the
  natural next tools are certified central $L$-values on $E_+/E_-/E_{\mathrm{tr}}$ and rank-one
  correlated $p$-adic height / Kummer sieves.
