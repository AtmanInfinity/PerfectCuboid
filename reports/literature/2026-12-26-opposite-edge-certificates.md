---
kind: reconciliation
title: "Opposite-edge descent certificates, rank-one generators, and Lorentz/spinor reconciliation"
date: 2026-12-26
baseline_commit: "f960a57"
agents:
  - "Codex (OpenAI), GPT-6 Luna (selector 6 Luna, Extra High, initial computation and certificate bundles)"
  - "Google-Antigravity:orchestrator-gemini-neon (reasoning High, independent replay, Lean verification, and integration)"
status: COMPUTATIONAL
ledger_ids:
  - R-014
  - R-039
  - R-040
  - R-041
  - R-042
  - R-043
  - R-044
  - R-045
  - R-046
search_log_updated: true
third_party_license_check: open-license-verified
---

# Opposite-edge descent certificates, rank-one generators, and Lorentz/spinor reconciliation

Baseline commit: `f960a570665223ce347e9be4d06e0377d4396ca6`. Date: 2026-12-26.
This report reconciles three attached research packages produced by Codex (GPT-6 Luna, Extra High)
against commit `c94f154` with this repository's Lorentz and block-universe review
([`2026-12-26-block-universe-and-lorentz-geometry.md`](2026-12-26-block-universe-and-lorentz-geometry.md))
and promotes the verified opposite-edge ratio exclusions to ledger entry `R-046`.

## Scope and reconciliation summary

All negative conclusions of [`2026-12-26-block-universe-and-lorentz-geometry.md`](2026-12-26-block-universe-and-lorentz-geometry.md)
are independently confirmed by the three reconciled packages:

- **Block-universe interpretation:** pure analogy, zero Diophantine content (`E`, [delsantogisin2021]).
- **Lorentz boosts and integral reduction:** boosts reparametrize the existing fixed-face curve
  $C_{U,V,W}$ (and induce $2$-isogenies to $E_{UW}, E_{VW}$), while integral Lorentz reduction on
  $a^2 + b^2 + c^2 = g^2$ loses face squares (`A`, [minkowski1909], [stolltesta2010]).
- **Gaussian spinors, conformal and Clifford maps:** exact reparametrizations of the single
  null cone that retain all three face-square conditions unchanged (`A`, [kocik2007]).
- **Bianchi boundary group:** no finite-index subgroup of $\operatorname{PSL}_2(\mathbb{Z}[i])$
  preserves the full rational lifting predicate including degenerate points (`E`).
- **Theta / modular counts:** finite upper bounds only; primitive positive solutions exist modulo
  every fixed modulus $M \ge 1$ (`B`).

In addition, the final reconciled bundle contributes a clean, self-contained extension on the
transverse **opposite-edge projection** $R_3: c : d : g = H : K : L$ ($H^2 + K^2 = L^2$):

1. **Eight certified ratio exclusions (`R-046`):** split $2$-isogeny graph certificates in
   [`data/opposite_edge/`](../../data/opposite_edge/) accepted by
   [`src/descent_cert.py`](../../src/descent_cert.py) with no PARI pairing, together with exact
   $\mathbb{F}_p$ torsion bounds of $8$.
2. **Two exact rank-one generators:** `32:255:257` and `15:8:17` from `mwrank 20250122`
   ([cremona2025]) with automatic saturation, independently verified on-curve with infinite order
   and torsion order $8$ in PARI/GP 2.19.1.
3. **Generic K3 rank-zero argument and infinite positive-rank specialization family:** the
   normalized family $Y^2 = X(X+1)(X+t^4)$ ($t = (L+K)/H$) defines an elliptic K3 surface of
   geometric generic rank $0$ ([kloosterman2007, Theorem 2.4]), yet an explicit infinite family of
   rational specializations has positive Mordell–Weil rank.

**Scope limit:** None of these eight ratio exclusions closes an entire canonical master-tuple
fiber $(m, n)$ (each ratio excludes only the single specialization $T = WH/K$ on a given face
$(U, V, W)$). No canonical open-fiber count changes.

## Opposite-edge model and relation to existing curves

For positive integers $H, K, L$ with $H^2 + K^2 = L^2$, projecting a perfect cuboid
$[a:b:c:d:e:f:g]$ to $[c:d:g] = [H:K:L]$ on the chart $d = 1$ with $h = H/K$ and
$a = (1-s^2)/(1+s^2)$, $b = 2s/(1+s^2)$ ($0 < s < 1$) yields two face-square conditions:

$$
Y_a^2 = (1-s^2)^2 + h^2(1+s^2)^2, \qquad Y_b^2 = 4s^2 + h^2(1+s^2)^2.
$$

Setting $Z = H^2 s^2$ and $R = K^3 h^2 s Y_b$ maps the second quartic (degree $2$) onto

