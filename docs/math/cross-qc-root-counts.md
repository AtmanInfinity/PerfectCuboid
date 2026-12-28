# Pole-at-T=0 quadratic Chabauty: proved root counts for CrossQC and DualT2QC

This note extends [`covering-qc-root-counts.md`](covering-qc-root-counts.md) and
[`t2-qc-root-counts.md`](t2-qc-root-counts.md) to [`src/cross_qc.py`](../../src/cross_qc.py). Its two
programs, `CrossQC` ($E_\pm$ with $E_{ij}$ or $E_{2b}$, through the sum over the four 2-torsion translates)
and `DualT2QC` ($E_{ij}$ with $E_{2b}$), counted the $p$-adic roots of the truncated series $\rho - \tau$,
the gap of item 2 of [`reports/cycles/cycle-14.md`](../../reports/cycles/cycle-14.md).
[`src/cross_qc_series.py`](../../src/cross_qc_series.py) builds $\rho$ on every residue disk the programs
visit as a series with a proved envelope and counts roots with the proved steps of
[`src/covering_qc_series.py`](../../src/covering_qc_series.py), unchanged. The disks, torsion tables, sign
flips, reduction lists and CRT combination are those of `run_qc`; `src/cross_qc.py` is not changed. Only
what is new is recorded here. Every step refuses (raises) instead of guessing when its hypothesis fails.

## The points on each disk

The disks are those of `run_qc`: affine $T = T_0 + p\tau$, the zero disk $T = p\tau$ (for `CrossQC` in two
branches) and the infinity disk $u = 1/T = p\tau$ (for `CrossQC` only when 2 is a square mod $p$). The
square roots $y_a = \sqrt{T^2 + a^2}$, $r_a = \sqrt{1 + a^2u^2}$ and the radicands of $E_\pm$ are units on
their disks and are expanded as in `t2-qc-root-counts.md` (`sqrt_unit_series`); a radicand that is not a
unit makes the disk unsupported (an error, never a skip).

**Points with a pole at $\tau = 0$.** Such a point is written through $A = 1/X = p^2\tau^2\alpha$ and
$B = Y/X^2 = p\tau\beta$ on the original model, with $\alpha, \beta$ series obtained by exact algebra, never by
dividing a computed series by $\tau$:

- $P_{ij} = (d_i^2 d_j^2/T^2,\ d_i^2 d_j^2 y_i y_j/T^3)$ on the zero disk: $\alpha = 1/(d_i d_j)^2$,
  $\beta = y_i y_j/(d_i d_j)^2$; $P_{2b}$ alike with $(UVW)^2$.
- `CrossQC` branch 2a ($s = O(T)$): $U y_V - V y_U = T^2(U^2 - V^2)/(U y_V + V y_U)$ exactly, so
  $s = p\tau\,\sigma$ with $\sigma = (U^2 - V^2)/(W(U y_V + V y_U))$, a unit series since
  $U y_V + V y_U \equiv 2UV$. With $q = (R/W)\sqrt{(1 - s^2)(1 - (W/R)^2 s^2)}$ (the branch of `run_qc`),
  $A = s^2/(2R(R + Wq))$ and $B = s(1 - 4W^2R^2A^2)/(2R)$.
- Branch 2b ($w = 1/s = O(T)$): $w = p\tau\,\omega$, $\omega = -W/(U y_V + V y_U)$, and the point in the formal
  group is $Q = P_b + T_1$ with $T_1 = (e_1, 0)$, $e_1 = 2WR$. Writing $X_b - e_1 = w^2 D$ with
  $D = 2R^2 + 2RW(-1 - R^2/W^2 + (R^2/W^2)w^2)/(q_w + 1)$ (from $q_w - 1 = (q_w^2 - 1)/(q_w + 1)$; $D(0)$ is
  checked to be a unit) and $n_1 = (e_1 - e_2)(e_1 - e_3)$, the addition formula gives
  $A_Q = w^2D/(n_1 + e_1w^2D)$ and $B_Q = -n_1(X_b + e_1)\,wD/(2R(n_1 + e_1w^2D)^2)$.

