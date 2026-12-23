# Covering-curve QC: bad-prime target sets by complete enumeration

This note restates the bad-prime part of Theorem 2.1 of
[`covering-bielliptic-qc.md`](covering-bielliptic-qc.md) (whose Parts 3–4 were withdrawn in `R-019`)
and records how [`src/covering_qc_localsets.py`](../../src/covering_qc_localsets.py) and
[`tests/test_covering_qc_localsets.py`](../../tests/test_covering_qc_localsets.py) check it. The
statement below is conditional, and no fiber is counted on it.

## Theorem 2.1′ (bad-prime target sets by complete enumeration), conditional

Steps marked **[W]** still need a written proof.

**Setting.** $X : Y^2 = c(x^2 - r_1)(x^2 - r_2)(x^2 - r_3)$ is one of $X_\pm, X_{+,uv}, X_{-,uv}$,
with quotients $E_1, E_2$, minimal models $E_{1m}, E_{2m}$, and $k \in \{k_A, k_B\}$ the chosen
2-torsion translate. For $P = (x, Y) \in X(\mathbb{Q}_q)$ put $s = x^2$, let
$Q_i = \phi_i(P) + T_{i,k}$ on $E_{im}$, and
$\Delta_q(P) = (\lambda_q(Q_1) - \lambda_q(Q_2))/\log q$.

**Lemma A (x-only local heights).** Let $n_i$ be the Tamagawa number $c_q(E_{im})$. For
$Q \in E_{im}(\mathbb{Q}_q)$ with $n_i Q \neq O$,
$$\lambda_q(Q)/\log q = \bigl(\max(0, -v(A(X)/B(X))) - v(B(X))\bigr)/n_i^2,$$
where $x([n]Q) = A(X)/B(X)$ from `ellxn` and $B = \psi_n^2$ (leading coefficient $n^2$, checked).
*Proof.* $n_i Q \in E_0(\mathbb{Q}_q)$, since $c_q = [E(\mathbb{Q}_q) : E_0(\mathbb{Q}_q)]$; then
[bianchi2020, Lemma 2.1]. Only $X(Q)$ enters, since $\lambda_q(-Q) = \lambda_q(Q)$. ∎

**Lemma B (Hensel realisability, odd $q$).** For rational $s$, a point of $X(\mathbb{Q}_q)$ with
$x^2 = s$ exists iff $s$ and $c\prod_i (s - r_i)$ are nonzero squares in $\mathbb{Q}_q$, i.e. both
have even valuation and quadratic-residue leading unit. For $s = z + q^t u$ ($u$ a unit) these
conditions depend only on $u \bmod q$ once no cancellation occurs ($v(s - r) = t$ exactly). ∎

**Claim C (dependence) [W].** At an odd prime of multiplicative reduction $I_m$, $\lambda_q(Q_i)$ is
a function of the valuations $v(X(Q_i) - e_j)$ only. By Part 1 these are affine in the valuation
vector $V(s) = (v(s), v(s - r_1), v(s - r_2), v(s - r_3))$, so $\Delta_q$ is a function of $V(s)$.
*Reduction to standard facts.* By [cremonaprickettsiksek2005, Prop. 5], credited there to
[silverman1988, pp. 351–354], in the normalisation of Lemma A: $\lambda_q(Q) = \max(0, -v(x(Q)))$
for $Q \in E_0(\mathbb{Q}_q)$, and $\lambda_q(Q) = -i(m - i)/m$ for $Q$ on the $i$-th component. Two
lemmas then give C, both still to be written out [W]: (1) $Q$ reduces to the node exactly when
$v(X - e_a) > 0$ and $v(X - e_b) > 0$ for the two 2-torsion $x$-coordinates that meet mod $q$;
(2) for $Q$ on the $i$-th component, $v(2y + a_1 x + a_3) = \min(i, m - i)$ (Tate parametrisation,
over an unramified quadratic extension in the non-split case), and at odd $q$ this valuation is
$\tfrac12 \sum_j v(X - e_j)$. As $-i(m - i)/m$ is unchanged by $i \mapsto m - i$, this gives
$\lambda_q(Q) = -M(m - M)/m$ with $M = \min(v(2y + a_1 x + a_3), m/2)$. *Check:* 14,309 integral
$q$-adic points on eight $I_m$ curves ($m = 4, 8, 12$; split and non-split), 2,385 of them off
$E_0$: in every case the value from Lemma A equals $-M(m - M)/m$. No pattern of $V(s)$ in the
enumeration gave two values. At $q = 2$ with additive reduction ($I_m^*$) Prop. 5(e) gives a value
that is not a function of $V(s)$ alone, so $q = 2$ relies on Claim E.

**Claim D (tails) [W].** Along $s = z + q^t u$, for $t > v_{\max}$ only one coordinate of $V(s)$
moves, and once $t \ge v_{\max} + \lceil N/2 \rceil + 1$ ($I_N$ the worse of the two reductions)
$\Delta_q$ is affine in $t$; equal values at two such $t$ make it constant. The same holds as
$s \to \infty$.

**Claim E (2-adic local constancy) [W].** At $q = 2$ (including additive reduction), $\Delta_2$ is
constant on classes $s \bmod 2^{t+K}$ for $K$ beyond an explicit bound.

**Theorem (conditional on C, D, E).** Enumerate $s = z + q^t u$ for $z \in \{0, r_1, r_2, r_3\}$,
$t \in [-7, v_{\max} + \max(7, \lceil N/2 \rceil + 3)]$, and one $u$ for every realised $V(s)$
(all $u \bmod q$ for odd $q$; all odd $u \bmod 2^{12}$ for $q = 2$). Then the set of values
$\Delta_q$ found contains $\{\Delta_q(P) : P \in X(\mathbb{Q}_q),\ Q_1, Q_2 \neq O\}$.

**Computation (2026-12-23).** [`src/covering_qc_localsets.py`](../../src/covering_qc_localsets.py) on the 59 withdrawn covering-QC exclusions whose
fibers are still open: odd primes, 1,366 (fiber, $q$, $k$) rows; $q = 2$, 118 rows at each of
$K = 6, 8, 10, 12$. Every value found lies in `exact_local_W_q`'s set; no pattern gave two values;
every tail was constant; the $q = 2$ sets did not change from $K = 6$ to $K = 12$. Two values found
earlier outside the sets ((101, 4) and (104, 5)) came only from patterns with no point of
$X(\mathbb{Q}_q)$ (Lemma B).

**Still needed before use:** write the two lemmas of C, and D and E; points with
$Q_1 = O$ or $Q_2 = O$ (the rational Weierstrass and pole points) handled as in gap (a)'s
item (3); an independent review. Points where $n_i Q_i = O$ with $Q_i \neq O$ are
skipped by Lemma A; $\lambda_q$ is continuous there, so their values are those of nearby $s$ with
the same $V(s)$ [W].
