# Quadratic Chabauty and Mordell–Weil sieving on covering and fiber curves

This note proves the clean-room $p$-adic height / quadratic Chabauty methods implemented in
[`src/covering_qc.py`](../../src/covering_qc.py), [`src/t2_qc.py`](../../src/t2_qc.py), and
[`src/cross_qc.py`](../../src/cross_qc.py) and tested in
[`tests/test_covering_qc.py`](../../tests/test_covering_qc.py) and
[`tests/test_cross_qc.py`](../../tests/test_cross_qc.py). All build on Bianchi's
bielliptic quadratic Chabauty framework [bianchi2020], Mazur–Stein–Tate $p$-adic heights
[mazursteintate2006], [harvey2008], and the Bruin–Stoll Mordell–Weil sieve [bruinstoll2010],
adapted to the Pythagorean fiber curve $C_{U,V,W}$ and its covering curves $E_+$, $E_-$
([`docs/math/covering-exclusions.md`](covering-exclusions.md)).

Let $(m, n)$ be a primitive Pythagorean fiber ($\gcd(m, n) = 1$, $m - n$ odd, $m > n \ge 1$) with
$U = m^2 - n^2$, $V = 2mn$, $W = m^2 + n^2$ ($U^2 + V^2 = W^2$, $U, W$ odd, $V$ even), and set
$R_+ = U + V$, $R_- = U - V$.

---

## 1. Covering bielliptic curves $X_\pm$, $X_{+,uv}$, $X_{-,uv}$

Suppose the PARI-free 5-curve 2-Selmer + good-prime sieve
([`src/covering_census.py`](../../src/covering_census.py)) certifies `other_classes == 0` on
$(m, n)$. By [`docs/math/covering-exclusions.md`](covering-exclusions.md), any positive perfect
cuboid on $(m, n)$ satisfies $d_+(P) = 1$, producing a rational parameter
$s = (U y_V - V y_U)/(WT) \notin \{0, \infty, \pm 1, \pm u_+, \pm u_-\}$ (with $u_\pm = R_\pm / W$,
$u_+^2 + u_-^2 = 2$, $u_\pm^2 - 1 = \pm 2UV/W^2$) and nonzero rationals $q_+, q_-, w$ satisfying

$$q_+^2 = (s^2 - 1)(s^2 - u_+^2), \qquad q_-^2 = (s^2 - 1)(s^2 - u_-^2), \qquad w^2 = (s^2 - u_+^2)(s^2 - u_-^2).$$

### Proposition 1.1 (Three bielliptic genus-2 covering maps)

Every non-degenerate $(s, q_+, q_-, w)$ maps to a non-Weierstrass rational point $(x, Y)$ ($Y \neq 0$)
on all three smooth bielliptic genus-2 curves:

1. **$X_\pm$ (quotients isogenous to $E_+$ and $E_-$):** with $x = R_+ q_- / q_+$ and
   $Y = \frac{W^3(x^2 - R_+^2)^2 s q_+}{2 U V R_+^2}$,
   $$X_\pm : \quad Y^2 = 2(x^2 - R_+^2)(x^2 + R_+^2)(x^2 - R_-^2).$$
2. **$X_{+,uv}$ (quotients isogenous to $E_+$ and isomorphic to $E_{UV}$):** with
   $x = W w / q_+$ and $Y = \frac{W(x^2 - W^2)^2 s q_+}{2 U V}$,
   $$X_{+,uv} : \quad Y^2 = -(x^2 - W^2)(x^2 - R_-^2)(x^2 - 2 W^2).$$
3. **$X_{-,uv}$ (quotients isogenous to $E_-$ and isomorphic to $E_{UV}$):** with
   $x = W w / q_-$ and $Y = \frac{W(x^2 - W^2)^2 s q_-}{2 U V}$,
   $$X_{-,uv} : \quad Y^2 = -(x^2 - W^2)(x^2 - R_+^2)(x^2 - 2 W^2).$$

