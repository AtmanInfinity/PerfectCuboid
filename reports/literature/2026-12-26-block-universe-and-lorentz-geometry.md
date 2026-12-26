---
kind: literature-review
title: "Block-universe relativity, Minkowski geometry, and Lorentz symmetry on the cuboid surface"
date: 2026-12-26
baseline_commit: "c94f154"
agents:
  - "Google-Antigravity:orchestrator-gemini-neon (reasoning High, mathematical and computational review)"
status: PROVED-PEER
ledger_ids: []
search_log_updated: true
third_party_license_check: not-applicable
---

# Block-universe relativity, Minkowski geometry, and Lorentz symmetry on the cuboid surface

Baseline commit: `c94f154930d26411a5f380a383886deaab512839`. Date: 2026-12-26.
This report records a bounded mathematical and literature screening of whether block-universe
interpretations of special relativity, Minkowski quadratic-form geometry, Lorentz boosts,
alternative fibrations of the cuboid surface, or spacetime-inspired local–global constraints offer
a new obstruction, reduction, infinite-family theorem, or computational speedup for the perfect
cuboid problem.

## Executive assessment

**Verdict: screened — no new leverage.** Only the single space-diagonal equation
$a^2 + b^2 + c^2 = g^2$ has Minkowski null-cone geometry; enforcing the three face-diagonal
equations eliminates all nontrivial continuous and rational Lorentz transformations, and every
useful $\mathbb{Q}$-rational algebraic structure that survives is already classified in
[stolltesta2010] and implemented or superseded by this project's existing methods. No fiber status
changes and no new ledger entry is introduced.

Answers to the seven screening questions:

1. **Is the Lorentz connection mathematically substantive?** Only on the isolated space-diagonal
   equation $a^2 + b^2 + c^2 = g^2$, which defines a signature-$(3,1)$ null cone acted on by
   $\operatorname{PO}(3,1)(\mathbb{Q})$. The block-universe interpretation itself contributes no
   Diophantine mathematics.
2. **What survives after imposing all cuboid equations?** Over $\overline{\mathbb{Q}}$, the
   automorphism group of the cuboid surface $\overline{S} \subset \mathbb{P}^6$ is finite of
   order $1{,}536$ ([stolltesta2010, Theorem 1.1]). Over $\mathbb{Q}$, only $384$ automorphisms
   survive, whose image in $\operatorname{PO}(3,1)(\mathbb{Q})$ is the hyperoctahedral group
   $B_3$ of order $48$ (signed coordinate permutations); preserving positive coordinates leaves
   only $S_3$ of order $6$. Zero nontrivial boosts preserve all four equations.
3. **What is already known?** Stoll and Testa ([stolltesta2010, Theorem 1.1, Proposition 2.2,
   Theorem 3.6, Proposition 5.1]) already determine the full geometric automorphism group, the
   vanishing of the algebraic Brauer–Manin obstruction, and all $28$ genus-$5$ fibrations of
   $\overline{S}$. Van Luijk ([vanluijk2000]) already establishes everywhere local solubility and
   studies the surface's curves and quotients.
4. **What does the current project already implement?** Master-tuple fibers ($Q_3$), pair elliptic
   curves and isogeny-class rank tests, certified central $L$-values, diagonal genus-$5$
   $2$-coverings ($E_+$, $E_-$, $E_{\mathrm{tr}}$), bielliptic quadratic Chabauty, Mordell–Weil
   sieving, and exhaustive modular scans (`src/fiber_curves.py`, `src/modular_scan.py`,
   `docs/methods.md`).
5. **Did any experiment produce a genuinely new exclusion or reduction?** No. Boosting a
   degenerate triple $(U, V, 0, W)$ by a rational parameter $r$ produces face-diagonal quartics
   that are **2-isogenous over $\mathbb{Q}$** to the project's existing pair curves $E_{UW}$ and
   $E_{VW}$ ($= E_3$). The alternative $\mathbb{Q}$-rational fibrations ($R_3$ and Type III split
   rank-$4$) are either isogenous to existing pair curves or have generic Mordell–Weil rank
   $\ge 1$ on all three elliptic quotients.