$$
E_{H,K,L} : R^2 = Z\bigl(Z + (L-K)^2\bigr)\bigl(Z + (L+K)^2\bigr) = Z\bigl(Z^2 + (4K^2 + 2H^2)Z + H^4\bigr).
$$

A positive perfect cuboid with $c:d:g = H:K:L$ requires a rational point with $0 < Z < H^2$ (as
well as $Z/H^2$ a rational square and the first quartic a square). The base locus $c=d=g=0$ has
no positive points, and the endpoints $s = 0, 1$ are degenerate.

**Relation to existing project curves.** For the same primitive Pythagorean triple
$(U, V, W) = (H, K, L)$ (up to swapping $U \leftrightarrow V$, i.e. master tuple $(m, n)$),
$E_{H,K,L}$ is the negative quadratic twist of the R-040 pair curve $E_{KL}$ over $\mathbb{Q}(i)$
via $(Z, R) \mapsto (-Z, iR)$. Checked explicitly in PARI/GP 2.19.1, for all eight excluded
ratios:

- `3:4:5` and `5:12:13` (where $H = U, K = V$): $E_{H,K,L}$ is $2$-isogenous over $\mathbb{Q}$ to $E_{UW}$ ($N = 240, 3{,}120$).
- `4:3:5`, `12:5:13`, `8:15:17`, `16:63:65`, `64:1023:1025`, and `128:4095:4097` (where $H = V, K = U$): $E_{H,K,L}$ is $\mathbb{Q}$-isomorphic to the $(-1)$-twist $E_{UW}^{(-1)}$ ($N = 15, 195, 510, 2{,}730, 419{,}430, 11{,}184{,}810$).

Because the projection fixes $c:d:g$ rather than $a:b:d$, excluding $c:d:g = H:K:L$ is a distinct
statement from excluding the master-tuple fiber $(m, n)$.

## Certified rank-zero exclusions (`R-046`)

Every certificate uses the positive-witness full $2$-Selmer descent along split $2$-isogeny
graphs ([silverman2009, VII.6.3 and X.1]), generated independently in
[`src/ratio_descent.py`](../../src/ratio_descent.py) (no PARI pairing) and verified by both
[`src/verify_ratio_certificates.py`](../../src/verify_ratio_certificates.py) and
[`src/descent_cert.py`](../../src/descent_cert.py). All eight ratios also satisfy the
primitive-cuboid mod-$4$ parity condition ($4 \mid H$ with $K$ odd, or $4 \mid K$ with $H$ odd).

| $H:K:L$ | Isogeny path | Terminal roots | Good-prime counts | Rank | Decision |
| --- | --- | --- | --- | ---: | --- |
| `3:4:5` | `[]` | `0, 80, 81` | `7 -> 8`, `11 -> 8` | 0 | Excluded |
| `4:3:5` | `[]` | `0, 15, 16` | `7 -> 8`, `11 -> 16` | 0 | Excluded |
| `5:12:13` | `[]` | `0, 624, 625` | `7 -> 8`, `11 -> 16` | 0 | Excluded |
| `12:5:13` | `[]` | `0, 65, 81` | `7 -> 8`, `11 -> 8` | 0 | Excluded |
| `8:15:17` | `[]` | `0, 255, 256` | `7 -> 8`, `11 -> 8` | 0 | Excluded |
| `16:63:65` | `[]` | `0, 4095, 4096` | `11 -> 8`, `17 -> 16` | 0 | Excluded |
| `64:1023:1025` | `[]` | `0, 1048575, 1048576` | `7 -> 8`, `13 -> 16` | 0 | Excluded |
| `128:4095:4097` | `[2]` | `0, 16769025, 16785409` | `11 -> 16`, `19 -> 24` | 0 | Excluded |

On every row, the two good-reduction point counts have $\gcd = 8$ and neither prime divides the
other count, bounding $\#E_{H,K,L}(\mathbb{Q})_{\mathrm{tors}} \le 8$. The eight visible torsion
points are $\infty$, the three $2$-torsion points $Z \in \{0, -(L-K)^2, -(L+K)^2\}$, and the four
order-$4$ points $(H^2, \pm 2H^2L)$ and $(-H^2, \pm 2H^2K)$. None lies in $0 < Z < H^2$.

## Rank-one ratios and bounded dyadic search

The remaining three saved certificates give Selmer rank upper bound $1$ (also accepted by
`src/descent_cert.py`):

| $H:K:L$ | Model $R^2 = Z(Z^2 + aZ + b)$ | Rank-1 generator $(Z, R)$ | Status |
| --- | --- | --- | --- |
| `32:255:257` | `a = 262148, b = 1048576` | `(692224/361, -6765584384/6859)` | Exact rank 1 (`mwrank 20250122`, saturated) |
| `15:8:17` | `a = 706, b = 50625` | `(-540, 4590)` | Exact rank 1 (`mwrank 20250122`, saturated) |
| `256:16383:16385` | $t = 128$ dyadic step | — | Rank upper bound 1 (inconclusive) |