*Proof.* For $X_\pm$, putting $r = q_+/q_- = R_+/x$ gives $s^2 = (R_+^2 - R_-^2 r^2)/(W^2(1 - r^2))$
and $q_-^2 = \frac{8 U^2 V^2}{W^4(1 - r^2)^2}(1 + r^2)$; multiplying the square identities
$(1 - r^2)(R_+^2 - R_-^2 r^2) = (W(1 - r^2)s)^2$ and $2(1 + r^2) = (W^2(1 - r^2) q_- / (2UV))^2$
and clearing $r = R_+/x$ yields the stated equation. For $X_{+,uv}$, putting $r_+ = q_+/w = W/x$
gives $s^2 = (W^2 - R_-^2 r_+^2)/(W^2(1 - r_+^2))$ and $q_+^2 = \bigl(\frac{2UV r_+}{W^2(1 - r_+^2)}\bigr)^2 (2 r_+^2 - 1)$;
multiplying and substituting $r_+ = W/x$ yields $X_{+,uv}$. Replacing $(R_+, q_+)$ with $(R_-, q_-)$
yields $X_{-,uv}$. All three rational identities are verified symbolically in
[`tests/test_covering_qc.py`](../../tests/test_covering_qc.py). Because $2$ and $-1$ are non-squares
in $\mathbb{Q}$, none of the three curves has $\mathbb{Q}$-rational points at $x = 0$, $x = \infty$,
or the third root ($x^2 = -R_+^2$ or $2 W^2$); their only degenerate rational points are the four
rational Weierstrass points ($Y = 0$). $\square$

At any good ordinary prime $p \equiv 3 \pmod 8$ with $p \nmid 2 U V W R_+ R_-$, both $-1$ and $2$
are quadratic non-residues modulo $p$, so $X(\mathbb{Q}_p)$ likewise has **no** $x = 0$ disks,
**no** $x = \infty$ disks, and **no** non-rational Weierstrass disks: every residue disk is either
affine ($x_0 \not\equiv 0$, $y_0 \not\equiv 0$) or one of the four rational Weierstrass disks.

---

## 2. 2-Torsion translated quadratic Chabauty on $X_\pm, X_{+,uv}, X_{-,uv}$

Write $X : Y^2 = c(x^2 - r_1)(x^2 - r_2)(x^2 - r_3)$ with elliptic quotients

$$E_1 : Y_1^2 = (X_1 - c r_1)(X_1 - c r_2)(X_1 - c r_3), \qquad \phi_1(x, Y) = (c x^2, c Y),$$
$$E_2 : Y_2^2 = (X_2 + c r_2 r_3)(X_2 + c r_1 r_3)(X_2 + c r_1 r_2), \qquad \phi_2(x, Y) = (-c r_1 r_2 r_3 / x^2,\, c r_1 r_2 r_3 Y / x^3).$$

Let $E_{im}$ ($i \in \{1, 2\}$) be the global minimal model of $E_i$ with Weierstrass isomorphism
$X_i = u_i^2 X_{im} + r_{\mathrm{ch}, i}$. Pick a distinguished rational-square root $r_k$ (Pair A:
$r_k = r_1$; Pair B: the second rational-square root, used only on the two Weierstrass disks
$x^2 = r_1$), and let $\{i, j, k\} = \{1, 2, 3\}$. Define the 2-torsion points
$T_1 = (c r_k, 0) \in E_1(\mathbb{Q})[2]$ and $T_2 = (-c r_i r_j, 0) \in E_2(\mathbb{Q})[2]$,
with minimal-model images $T_{1m}, T_{2m}$.

### Theorem 2.1 (2-Torsion pole cancellation and closed-form bad-prime target set)

For $P = (x, Y) \in X$ with $x \notin \{0, \infty\}$ and $x^2 \neq r_k$, set $P_i = \phi_i(P)$ and
$Q_{im} = P_{im} + T_{im} \in E_{im}$. Then:

1. **Exact $X$-coordinate ratio:**
   $$X(P_1 + T_1) - c r_k = \frac{c(r_k - r_i)(r_k - r_j)}{x^2 - r_k}, \qquad X(P_2 + T_2) + c r_i r_j = x^2\bigl(X(P_1 + T_1) - c r_k\bigr).$$
2. **Good primes:** For every prime $q \nmid 2 U V W R_+ R_-$,
   $\Delta_q(P) := \lambda_q^{E_{1m}}(Q_{1m}) - \lambda_q^{E_{2m}}(Q_{2m}) = 0$ identically on
   $X(\mathbb{Q}_q)$ (all poles at $x = 0$, $x = \infty$, and $x^2 = r_k$ cancel identically).
