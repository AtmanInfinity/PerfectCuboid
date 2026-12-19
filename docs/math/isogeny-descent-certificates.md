# Compact PARI-free 2-Selmer certificates for split cubics

This note states the mathematical basis for [`src/descent_cert.py`](../../src/descent_cert.py),
which produces and independently verifies compact, PARI-free rank-zero certificates for elliptic
curves over $\mathbb{Q}$ with full rational 2-torsion (covering the cuboid factor curves $E_{UV}$,
$E_{UW}$, $E_{VW} = E_3$, $E_{2b}$, and their split 2-isogenous curves).

## 1. Positive-witness local-image 2-Selmer descent

Let $E : y^2 = (x - e_1)(x - e_2)(x - e_3)$ with distinct integers $e_1, e_2, e_3$, and put
$d_{12} = e_2 - e_1$, $d_{13} = e_3 - e_1$, $d_{23} = e_3 - e_2$. Let $S$ be the finite set of
places $\{\infty, 2\}$ together with all odd primes dividing $d_{12} d_{13} d_{23}$.

The standard full 2-descent homomorphism (Silverman [silverman2009, X.1.4]) is

$$\delta : E(\mathbb{Q})/2E(\mathbb{Q}) \hookrightarrow \bigl(\mathbb{Q}^\times / \mathbb{Q}^{\times 2}\bigr)^2, \qquad (x, y) \longmapsto \bigl([x - e_1],\, [x - e_2]\bigr),$$

with the usual root replacements $\delta(e_1, 0) = [(e_1-e_2)(e_1-e_3),\, e_1-e_2]$,
$\delta(e_2, 0) = [e_2-e_1,\, (e_2-e_1)(e_2-e_3)]$, and
$\delta(e_3, 0) = [e_3-e_1,\, e_3-e_2]$.

1. **Support at good odd primes.** For any odd prime $p \nmid d_{12} d_{13}$ and any
   $P = (x, y) \in E(\mathbb{Q}_p)$, the valuation $v_p(x - e_1)$ is even: if $v_p(x - e_1) > 0$,
   then $v_p(x - e_2) = v_p(x - e_3) = 0$ so $v_p(x - e_1) = v_p(y^2)$ is even; if
   $v_p(x - e_1) < 0$, then $v_p(x - e_1) = v_p(x - e_2) = v_p(x - e_3)$ and their sum is even.
   Symmetrically, $d_2$ is unramified outside $2 \mid d_{12} d_{23}$ and $d_3 = d_1 d_2$ is
   unramified outside $2 \mid d_{13} d_{23}$. Thus $\mathrm{Sel}^{(2)}(E)$ lies inside an explicit
   finite-dimensional $\mathbb{F}_2$-vector space $V \subseteq (\mathbb{Q}(S, 2))^2$.
2. **Exact dimension of local images.** Because $E(\mathbb{Q})[2] \cong (\mathbb{Z}/2\mathbb{Z})^2$,
   $E(\mathbb{R})$ has two connected components and Mattuck's theorem gives an open subgroup of
   $E(\mathbb{Q}_p)$ isomorphic to $\mathbb{Z}_p$ (Silverman [silverman2009, VII.6.3]). Hence the
   local image $L_v = \delta_v(E(\mathbb{Q}_v)) \subseteq (\mathbb{Q}_v^\times/\mathbb{Q}_v^{\times 2})^2$
   is an $\mathbb{F}_2$-subspace of **exact** dimension

   $$d_v = \dim_{\mathbb{F}_2} L_v = \begin{cases} 1 & v = \infty\ (\mathbb{R}), \\ 3 & v = 2, \\ 2 & v = p\ \text{odd prime.} \end{cases}$$

3. **Positive-witness certification.** To certify $L_v$ completely at each $v \in S$, it suffices
   to exhibit $d_v$ points $P_1, \dots, P_{d_v} \in E(\mathbb{Q}_v)$—either rational 2-torsion
   points or rational $x$-coordinates whose cubic value $(x - e_1)(x - e_2)(x - e_3)$ is a nonzero
   square in $\mathbb{Q}_v$ by Hensel's lemma—such that $\delta_v(P_1), \dots, \delta_v(P_{d_v})$
   are linearly independent over $\mathbb{F}_2$. Because $\dim_{\mathbb{F}_2} L_v = d_v$, these
   vectors span **all** of $L_v$; no local insolubility search is needed.
4. **Global Selmer rank via $\mathbb{F}_2$ linear algebra.** For each $v \in S$, the orthogonal
   complement $L_v^\perp$ pulls back to $d_v$ linear equations over $\mathbb{F}_2$ on $V$. The
   kernel of the stacked $\mathbb{F}_2$-matrix is $\mathrm{Sel}^{(2)}(E)$, so

   $$\mathrm{rk}\,E(\mathbb{Q}) \le \dim_{\mathbb{F}_2} \mathrm{Sel}^{(2)}(E) - 2.$$

   When $\dim_{\mathbb{F}_2} \mathrm{Sel}^{(2)}(E) = 2$, this proves $\mathrm{rk}\,E(\mathbb{Q}) = 0$.

## 2. Full-2-torsion 2-isogeny graph

If $E : y^2 = (x - e_1)(x - e_2)(x - e_3)$ and $(e_2 - e_1)(e_3 - e_1) = s^2$ is a square in
$\mathbb{Z}_{>0}$, then the 2-isogenous curve with kernel $\langle (e_1, 0) \rangle$ is again a
split cubic over $\mathbb{Q}$:

$$E' : Y^2 = X\bigl(X + (r_1 + r_2) - 2s\bigr)\bigl(X + (r_1 + r_2) + 2s\bigr), \qquad r_1 = e_2 - e_1,\ r_2 = e_3 - e_1.$$

Because Mordell–Weil rank is an isogeny invariant, a verified rank-zero certificate on any split
cubic reachable by a verified chain of such 2-isogeny steps proves $\mathrm{rk}\,E(\mathbb{Q}) = 0$.
The verifier [`verify_isogeny_graph_certificate`](../../src/descent_cert.py) checks every 2-isogeny
step, the completeness of the prime factorization of the root differences, every local square
condition by Hensel's lemma, and the $\mathbb{F}_2$-matrix rank using Python standard-library
integer arithmetic only.

## 3. Limits

- The positive-witness verifier relies on deterministic Miller–Rabin primality testing for
  $p < 3.3 \times 10^{24}$ (all primes encountered here are far smaller).
- Curves whose 2-Selmer group is strictly larger than the rank on every split 2-isogenous neighbor
  (e.g. nontrivial $\mathrm{Sha}[2]$ visible only via Cassels–Tate pairing or non-split 2-isogenous
  curves) yield a valid upper bound $\ge 1$ rather than $0$; they require higher descent or
  certified $L$-values (`docs/math/certified-l-values.md`).
