# Quadratic Chabauty on the genus-2 quotient H of the fiber curve

This note records the method of [`src/h_qc.py`](../../src/h_qc.py) and
[`src/h_qc_localsets.py`](../../src/h_qc_localsets.py): bielliptic quadratic Chabauty on the curve $H$
whose Jacobian is $E_{2a} \times E_{2b}$, followed by a Mordell–Weil sieve on the fiber curve. It is the
pair of factors that the genus-3 quotients of [`genus3-quotients.md`](genus3-quotients.md) add to the
pairs already in use. No result rests on it until the main thread gates it.

## 1. Why this pair

Each genus-3 quotient $D_X$ has $\operatorname{Jac}(D_X) \sim E_{ij} \times E_{2a} \times E_{2b}$
(Theorem of [`genus3-quotients.md`](genus3-quotients.md) §2). Quadratic Chabauty on $D_X$ needs total
rank at most 4 there (§3). If a factor has rank 0, the fiber is settled by that factor alone; otherwise
all ranks are at least 1, and a total of at most 4 leaves at least two factors of rank 1. Every pair of
rank-1 factors of $D_X$ already has a two-curve method: $(E_{ij}, E_{2a})$ in
[`src/t2_qc.py`](../../src/t2_qc.py) (common $x = T^2$), $(E_{ij}, E_{2b})$ in the `dual_t2` mode of
[`src/cross_qc.py`](../../src/cross_qc.py), and $(E_{2a}, E_{2b})$ on $H$ here. Each needs generators of
two curves where the genus-3 method needs three, so the genus-3 method adds no fiber that the pairs
cannot reach with the same generators. The pair here needs only one search: $Q_1 = (0, UVW)$ is a point
of $E_{2a}$, of infinite order when $E_{2a}$ has rank 1 and saturated by `ellsaturation`.

## 2. The curve, the maps and ρ

