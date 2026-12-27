# Lean proofs

Each file in `PerfectCuboid/` is self-contained and ends with `#print axioms` lines.
A correct build prints only `propext`, `Classical.choice` and `Quot.sound`
(some files use none of them).

| File | Proves | Ledger |
| --- | --- | --- |
| `HalckeBrick.lean` | (44, 117, 240) is an Euler brick, not a perfect cuboid | R-001 |
| `EulerBrickCore.lean` | Euler bricks: two edges divisible by 3; edges divisible by 5, 9, 11 | R-002, R-003 |
| `Nine.lean` | Perfect cuboids: an edge divisible by 9 | R-003 |
| `Sixteen.lean` | Primitive Euler bricks: an edge divisible by 16 | R-004 |
| `Div3.lean` … `Div37.lean` | Perfect cuboids: divisibility by 3, 5, 7, 11, 13, 17, 19, 29, 37 | R-005 |
| `Korec.lean` | Primitive perfect cuboids: no prime 4k+3 divides the space diagonal | R-006 |
| `E2bTorsion.lean` | Polynomial identities for a point of order 8 on E_2b (the deduction is in the math note) | R-014 |
| `MasterTupleReduction.lean` | Unique odd edge, master-tuple parametrization (Theorem 2.4), uniqueness, scaling, and fiber-census reduction | R-039 |
| `FaceExclusion.lean` | Birational map `Q_AB ↔ E_AB` (exact twist), 2-torsion distinctness, and algebraic face-exclusion theorem | R-040 |
| `CurveEquivalences.lean` | Exact `E_3 ≅ Q_VW`, `E_uV ~_2 E_2b`, cuboid-to-`E_2b` 4-square map, and algebraic `k = 0` on `E_uV` | R-040 |
| `CoveringExclusions.lean` | Gaussian-rational `E_0(ℚ(i))` infinity-class elimination, `R^2` cross-cover identity, `E_± → C_±` map and torsion degeneracy | R-041 |
| `TraceCurve.lean` | `ℚ(i)`-trace curve `E_tr`: quartic factorization, Mordell map, twisted Weierstrass equivalence and scaling invariance, anti-trace twist, 4 torsion cases | R-043 |
| `OppositeEdgeCertificates.lean` | Opposite-edge projection `c : d : g = H : K : L` factorization, degree-2 map, K3 family section identity, and rank-1 generator substitutions | R-046 |
| `FiberClosureTemplate.lean` | Reusable template certifying `¬∃` primitive solution on a descent quartic via explicit mod-`p` obstruction (`M5`) | Side dev |
| `CrossQCSoundness.lean` | `X = T²` and cleared-denominator pole-at-`T=0` cancellation identities for CrossQC and DualT2QC local sets (`W_q`) | Side dev |
| `FiberFilters.lean` | Sharper parity, mod-4, and mod-3 necessary conditions for admissible master tuples `(m, n)` | Side dev |
| `E2bTorsionExt.lean` | Shifted-factor and non-degeneracy lemmas for the order-8 torsion point `Q₈` on `E_2b` (extends pinned `E2bTorsion.lean`) | Side dev |
| `FisherDescentCert.lean` | Rational 2-isogeny map `φ : E → E'` soundness and mod-`p` obstruction exclusion on `H_d` | Side dev |
| `MWSieveSoundness.lean` | Multi-prime Mordell–Weil sieve exclusion soundness (`excluded_of_foldl_empty`) | Side dev |
| `TwoTorsionRankBound.lean` | Full 2-torsion dual discriminant squareness (`a² - 4b = (e₁ - e₂)²`), 2-isogeny rank bound, and Cassels–Tate parity drop | Side dev |

The checked a_p certificates are a separate package with its own pins: [`apcheck/`](apcheck/README.md).

Toolchain: Lean 4.37.0; Mathlib pinned in `lakefile.toml` (used by `Korec.lean`, `E2bTorsion.lean`, `MasterTupleReduction.lean`, `FaceExclusion.lean`, `CurveEquivalences.lean`, `CoveringExclusions.lean`, `TraceCurve.lean`, `OppositeEdgeCertificates.lean`, `FiberClosureTemplate.lean`, `CrossQCSoundness.lean`, `FiberFilters.lean`, `E2bTorsionExt.lean`, `FisherDescentCert.lean`, `MWSieveSoundness.lean`, and `TwoTorsionRankBound.lean`).

```bash
lake exe cache get
lake build
```

Each file also compiles on its own with `lake env lean PerfectCuboid/<File>.lean`.