3. **Shared odd bad primes:** For every odd prime $q$ where both $E_{1m}$ and $E_{2m}$ have bad
   reduction ($q \mid U V W$ on $X_\pm$; $q \mid U V R_+$ on $X_{+,uv}$; $q \mid U V R_-$ on
   $X_{-,uv}$), both minimal models have $v_q(u_1) = v_q(u_2) = 0$, $v_q(r_k) = 0$, and identical
   multiplicative reduction type ($I_{2e}$ or $I_{4e}$) with matching colliding-root parameter, so
   $\Delta_q(P) = 0$ identically on $X(\mathbb{Q}_q)$ for both Pair A and Pair B.
4. **Remaining odd bad primes and $q = 2$:** At every remaining odd prime $q$ (where one of
   $E_{1m}, E_{2m}$ is good and the other has $I_{4e}$) and at $q = 2$, $2 v_q(u_1) - 2 v_q(u_2) + v_q(r_k)$
   is the exact asymptotic pole difference as $x^2 \to r_k$, and $\Delta_q(P)$ lies in the explicit
   finite set computed by `exact_local_W_q` in [`src/covering_qc.py`](../../src/covering_qc.py)
   solely from Bianchi's minimal-model tables [bianchi2020, Prop. 2.4 & Table 1] (no $q$-adic sampling).

