# X = T² quadratic Chabauty: proved root counts on the disks of C_{U,V,W}

This note extends [`covering-qc-root-counts.md`](covering-qc-root-counts.md) to the quadratic Chabauty of
[`src/t2_qc.py`](../../src/t2_qc.py). That program counts the $p$-adic roots of the truncated series
$\rho - \tau$ (PARI `polrootspadic` on the truncation; only the last three stored coefficients are
looked at, and no bound on the omitted tail is used): the gap of item 2 of
[`reports/cycles/cycle-14.md`](../../reports/cycles/cycle-14.md). [`src/t2_qc_series.py`](../../src/t2_qc_series.py)
replaces that count by the proved one of [`src/covering_qc_series.py`](../../src/covering_qc_series.py),
whose steps (series with proved envelopes, local heights through $\sigma/t$, the error from two values
of $c$, Strassmann with the proved tail, isolation, reading $k_i \bmod p^2$) are proved in
`covering-qc-root-counts.md` and are used here unchanged. Only the disks and the maps to the elliptic
curves are new; they are recorded below. `src/t2_qc.py` itself is not changed (the `R-019` record pins it).

## Setting

$C = C_{U,V,W}$: $y_U^2 = T^2 + U^2$, $y_V^2 = T^2 + V^2$, $y_W^2 = T^2 + W^2$ with $(U, V, W)$ a primitive
Pythagorean triple, and $p \equiv 3 \pmod 4$ a prime of good ordinary reduction for the two curves of the
pair, prime to $2UVW(U^2 - V^2)(W^2 - U^2)(W^2 - V^2)$ (`choose_t2_primes`), $p > 3$. The four quotients
of `t2_qc.py` share the coordinate $X = T^2$: $R_{uv} = (T^2, T y_U y_V)$, $R_{uw}$, $R_{vw}$ likewise, and
$R_{2a} = (T^2, y_U y_V y_W)$, on the models of `t2_curve`, moved to minimal models by PARI's change of
variables. For a pair $(A, B)$, $\rho = (\lambda_p(R_A) - c_A L_A^2) - (\lambda_p(R_B) - c_B L_B^2)$, and a
rational point of $C$ is a zero of $\rho - \tau$ for a target $\tau$ of `build_t2_targets` in
[`src/t2_targets.py`](../../src/t2_targets.py): the sets of `src/t2_qc.py` with one branch corrected (at an odd
$q \mid U^2 - V^2$ with an $I_n$ fibre, $n \ge 4$, the point need only lie on an even component; a sampled
point on (107, 84) at $q = 17$ lies outside the old set).

Since $-U^2, -V^2, -W^2$ are non-squares mod $p$, no $y_a$ vanishes mod $p$ at a point of $C(\mathbb{Q}_p)$,
and $C(\mathbb{Q}_p)$ is covered by the residue disks that `T2QC.run_qc` visits:

- **affine** $T = T_0 + p\tau$, $1 \le T_0 \le (p - 1)/2$, with $T_0^2 + a^2$ a nonzero square mod $p$
  for $a = U, V, W$ (the disks at $-T_0$ and the sign changes of the $y_a$ give $\pm R_A, \pm R_B$, which
  `run_qc` adds as the four sign flips);
- **zero** $T = p\tau$ ($T_0 = 0$; the point $\tau = 0$ is the trivial point $T = 0$);
- **infinity** $u = 1/T = p\tau$ (the point $\tau = 0$ is a point at infinity).

Every $\tau \in \mathbb{Z}_p$ gives a point of the disk, and every point of $C(\mathbb{Q}_p)$ lies in one disk.

## The series on each disk

**Affine disks.** $T = T_0 + p\tau$ has envelope $\operatorname{ord}(T_k) \ge k$. With $f_0 = T_0^2 + a^2$ a
unit, $T^2 + a^2 = f_0(1 + w)$, $\operatorname{ord}(w_k) \ge k$, and $y_a = r_a\sqrt{1 + w}$ with $r_a$ a
$p$-adic square root of $f_0$ (`sqrt_unit_series`, the composition with $\sqrt{1 + u}$ of
`covering-qc-root-counts.md`). $R_A$ and $R_B$ are polynomials in these series, moved to the minimal
models by `change_point`. Each reduces to a point of $E(\mathbb{F}_p)$ with $X \ne 0$ and $Y$ a unit, so not
$O$ and not 2-torsion, and `lam_and_log` (multiplication by $m = \#E(\mathbb{F}_p)$ through the division
polynomials) gives $\lambda_p$ and $L$ with proved envelopes.

