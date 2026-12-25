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

1. **Every fiber in a range.** Settle each admissible fiber band by band, using the verified curves
   and methods tracked in the [methods register](methods.md) (and re-proving the m ≤ 100 fibers
   settled by Peschmann [peschmann2026b] and Cipollini [cipollini2026] with the project's own code).
2. **Infinitely many fibers at once.** Look for a theorem that rules out perfect cuboids on an
   infinite family of fibers, guided by patterns in the per-fiber data, and formalize the core
   reductions in Lean 4.

The table below is the project's single canonical work queue (method status lives in
[docs/methods.md](methods.md); tool and upstream side projects live in
[docs/side-developments.md](side-developments.md)). When multiple machines or agents work in
parallel, assign disjoint bands or tracks from this table:

| ID | Track | Status | Next action |
| --- | --- | --- | --- |
| W1 | **Band 2–100 re-proof** (2,009 / 2,040 done; 31 in `not_reproved_m2_100.csv`, all from Cipollini) | in progress | 31-fiber triage done: 6 with two rank-1 covering quotients (4 with generators ready for further primes, 2 needing huge-height generators), 3 undecided ranks (`(40,1)`, `(84,47)`, `(87,28)` after `(67,20)` resolved to rank 2), and 22 needing a method beyond covering-curve QC (proved pair QC or higher descent) |
| W2 | **Band 101–200** (5,833 / 6,116 done; 283 open: 45 in 101–150, 238 in 151–200) | in progress | Rank-1 scan on 151–200 done (`rank1_scan_m151_200.jsonl`: 171 / 238 eligible; 32 already have both `ellrank` generators, 59 need 1, 80 need 2); next: run `covering_qc_proved.py` on the 32 ready fibers and race Magma + `ratpoints` on the remaining 139 |
| W3 | **Band 201–300** (4,247 / 4,551 for m ≤ 250; 304 open; 5,574 with m > 250 not started) | in progress | Rank-1 scan on 201–250 done (`rank1_scan_m201_250.jsonl`: 209 / 304 eligible; 24 already have both `ellrank` generators, 79 need 1, 106 need 2); finish the 48 remaining large L-value jobs (`lcert_c18_large_jobs_m151_250.csv`), run `covering_qc_proved.py` on the 24 ready fibers, and start initial screens on 251–300 |
| M3 | Independent checks of ledger results | in progress | Independent review of `R-037`–`R-041` and `src/descent_cert.py` |
| M4 | Formalize the fiber reductions in Lean 4 | in progress | `R-039` (`MasterTupleReduction.lean`), `R-040` (`FaceExclusion.lean`, `CurveEquivalences.lean`), and `R-041` (`CoveringExclusions.lean`) proved; next: trace-curve (`E_tr`) algebraic reduction and two-modulus / primitivity necessary conditions |
| F-A | Collect the Lean proofs into one library | in progress | Keep every new proof self-contained in `lean/PerfectCuboid/` with `#print axioms` and Golden Library referee/mutation tests |
| M1 | The 1,355 fibers with m ≤ 150 left undecided by 2-descent (L-value test) | done | Certified in `R-010`, `R-011` |

## Conventions

Formats, file layout, commit messages and writing rules are in [conventions/](conventions/README.md).
