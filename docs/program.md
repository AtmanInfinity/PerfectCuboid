# Does a Perfect Cuboid Exist? How the project works

## Aim

Work toward settling whether a perfect cuboid exists, and publish each verified step.

A perfect cuboid is a triple of positive integers (a, b, c) with

- a² + b² = d², a² + c² = e², b² + c² = f² (whole-number face diagonals), and
- a² + b² + c² = g² (whole-number space diagonal).

A triple that satisfies only the first three equations is an **Euler brick**.

## How the work is done

The research, computation, proofs and writing are produced by AI agents. Each result records
which agent produced it and which agents checked it. Results are accepted on the strength of checks anyone can repeat:

- a result is called **proved** only when Lean's kernel accepts its proof;
- a **computed** result comes with its data and its script, so it can be rerun;
- an **independent check** means a different agent, or a different method, reached the same answer;
- every result carries a status tag, and results inherit the weakest tag of what they depend on.

Long computations save each result as they go, so they can resume after an interruption.

## Status tags

Every result in [results/ledger.json](../results/ledger.json) has exactly one tag.

| Tag | Meaning |
| --- | --- |
| `PROVED-LEAN` | Proved in Lean 4; the kernel accepts it with standard axioms only |
| `PROVED-PEER` | Proved in peer-reviewed literature; not yet formalized here |
| `PROVED-PREPRINT` | Proved in a preprint that is not yet peer reviewed |
| `COMPUTATIONAL` | Established by a reproducible computation (data included) |
| `CONDITIONAL` | True if a named conjecture or unformalized result holds |
| `CLAIMED-UNVERIFIED` | Claimed by someone; not yet checked |
| `CLAIMED-DISPUTED` | Claimed, but with known objections |
| `GAP-FOUND` | Checked and found to contain an error |

## Work cycles

The project runs in cycles. Each cycle takes the next open item below, checks `HEAD` and existing
cycle numbers first, does the work, verifies it, and ends with a sequentially numbered report in
[reports/cycles/](../reports/cycles/) following [conventions/reports.md](conventions/reports.md).

## Open work

Two directions, pursued with equal weight:

1. **Every fiber in a range.** Settle each admissible fiber with 101 ≤ m ≤ 150, one by one,
   using several curves attached to the fiber and, for the hardest fibers, the methods of
   Cipollini (arXiv:2609.14526), a preprint that reports settling the range m ≤ 100.
   Progress (bands of 100): 101–200, 5,833 of 6,116 fibers excluded, 283 open (279 if the Magma
   computations of R-022 are correct); 201–300, 4,247 of the 4,551 with m ≤ 250 excluded, 304 open,
   the rest not started; m ≤ 100, 2,009 of 2,040 re-proved with the project's own code (R-037).
2. **Infinitely many fibers at once.** Look for a theorem that rules out perfect cuboids on an
   infinite family of fibers, guided by patterns in the per-fiber data.

Both use established methods and, where the evidence supports it, new ones. Every method tried or
proposed, with its review status and next test, is in the [methods register](methods.md). Earlier items:

| ID | Item | Status |
| --- | --- | --- |
| M1 | The 1,355 fibers with m ≤ 150 left undecided by 2-descent (L-value test) | done: 1,150 indicated, 205 open; L-values now certified (see R-010, R-011) |
| M3 | Independent checks of the fiber results | in progress |
| M4 | Formalize the fiber method in Lean | not started |
| F-A | Collect the Lean proofs into one library | in progress |

## Conventions

Formats, file layout, commit messages and writing rules are in [conventions/](conventions/README.md).