With $[u, r, s, t]$ the change from the original to the short model at $p$ (composed and checked against
PARI's short model; $u$ a unit, $r, s, t$ $p$-integral), the formal parameter is
$t = -uA(1 - rA)/(B - sA(1 - rA) - tA^2) = p\tau\,\mathrm{tt}$ with $\mathrm{tt}$ a unit series (checked).
So $\lambda_p = -2(\log\tau + \log\mathrm{tt} + \log S(t))$ (the formal-group case $m = 1$), and for the two
curves of a pair, one pole on each side, the $\log\tau$ cancels exactly, leaving
$-2\log(\mathrm{tt}_1/\mathrm{tt}_2) - 2\log S_1(t_1) + 2\log S_2(t_2)$.

**Translates by 2-torsion.** On $E_\pm: Y^2 = (X - e_1)(X - e_2)(X - e_3)$ the exact formula
$P + (e_k, 0) = (e_k + n_k/(X - e_k),\ -n_k Y/(X - e_k)^2)$, $n_k = \prod_{j \ne k}(e_k - e_j)$, is used: for an
affine $P$ with $Y(P)$ a unit (so $X - e_k$ is a unit; checked), and for a point with a pole through
$A$ and $B$: $X' = e_k + n_k A/(1 - e_k A)$, $Y' = -n_k B/(1 - e_k A)^2$. The translates of a point with a
pole reduce to the 2-torsion points, where `lam_and_log_w` applies; affine translates use `lam_and_log`.

**The other points** ($P_{ij}$, $P_{2b}$ on affine disks; $P_{2b}$ and the affine $P_\pm$ at infinity;
$P_{ij}$ at infinity, reducing to $(0, 0)$) use `lam_and_log` or `lam_and_log_w` directly, as in
`t2-qc-root-counts.md`.

## $\rho$, the error terms and the counts

For `CrossQC`, $\rho = \sum_k \lambda_p(P_\pm + T_k) - 4c_1L_1^2 - (\lambda_p(P_2) - c_2L_2^2)$. A change
$\delta$ of the constant $c$ shifts each of the four local heights by $\delta L_1^2$, so the error term for
the two values of $c$ is `c_error` applied to $2L_1$ (and to $L_2$); for `DualT2QC` it is as for `t2_qc`.
Targets come from `run_qc`'s `_TargetIndex`; it is asked only for the targets congruent to $\rho(0)$ modulo
$p^k$, where $k \le 4$ is at most every proved lower bound for the coefficients of index $\ge 1$ (head
and tail envelope) and the precision of $\rho(0)$: every other target has Strassmann bound 0. Each
remaining target goes through `_eval_targets_collapsed`; the zero and infinity disks are even in $\tau$
and hold a known point at $\tau = 0$, and are handled with the Weierstrass-disk rule, as in
`t2-qc-root-counts.md`. A target without a proved count makes the run fail.

## Checks, and a branch the old code skipped

`tests/test_cross_qc_series.py`: the proved candidate sets equal the old code's on (109, 38) $uw/e_{2b}$ at
$p = 11$ and (104, 23) $e_+/uv$ at $p = 11$; the head of $\rho$ equals the old code's series on every disk of
(115, 94) $e_-/uw$ at $p = 43$, (38, 23) $uv/e_{2b}$ at $p = 71$ and (109, 30) $e_-/vw$ at $p = 23$. On eight
fibers in all (every disk kind) the proved and old candidate sets are equal, with one exception.

On (109, 30) $e_-/vw$ at $p = 23$ the proved code visits one more disk than the old one: the infinity-disk
branch in which $s(0)^2 = (R/W)^2$ ($s = (U y_V \mp V y_U)/(WT)$ at $T = \infty$). There the radicand has a double
zero in $u$, which the old code detects with `valuation(diff, 'T') >= 2` on a series whose constant term is an
inexact $p$-adic zero; the test fails and the branch is dropped although it has points. The proved code
decides the case exactly ($s_0 = (\pm U - V)/W$ is rational) and writes $s^2 - s_0^2 = u^2\varsigma(s + s_0)$ with
$\varsigma = (\pm UV^2/(r_V + 1) - VU^2/(r_U + 1))/W$, so it keeps the branch: 32,800 candidates instead of
24,544, a superset. This affects only `CrossQC` at $p \equiv 7 \pmod 8$; every counted `cross_qc` row uses
$p \equiv 3 \pmod 8$, where that disk is empty.