6. **Is there a credible route to an infinite-family theorem?** No. None of the Lorentz,
   null-cone, or alternative-fibration constructions yields a uniform congruence, torsion,
   local-solubility, or rank-zero condition ruling out infinitely many admissible fibers.
7. **What should the project do next?** Record this investigation as `screened` in
   [`docs/methods.md`](../../docs/methods.md) and close the line of inquiry. Keep compute and
   proof effort on the active open-work items in [`docs/program.md`](../../docs/program.md).

## Mathematical foundations and concept separation

Six distinct concepts are frequently conflated under "block-universe mathematics" and must be
separated strictly:

| Concept | Primary source | Mathematical object | Relevance to perfect cuboids |
| --- | --- | --- | --- |
| Block-universe philosophy | [delsantogisin2021] | Eternalism, Rietdijk–Putnam argument, finite-information indeterminacy in special relativity | **None** (philosophical interpretation; zero Diophantine content) |
| Minkowski quadratic form | [minkowski1909] (second-hand bibliographic record) | Indefinite form $Q(a,b,c,g) = a^2 + b^2 + c^2 - g^2$ of signature $(3,1)$ | Matches the single space-diagonal equation $a^2+b^2+c^2=g^2$ only |
| Lorentz / spinor groups | [kocik2007, Proposition 4.1] | $O(2,1;\mathbb{Z})$, $O(3,1;\mathbb{Z})$, $\operatorname{PSL}_2(\mathbb{Z}[i])$, Clifford spinors | Parametrizes Pythagorean triples and quadruples; does not preserve face-square conditions |
| Relativistic foliations | Standard SR | $1$-parameter slices by constant boost or null coordinates | Algebraic coordinate projections; equivalent to pencil/fibration choices on $\overline{S}$ |
| Local–global constraints | [vanluijk2000], [stolltesta2010, Theorem 3.6] | $\mathbb{Q}_p$-solubility, Brauer–Manin pairing, Selmer / Mordell–Weil sieves | Already analyzed; pure local and algebraic BM obstructions vanish |
| Cuboid surface arithmetic | [stolltesta2010], [vanluijk2000] | Complete intersection $\overline{S} \subset \mathbb{P}^6$ of four diagonal quadrics | The actual object of study |

Source inspection note: `[stolltesta2010]` (PDF of arXiv:1009.0388v3, pages 1–16, revised
24 September 2026), `[delsantogisin2021]` (full text via PubMed Central `PMC8535112`), and
`[kocik2007]` (arXiv:1201.4418v1 HTML, abstract and Proposition 4.1) were read directly during
this screening. `[minkowski1909]` is cited solely from its bibliographic record for the historical
origin of the signature-$(3,1)$ quadratic form.

## Exact algebraic connection and collapse of Lorentz symmetry

In projective coordinates $(a_1, a_2, a_3, b_1, b_2, b_3, c) = (a, b, c, f, e, d, g)$ on
$\mathbb{P}^6$, the perfect cuboid equations define the complete intersection $\overline{S}$:

$$
a^2 + b^2 = d^2, \qquad a^2 + c^2 = e^2, \qquad b^2 + c^2 = f^2, \qquad a^2 + b^2 + c^2 = g^2.
$$

By [stolltesta2010, Lemma 2.1], $\overline{S}$ is a geometrically integral complete intersection
of multidegree $(2,2,2,2)$ with $48$ isolated $A_1$ singularities; its minimal desingularization
$S$ is a minimal surface of general type with $p_g = 7$, $q = 0$, $(K_S)^2 = 16$, and
$h^{1,1} = 64$.

By [stolltesta2010, Theorem 1.1 and Proposition 2.2], the geometric automorphism group is finite
and extends linearly to $\operatorname{PGL}_7(\overline{\mathbb{Q}})$:

$$
\operatorname{Aut}_{\overline{\mathbb{Q}}}(S) = \operatorname{Aut}_{\overline{\mathbb{Q}}}(\overline{S}) = G, \qquad |G| = 2^{7-1} \cdot |S_4| = 64 \cdot 24 = 1{,}536,
$$

sitting in the exact sequence $1 \to \mu_2^7 / \mu_2 \to G \to S_4 \to 1$. It is generated by
coordinate sign changes, $S_3$ edge permutations, and the order-$2$ map

$$
\sigma : (a, b, c, f, e, d, g) \longmapsto (a, b, -i g, -i e, i f, d, i c),
$$

which is defined over $\mathbb{Q}(i)$ and **not** over $\mathbb{Q}$. Distinguishing field of
definition and positivity gives:

| Group | Order | Description |
| --- | ---: | --- |
| $\operatorname{Aut}_{\overline{\mathbb{Q}}}(\overline{S}) = G$ | $1{,}536$ | All projective automorphisms of $\overline{S}$ over $\overline{\mathbb{Q}}$ (already defined over $\mathbb{Q}(i)$) |
| $\operatorname{Aut}_{\mathbb{Q}}(\overline{S})$ | $384$ | Sign changes ($64$) times $S_3$ edge permutations ($6$); $\sigma$ is excluded |
| Image of $\operatorname{Aut}_{\mathbb{Q}}(\overline{S})$ in $\operatorname{PO}(3,1)(\mathbb{Q})$ | $48$ | Signed permutations of $(a,b,c)$ fixing $g$ up to sign (hyperoctahedral group $B_3$) |
| Stabilizer of the positive real locus $\mathbb{R}_{>0}^7 / \mathbb{R}_{>0}$ | $6$ | Edge permutations $S_3$ only |

The continuous group $\operatorname{PO}(3,1)(\mathbb{R})$ and the arithmetic group
$\operatorname{SO}^+(3,1)(\mathbb{Z})$ preserve only the single null cone
$a^2 + b^2 + c^2 - g^2 = 0$, not the defining ideal $I(\overline{S})$.

**Symbolic proof for a general one-parameter boost.** Set
$\gamma = (1+r^2)/(1-r^2)$ and $\eta = 2r/(1-r^2)$, and let the boost act by
$a' = a$, $b' = b$, $c' = \eta g + \gamma c$, $g' = \gamma g + \eta c$. Then:

1. $a'^2 + b'^2 + c'^2 - g'^2 = a^2 + b^2 + c^2 - g^2$ identically in $\mathbb{Q}(r)[a,b,c,g]$
   (null-cone invariance).
2. Clearing denominators in the face quadric $a'^2 + c'^2$ gives
   $(1-r^2)^2(a'^2 + c'^2)$, whose coefficient of the cross-term $c g$ is identically
   $$4 r (r^2 + 1).$$

Because every generator of the cuboid ideal $I(\overline{S})$ is purely diagonal (containing no
$cg$ term), $a'^2 + c'^2$ cannot lie in the ideal span of the cuboid quadrics unless
$r(r^2+1) = 0$. Over $\mathbb{Q}$, the unique solution is $r = 0$ (the identity). Over
$\mathbb{C}$, the roots $r = \pm i$ recover the degenerate swap $c \leftrightarrow \pm i g$
belonging to the $\mathbb{Q}(i)$-automorphism $\sigma$. This symbolic calculation is verified in
[`tests/test_lorentz_cuboid_analysis.py`](../../tests/test_lorentz_cuboid_analysis.py).

## Reproducible Lorentz boost experiment and exact 2-isogeny collapse

### Control example and bounded search

Starting from the degenerate quadruple $(a, b, c, g) = (3, 4, 0, 5)$ and applying the rational
boost $r = 1/3$ gives $\gamma = 5/4$, $\eta = 3/4$, and after clearing denominators by $4$:

$$
(a', b', c', g') = (12, 16, 15, 25).
$$

This satisfies $12^2 + 16^2 = 400 = 20^2$ and $12^2 + 16^2 + 15^2 = 625 = 25^2$, while
$12^2 + 15^2 = 369$ and $16^2 + 15^2 = 481$ are both non-squares.

An exhaustive search over all $12{,}231$ reduced fractions $r = p/q$ with $0 < p < q \le 200$ and
$\gcd(p, q) = 1$ applied to $(3, 4, 0, 5)$ yields $0$ values with $a'^2+c'^2$ a square, $0$ with
$b'^2+c'^2$ a square, and $0$ with both a square (the subset $0 < p < q \le 50$ is regression-tested
in [`tests/test_lorentz_cuboid_analysis.py`](../../tests/test_lorentz_cuboid_analysis.py)).

### Exact collapse of the general boost to existing pair curves

Applying the general rational boost $r \in \mathbb{Q}$ to a primitive Pythagorean base triple
$(U, V, 0, W)$ with $U^2 + V^2 = W^2$ gives

$$
a' = U(1 - r^2), \qquad b' = V(1 - r^2), \qquad c' = 2 W r, \qquad g' = W(1 + r^2).
$$

Setting $t = c'/(1-r^2) = 2Wr/(1-r^2)$ automatically satisfies the third fiber equation
$t^2 + W^2 = (W(1+r^2)/(1-r^2))^2 = (g'/(1-r^2))^2$. Requiring the two remaining faces to be
squares yields the genus-$1$ quartics

$$
E^2 = U^2 (1 - r^2)^2 + 4 W^2 r^2, \qquad F^2 = V^2 (1 - r^2)^2 + 4 W^2 r^2.
$$

The explicit degree-$2$ rational map

$$
(r, E) \longmapsto (t, z) = \left(\frac{2 W r}{1 - r^2}, \frac{W(1 + r^2) E}{(1 - r^2)^2}\right)
$$

sends the first quartic onto the project's existing pair curve
$Q_{UW}: z^2 = (t^2 + U^2)(t^2 + W^2)$ (and symmetrically the second quartic onto
$Q_{VW}: z^2 = (t^2 + V^2)(t^2 + W^2)$). Verified in PARI/GP 2.19.1 via `ellisomat`, both boost
quartics lie in the exact $\mathbb{Q}$-isogeny classes of `pair_curve(pari, m, n, "uw")` and
`pair_curve(pari, m, n, "vw")` from [`src/fiber_curves.py`](../../src/fiber_curves.py) across
all eight tested fibers $(2,1)$, $(3,2)$, $(4,1)$, $(5,2)$, $(11,2)$, $(28,27)$, $(84,47)$, and
$(101,42)$. On $(2,1)$, the explicit isogeny degree from $E_{UW}$ to the boost quartic is $2$.
Imposing both face conditions simultaneously is therefore literally the project's existing
genus-$5$ master-tuple fiber $C_{U,V,W}$ expressed in a boost parameter $r$ rather than $t$.

## Complete classification of alternative fibrations

By [stolltesta2010, Section 5, Proposition 5.1], all $28$ genus-$5$ fibrations of $\overline{S}$
arise from the exactly $6$ rank-$3$ quadrics ($Q_j, R_j$) and $11$ rank-$4$ quadrics in
$I(\overline{S})$ ($6 + 2 \cdot 11 = 28$, in four $G$-orbits). Section 6 of [stolltesta2010] also
records the K3 quotients obtained by forgetting one coordinate (including the Euler-brick surface
$K_c$, which has Picard rank $20$ and an extra Euler involution
$[a,b,c,f,e,d] \mapsto [bc, ac, ab, af, be, cd]$ that does not lift to $S$).

| Fibration (Stoll–Testa orbit) | Defining quadric & rational map | Field of splitting | Generic fiber / quotients | Covers all cuboids? | Comparison with project methods |
| --- | --- | --- | --- | --- | --- |
| **Type I ($Q_3$, in use)** | $a^2+b^2=d^2$; master tuple $(m,n)$ | $\mathbb{Q}$ | Genus $5$; 5 factor curves $E_{UV}, E_{UW}, E_{VW}, E_{2a}, E_{2b}$ | Yes | Existing baseline ([`docs/math/face-exclusion.md`](../../docs/math/face-exclusion.md), [`docs/math/covering-exclusions.md`](../../docs/math/covering-exclusions.md)) |
| **Type I ($R_3$)** | $c^2+d^2=g^2$; $(c:d:g)$ Pythagorean triple, $a = d\frac{1-s^2}{1+s^2}, b = \frac{2ds}{1+s^2}$ | $\mathbb{Q}$ | Genus $5$; $E_e(s) \cong_{\mathbb{Q}} E_f(s)$ plus $E_{ef}(s^2)$ | Yes (transverse to $(m,n)$) | **Strictly weaker:** $E_e$ is isogenous to $E_{UW}$ or $E_{VW}$ (details below) |
| **Type II (Minkowski null cone)** | $a^2+b^2+c^2=g^2$; rulings of $Q \subset \mathbb{P}^3$ | $\mathbb{Q}(i)$ (not $\mathbb{Q}$) | Isotrivial $X(8)$ fibers | Over $\mathbb{Q}(i)$ only | Does not give a $\mathbb{Q}$-rational curve family ([stolltesta2010, Section 4]) |
| **Type III-A (split rank 4)** | $a^2-b^2+f^2-e^2=0$; $t=(a+b)/(e+f)$ | $\mathbb{Q}$ | Genus $5$; $E_{cd}, E_{cg}, E_{dg}$; genus-$2$ quotient | Yes | **Dead end:** all 3 elliptic quotients have generic rank $\ge 1$ (section $X=1/t$) |
| **Type III-B (split rank 4)** | $g^2+c^2=e^2+f^2$; $u=(g+e)/(f+c)$ | $\mathbb{Q}$ | Genus $5$; $E_{ab}, E_{ad}, E_{bd}$ | Yes | **Dead end:** all 3 elliptic quotients have generic rank $\ge 1$ (section $X=u$) |
| **Type IV (vertex rank 4)** | $d^2+e^2+f^2=2g^2$ | $\mathbb{Q}(\sqrt{2}, i)$ (not $\mathbb{Q}$) | Genus $5$ | Over $\mathbb{Q}(\sqrt{2},i)$ only | Not defined over $\mathbb{Q}$ |
| **Euler-brick K3 ($K_c$)** | Forget $g$ | $\mathbb{Q}$ | K3, Picard rank $20$, $15$ elliptic fibrations | Yes (forgets $g$) | Drops the space-diagonal condition; extra involution fails to lift to $S$ |

### Detailed check of $R_3$ ($c^2 + d^2 = g^2$)

On $R_3$, fixing a primitive Pythagorean triple $(c, d, g)$ and parametrizing
$a = d(1-s^2)/(1+s^2)$, $b = 2ds/(1+s^2)$ yields two face-square quartics:

$$
E_e(s): y_e^2 = g^2 s^4 + 2(c^2 - d^2) s^2 + g^2, \qquad E_f(s): y_f^2 = c^2 s^4 + 2(c^2 + 2 d^2) s^2 + c^2.
$$

The Möbius substitution $s \mapsto (1-s)/(1+s)$ induces a $\mathbb{Q}$-isomorphism
$E_f \xrightarrow{\sim} E_e$ (swapping $a \leftrightarrow b$). The eight rational points
$s \in \{0, \pm 1, \infty\}$ all have $ab = 0$ (degenerate cuboids). Across all $62$ primitive
triples with $2 \le p \le 12$ (both leg orientations), PARI/GP `elltors` gives torsion order $8$
for every single fiber (`{8: 62}`) and `ellrank` proves rank $0$ on $34/62$ ($54.8\%$). However,
for the same triple $(U,V,W)$, $E_e$ is $\mathbb{Q}$-isogenous to $E_{UW}$ (when $c=U, d=V$) or to
both $E_{VW}$ and the $(-1)$-twist $E_{UW}^{(-1)}$ (when $c=V, d=U$). Thus $R_3$ is a transverse
re-indexing of the same pair-curve arithmetic without the richer five-curve and covering-class
structure available on $Q_3$ fibers.

### Detailed check of Type III split rank-$4$ fibrations (III-A and III-B)

For **III-A** ($a^2 - b^2 + f^2 - e^2 = 0$), setting $t = (a+b)/(e+f) = (e-f)/(a-b)$ and
$X = (e+f)/(a-b)$ gives

$$
\left(\frac{2d}{u_2}\right)^2 = 2(t^2 X^2 + 1), \qquad
\left(\frac{2c}{u_2}\right)^2 = (1 - t^2)(X^2 - 1), \qquad
\left(\frac{2g}{u_2}\right)^2 = (1 + t^2)(X^2 + 1),
$$

reproducing the genus-$2$ quotient $Y_4^2 = 2(1-t^4)(t^2 X^2 + 1)(X^4 - 1)$ of
[stolltesta2010, p. 13]. The Euler brick $(44, 117, 240)$ with face diagonals $(125, 244, 267)$
maps to $t = 23/73$, $X = -7$, where the first two expressions are indeed $(2d/u_2)^2 = 62500/5329$
and $(2c/u_2)^2 = 230400/5329$, while the third equals $292900/5329$ (since
$44^2 + 117^2 + 240^2 = 73225 = 5^2 \cdot 2929$ is not a square; note also that this Euler brick
does not lie on the Minkowski null cone).

Crucially, the three pairwise elliptic quotients of III-A ($E_{cd}, E_{cg}, E_{dg}$) admit
rational points at $X = 1/t$. In particular, $E_{cg}: Y^2 = (1-t^4)(X^4-1)$ transforms via
$X = (u+1)/(u-1)$ to $y^2 = x^3 + 4(1-t^4)^2 x$ (a $j=1728$ curve $2$-isogenous to the congruent
number curve for $1-t^4$). Verified in PARI/GP for $t \in \{1/2, 1/3, 2/3, 1/4\}$, the point
corresponding to $X = 1/t$ has **infinite order** (`ellorder == 0`) on both $E_{cg}$ and $E_{cd}$,
and `ellrank` finds rank $\ge 1$ on $E_{dg}$ (ranks $1, 1, 2, 2$).

For **III-B** ($g^2 + c^2 = e^2 + f^2$), setting $u = (g+e)/(f+c)$ and $X = v_1/v_2$ gives
$(2a/v_2)^2 = (u^2-1)(X^2-1)$, $(2b/v_2)^2 = 4uX$, and
$(2d/v_2)^2 = (u^2-1)X^2 + 4uX + (1-u^2)$. Again, the rational section $X = u$ produces
infinite-order points (`ellorder == 0`) on both $E_{ab}$ (the congruent number curve for
$u(u^2-1)$) and $E_{bd}$ for every tested $u \in \{2, 3, 3/2, 4, 5/2\}$, and `ellrank` finds rank
$1$ on $E_{ad}$ in all five cases. Because all elliptic quotients have generic rank $\ge 1$,
neither Type III fibration supports rank-$0$ elliptic screening.

## Local–global compatibility and Brauer–Manin obstruction

- **Local solubility:** Perfect cuboids are everywhere locally soluble over $\mathbb{R}$ and
  $\mathbb{Q}_p$ for every prime $p$ ([vanluijk2000]; see
  [`docs/math/local-obstructions.md`](../../docs/math/local-obstructions.md)). An exhaustive
  modular scan (`src/modular_scan.py`) across all primes $q \le 997$ and prime powers $q \le 150$
  finds congruences only at the ten classical primes $\{2, 3, 5, 7, 11, 13, 17, 19, 29, 37\}$,
  all already proved in Lean.
- **Algebraic Brauer–Manin obstruction:** By [stolltesta2010, Theorem 3.6],
  $\operatorname{Br}_1(S)/\operatorname{Br}(\mathbb{Q}) \cong H^1(\mathbb{Q}, \operatorname{Pic} S) = 0$.
  There is **no algebraic Brauer–Manin obstruction** on the cuboid surface.
- **Coupled arithmetic constraints:** Simultaneous square classes, $2$-Selmer conditions,
  isogeny-class rank invariance, covering collections ([stoll2019], [cipollini2026]),
  Mordell–Weil sieving ([bruinstoll2010]), and bielliptic quadratic Chabauty ([bianchi2020],
  [bianchipadurariu2022], [bdhs2024]) are already the core machinery of this repository. Framing
  them as "spacetime global consistency" adds no stronger invariant.

## Overlap, novelty classification, and candidate investigations

| Candidate idea | Classification | Existing project overlap | Evidence | Verdict |
| --- | --- | --- | --- | --- |
| Block-universe philosophy (eternalism, relative indeterminacy) | **E** (analogy only) | None | [delsantogisin2021] | Discard |
| Rational $O(3,1)$ boosts generating new cuboid candidates | **A** (existing method in new terminology) | `E_UW`, `E_VW` in `src/fiber_curves.py` | Cross-term $4r(r^2+1)$; exact $2$-isogeny to pair curves | Discard |
| Space-diagonal rank-$3$ fibration $R_3$ ($c^2+d^2=g^2$) | **A** (known, transverse) | Pair curves $E_{UW}, E_{VW}, E_{UW}^{(-1)}$ | [stolltesta2010, Prop. 5.1]; torsion $8$, $34/62$ rank-$0$ | Discard |
| Type III split rank-$4$ fibrations (III-A, III-B) | **A** (known, weaker) | [stolltesta2010, p. 13] | Generic rank $\ge 1$ on all 3 elliptic quotients | Discard |
| Minkowski null-cone / spinor fibration ($a^2+b^2+c^2=g^2$) | **E** (splits over $\mathbb{Q}(i)$ only) | [kocik2007]; [stolltesta2010, Sec. 4] | Isotrivial $X(8)$ fibers only over $\mathbb{Q}(i)$ | Discard |
| Spacetime local–global / Brauer–Manin obstruction | **A/E** (vanishes or already used) | `docs/math/local-obstructions.md`, `src/modular_scan.py`, covering/MW sieves | $\operatorname{Br}_1(S)/\operatorname{Br}(\mathbb{Q}) = 0$ ([stolltesta2010, Thm. 3.6]) | Discard |

No candidate reaches category B, C, or D (new implementation, extension, or theorem). This aligns
with the earlier structural screening in [`reports/cycles/cycle-11.md`](../cycles/cycle-11.md) and
the literature boundary recorded in
[`2026-12-24-conditional-finiteness-and-atg.md`](2026-12-24-conditional-finiteness-and-atg.md).
Background citations to [peschmann2026a], [peschmann2026b], [peschmann2026c], [degrey2024],
[asiryan2025], [roberts2010], and [freitagsalvatimanni2016] reflect the repository's existing
bibliography without introducing new claims about those works.

## Infinite-family assessment and falsification summary

No candidate in this review produces a quantified theorem of the form "for every admissible
$(m,n)$ satisfying $C(m,n)$, no perfect cuboid lies on the fiber." Attempts to falsify the
strongest hypotheses succeeded immediately:

- **Boost ideal preservation fails symbolically:** the $cg$ cross-term $4r(r^2+1)$ rules out
  every nonzero rational boost.
- **Boost search counterexample:** $(12, 16, 15, 25)$ lies on the null cone and preserves one
  face diagonal ($20$), yet fails both remaining faces ($369, 481$); $12{,}231$ reduced boosts
  $0 < p < q \le 200$ give zero hits.
- **Euler-brick control:** $(44, 117, 240)$ satisfies all three face-diagonal equations and lies
  on Type III-A at $t = 23/73, X = -7$, yet fails the Minkowski null cone
  ($44^2 + 117^2 + 240^2 = 73225 = 5^2 \cdot 2929$).
- **Type III rank-zero screening fails:** explicit sections $X = 1/t$ (III-A) and $X = u$ (III-B)
  have infinite order, forcing generic rank $\ge 1$ on all elliptic quotients.
- **Brauer–Manin fails identically:** $H^1(\mathbb{Q}, \operatorname{Pic} S) = 0$.

## Computational evidence and reproducibility

All symbolic and arithmetic checks were run on Python `3.13.18`, SymPy `1.14.0`, `cypari2` `2.2.9`,
PARI/GP `2.19.1`, and `pytest` `9.1.1` against repository commit `c94f154`:

```bash
PYTHONPATH=src python3 -m pytest tests/test_lorentz_cuboid_analysis.py -v
```

The test suite runs deterministically in under one second and checks:

- Control boost $(3, 4, 0, 5) \to (12, 16, 15, 25)$ and bounded search $0 < p < q \le 50$ ($0$ hits).
- Symbolic null-cone invariance and cross-term $4r(r^2+1)$ vanishing only at $\{0, \pm i\}$.
- Degree-$2$ algebraic map and `ellisomat` $\mathbb{Q}$-isogeny between boost quartics and
  $E_{UW}, E_{VW}$ on $(2,1), (3,2), (4,1), (11,2), (28,27), (84,47), (101,42)$ (exact degree $2$
  checked on $(2,1)$).
- $R_3$ $\mathbb{Q}$-isomorphism $E_f \xrightarrow{\sim} E_e$, torsion order $8$, and isogenies
  to $E_{UW}, E_{VW}, E_{UW}^{(-1)}$ on $(2,1)$ and $(3,2)$.
- Type III-A and III-B symbolic identities, Euler brick $(44, 117, 240)$ mapping, and
  `ellorder == 0` for the rational sections on III-A ($t \in \{1/2, 1/3, 2/3, 1/4\}$) and III-B
  ($u \in \{2, 3, 3/2, 4\}$).

The wider scans cited in prose ($0 < p < q \le 200$ with $12{,}231$ fractions, and $R_3$ across
$62$ triples with $2 \le p \le 12$) were run once in read-only scratch scripts during this
screening (total runtime $< 2\text{ s}$).

## Ranked recommendations and governance status

All six candidates are ranked below the project's active priorities and recommended for **discard
(record as screened)**:

1. **Type III split rank-$4$ fibrations** — mathematically concrete, but generic rank $\ge 1$
   blocks rank-$0$ screening; low cost to test, zero expected payoff.
2. **$R_3$ space-diagonal fibration** — genuine $\mathbb{Q}$-rational fibration, but isogenous to
   existing pair curves and transverse to fixed $(m,n)$ fibers.
3. **$O(3,1)$ boost generation** — reduces by explicit $2$-isogeny to $E_{UW}$ and $E_{VW}$.
4. **Minkowski null-cone / spinor fibration** — splits only over $\mathbb{Q}(i)$.
5. **Spacetime local–global / Brauer–Manin** — algebraic BM obstruction vanishes identically.
6. **Block-universe philosophical analogy** — no mathematical content.

**Governance status:** No change is needed to `schemas/`, `.github/`, `tools/`,
`docs/conventions/`, `results/ledger.json`, or any fiber status. Updates are limited to this
report, [`references.bib`](references.bib), [`search-log.md`](search-log.md), one `screened` row
in [`docs/methods.md`](../../docs/methods.md), and the regression test file
[`tests/test_lorentz_cuboid_analysis.py`](../../tests/test_lorentz_cuboid_analysis.py).