*Proof.* Part 1 is direct from the 2-torsion translation formula $X(P + (e_k, 0)) - e_k = (e_k - e_i)(e_k - e_j)/(X(P) - e_k)$.
For Parts 2–3, at any odd prime $q$ with $v_q(u_1) = v_q(u_2) = v_q(r_k) = 0$, checking $v_q(x) > 0$,
$v_q(x) < 0$, and $v_q(x) = 0$ shows that whenever $Q_{1m}, Q_{2m}$ reduce to the identity component,
$\max(0, -v_q(X(Q_{1m}))) = \max(0, -v_q(X(Q_{2m})))$, while at a shared multiplicative prime $I_n$,
both $Q_{1m}$ and $Q_{2m}$ achieve the exact same node index $j = \min(v_q(X - e_{\mathrm{node}}), n/2)$
(whether $r_k$ is one of the two colliding roots or the third root, since in the latter case
$X_1' - e_2$ and $X_2' - e_2'$ share the exact factor $(x^2 - r_3)/(x^2 - r_1)$). For Part 4, on
the minimal models $X(Q_{im}) = x(T_{im}) + \text{frac}_i$ with $x(T_{im}) \in \mathbb{Z}_q$
(checked explicitly in code); when $v_q(x^2 - r_k)$ exceeds the finite threshold
$\max(A_1, A_2)$, both $Q_{1m}$ and $Q_{2m}$ lie in the formal group $E_{im}^1(\mathbb{Q}_q)$ and
their $-v_q(X)$ terms cancel up to the exact constant $2 v_q(u_1) - 2 v_q(u_2) + v_q(r_k)$, while
for all smaller $v_q(x^2 - r_k)$ every integral coordinate lies in $W_q^{\min}(E_{im}) \cup \{0\}$. $\square$

When $\mathrm{rk}\,E_1(\mathbb{Q}) = \mathrm{rk}\,E_2(\mathbb{Q}) = 1$ with generators $G_1, G_2$,
the global height identity $h_p(Q_{im}) = h_p(P_{im}) = c_i \mathrm{Log}(P_{im})^2$ (with
$c_i = h_p(G_i) / \mathrm{Log}(G_i)^2$) yields the locally analytic function

$$\rho(P) := \bigl[\lambda_p^{E_{1m}}(Q_{1m}) - c_1 \mathrm{Log}^{E_{1m}}(P_{1m})^2\bigr] - \bigl[\lambda_p^{E_{2m}}(Q_{2m}) - c_2 \mathrm{Log}^{E_{2m}}(P_{2m})^2\bigr] = -\sum_{q \neq p} \Delta_q(P) \in W.$$

On affine disks we use Pair A with uniformizer $x = x_0 + p T$. On the four rational Weierstrass
disks ($x = \pm a$ using Pair B; $x = \pm b$ using Pair A), we use uniformizer $Y = p T$ with
exact $x_{\mathrm{exact}}$ constant term and doubling multiple $m = 2$ (putting $2 Q_{im}$ directly
into the formal group with $\psi_2 = 2y + a_1 x + a_3$, where the $T = 0$ singularity cancels
between $\log z$ and $\log \psi_2$).

---

## 3. Unified $X = T^2$ quadratic Chabauty on $C_{U,V,W}$

Without needing any covering-class reduction (`other_classes == 0` is not required), any positive
perfect cuboid $(T, y_U, y_V, y_W) \in C_{U,V,W}(\mathbb{Q})$ maps to four split elliptic quotients
sharing the **identical $X$-coordinate $X = T^2$**:

- $E_{UV} : Y^2 = X(X + U^2)(X + V^2)$, $R_{UV} = (T^2, T y_U y_V) = 2 Q_{UV} + (0, 0)$,
- $E_{UW} : Y^2 = X(X + U^2)(X + W^2)$, $R_{UW} = (T^2, T y_U y_W) = 2 Q_{UW} + (0, 0)$,
- $E_{VW} : Y^2 = X(X + V^2)(X + W^2)$, $R_{VW} = (T^2, T y_V y_W) = 2 Q_{VW} + (0, 0)$,
- $E_{2a} : Y^2 = (X + U^2)(X + V^2)(X + W^2)$, $R_{2a} = (T^2, y_U y_V y_W) = 2 Q_A$.

### Theorem 3.1 (Common-$X$ pole and bad-prime cancellation on $C_{U,V,W}$)

Fix any distinct pair $(A, B) \subset \{\mathrm{uv}, \mathrm{uw}, \mathrm{vw}, \mathrm{e2a}\}$
with minimal models $E_{Am}, E_{Bm}$ and $\Delta_q(P) := \lambda_q^{E_{Am}}(R_{Am}) - \lambda_q^{E_{Bm}}(R_{Bm})$.

1. **Good primes and $q \mid (U^2 - V^2)$:** For every odd prime $q \nmid U V W$ with
   $v_q(u_A) = v_q(u_B) = 0$, $\Delta_q(P) = 0$ identically on $C_{U,V,W}(\mathbb{Q}_q)$.
   Specifically, when $v_q(T) < 0$ both $R_{Am}, R_{Bm}$ have $v_q(X) = 2 v_q(T) < 0$ on the
   identity component; when $v_q(T) \ge 0$ and $q \mid (U^2 - V^2)$, $E_{UW}$ and $E_{VW}$ have
   good reduction while $E_{UV}$ and $E_{2a}$ have Kodaira type $I_{2e}$ ($c_q = 2$) where
   $2 Q_A \in 2 E_A(\mathbb{Q}_q) \subset E_A^0(\mathbb{Q}_q)$ and $(0, 0) \in E_{UV}^0(\mathbb{Q}_q)$
   force $R_A \in E_A^0(\mathbb{Q}_q)$, giving $\lambda_q = 0$.
2. **Odd primes $q \mid U V W$ (with $v_q(u_A) = v_q(u_B) = 0$):** Each curve $E_C$ has either good
   reduction or $I_{4e}$ ($e = v_q(\cdot)$) whose node condition on $C_{U,V,W}(\mathbb{Q}_q)$ is
   one of $v_q(T) > 0$, $v_q(y_U) > 0$, or $v_q(y_V) > 0$. Whenever $A$ and $B$ share the same node
   condition (for example $q \mid U$ on `(uv, uw)`, $q \mid V$ on `(uv, vw)` and `(uw, e2a)`,
   $q \mid W$ on `(uw, vw)`, $q \mid U$ on `(vw, e2a)`), $\Delta_q(P) = 0$ identically. When their
   node conditions differ, they are mutually exclusive on a primitive triple ($\gcd(U, V, W) = 1$),
   the index $j = \min(2 v_q(\cdot), 2e)$ is always even, and $v_q(y_U) > 0$ or $v_q(y_V) > 0$ is
   impossible when $q \equiv 3 \pmod 4$.
3. **Prime $q = 2$ (and odd $q$ with $v_q(u_A)$ or $v_q(u_B) > 0$):** For $v_q(T) < 0$,
   $\Delta_q(P) = 2(v_q(u_A) - v_q(u_B)) \log q$; for $v_q(T) \ge 0$, each curve satisfies
   $\lambda_q^{E_{Cm}}(R_{Cm}) / \log q \in W_q^{\min}(E_{Cm}) \cup \{0, 2, \dots, 2 v_q(u_C)\}$.

At any good ordinary prime $p \equiv 3 \pmod 4$, $-U^2, -V^2, -W^2$ are non-squares modulo $p$, so
$C_{U,V,W}(\mathbb{Q}_p)$ has no branch disks: only affine disks $T = T_0 + p \tau$ (requiring all
three of $T_0^2 + U^2, T_0^2 + V^2, T_0^2 + W^2$ to be squares mod $p$), the $T = p \tau$ zero disk
(handled with $m = 2$ on `uv`, `uw`, `vw` where $R(0) = (0, 0)$), and the $u = 1/T = p \tau$
infinity disk (where both $R_{Am}, R_{Bm}$ lie in the formal group and the $\log \tau$ pole cancels
identically in $-2\log(z_A/\tau) + 2\log(z_B/\tau)$).

---

## 4. Saturation and the Bruin–Stoll Mordell–Weil sieve

Both [`src/covering_qc.py`](../../src/covering_qc.py) and [`src/t2_qc.py`](../../src/t2_qc.py) prove
$\mathrm{rk}\,E_{im}(\mathbb{Q}) = 1$ via PARI's `ellrank` [pari2191] (and its $\mathbb{Q}$-isogeny
class `ellisomat`) and compute a $B$-saturated generator $G_i$ using `ellsaturation(E_im, [G_i], B)`
(guaranteeing the subgroup index $I_i = [E_{im}(\mathbb{Q}) : \mathbb{Z} G_i \oplus E_{im}(\mathbb{Q})_{\mathrm{tors}}]$
has no prime factor $< B$). Every prime factor of $p$, $\#E_{im}(\mathbb{F}_p)$, and the sieve
moduli $M_1, M_2$ is asserted strictly $< B$.

