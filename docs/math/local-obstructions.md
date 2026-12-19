# Local obstructions and the modulo-49 count

This note records two elementary facts about modular (p-adic) constraints on primitive perfect
cuboids, verified by [`src/local_obstructions.py`](../../src/local_obstructions.py) and
[`tests/test_local_obstructions.py`](../../tests/test_local_obstructions.py). Both facts are
classical (compare Roberts [roberts2010] and van Luijk [vanluijk2000]); they are written out here
to close a recurring question from exploratory modular experiments.

## 1. The modulo-49 reduction is purely the known modulo-7 constraint

For a prime power $M = p^k$, call an ordered triple $(a, b, c) \in (\mathbb{Z}/M\mathbb{Z})^3$
locally primitive if $\gcd(a, b, c, p) = 1$, *face-compatible* if $a^2 + b^2$, $a^2 + c^2$ and
$b^2 + c^2$ are all squares modulo $M$, and *fully compatible* if $a^2 + b^2 + c^2$ is also a
square modulo $M$.

- Modulo $7$: there are $78$ face-compatible triples and $54$ fully compatible triples, a
  reduction of $24/78 = 4/13 \approx 30.77\%$. Every fully compatible triple has $7 \mid abc$
  (because the nonzero squares modulo $7$ are $\{1, 2, 4\}$; the face-compatible triples with
  $7 \nmid abc$ have $(a^2, b^2, c^2) \equiv (1,1,1), (2,2,2), (4,4,4) \pmod 7$, whose triple sums
  $3, 6, 5$ are non-squares modulo $7$). This is the classical divisibility theorem $7 \mid abc$
  (Roberts [roberts2010], formalized in `lean/PerfectCuboid/Div7.lean`, result `R-003`).
- Modulo $49$: there are $26{,}754 = 78 \cdot 7^3$ face-compatible triples and
  $18{,}522 = 54 \cdot 7^3$ fully compatible triples, again a reduction of exactly $4/13$.
  Whenever $7 \mid a$, we have $a^2 \equiv 0 \pmod{49}$, so
  $a^2 + b^2 + c^2 \equiv b^2 + c^2 \pmod{49}$ is automatically a square whenever $b^2 + c^2$ is.
  Thus modulo $49$ adds no obstruction beyond modulo $7$.

The same mechanism produces the $432/918 = 8/17 \approx 47.06\%$ drop modulo $19$ (corresponding
to $19 \mid abc$, formalized in `lean/PerfectCuboid/Div19.lean`).

## 2. Everywhere local solubility (no pure p-adic obstruction exists)

Every prime $p$ admits a locally primitive triple $(a, b, c) \in \mathbb{Z}_{>0}^3$ whose four
diagonal sums $a^2 + b^2$, $a^2 + c^2$, $b^2 + c^2$ and $a^2 + b^2 + c^2$ are nonzero squares in
$\mathbb{Z}_p$:

- $p = 2$: $(a, b, c) = (16, 4, 3)$ gives diagonal sums $16 \cdot 17$, $265$, $5^2$, $281$; since
  $17 \equiv 265 \equiv 281 \equiv 1 \pmod 8$, all four are squares in $\mathbb{Z}_2$ by Hensel's
  lemma.
- $p = 3$: $(a, b, c) = (9, 3, 4)$ gives $9 \cdot 10$, $97$, $5^2$, $106$; since
  $10 \equiv 97 \equiv 106 \equiv 1 \pmod 3$, all four are squares in $\mathbb{Z}_3$.
- $p = 5$: $(a, b, c) = (25, 20, 21)$ gives $25 \cdot 41$, $1066$, $29^2$, $1466$; since
  $41 \equiv 1066 \equiv 1466 \equiv 1 \pmod 5$, all four are squares in $\mathbb{Z}_5$.
- $p \ge 7$: $(a, b, c) = (p, 3, 4)$ gives $p^2 + 9 \equiv 3^2$, $p^2 + 16 \equiv 4^2$,
  $25 = 5^2$, and $p^2 + 25 \equiv 5^2 \pmod p$; since $p \nmid 3 \cdot 4 \cdot 5$, all four lift
  to squares in $\mathbb{Z}_p^\times$ by Hensel's lemma.

Over $\mathbb{R}$, positive solutions exist trivially (for example $(a, b, c) = (1, 1, 1)$).
Consequently, no finite-modulus or $p$-adic local-obstruction test can rule out perfect cuboids
globally; modular congruences yield divisibility restrictions only.
