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

The checked a_p certificates are a separate package with its own pins: [`apcheck/`](apcheck/README.md).

Toolchain: Lean 4.37.0; Mathlib pinned in `lakefile.toml` (only `Korec.lean` and `E2bTorsion.lean` use Mathlib).

```bash
lake exe cache get
lake build
```

Each file also compiles on its own with `lake env lean PerfectCuboid/<File>.lean`.
