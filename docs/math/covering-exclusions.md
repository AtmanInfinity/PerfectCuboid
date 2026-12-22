# Covering-class exclusions on perfect cuboid fibers

This note proves the self-contained covering-class reduction implemented in
[`src/covering_census.py`](../../src/covering_census.py) and tested in
[`tests/test_covering_census.py`](../../tests/test_covering_census.py). The method combines the
diagonal genus-5 two-covering framework of Stoll [stoll2019] with the identity/infinity class
splitting and covering curves $E_+$, $E_-$, $E_{\mathrm{tr}}$ used by Cipollini
[cipollini2026, Sec. 2] on $m \le 100$. Every polynomial identity below is verified exactly
([`tests/test_covering_census.py`](../../tests/test_covering_census.py)), and the covering-class
restriction itself is computed without PARI using the positive-witness 2-Selmer solver of
[`src/descent_cert.py`](../../src/descent_cert.py) (Silverman [silverman2009, X.1.4]).

## 1. The fiber curve and five correlated half-points

Fix a primitive Pythagorean fiber $(m, n)$ with $U = m^2 - n^2$, $V = 2mn$, $W = m^2 + n^2$
($U^2 + V^2 = W^2$). As shown in [`docs/math/face-exclusion.md`](face-exclusion.md), any positive
perfect cuboid on this fiber produces a finite nonzero rational point $(T, y_U, y_V, y_W)$ with
$T, y_U, y_V, y_W > 0$ on the smooth projective genus-5 curve

$$C_{U,V,W} : \quad y_U^2 = T^2 + U^2, \qquad y_V^2 = T^2 + V^2, \qquad y_W^2 = T^2 + W^2.$$

Every such point maps to explicit rational points $P_j = 2 Q_j$ on the five split elliptic
quotients of $C_{U,V,W}$:

1. $E_{UV} : Y^2 = X(X + U^2)(X + V^2)$, half-point $Q_{UV} = ((T + y_U)(T + y_V),\ (T + y_U)(T + y_V)(y_U + y_V))$,
2. $E_{UW} : Y^2 = X(X + U^2)(X + W^2)$, half-point $Q_{UW} = ((T + y_U)(T + y_W),\ (T + y_U)(T + y_W)(y_U + y_W))$,
3. $E_{VW} : Y^2 = X(X + V^2)(X + W^2)$, half-point $Q_{VW} = ((T + y_V)(T + y_W),\ (T + y_V)(T + y_W)(y_V + y_W))$,
4. $E_A (= E_{2a}) : Y^2 = (X + U^2)(X + V^2)(X + W^2)$, half-point $Q_A = (T^2 + y_U y_V + y_U y_W + y_V y_W,\ (y_U + y_V)(y_U + y_W)(y_V + y_W))$,
5. $E_B : Y^2 = X(X + U^4)(X + V^4)$ (isomorphic over $\mathbb{Q}$ to $E_{2b}$), half-point $Q_B$ with
   $T^2 X(Q_B) = UV(W y_U + U y_W)(W y_V + V y_W)$.

**Two curves share the names $E_{UV}$, $E_{UW}$, $E_{VW}$.** The curves above are
$Y^2 = X(X + A^2)(X + B^2)$. The pair curves of [face-exclusion](face-exclusion.md) are the Jacobians of
$z^2 = (t^2 + A^2)(t^2 + B^2)$, which are $y^2 = x(x - (A - B)^2)(x - (A + B)^2)$: a different curve,
2-isogenous to the one above. The two have the same rank but can have different torsion, so the
torsion condition of the face argument applies only to the Jacobian. `tests/test_curve_models.py`
checks both models, and every other curve the code builds, against these formulas.

Let $\delta(Q_j) = (\delta_1(Q_j), \delta_2(Q_j), \delta_3(Q_j)) \in (\mathbb{Q}^\times / \mathbb{Q}^{\times 2})^3$
be the full 2-descent coordinates ($\delta_1 \delta_2 \delta_3 = [1]$). Setting $a_i = [T + y_i]$,
$b_{ij} = [y_i + y_j]$, and $c_{ij} = [d_i y_j + d_j y_i]$ (all strictly positive for positive
$T, y_U, y_V, y_W$), direct polynomial expansion gives:

$$\delta(Q_{UV}) = (a_1 a_2,\, a_1 b_{12},\, a_2 b_{12}), \qquad \delta(Q_{UW}) = (a_1 a_3,\, a_1 b_{13},\, a_3 b_{13}),$$
$$\delta(Q_{VW}) = (a_2 a_3,\, a_2 b_{23},\, a_3 b_{23}), \qquad \delta(Q_A) = (b_{12} b_{13},\, b_{12} b_{23},\, b_{13} b_{23}),$$
$$\delta(Q_B) = (UV c_{13} c_{23},\, UW c_{23} c_{12},\, VW c_{13} c_{12}).$$

On $E_{ij}$, the alternative point $P'_{ij} = (d_i^2 d_j^2 / T^2,\ d_i d_j y_i y_j / T^3)$ satisfies
$P'_{ij} = P_{ij} + (0, 0)$, so its positive half-point $Q'_{ij}$ satisfies $Q'_{ij} = Q_{ij} - T_4^{(ij)}$
where $T_4^{(ij)} = (d_i d_j,\, d_i d_j(d_i + d_j))$ has $2 T_4^{(ij)} = (0, 0)$. Since
$U + W = 2m^2$ and $V + W = (m + n)^2$ satisfy $(U + W)(V + W) \equiv 2 \pmod{\mathbb{Q}^{\times 2}}$,
the Kummer homomorphism gives five exact $\mathbb{F}_2$-affine cross-curve relations:

$$\delta_1(Q_{UV})\,\delta_1(Q_{UW})\,\delta_1(Q_{VW}) = [1],$$
$$\delta_2(Q_{UV})\,\delta_2(Q_{UW}) = \delta_1(Q_A), \qquad \delta_3(Q_{UV})\,\delta_2(Q_{VW}) = \delta_2(Q_A),$$
$$\delta_1(Q_B) = [2UV]\,\delta_2(Q_{UW})\,\delta_2(Q_{VW}), \qquad \delta_2(Q_B) = [UW(U+V)(V+W)]\,\delta_2(Q_{UV})\,\delta_3(Q_{VW}).$$

## 2. PARI-free 5-curve 2-Selmer + good-prime sieve

Each $\delta(Q_j)$ lies in the exact 2-Selmer group $\mathrm{Sel}^{(2)}(E_j)$, certified without
PARI by positive local witnesses in [`src/descent_cert.py`](../../src/descent_cert.py), and all ten
coordinates are positive at $\mathbb{R}$. Solving the stacked $\mathbb{F}_2$-affine system yields a
finite affine space of global 10-tuples.

For any good odd prime $p \nmid 2 U V W (U^2 - V^2)$, every $\mathbb{Q}_p$-point
$P = (T, y_U, y_V, y_W) \in C_{U,V,W}(\mathbb{Q}_p)$ falls into one of three exhaustive cases:

1. **$v_p(T) = 0$:** Because $(T + y_i)(y_i - T) = d_i^2$, $(y_i + y_j)(y_i - y_j) = d_i^2 - d_j^2$,
   and $(d_i y_j + d_j y_i)(d_i y_j - d_j y_i) = (d_i^2 - d_j^2) T^2$ are all units mod $p$, none of
   the nine linear forms vanishes mod $p$ (even at branch points $y_i \equiv 0 \pmod p$), so the
   10-tuple of Legendre symbols is computed directly over $\mathbb{F}_p$.
2. **$v_p(T) > 0$ ($T \equiv 0 \pmod p$):** Writing $y_i = s_i d_i (1 + T^2 / (2 d_i^2) + O(T^4))$
   with $s_i \in \{\pm 1\}$, any vanishing form $d_i y_j + d_j y_i$ ($s_i = -s_j$) has exact leading
   term $\frac{s_i (d_j^2 - d_i^2)}{2 d_i d_j} T^2$, whose $\mathbb{Q}_p$-square class is
   $[s_i \cdot 2 d_i d_j (d_j^2 - d_i^2)]$ independent of $T$.