**Zero disk.** $T = p\tau$ and $y_a = a\sqrt{1 + (p\tau/a)^2}$, with the exact square root $a$ of the
constant term. On $uv$, $uw$, $vw$ the point $R = (T^2, T y y')$ reduces to the 2-torsion point $(0, 0)$,
so `lam_and_log_w` applies (through $2R$; it checks that $t(2R)/\psi_2(R)$ has a unit constant term). On
$E_{2a}$, $R_{2a}$ reduces to $(0, UVW)$, neither $O$ nor 2-torsion, and `lam_and_log` applies.

**Infinity disk.** With $w = p\tau$, $X = 1/w^2$ and $Y = \prod r_a / w^3$ on the original model, where
$r_a = \sqrt{1 + a^2 w^2}$ (constant term exactly 1) and the product runs over the two or three $a$ of the
curve. Composing PARI's change to the minimal model with the change to the short model at $p$
(`short_model`; the composite is checked against PARI's short model), $[u, r, s, t]$ with $u$ a $p$-unit
and $r, s, t$ $p$-integral, the formal parameter on the short model is
$$t(R) = \frac{-u\,w\,(1 - r w^2)}{\prod r_a - s\,w(1 - r w^2) - t\,w^3},$$
a series with $t_0 = 0$ and $\operatorname{ord}(t_1) = 1$ (both checked), so $R$ lies in the formal group
and $\lambda_p(R) = -2(\log t(R) + \log S(t(R)))$ ($m = 1$ in the formula of `covering-qc-root-counts.md`).
For the pair, the factors $w = p\tau$ cancel exactly:
$$\lambda_p(R_A) - \lambda_p(R_B) = -2\log\frac{u_A(1 - r_A w^2)\,D_B}{u_B(1 - r_B w^2)\,D_A} - 2\log S_A(t_A) + 2\log S_B(t_B),$$
$D$ the denominators above; the argument of the first logarithm is a unit series (`log_unit`). The same
constant $\log_p$ convention ($\log_p p = 0$) as `T2QC._slog` is used, and it cancels here. $L = \log(t)$ by
the formal logarithm of the short model, which equals that of the minimal model because the change has
$u = 1$.

On every disk $\rho$ is then formed with the error terms for the two values of $c$ (`c_error`), as in
`covering-qc-root-counts.md`.

## Counting roots, and the points at $\tau = 0$

Each target goes through `_eval_targets_collapsed` of `covering_qc_series.py`: Strassmann's bound with
the proved tail, `verify_roots`, and `refine_for_k` for $(k_1, k_2) \bmod p^2$; any target left without a
proved count makes the run fail (`run_t2_qc_proved` raises), and precision is raised by tiers
($(N, \text{prec}) = (12, 24), (18, 30)$ on affine disks, $(24, 30), (40, 40)$ on the other two), each of
which gives proved counts or none.

On the zero and infinity disks $\rho$ is even in $\tau$: $T \mapsto -T$ (and $u \mapsto -u$) sends
$R_{uv}, R_{uw}, R_{vw}$ to their negatives and fixes $R_{2a}$, and $\lambda_p(-R) = \lambda_p(R)$,
$L(-R)^2 = L(R)^2$. The point $\tau = 0$ is a known rational point of $C$ (the trivial point, or a point at
infinity) which the old code dropped (`skip_zero`). For a target equal to $\rho(0)$ to the working
precision, $\rho - \tau = \tau^2 H$; the double root is removed only after the odd coefficients are
checked to vanish and $H(0)$ is shown nonzero, and every root of $H$ is counted, including any near
$\tau = 0$, which would be another point. This is the Weierstrass-disk rule of `covering-qc-root-counts.md`,
used with `is_weierstrass=True`. A target merely close to $\rho(0)$ leaves two roots in the class of 0
that `verify_roots` cannot separate, and the run refuses.

## Checks

`tests/test_t2_qc_series.py`: on (163, 68) $uv$/$uw$ at $p = 43$ (two affine disks, the zero and the
infinity disk) the proved candidates equal the old code's (19,904); the head of $\rho$ on every disk equals
the old series to the old series' precision; the envelope at 18 terms holds for the coefficients 18 to 59
of the same series computed to 60 terms, and the largest constant for which the slope still holds,
raised by one, is violated (the check has teeth); a series whose 18-term truncation has no root but which
has a root in $\mathbb{Z}_{43}$ is refused by the proved count and missed by the truncated one; and on
(144, 97) $vw$/$e_{2a}$ at $p = 11$ the proved set has the 2,624 candidates the earlier run recorded.

Comparison on 10 fibers covering every pair kind and $p \in \{11, 19, 31, 43, 59\}$: proved and old
candidate sets equal on each. The rerun of all excluding rows with `src/t2_qc_proved.py` (each row's own
settings, sieve at least to its range) records `same_as_old` per row.