On a fiber with sides $U, V, W$, a point $(T, y_U, y_V, y_W)$ of $C_{U,V,W}$ gives the point $(x, w) = (T, y_U y_V y_W)$
of
$$H : w^2 = (T^2 + U^2)(T^2 + V^2)(T^2 + W^2) = x^6 + a_4 x^4 + a_2 x^2 + a_0, \quad a_0 = (UVW)^2,$$
the genus-2 curve of [`genus3-quotients.md`](genus3-quotients.md) §2, with
$\varphi_1 = (x^2, w) : H \to E_1 = E_{2a}$ and $\varphi_2 = (a_0/x^2, a_0 w/x^3) : H \to E_2 = E_{2b}$
on the models $y^2 = x^3 + a_4 x^2 + a_2 x + a_0$ and $y^2 = x^3 + a_2 x^2 + a_4 a_0 x + a_0^2$. With
$Q_1 = (0, UVW)$, $Q_2 = (0, a_0)$ and both ranks 1, [bianchi2020, Thm 6.1 with Rem. 6.2] gives, for
$z \in H(\mathbb{Q})$ outside $\varphi_i^{-1}(\pm Q_i)$,
$$\rho_i(z) = 2\lambda_p^{E_j}(\varphi_j z) - \lambda_p^{E_i}(\varphi_i z + Q_i) - \lambda_p^{E_i}(\varphi_i z - Q_i) - 2c_j L_j^2 + 2c_i L_i^2 + 2h_p(Q_i) = \sum_{q \ne p} w_{q,i}(z) \log_p q,$$
with $w_{q,i}(z) = \lambda_q(\varphi_i z + Q_i) + \lambda_q(\varphi_i z - Q_i) - 2\lambda_q(\varphi_j z)$ (multiples of $\log q$).
[`src/bielliptic_qc.py`](../../src/bielliptic_qc.py) computes $\rho_i$ (tested on Bianchi's Example 6.3);
$\rho_1$ is used on affine disks and at $x = \infty$, $\rho_2$ at $x = 0$.

## 3. The targets

The local quasi-parallelogram law $\lambda_q(P + Q) + \lambda_q(P - Q) = 2\lambda_q(P) + 2\lambda_q(Q) + 2 v_q(x(P) - x(Q)) \log q$
(in the normalisation of [`src/local_heights.py`](../../src/local_heights.py), on a fixed model; checked on
rational points in [`tests/test_h_qc.py`](../../tests/test_h_qc.py)) gives, with $R = \varphi_1 z$, $R' = \varphi_2 z$,
$$w_{q,1} = 2\bigl[c_1(R) + c_1(Q_1) + 2 v_q(T) - c_2(R')\bigr], \qquad w_{q,2} = \kappa_q - w_{q,1}, \quad \kappa_q = 2c_1(Q_1) + 2c_2(Q_2) + 4 v_q(UVW),$$
$c = \lambda_q/\log q$. A cuboid point lies on $C_{U,V,W}$, so only $T$ with $T^2 + d^2$ a square in
$\mathbb{Q}_q$ for $d = U, V, W$ matter; the target sets are taken over $C_{U,V,W}(\mathbb{Q}_q)$.

- **Good primes.** For $q \nmid 2UVW(U^2 - V^2)$ both curves have good reduction, $c_1(Q_1) = 0$ and
  $w_{q,1} = 2[\max(0, -2t) + 2t - \max(0, 2t)] = 0$ with $t = v_q(T)$.
- **Odd bad primes.** The discriminants are $16(U^2 - V^2)^2 U^4 V^4$ and $16 W^4 (U^2 - V^2)^2 U^8 V^8$, and
  $U, V, W$ are pairwise coprime, so at an odd bad prime each cubic has at most one double root mod $q$:
  the reduction is multiplicative or good and the models are minimal (checked in the code). By Lemmas
  C1 and C2 of [`covering-qc-local-sets.md`](covering-qc-local-sets.md) (from
  [cremonaprickettsiksek2005, Prop. 5]), $c(P) = \max(0, -v(x))$ on $E_0$ and
  $c(P) = -\alpha(m - \alpha)/m$ with $\alpha = \min(v(\psi_2(P)), m/2)$ off it, and $P \notin E_0$ exactly
  when $P$ is integral and $x(P)$ is congruent to the double root. For $R$ and $R'$ these data are
  functions of $t = v(T)$ and $s_d = v(T^2 + d^2)$, since $\psi_2(R) = 2 y_U y_V y_W$,
  $\psi_2(R') = 2 a_0 y_U y_V y_W / T^3$, and the double roots are $-V^2$ ($q \mid U$), $-U^2$ ($q \mid V$ or
  $q \mid U^2 - V^2$) on $E_1$ and $0$ ($q \mid UVW$), $-V^2W^2$ ($q \mid U^2 - V^2$) on $E_2$.
  `W_odd` enumerates the possible data by refining classes $T \in q^t(u + q^k\mathbb{Z}_q)$ until each
  $s_d$ is fixed or so large that $\alpha$ no longer changes, for $t$ from $-1$ to $D + 1$
  ($D$ the largest valuation of $U, V, W, U^2 - V^2$). For $t < 0$ and $t > D$ the data, and so
  $w_{q,1}$, do not depend on $t$ (a short computation from the formulas above), so these two classes
  stand for all $t$. Classes whose square conditions are not decided at the saturation depth are kept,
  so the set is exact or larger.
- **q = 2.** $E_{2b}$ is multiplicative at 2 (checked), with the same formula on its minimal model,
  using $v(\psi_2^2(x))$, a polynomial in $x$. For $E_{2a}$ (additive) the code uses
  $c(P) = -\min(v\,\phi_n(x), v\,\psi_n^2(x))/n^2$ on the minimal model with $n = c_2(E_{2a})$ (PARI's
  `ellxn`; the formula of `local_heights.lambda_q`), plus the model shift $-v_2(\Delta/\Delta_{\min})/6$.
  `W_two_exact` refines 2-adic classes until every valuation it needs is constant on the class
  (Taylor expansion at the class centre with the exact tail bound), and keeps a class only if the
  three square conditions hold on it. It stops with an error if a class stays undecided at depth 48.
  It covers $|t| \le 2v_2(V) + 2m + 24$ ($m$ the index of the multiplicative reduction of $E_{2b}$); on
  (32, 15) the value is the same for the last 100 values of $t$ at each end. That it stays constant is the
  computation of the odd case: for large $|t|$ every valuation used is linear in $t$ and the terms cancel.
- **Check.** `delta_xonly` evaluates $w_{q,1}$ at one rational $T$ exactly, from the $x$-only formula on
  both curves. For (32, 15), every decided class at the odd bad primes (about 80,600) and every class with
  $|t| \le 12$ at $q = 2$ (76) gives the same value as the class computation (`tests/test_h_qc.py` repeats this at $q = 2, 3, 5, 7, 47$).

## 4. Proved root counts

On each residue disk $\rho_i$ is built as a `BSeries` with a proved bound on every coefficient, using
the pieces of [`covering-qc-root-counts.md`](covering-qc-root-counts.md) unchanged: `disk_coords`,
`lam_and_log` (local height at $p$ from the $\sigma/t$ envelope on the short model), `c_error` for the two
values of PARI's constant $c$, and Strassmann's bound with `verify_roots` and `refine_for_k`
($k_i \bmod p^2$). Three points differ from the covering curves.

- **Models.** $\lambda_p$ on the given model of $E_i$ equals $\lambda_p$ on its minimal model plus
  $2\log_p u_i$, with $u_i$ the scaling to the minimal model ($u = 2$ for $E_{2b}$).
- **Constants.** $-2\lambda_p(Q_i) + 2h_p(Q_i) = 2\sum_{q \ne p} \lambda_q(Q_i)$ is computed exactly from the local
  heights of the rational point $Q_i$ ($Q_2$ is torsion: $h_p(Q_2) = 0$).
- **The disks x = 0 and x = ∞.** One image point is near $O$ there ($\varphi_2 z$ at $x = 0$, $\varphi_1 z$ at
  $x = \infty$). With $t$ its formal parameter on the short model and $S = \sigma/t$, the law of §3 at $p$ and
  $\lambda_p = -2(\log t + \log S(t))$ give the regular form
  $2\lambda_p(R) - 2\log x(R) = -4\log S(t) - 2\log(t^2 x(R)) + 2\cdot\mathrm{off}$, and $t^2 x$ is a unit power
  series; $L = \log(t)$ is the formal logarithm of $t$. Both disks are fixed by an involution of $H$
  ($(x, w) \mapsto (-x, w)$ at $x = 0$, $(x, w) \mapsto (-x, -w)$ at $x = \infty$) that preserves $\rho$, so $\rho$ is
  even. The trivial points of $C_{U,V,W}$ ($T = 0$ and $T = \infty$) are double roots $T = 0$ of the
  disk parameter for the target equal to $\rho(0)$. They are removed as on Weierstrass disks
  (`_eval_targets_collapsed`: $g = T^2 h$ after checking that $h(0) \ne 0$), and every other root is counted.

`tests/test_h_qc.py` checks that the proved series equal those of
[`src/bielliptic_qc_fast.py`](../../src/bielliptic_qc_fast.py) on an affine disk and on the disks $x = 0$
and $x = \infty$, and reproduces the rational points $(\pm 1/2, \pm 9/8)$ of Bianchi's Example 6.3 as proved
roots for its published target $\log 2$ (positive control).

## 5. Sieve

A rational point has $\varphi_i z = a_i G_i + \tau_i$. The labels $(a_1 \bmod M_1, \tau_1, a_2 \bmod M_2, \tau_2)$
from the roots (with $M_i = \operatorname{lcm}(p^2, \operatorname{ord}_p G_i)$) go through the Bruin–Stoll
sieve of `cross_qc._BasePoleQC` [bruinstoll2010], with the images of $C_{U,V,W}(\mathbb{F}_\ell)$ in
$E_{2a}(\mathbb{F}_\ell) \times E_{2b}(\mathbb{F}_\ell)$, including the points at $T = \infty$. A fiber is
excluded when no label survives. Generators are saturated below `sat_B` = 200, and $p$ and the prime
factors of $\#E_i(\mathbb{F}_p)$ are below `sat_B` (checked).

## 6. Use so far (interim)

(32, 15), where $E_{UV}, E_{UW}, E_{VW}$ have rank 2 and $E_{2a}, E_{2b}$ rank 1: at $p = 19$, 43 and 59
separately, every target has a proved root count (3,436, 17,324 and 24,488 roots) and the sieve leaves
no label. The generator of $E_{2b}$ was found by Magma's `TwoDescent` on an isogenous curve and checked
and saturated in PARI. Without proved counts (before §4), $p = 11$ left four labels equal to those of
the trivial points. They came from roots in the disk $x = 0$ that agree with $T = 0$ modulo 11 and differ
modulo $11^2$, which shows why $k_i \bmod p^2$ is needed.

## Limits

The target sets at odd primes rest on the multiplicative-reduction formulas cited above, and at 2 on
`ellxn` and those formulas. The proved counts inherit everything
[`covering-qc-root-counts.md`](covering-qc-root-counts.md) rests on, including PARI's value of $c$. The
method needs rank exactly 1 for both $E_{2a}$ and $E_{2b}$ (the code checks the `ellrank` upper bounds).