3. **$v_p(T) < 0$ ($T = 1/\epsilon$, $v_p(\epsilon) > 0$):** Writing
   $y_i = \frac{s_i}{\epsilon}(1 + \frac{d_i^2}{2}\epsilon^2 + O(\epsilon^4))$, every one of the 10
   products is homogeneous of degree $0$ or $\pm 2$ in $\epsilon$, so $\epsilon$ cancels up to
   $\mathbb{Q}_p$-squares regardless of the parity of $v_p(\epsilon)$.

Thus `good_prime_image(U, V, W, p)` computes the exact local image
$\delta_p(C_{U,V,W}(\mathbb{Q}_p)) \subset \mathbb{F}_2^{10}$. Intersecting the global affine Selmer
space with these images at small good odd primes removes every non-realizable Selmer class without
ever discarding a valid $\mathbb{Q}$-point.

## 3. Uniform infinity-class elimination via $E_0(\mathbb{Q}(i))$

Define $d_\infty(P) := \mathrm{sqfree}\bigl(2 U V \cdot \delta_1(Q_B)\bigr) = \mathrm{sqfree}\bigl(2 (W y_U + U y_W)(W y_V + V y_W)\bigr)$.
Modulo the defining equations of $C_{U,V,W}$ and $W^2 = U^2 + V^2$, we have the exact polynomial
identity over $\mathbb{Z}[i]$:

$$S^2 = 2 (W y_U + U y_W)(W y_V + V y_W)\, W^4 \bigl((y_W + T)^4 - (U + iV)^4\bigr),$$

where $S = (1 - i)(y_W + T)(U + iV)(W y_U + U y_W - i V T)(W y_V + V y_W + i U T)$.