Both generators were verified independently in PARI/GP 2.19.1 (`ellisoncurve == 1`,
`ellorder == 0`, `elltors == 8`) and kernel-checked for curve membership in
[`lean/PerfectCuboid/OppositeEdgeCertificates.lean`](../../lean/PerfectCuboid/OppositeEdgeCertificates.lean).
The dyadic sequence $t = 2^j$ ($j = 1, 3, 5, 7$) gives rank upper bounds $0, 0, 0, 1$; the
varying odd prime factors of $t^4 - 1$ prevent a uniform local proof.

## Generic K3 rank and infinite positive-rank family

Parametrizing $H:K:L = 2t:(t^2-1):(t^2+1)$ with $t = (L+K)/H > 1$ and scaling $X = t^2 Z/H^2$,
$Y = t^3 R/H^3$ normalizes the opposite-edge cubic to

$$
Y^2 = X(X + 1)(X + t^4).
$$

This model has invariants $c_4 = 16(t^8 - t^4 + 1)$ and
$\Delta = 16 t^8 (t-1)^2 (t+1)^2 (t^2+1)^2$, giving singular fibers of type $I_8$ at $t = 0, \infty$
and $I_2$ at the four roots of $t^4 = 1$ (total discriminant degree $24$, an elliptic K3 surface).
The trivial lattice has rank $2 + 7 + 7 + 4 = 20$; since the geometric Picard number of a
characteristic-$0$ K3 surface is at most $20$, the Shioda–Tate formula
([kloosterman2007, Theorem 2.4]) forces geometric generic Mordell–Weil rank $0$ over
$\mathbb{C}(t)$ and hence over $\mathbb{Q}(t)$.

Despite generic rank $0$, infinitely many rational specializations have positive rank. Setting

$$
m_n = \frac{1}{2} + \frac{403}{1 + 403n} \quad (n \ge 3), \qquad
t = \frac{1 + 2m_n}{1 - m_n^2}, \qquad z = 1 + m_n t,
$$

gives $0 < m_n < 1$ (so $t > 1$, strictly decreasing in $n$), $z^2 = t^2 - t + 1$, and the point
$P = (t, t(t+1)z)$ on $Y^2 = X(X+1)(X+t^4)$ (kernel-checked in `family_identity`). Since
$403 = 13 \cdot 31$, every specialization reduces at $p = 13, 31$ to $t = 8/3$, where
$\#E(\mathbb{F}_{13}) = 16$ and $\#E(\mathbb{F}_{31}) = 40$ ($\gcd = 8$, bounding rational torsion
by $8$), while $P \equiv (13, 1) \pmod{31}$ satisfies $8P \equiv (18, 20) \ne \mathcal{O} \pmod{31}$.
Hence $P$ has infinite order for every $n \ge 3$. (This corrects the typographical `$nge3$` in the
original unintegrated reconciliation draft.)

## Verification, licensing, and corrections applied during integration

- **Naming and layout:** normalized all files to repository conventions (`data/opposite_edge/`,
  `src/opposite_edge_curve.py`, `src/local_square_classes.py`, `src/ratio_descent.py`,
  `src/verify_ratio_certificates.py`, `lean/PerfectCuboid/OppositeEdgeCertificates.lean`,
  `tests/test_opposite_edge_certificates.py`, no timestamp suffixes, no stray `.bib` or
  `proposals/` directories, no `.license` sidecars).
- **Licensing:** code, tests, and Lean files carry `Apache-2.0`; reports carry `CC-BY-4.0`; data
  files carry `CC0-1.0` via `REUSE.toml`. Notice the earlier intermediate archive omitted personal
  author fields in its proposed bibliography; the integrated entries in
  [`references.bib`](references.bib) (`cremona2025`, `kloosterman2007`) restore complete metadata.
- **Independent checks:** all 11/11 certificates verified by
  `src/descent_cert.py:verify_isogeny_graph_certificate`, all 10 torsion bounds recomputed, both
  rank-1 generators checked in PARI/GP 2.19.1, K3 invariants and positive-rank family checked in
  SymPy 1.14.0 and PARI/GP 2.19.1 (`tests/test_opposite_edge_certificates.py`), and all 5 Lean
  theorems compiled under Lean 4.37.0 with standard axioms only.
- **Prior verdict cleanup:** the earlier draft's `GAP-FOUND` tag for the physical analogy is
  recorded as verdict `E` (no mathematical consequence), reserving `GAP-FOUND` for checked errors
  in claims.