Consequently, for any rational point $Q_i \in E_{im}(\mathbb{Q})$, $I_i Q_i = a_i G_i + T'_i$ with
$\gcd(I_i, M_i) = 1$, so $Q_i$ determines a single global pair $(k_i \bmod M_i,\, T_i)$
($k_i \equiv a_i I_i^{-1} \pmod{M_i}$, $T_i = I_i^{-1} T'_i \in E_{im}(\mathbb{Q})_{\mathrm{tors}}$)
such that:

1. At the QC prime $p$, $k_i \bmod p^2 = \mathrm{Log}(Q_i) / \mathrm{Log}(G_i) \bmod p^2$ (checked
   to have at least 2 digits of $p$-adic precision) and $k_i \tilde{G}_i + \tilde{T}_i = \tilde{Q}_i$
   in $E_{im}(\mathbb{F}_p)$, combined via CRT to modulus $M_i = \mathrm{lcm}(p^2, \mathrm{ord}_p(\tilde{G}_i))$.
2. At every good sieve prime $\ell \neq p$, let $d_i$ be the exponent of $E_{im}(\mathbb{F}_\ell)$
   and $g_i = \gcd(M_i, d_i)$. Multiplication by $s_i = d_i / g_i$ is a group homomorphism
   $E_{im}(\mathbb{F}_\ell) \to E_{im}(\mathbb{F}_\ell)$ whose kernel contains $M_i E_{im}(\mathbb{F}_\ell)$,
   so it factors unconditionally through $E_{im}(\mathbb{F}_\ell) / M_i E_{im}(\mathbb{F}_\ell)$
   regardless of any prime factor $\ge B$ dividing $I_i$. Every rational point of $X$ (resp.
   $C_{U,V,W}$) therefore maps into the image of $X(\mathbb{F}_\ell)$ (resp. $C_{U,V,W}(\mathbb{F}_\ell)$,
   including $T = 0$, $T = \infty$, and branch points) under $(s_1 \phi_1, s_2 \phi_2)$.

When lifting $(M_1, M_2)$ by small primes $< B$ and intersecting across good primes $\ell$ reduces
the surviving set to empty (`final_surv == 0`), no non-trivial rational point can exist on $X$
(resp. $C_{U,V,W}$), rigorously excluding the fiber $(m, n)$.

---

## 5. Pole-at-$T = 0$ cross-curve and dual $E_{2b}$ quadratic Chabauty

Implemented in [`src/cross_qc.py`](../../src/cross_qc.py) and tested in
[`tests/test_cross_qc.py`](../../tests/test_cross_qc.py), two further quadratic Chabauty methods
align poles at $T = 0$ on $C_{U,V,W}$ directly, bridging covering curves ($E_+, E_-$) with pair
curves ($E_{UV}, E_{UW}, E_{VW}$) and pairing pair curves unconditionally with $E_{2b}$.

### Theorem 5.1 (4-translate pole-at-$T = 0$ cancellation between $E_\pm$ and $E_{ij}$)

Assume `other_classes == 0` so $d_+(P) = 1$, and fix $\mathrm{pm} \in \{+, -\}$ ($R = U \pm V$,
$R' = U \mp V$) and $(d_i, d_j) \in \{(U, V), (U, W), (V, W)\}$. Define
$$P_\pm = \left(\frac{2 R^2 + 2 R W q_\pm}{s^2},\; \frac{s\bigl(X(P_\pm)^2 - 4 W^2 R^2\bigr)}{2 R}\right) \in E_\pm, \qquad P_{ij} = \left(\frac{d_i^2 d_j^2}{T^2},\; \frac{d_i^2 d_j^2 y_i y_j}{T^3}\right) \in E_{ij},$$
where $E_\pm : Y^2 = (X - 2WR)(X + 2WR)(X - (W^2 + R^2))$ and
$E_{ij} : Y^2 = X(X + d_i^2)(X + d_j^2)$, with global minimal models $E_{\pm, m}, E_{ij, m}$.
Consider the 4-translate local-height difference
$$\Delta_q(P) := \sum_{T_k \in E_{\pm, m}(\mathbb{Q})[2]} \lambda_q^{E_{\pm, m}}(P_{\pm, m} + T_k) - \lambda_q^{E_{ij, m}}(P_{ij, m}).$$

1. **Universal pole alignment at $T = 0$:** On $C_{U,V,W}$, $P_{ij}$ has a pole of order $2$ in $X$
   at every branch above $T = 0$ and no poles elsewhere. On $E_\pm$:
   - Along the branches $s_U = +s_V$ ($s = \frac{R'}{2UV} \cdot \frac{U^2 - V^2}{W} \cdot \dots = O(T)$),
     $q_\pm \to \pm R/W$ so either $P_\pm$ itself or $P_\pm + (W^2 + R^2, 0)$ satisfies
     $X \sim 16 U^2 V^2 W^2 / (R'^2 T^2)$ (pole of order $2$ in $X$), while the other three
     2-torsion translates converge to the three non-trivial 2-torsion points of $E_\pm$.
   - Along the branches $s_U = -s_V$ ($s \sim \pm 2UV/(WT)$, $q_\pm \sim \pm s^2$), the
     2-torsion translation formula on $E_\pm$ cancels the $(W \mp R)^2$ factor identically for
     both signs of $q_\pm$, giving $X(P_\pm + (\pm 2WR, 0)) \sim 4 W^2 s^2 \sim 16 U^2 V^2 / T^2$
     (pole of order $2$ in $X$), while the other three translates converge to $E_\pm[2] \setminus \{O\}$.
   At $T = \infty$ ($s = (U s_V - V s_U)/W \in \{\pm R/W, \pm R'/W\}$), $P_{ij} = (0, 0)$ and
   $P_\pm$ is finite (either $(2W^2, \pm 2W(W^2-R^2))$ or finite non-Weierstrass), and at any
   affine point $T \neq 0, \infty$ neither map has a pole.
2. **Good primes:** For every prime $q \nmid 2 U V W R_+ R_-$, $\Delta_q(P) = 0$ identically on
   $C_{U,V,W}(\mathbb{Q}_q)$ (since $\lambda_q(T_k) = 0$ for all $T_k \in E_{\pm, m}[2]$ at good
   primes, and the $-2 v_q(T)$ poles at $T = 0$ cancel identically).
3. **Bad primes ($q \mid 2 U V W R_+ R_-$):** For $v_q(T)$ large, $\Delta_q(P)/\log q$ takes one
   of the two exact asymptotic constants
   $$A_+ = C_{\mathrm{tors}, q} + 2\nu_1 - 2\nu_2 + 2 v_q(d_i d_j) - v_q(16 U^2 V^2 W^2) + 2 v_q(R'),$$
   $$A_- = C_{\mathrm{tors}, q} + 2\nu_1 - 2\nu_2 + 2 v_q(d_i d_j) - v_q(16 U^2 V^2),$$
   where $C_{\mathrm{tors}, q} = \sum_{T_k \neq O} \lambda_q(T_k)/\log q$ (computed exactly from
   $\lambda_q(T_k)/\log q = -v_q(\psi_3(T_k))/4$). At $q = 2$, local solubility of $T^2 + U^2$,
   $T^2 + V^2$, and $q_\pm^2 = (s^2-1)(s^2-(R/W)^2)$ in $\mathbb{Q}_2$ excludes $v_2(T) < 0$,
   $v_2(T) \in \{0, 1, v_2(V)-1, v_2(V), v_2(V)+1\}$, and $v_2(T) = 2$ when $v_2(V) \ge 4$; hence
   for $v_2(V) \le 4$ only $\{A_+, A_-\}$ occurs, and for $v_2(V) \ge 5$ only $3 \le v_2(T) \le v_2(V)-2$
   contributes finitely many additional orbit-sum differences. All odd bad primes are classified
   explicitly by `exact_cross_W_q` in [`src/cross_qc.py`](../../src/cross_qc.py).

Since $h_p(P_{\pm, m} + T_k) = h_p(P_{\pm, m}) = c_1 \mathrm{Log}(P_{\pm, m})^2$ for every
$T_k \in E_{\pm, m}[2]$, the 4-translate global height identity gives
$$\rho(P) := \left[\sum_{T_k \in E_{\pm, m}[2]} \lambda_p(P_{\pm, m} + T_k) - 4 c_1 \mathrm{Log}(P_{\pm, m})^2\right] - \left[\lambda_p(P_{ij, m}) - c_2 \mathrm{Log}(P_{ij, m})^2\right] = -\sum_{q \neq p} \Delta_q(P) \in W.$$
At good ordinary primes $p \equiv 3 \pmod 4$, $C_{U,V,W}(\mathbb{Q}_p)$ has no branch disks; when
$p \equiv 3 \pmod 8$, $2$ is a non-square modulo $p$ so the $T = \infty$ disk is empty as well.

### Theorem 5.2 (Unconditional pole-at-$T = 0$ cancellation between $E_{ij}$ and $E_{2b}$)

Without any covering-class hypothesis, every non-degenerate point $(T, y_U, y_V, y_W) \in C_{U,V,W}(\mathbb{Q})$
maps to $P_{ij} = (d_i^2 d_j^2 / T^2,\, d_i^2 d_j^2 y_i y_j / T^3) \in E_{ij}$ and
$$P_{2b} = \left(\frac{U^2 V^2 W^2}{T^2},\; \frac{U^2 V^2 W^2 y_U y_V y_W}{T^3}\right) \in E_{2b} : Y^2 = (X + V^2 W^2)(X + U^2 W^2)(X + U^2 V^2).$$
Both $P_{ij}$ and $P_{2b}$ have a pole of order $2$ in $X$ at $T = 0$ and are finite elsewhere, so
$\Delta_q(P) := \lambda_q^{E_{ij, m}}(P_{ij, m}) - \lambda_q^{E_{2b, m}}(P_{2b, m})$ vanishes
identically at every good prime $q \nmid 2 U V W R_+ R_-$ and lies in the explicit finite set
`exact_dual_t2_W_q` in [`src/cross_qc.py`](../../src/cross_qc.py) at every bad prime. On the
$T = \infty$ disk ($u = 1/T = p\tau$), $P_{ij}(0) = (0, 0)$ and $P_{2b}(0) = (0, \pm U^2 V^2 W^2)$
(a rational 4-torsion point since $U^2 + V^2 = W^2$).

For both `CrossQC` and `DualT2QC`, large product target sets $W = \sum_q W_q$ are queried without
approximation via a meet-in-the-middle modular index (`_TargetIndex` in [`src/cross_qc.py`](../../src/cross_qc.py)),
partitioning the prime factors into balanced halves $L, R$ modulo $p^{\mathrm{prec}+4}$ and
indexing $R$ modulo $p^k$ ($k = \min(v_{\mathrm{tail}}, 4)$) to return the exact subset of targets
matching the constant term $c_0$ of $\rho$. The resulting $p$-adic roots are combined modulo
$(M_1, M_2)$ and sieved against $C_{U,V,W}(\mathbb{F}_\ell)$ (including $T = 0$ and $T = \infty$)
for primes $\ell \le 4000$.