If $d_\infty(P) = 1$, then $(y_W + T)^4 - (U + iV)^4$ is a square in $\mathbb{Q}(i)$, so
$\mu = (y_W + T)/(U + iV) \in \mathbb{Q}(i)^\times$ gives a $\mathbb{Q}(i)$-rational point on the
fixed CM curve $w^2 = \mu^4 - 1$ (birational to $E_0 : y^2 = x^3 - x$). Since $\mathrm{rk}\,E_0(\mathbb{Q}) = 0$
(Fermat's right-triangle theorem) and $E_0$ is isomorphic to its $(-1)$-twist,
$\mathrm{rk}\,E_0(\mathbb{Q}(i)) = 2\,\mathrm{rk}\,E_0(\mathbb{Q}) = 0$, and
$|E_0(\mathbb{Q}(i))| = 8$ with $\mu \in \{0, \infty, \pm 1, \pm i\}$. Because $y_W + T \in \mathbb{Q}^\times$
is real and nonzero while $U, V > 0$, $\mu = (y_W + T)/(U + iV)$ is finite, nonzero, and neither
real nor purely imaginary—a contradiction. Hence no finite rational point can have $d_\infty(P) = 1$.

## 4. Identity-class elimination via $E_+$, $E_-$, and $E_{\mathrm{tr}}$

Set $u = U/W$, $v = V/W$, $D = u^2 - v^2$, and $s = (U y_V - V y_U)/(WT)$.

### 4.1 Cross-covers $C_\pm$ and $E_\pm$

Unconditionally on $C_{U,V,W}$, $(s^2 - 1)(s^2 - D^2) = \square$ and
$(s^2 - (u+v)^2)(s^2 - (u-v)^2) = \square$. Moreover, the exact polynomial identity

$$R^2 = 2 (y_U + y_W)(y_V + y_W)(y_U y_V - UV)(T^2 - UV + y_U y_V),$$

with $R = (y_U + y_V)(y_U y_V - UV) + y_W(y_U y_V + T^2 - UV)$, together with
$(s^2 - 1)(s^2 - (u + v)^2) = \frac{4 U^2 V^2}{T^4 W^4}(y_U y_V - UV)(T^2 - UV + y_U y_V)$, proves that
for $d_+(P) := \mathrm{sqfree}\bigl(2 \cdot \delta_3(Q_A)\bigr)$,

$$(s^2 - 1)(s^2 - (u + v)^2) \equiv (s^2 - 1)(s^2 - (u - v)^2) \equiv d_+(P) \pmod{\mathbb{Q}^{\times 2}}.$$

Thus whenever $d_+(P) = 1$, $P$ maps to rational points on both genus-1 covers
$C_\pm : q^2 = (s^2 - 1)(s^2 - ((U \pm V)/W)^2)$. With $R_\pm = U \pm V$, the birational map

$$s = \frac{2 R_\pm Y}{X^2 - (2 W R_\pm)^2}, \qquad q = \frac{R_\pm(X - 2 W^2)(X - 2 R_\pm^2)}{W(X^2 - (2 W R_\pm)^2)}$$

identifies $C_\pm$ over $\mathbb{Q}$ with
$E_\pm : Y^2 = (X - 2 W R_\pm)(X + 2 W R_\pm)(X - (W^2 + R_\pm^2))$. Its eight visible rational
torsion points—$O$, $(W^2 + R_\pm^2, 0)$, $(\pm 2 W R_\pm, 0)$, $(2 W^2, \pm 2 W(W^2 - R_\pm^2))$,
and $(2 R_\pm^2, \pm 2 R_\pm(R_\pm^2 - W^2))$—map exclusively to the degenerate values
$s \in \{0, \infty, \pm 1, \pm R_\pm / W\}$. Therefore, if $\mathrm{rk}\,E_\pm(\mathbb{Q}) = 0$
and $|E_\pm(\mathbb{Q})_{\mathrm{tors}}| = 8$, no nondegenerate point can have $d_+(P) = 1$.

### 4.2 The $\mathbb{Q}(i)$-trace curve $E_{\mathrm{tr}}$

Let $\lambda = (y_W + T)/W \in \mathbb{Q}^\times \setminus \{\pm 1\}$, $z = u + iv$, and
$k = W^2 / (UV) > 2$. Combining the exact factorizations
$(\lambda^2 + z^2)/\lambda = 2 z (u y_W - i v T)/W$ and
$(\lambda^2 - \bar{z}^2)/\lambda = 2 \bar{z} (u T + i v y_W)/W$ with the identity
$(\lambda^2 + z^2)(\lambda^2 - \bar{z}^2) = \lambda^4 + \frac{4i}{k}\lambda^2 - 1$ shows that whenever
$\delta_1(Q_B) = [1]$, the $\mathbb{Q}(i)$-quartic

$$W_{\mathrm{tr}}^2 = \frac{k}{2}(\lambda^4 - 1) + 2i \lambda^2$$

has a $\mathbb{Q}(i)$-rational solution. Putting $(1 - i) W_{\mathrm{tr}} = \alpha + i\beta$
($\alpha, \beta \in \mathbb{Q}$), we have $\alpha^2 - \beta^2 = 4\lambda^2$ and
$2\alpha\beta = -k(\lambda^4 - 1)$, and the Mordell transformation from the basepoint
$(\lambda, W_{\mathrm{tr}}) = (1, 1 + i)$ maps $(\lambda, W_{\mathrm{tr}})$ birationally over
$\mathbb{Q}(i)$ to a point $P_{\mathrm{tr}} = (x, y)$ on

$$E_{\mathrm{tr}} : \quad y^2 = (x + 8)\bigl(x - (8 - 8k)\bigr)\bigl(x - (8 + 8k)\bigr) \;\cong_{\mathbb{Q}}\; Y^2 = X\bigl(X + d (U - V)^2\bigr)\bigl(X - d (U + V)^2\bigr),$$

where $d = \mathrm{sqfree}(2UV) = \mathrm{sqfree}\bigl(m n (m^2 - n^2)\bigr)$ (the substitution
$x + 8 = \frac{8}{UV} \tilde{X}$ scales $y^2$ by $(8/(UV))^3 \equiv d \pmod{\mathbb{Q}^{\times 2}}$,
so clearing denominators over $\mathbb{Q}$ multiplies the cubic roots by $d$; the untwisted model
used in the withdrawn `R-017`–`R-019` is corrected in
[Cycle 14](../../reports/cycles/cycle-14.md)), with
$x = \bigl(16(\alpha + i\beta) + 8(\lambda + 1)^2 - 8 i k (\lambda^2 - 1)\bigr) / (\lambda - 1)^2$.

Both the Galois trace $P_{\mathrm{tr}} + \overline{P_{\mathrm{tr}}} \in E_{\mathrm{tr}}(\mathbb{Q})$
and the Galois anti-trace $\phi(P_{\mathrm{tr}} - \overline{P_{\mathrm{tr}}}) \in E_{\mathrm{tr}}^{(-1)}(\mathbb{Q})$
— where $\phi(X, Y) = (-X, iY)$ identifies $E_{\mathrm{tr}}(\mathbb{Q}(i))^{\sigma = -1}$ with the
$(-1)$-quadratic twist

$$E_{\mathrm{tr}}^{(-1)} : \quad Y^2 = X\bigl(X - d (U - V)^2\bigr)\bigl(X + d (U + V)^2\bigr)$$

and maps $E_{\mathrm{tr}}(\mathbb{Q})[2]$ bijectively onto $E_{\mathrm{tr}}^{(-1)}(\mathbb{Q})[2]$ —
exclude the identity class whenever their rank is 0 and rational torsion order is 4. Indeed, if
either $\mathrm{rk}\,E_{\mathrm{tr}}(\mathbb{Q}) = 0$ with $|E_{\mathrm{tr}}(\mathbb{Q})_{\mathrm{tors}}| = 4$,
or $\mathrm{rk}\,E_{\mathrm{tr}}^{(-1)}(\mathbb{Q}) = 0$ with $|E_{\mathrm{tr}}^{(-1)}(\mathbb{Q})_{\mathrm{tors}}| = 4$,
then $\overline{P_{\mathrm{tr}}} = \pm P_{\mathrm{tr}} + T$ for some
$T \in E_{\mathrm{tr}}(\mathbb{Q})[2] = \{O, (-8, 0), (8 - 8k, 0), (8 + 8k, 0)\}$. Because
$x(-P_{\mathrm{tr}} + T) = x(P_{\mathrm{tr}} + T)$ for every 2-torsion point $T$, both signs yield
the identical equation $\overline{x(P_{\mathrm{tr}})} = x(P_{\mathrm{tr}} + T)$:

1. **$O$:** $\mathrm{Im}(x) = 0 \implies \beta = \frac{k}{2}(\lambda^2 - 1)$, whence
   $(1 - k^2/4)(\lambda^2 - 1)^2 = 0$; since $k > 2$, $\lambda = \pm 1$ ($T = 0$), degenerate.
2. **$(-8, 0)$:** The 2-torsion translation formula gives $|x + 8|^2 = -64(k^2 - 4) < 0$, impossible.
3. **$(8 + 8k, 0)$:** Eliminating $\beta$ between $|x - (8 + 8k)|^2 = 128k(k + 2)$ and
   $4\beta^4 + 16\lambda^2\beta^2 = k^2(\lambda^4 - 1)^2$ yields the exact resultant factor
   $k\lambda^2 + 2\lambda^4 + 2 = 0$, impossible for real $\lambda$ and $k > 0$.
4. **$(8 - 8k, 0)$:** The exact resultant leaves only $2\lambda^4 - k\lambda^2 + 2 = 0$, which gives
   $(\lambda - 1/\lambda)^2 = \frac{k}{2} - 2 = \frac{W^2 - 4UV}{2UV}$, so $2UV(W^2 - 4UV) = \square$.
   Since $\gcd(W, 2UV) = 1$, we have $\gcd(2UV, W^2 - 4UV) = 1$, forcing
   $2UV = 4 m n (m^2 - n^2) = \square$. Because $m n (m^2 - n^2)$ is the area of the primitive
   Pythagorean triangle $(m^2 - n^2, 2mn, m^2 + n^2)$, this is excluded by Fermat's right-triangle
   theorem.

Therefore, whenever the 5-curve Selmer + good-prime sieve leaves `other_classes == 0` (every
surviving class satisfies either $d_\infty = 1$ or both $d_+ = 1$ and $\delta_1(Q_B) = 1$) and at
least one of $E_+$ (torsion 8), $E_-$ (torsion 8), $E_{\mathrm{tr}}$ (torsion 4), or
$E_{\mathrm{tr}}^{(-1)}$ (torsion 4) has rank 0 over $\mathbb{Q}$, the fiber $(m, n)$ admits no
positive perfect cuboid.
