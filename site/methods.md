---
layout: page
title: How the tests work
permalink: /methods.html
---

Each fiber comes with a few elliptic curves, a kind of curve studied in number theory. If one of
them has no "extra" points (rank 0), the fiber holds no perfect cuboid. Every test below is a
way of proving that. The words in *italics* are explained in the [glossary](glossary.html).

## Where the fibers come from

On each face of a box, two edges and the diagonal across it form a right triangle with
whole-number sides. An ancient formula, Euclid's, describes every such triangle by a pair of
whole numbers, m and n, so the box itself fixes them. Peschmann's master-tuple reduction sorts the
possible perfect cuboids into fibers, one for each allowed pair (m, n), and gives each fiber its
curves; that sorting and the algebraic face-exclusion, curve-equivalence, covering-class, and
`E_tr` trace-curve reductions are now machine-checked in Lean 4 (results R-039, R-040, R-041 and R-043).

## The tests, in the order they are tried

1. **The factor curves.** Each fiber has five curves built directly from m and n. A standard
   computer method, *2-descent*, gives an upper limit on a curve's rank; a limit of 0 proves
   rank 0 and empties the fiber.
2. **Isogenous curves.** Some curves are linked to others by an *isogeny*, which guarantees the
   same rank. If 2-descent works on a linked curve, it settles the original one.
3. **Covering curves.** A perfect cuboid in the fiber would give a point on each factor curve,
   and these points would have to fit together in a restricted way. Three further curves per
   fiber, the covering curves, keep track of how they fit; 2-descent on them, done with care about
   which of several related forms is the right one, empties more fibers.
4. **Certified L-values.** A number computed from a curve, its *L-value*, proves rank 0 when it is
   not zero (a theorem of Gross, Zagier and Kolyvagin). The computation carries a guaranteed
   error bound, so "not zero" is certain rather than just very likely. The largest of these sums
   need billions of terms.
5. **Quadratic Chabauty.** When every curve of a fiber has extra points, rank 0 cannot be proved.
   This method still finds every point that could come from a perfect cuboid, using numbers
   measured in a different way (p-adic numbers), and shows that none does. Each step comes with a
   proof that no solution was missed.
6. **Magma descent (conditional).** A stronger form of 2-descent, run in the closed-source Magma
   system. Its results are labelled conditional: they hold only if Magma's computation is
   correct, because its code cannot be inspected.

## How the results are checked

- Every computation can be rerun from the data and scripts in the
  [repository](https://github.com/AtmanInfinity/PerfectCuboid), with the exact commands in
  [docs/reproduce.md](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/docs/reproduce.md).
- Results are checked by a second AI agent before they are published, and each result records
  which agents produced and checked it.
- Classical facts about perfect cuboids and the core algebraic fiber and covering reductions
  (R-039, R-040, R-041, R-043) are proved in Lean, a program that checks proofs line by line.

The precise mathematics of each test is in the project's
[mathematical notes](https://github.com/AtmanInfinity/PerfectCuboid/tree/main/docs/math).
