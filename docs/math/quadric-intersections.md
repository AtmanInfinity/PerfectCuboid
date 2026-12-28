# Quadric intersections: minimisation, reduction and points on 4-coverings

[`src/quadric_intersection.py`](../../src/quadric_intersection.py) works with genus one models of
degree 4, pairs $(Q_1, Q_2)$ of quadrics in four variables defining a curve $C \subset \mathbb{P}^3$.
A 4-covering of an elliptic curve has such a model. Magma's `FourDescent` returns them already
minimised and reduced, but PARI/GP has no routine for either step, and a model built from a descent
(for example Stage 3 of [`src/fisher_2power_tower.py`](../../src/fisher_2power_tower.py)) can have
coefficients too large to search. The module follows Cremona, Fisher and Stoll [cfs2010]. No
open-source implementation of their algorithms for $n = 4$ turned up in a search on 2026-12-28
(only Magma's), so this one is written from the paper.

A model is used only as a place to search. Every point it gives is checked exactly on both quadrics
and then on the elliptic curve, so the steps below affect how fast points are found, not whether a
returned point is correct.

## Invariants

Let $A, B$ be the matrices of second partial derivatives of $Q_1, Q_2$ and
$F(x, z) = \det(Ax + Bz) = a x^4 + b x^3 z + c x^2 z^2 + d x z^3 + e z^4$. With the classical
invariants $I = 12ae - 3bd + c^2$ and $J = 72ace - 27ad^2 - 27b^2e + 9bcd - 2c^3$ of $F$, the model has
$c_4 = I$, $c_6 = J/2$ and $\Delta = (c_4^3 - c_6^2)/1728$, and its Jacobian is
$y^2 = x^3 - 27 I x - 27 J$ [cfs2010, Def. 2.4 and Thm 2.8]. A transformation $[M, N]$ (a change of
basis $M$ of the pencil, then $x = Nx'$) multiplies $c_4$, $c_6$ and $\Delta$ by $\det(M)\det(N)$ to the
powers 4, 6 and 12. The level at $p$ is $(v_p(\Delta) - v_p(\Delta_{\min}))/12$, with $\Delta_{\min}$ the
minimal discriminant of the Jacobian.

## Minimisation

At a prime $p$ of positive level the module tries, in turn, the moves of [cfs2010, proof of
Lemma 4.10 and Prop. 4.12]:

- divide both quadrics by $p$, or one member of the pencil that vanishes mod $p$ (this lowers the
  level of $F$, [cfs2010, Lemma 4.7]);
- **Situation 1:** a plane in the reduction mod $p$, moved to $x_1 = 0$, then
  $[p^{-1} I_2, \operatorname{diag}(p, 1, 1, 1)]$;
- **Situation 2:** a point of the common kernel of $A$ and $B$ mod $p$ at which $Q_1, Q_2$ vanish mod
  $p^2$, moved to $(1 : 0 : 0 : 0)$, then $[I_2, \operatorname{diag}(p^{-1}, 1, 1, 1)]$;
- **Situation 3 (flip-flop):** a line in the reduction, moved to $x_1 = x_2 = 0$, then
  $[p^{-1} I_2, \operatorname{diag}(p, p, 1, 1)]$, which keeps the level, followed by one of the
  moves above.

For odd $p$ the planes, points and lines come from the reduction mod $p$: the common kernel, the
linear factors of $Q_1$ or $Q_2$ when one of them has rank at most 2, and the members of the pencil of
rank at most 2 (the roots of the gcd of the $3 \times 3$ minors of $A t + B$) with the factors of the
other quadric on each of their planes. For $p \le 3$ every plane, point and line of
$\mathbb{P}^3(\mathbb{F}_p)$ is tried instead; this replaces the doubling map $d'$ that [cfs2010,
Section 4.4] needs at $p = 2$. Each move is kept only if the new model is integral and its level is
lower, so a case this list misses leaves the model less than minimal (`minimise` reports the level
left at each prime) but never wrong. Every move is a change of coordinates by a matrix of
determinant $\pm 1$ followed by a diagonal one, so the accumulated change of coordinates maps points
back to the original model.

## Reduction

The pencil is reduced first, by the reduction covariant of $F$,
$\sum_i |f'(\theta_i)|^{-1} |x - \theta_i z|^2$ over the roots $\theta_i$ of $f(X) = F(X, 1)$ [cfs2010,
Section 6.2.1], and LLL (`qflllgram`). For $\mathbb{P}^3$, write
$\operatorname{adj}(\operatorname{adj}(A) x + \operatorname{adj}(B) z) = a^2 A x^3 + a M_1 x^2 z + e M_2 x z^2 + e^2 B z^3$
[cfs2010, (4.3)]. For each root, $e\theta_j^{-1} A + M_1 + \theta_j M_2 + a\theta_j^2 B$ has rank 1, equal
to $\alpha_j G_j^2$, and the reduction covariant of $C$ is
$\sum_j |\alpha_j| \, |f'(\theta_j)|^{-1/2} \, |G_j|^2$ [cfs2010, Lemma 6.8]. With $c$ the column of the
rank-1 matrix whose diagonal entry $r$ is largest, the term $|\alpha_j||G_j|^2$ is $\bar c c^T / |r|$.
The real part of the sum is a positive definite Gram matrix, and LLL on it gives the unimodular
change of coordinates. When $a$ or $e$ is zero, a change of pencil basis comes first.

