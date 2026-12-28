# Genus-3 quotients of the fiber curve and their Jacobians

This note proves the splitting of the three genus-3 quotients of the fiber curve that the
family-wide methods review [`2026-12-28-family-wide-exclusion-methods.md`](../../reports/literature/2026-12-28-family-wide-exclusion-methods.md)
found by comparing Frobenius traces on five fibers. The proof is the theorem of Kani and Rosen
[kanirosen1989, Thm B] applied twice, with explicit maps; the identities are checked exactly in
[`tests/test_genus3_quotients.py`](../../tests/test_genus3_quotients.py).

## 1. The quotients

Let $(m, n)$ be a primitive Pythagorean fiber with sides $U, V, W$ and fiber curve
$C_{U,V,W}: y_U^2 = T^2 + U^2,\ y_V^2 = T^2 + V^2,\ y_W^2 = T^2 + W^2$
([`covering-exclusions.md`](covering-exclusions.md) §1). The sign changes $\iota_U, \iota_V, \iota_W$ of
$y_U, y_V, y_W$ generate a group $(\mathbb{Z}/2)^3$ acting on $C_{U,V,W}$ over $\mathbb{Q}$. The product
$\iota_U \iota_V$ has no fixed points, and its quotient is

$$D_W:\quad y_W^2 = T^2 + W^2,\qquad z^2 = (T^2 + U^2)(T^2 + V^2),\qquad z = y_U y_V.$$

$D_U$ and $D_V$ are defined in the same way from $\iota_V\iota_W$ and $\iota_U\iota_W$. A rational point
on $C_{U,V,W}$ gives one on each $D_X$.

**Genus.** $D_W \to \mathbb{P}^1$, $(T, y_W, z) \mapsto T$, is Galois with group $\langle \iota_W, \iota_z\rangle
\cong (\mathbb{Z}/2)^2$. Since $U^2, V^2, W^2$ are distinct and non-zero, the branch points are the six
points $T = \pm iU, \pm iV, \pm iW$, and above each lie two points with ramification index 2. By
Riemann–Hurwitz, $2g - 2 = 4 \cdot (-2) + 6 \cdot 2 \cdot 1 = 4$, so $g(D_W) = 3$.

## 2. The splitting

**Theorem.** For every fiber, $\operatorname{Jac}(D_W)$ is isogenous over $\mathbb{Q}$ to
$E_{UV} \times E_{2a} \times E_{2b}$; likewise $\operatorname{Jac}(D_U) \sim E_{VW} \times E_{2a} \times E_{2b}$
and $\operatorname{Jac}(D_V) \sim E_{UW} \times E_{2a} \times E_{2b}$.

*Proof.* Let $G = \langle \iota_W, \iota_z \rangle$ act on $D_W$. Its three non-trivial elements give the
quotients

- $D_W / \langle \iota_W \rangle$: $z^2 = (T^2 + U^2)(T^2 + V^2)$, of genus 1, whose Jacobian is $E_{UV}$ by
  definition ([`src/fiber_curves.py`](../../src/fiber_curves.py), `pair_curve`, the Jacobian of exactly this quartic);
- $D_W / \langle \iota_z \rangle$: the conic $y_W^2 = T^2 + W^2$, of genus 0;
- $D_W / \langle \iota_W \iota_z \rangle = H$: $w^2 = (T^2 + U^2)(T^2 + V^2)(T^2 + W^2)$ with $w = y_W z$, of genus 2.

$D_W / G = \mathbb{P}^1$. Kani–Rosen for the Klein four group gives
$\operatorname{Jac}(D_W) \times \operatorname{Jac}(D_W/G)^2 \sim \prod_{\sigma \ne 1} \operatorname{Jac}(D_W/\langle\sigma\rangle)$,
so $\operatorname{Jac}(D_W) \sim E_{UV} \times \operatorname{Jac}(H)$, over $\mathbb{Q}$ because $G$ and the
quotient maps are defined over $\mathbb{Q}$.

On $H$ the involutions $\tau: T \mapsto -T$ and $\iota: w \mapsto -w$ commute. The maps

$$H \to E_{2a}: (X, Y) = (T^2, w),\qquad H \to E_{2b}: (X, Y) = \left(\frac{c}{T^2}, \frac{c\,w}{T^3}\right),\quad c = U^2V^2W^2,$$

with $E_{2a}: Y^2 = (X + U^2)(X + V^2)(X + W^2)$ and $E_{2b}: Y^2 = (X + V^2W^2)(X + U^2W^2)(X + U^2V^2)$,
are invariant under $\tau$ and $\tau\iota$ respectively and have degree 2, so they are the quotients
$H/\langle\tau\rangle$ and $H/\langle\tau\iota\rangle$; $H/\langle\iota\rangle = \mathbb{P}^1$. Kani–Rosen again gives
$\operatorname{Jac}(H) \sim E_{2a} \times E_{2b}$. The same argument with $(U, V, W)$ permuted proves the
other two cases; $H$ is the same curve for all three. $\square$

$E_{2a}$ is the curve $E_A$ of [`covering-exclusions.md`](covering-exclusions.md) §1, and $E_{2b}$ is
isomorphic over $\mathbb{Q}$ to $E_B$ there. The cuboid curve $H_{m,n}$ of Peschmann [peschmann2026b] has
the factors of $D_U$.

## 3. What this gives for quadratic Chabauty

If the three factors of $\operatorname{Jac}(D_X)$ are pairwise non-isogenous over $\mathbb{Q}$, the
Néron–Severi rank of $\operatorname{Jac}(D_X)$ over $\mathbb{Q}$ is 3, and quadratic Chabauty applies when
the Mordell–Weil rank $r$ satisfies $r < g + \rho - 1 = 5$, that is $r \le 4$ [duquerosero2023]. An
isogeny between two factors raises $\rho$ and weakens the condition further. Whether two factors are isogenous is a finite check per fiber (`ellisomat`).
