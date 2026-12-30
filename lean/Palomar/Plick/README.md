# Plick's constraint on perfect cuboids

A Lean 4 proof of Theorem 1 of T. A. Plick, *A new constraint on perfect cuboids*, Integers 17
(2017), A3 [plick2017], prepared for the [Palomar registry](https://palomar-registry.org/).

## The result

A perfect cuboid is a box whose three edges `a, b, c`, three face diagonals `d, e, f` and space
diagonal `g` are all integers. Whether one exists is a long-standing open problem. Much of the work
on it gives necessary conditions: a perfect cuboid, if it exists, must have lengths divisible by
particular numbers. Known conditions of this kind involve 3, 4, 5, 7, 9, 11, 13, 16, 17, 19, 29
and 37 (this project proves several of them in Lean). Plick's theorem sharpens the condition at 5:
one of the seven lengths is divisible by 25, and either another is divisible by 25 or two others
are divisible by 5. Such conditions are the tools of anyone searching for a
perfect cuboid or ruling one out.

## Files

| File | Contents |
| --- | --- |
| [`Challenge.lean`](Challenge.lean) | The statement, `Plick2017.theorem_one`, with only Mathlib imports and a deliberate `sorry` |
| [`Solution.lean`](Solution.lean) | The same statement, proved by `PerfectCuboid.Div25.plick_divisibility_by_25` ([`../../PerfectCuboid/Div25.lean`](../../PerfectCuboid/Div25.lean)) |
| [`comparator.json`](comparator.json) | Configuration for Lean's `lake comparator`: the theorem and the three permitted axioms |
| [`formalization.yaml`](formalization.yaml) | Registry metadata (format v0.4 of the Mathlib Initiative) |

The Lake project is the repository's `lean/` folder (Lean 4.37.0, Mathlib `863b4fa`), where these
files form the library `Palomar`. It is not a default target, because the Challenge ends in
`sorry`. In this project the result is ledger record `R-053`.

## Statement and fidelity

The lengths are natural numbers with `a² + b² = d²`, `a² + c² = e²`, `b² + c² = f²` and
`a² + b² + c² = g²`, written as the list `[a, b, c, d, e, f, g]` and counted by position. "Two
others divisible by 5" becomes "at least three of the seven are divisible by 5", which is the same
thing, since a length divisible by 25 is divisible by 5. The paper assumes positive lengths; the
formal statement does not need this, so it is slightly more general.

## Proof

A square is 0, 1 or 4 modulo 5 and, when divisible by 5, 0, 25 or 100 modulo 125. A finite check
over these residues (`decide +kernel`) shows that the seven squares cannot avoid both conclusions.
The facts `125 ∣ n² ↔ 25 ∣ n` and `25 ∣ n² ↔ 5 ∣ n` carry the result from the squares to the
lengths. Only Lean's standard axioms are used.

## Checking it

```bash
cd lean
lake exe cache get
lake build Palomar
```

`lake comparator` (bundled with the toolchain) then checks that the Solution proves exactly the
Challenge's statement; locally it was run with the con-ron, nanoda and Lean kernels, and all three
accepted the proof. The Challenge imports `Mathlib.Data.Nat.Prime.Basic` so that its statement
elaborates with the same decidability instances as the proof.

## Role of AI

AI agents wrote the proof. A Google Antigravity agent wrote the first draft for the
formal-conjectures repository (it was not submitted there). Claude (Anthropic, Claude Opus 5.5)
ported it to this project's pins and to the Lean module system, checked the statement against the
paper, wrote the Challenge and ran the comparator. The project's maintainer chose the result,
directed the work and approved the submission. No human wrote proof code, and the statement
check is the agent's and the maintainer's own (`review.status: self-assessed`).