## Points and the map to the elliptic curve

`search` looks for points with three coordinates of absolute value at most a bound, solving for
the fourth: the member $A_{44} Q_2 - B_{44} Q_1$ of the pencil has no $x_4^2$ term, so $x_4$ is a
rational function of $x_1, x_2, x_3$, and the point is then checked on $Q_1$ and $Q_2$. It runs four
times, once for each coordinate solved for. `search_ellipsoid` does the same over the integer
vectors of the other three coordinates inside an ellipsoid of the reduction covariant (its Schur
complement at the solved coordinate, enumerated by `qfminim` with flag 2), sized to visit about a
given number of vectors. A reduced model can still be unbalanced (on the Stage 3 models of
`fisher_2power_tower` the two pairs of coordinates of a point differ in size by a factor of several hundred), and
the covariant follows the shape of the real points where a box does not. Neither search is from
[cfs2010].

A point $x$ of $C$ maps to the 2-covering $Y^2 = F(X, Z)$ by $(X : Z : Y) = (T_1 : -T_2 : J)$, where
$T_1, T_2$ are the quadrics with matrices $M_1, M_2$ and $J = \tfrac14 \det(\nabla Q_1, \nabla Q_2,
\nabla T_1, \nabla T_2)$ [cfs2010, Lemma 4.6]; the module checks $J^2 = F(T_1, -T_2)$ at the point. A
point of the 2-covering maps to $y^2 = x^3 - 27 I x - 27 J$ by
$(x, y) = (3 g_4 / (4 Y^2), 27 g_6 / (8 Y^3))$, where $g_4$ and $g_6$ are the quartic and sextic
covariants of $F$, which satisfy $27 g_6^2 = g_4^3 - 48 I F^2 g_4 - 64 J F^3$ [cremona1997,
Section 3.2] (checked in the tests). The point is checked with `ellisoncurve`, moved to the target
curve by an isomorphism or a rational isogeny (`ellisomat`), and saturated (`ellsaturation`). The
map $C \to E$ multiplies canonical heights by 16, so the saturation step is what recovers a generator.

## Checks

[`tests/test_quadric_intersection.py`](../../tests/test_quadric_intersection.py):

- the Jacobian of the Weierstrass model $(x_1^2 - x_0 x_3, x_2^2 - x_1 x_3 - a x_0 x_1 - b x_0^2)$ of
  $y^2 = x^3 + ax + b$, and the weights of $c_4, c_6$;
- the syzygy of $g_4, g_6$;
- a disguised copy of that model for $y^2 = x^3 - 2$ (size 460, level 2 at 2 and 1 at 5 and 379)
  minimised to level 0 and reduced to coefficients of size 2; the points found map back to
  the disguised model, and `generators` returns $(3, 5)$ up to sign and torsion;
- (slow, about 20 s) Fisher's 4-covering $C_4$ for $y^2 = x^3 + 877x$ [fisher2015, Section 6]: from
  coefficients of size 70 to size 4, then the generator of height 95.98 with
  $x = 375494528127162193105504069942092792346201 / 6215987776871505425463220780697238044100$, found by
  `generators` with bound 75;
- the tower route on $y^2 = x^3 - 103^2 x$ (see the next section).

## What is not done

- At $p = 2$ the search over $\mathbb{P}^3(\mathbb{F}_2)$ replaces [cfs2010, Section 4.4] and is not
  shown to find every move; models that stay at positive level are reported, not hidden.
- Insoluble (critical) models [cfs2010, Section 5] are not recognised as such; `minimise` stops and
  reports the level left.
- `tower_coverings` yields the Stage 3 models $C_3$ of `fisher_2power_tower` for a curve with a
  rational 2-torsion point: for each 2-isogeny class and each $\xi_2$ the second descent leaves,
  every squarefree $\xi_3$ made of 2 and the primes of $\operatorname{Res}(p_1, p_2)
  \operatorname{Res}(q_1, q_2)$, kept when $C_3$ is nonsingular and has a smooth point modulo each
  odd one of these primes. Solubility at 2 and at the real place is not tested, so some of these
  models have no rational points (a model left at positive level at 2 is likely one of them). On
  $y^2 = x^3 - 103^2 x$ one of the 16 models gives the generator of height 37.02 (a test, 1.4 s).
