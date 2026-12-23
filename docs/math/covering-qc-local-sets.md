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

**Claim C (dependence).** At an odd prime $q$ where $E_{im}$ has multiplicative reduction $I_m$,
$\lambda_q(Q_i)$ is a function of the valuations $v(X(Q_i) - e_j)$ only. By Part 1 these are affine
in the valuation vector $V(s) = (v(s), v(s - r_1), v(s - r_2), v(s - r_3))$, so $\Delta_q$ is a
function of $V(s)$.

*Proof.* Work on the minimal model $E = E_{im}$ at $q$, with $e_1, e_2, e_3$ the $x$-coordinates of
its 2-torsion points, so that $(2y + a_1 x + a_3)^2 = 4\prod_j (x - e_j)$. The $e_j$ are $q$-integral,
since a torsion point whose order is not a power of $q$ has integral coordinates on a minimal model
[silverman2009, Thm. VII.3.4]. By [cremonaprickettsiksek2005, Prop. 5], credited there to
[silverman1988, pp. 351–354], in the normalisation of Lemma A: $\lambda_q(Q) = \max(0, -v(x(Q)))$ for
$Q \in E_0(\mathbb{Q}_q)$, and $\lambda_q(Q) = -i(m - i)/m$ for $Q$ on the $i$-th component.

*Lemma C1 (which points leave $E_0$).* Multiplicative reduction at odd $q$ means the cubic
$\prod_j (x - e_j)$ has exactly a double root mod $q$: say $e_a \equiv e_b \not\equiv e_c$. A point
with $v(X) < 0$ reduces to $O$, so lies in $E_0$. An integral point reduces to the node exactly
when $X \equiv e_a$ and $2y + a_1 x + a_3 \equiv 0 \pmod q$; the second follows from the first,
since then two factors of $4\prod_j (X - e_j)$ are divisible by $q$. So $Q \notin E_0$ if and only
if $v(X - e_a) > 0$. ∎

*Lemma C2 (the component from $\psi_2$).* If $Q$ lies on the $i$-th component, $0 < i < m$, then
$v(2y + a_1 x + a_3) \ge \min(i, m - i)$, with equality when $i \ne m/2$. *Proof.* Pass to the
unramified quadratic extension $L$ if the reduction is non-split; this changes neither $v$ nor the
local height in the normalisation used. By Tate's parametrisation [silverman1994, Ch. V],
$E(L) \cong L^\times / q_T^{\mathbb{Z}}$ with $v(q_T) = m$, the $i$-th component is
$\{u : v(u) = i\}$ modulo $q_T^{\mathbb{Z}}$, and on the model $y^2 + xy = x^3 + a_4 x + a_6$ of the
Tate curve (minimal, and isomorphic to $E$ over $L$ by a change of coordinates with unit scaling,
which multiplies $2y + a_1 x + a_3$ by a unit),
$$2y + x = \sum_{n \in \mathbb{Z}} f(q_T^n u), \qquad f(w) = \frac{w(1 + w)}{(1 - w)^3},$$
the constant series in $x$ and $y$ cancelling. For $0 < v(u) = i < m$, $v(q_T^n u) = nm + i$;
$v(f(w)) = v(w)$ when $v(w) > 0$ and $v(f(w)) = -v(w)$ when $v(w) < 0$. The two smallest valuations
are $i$ (from $n = 0$) and $m - i$ (from $n = -1$), and all others are larger. ∎

Since $-i(m - i)/m$ is unchanged by $i \mapsto m - i$, C1 and C2 give: $\lambda_q(Q) =
\max(0, -v(X))$ if $v(X - e_a) \le 0$, and $\lambda_q(Q) = -M(m - M)/m$ with
$M = \min(\tfrac12 \sum_j v(X - e_j),\, m/2)$ otherwise (at odd $q$,
$v(2y + a_1 x + a_3) = \tfrac12 \sum_j v(X - e_j)$; when $i = m/2$ both sides give $M = m/2$).
Every quantity here is a valuation $v(X - e_j)$ (with $v(X) = v(X - e_j)$ when negative). ∎

*Check.* 14,309 integral $q$-adic points on eight $I_m$ curves ($m = 4, 8, 12$; split and
non-split), 2,385 of them off $E_0$: in every case the value from Lemma A equals the formula above
(`test_node_points_follow_the_multiplicative_formula` repeats this on one $I_8$ curve). No pattern
of $V(s)$ in the enumeration gave two values. At $q = 2$ with additive reduction ($I_m^*$),
[cremonaprickettsiksek2005, Prop. 5(e)] gives a value that is not a function of $V(s)$ alone, so
$q = 2$ relies on Claim E.

**Claim D (tails), odd $q$.** Along a tail $s = z + q^t u$ ($z$ a root, $0$, or $s \to \infty$)
that contains points of $X(\mathbb{Q}_q)$, $\Delta_q$ is constant from some $t_0$ on, and $t_0$ lies
inside the enumeration's range of $t$.

*Proof and check.* For $t > v_{\max}$ only $v(s - z) = t$ moves. By Part 1,
$$x(Q_1) - c r_k = \frac{c (r_k - r_i)(r_k - r_j)}{s - r_k}, \qquad
x(Q_1) - c r_i = \frac{c (r_k - r_i)(s - r_j)}{s - r_k}$$
(and the same with $i, j$ exchanged), with the analogous formulas on $E_2$; the minimal-model change
divides these by $u_i^2$. So each $w_j = v(X(Q_i) - e_j)$ is exactly affine in $t$ along the tail,
$w_j = \alpha_j + \beta_j t$ with $\beta_j \in \{-1, 0, 1\}$, and since points of $X(\mathbb{Q}_q)$ need
even valuations, a tail of such points moves $t$ in steps of 2. By Claim C, $\Delta_q$ is then an
explicit piecewise-affine function of $t$, whose pieces change only where some $w_j$ crosses $0$ or
$\tfrac12 \sum_j w_j$ crosses $m/2$. `tail_check` in
[`src/covering_qc_localsets.py`](../../src/covering_qc_localsets.py) reads off $\alpha_j, \beta_j$ from
three points of each tail (both parities of $t$), evaluates this function for 200 steps, and records
where it becomes constant. The code stops unless every starting $|w_j|$ is at most 100, so after 200
steps the last piece has been reached. On the 59 fibers: 4,466 tails with points of $X(\mathbb{Q}_q)$, every one constant from a
$t_0$ inside the enumeration's range. As $s \to r_k$ both $Q_1$ and $Q_2$ tend to $O$ with pole
orders that differ by a constant (the cancellation that the 2-torsion translation was chosen for);
along the other tails both tend to points other than $O$. ∎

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

**Still needed before use:** write E; points with
$Q_1 = O$ or $Q_2 = O$ (the rational Weierstrass and pole points) handled separately; an independent review. Points where $n_i Q_i = O$ with $Q_i \neq O$ are
skipped by Lemma A; $\lambda_q$ is continuous there, so their values are those of nearby $s$ with
the same $V(s)$ [W].
