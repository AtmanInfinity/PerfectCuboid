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
At the end of each band, run the read-only congruence and clustering scan
(`python3 tools/pattern_scan.py`; see [reproduce.md](reproduce.md)) to surface candidate infinite-family
patterns.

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
| W1 | **Band 2–100 re-proof** (2,016 / 2,040 done; 24 in `not_reproved_m2_100.csv`, all from Cipollini) | in progress | `R-045` closed `(40,1)`, `(61,14)`, `(79,58)`, `(83,54)`, and `(87,28)` via `ellisomat` rank-(1,1) discovery, Magma `TwoDescent + FourDescent` on 2-isogenous curves, and `p = 19` sieve. Remaining: `(28,27)` (blocked by 4 non-cuboid rational points at `x = ±48577/17` on `X_pm`), `(84,47)` (undecided rank `(0,2)`, `L ≈ 0`), and 22 needing a method beyond covering-curve QC (6 of which have `e2a = e2b = (1,1)` with `BiellipticQC` timed at 55 s for 20 disks on `(38,23)`) |
| W2 | **Band 101–200** (5,861 / 6,116 done; 255 open: 45 in 101–150, 210 in 151–200) | in progress | `R-042` settled 28 of 32 ready `151–200` fibers (4 left open with small survivor counts); next: race Magma `TwoDescent + FourDescent` on 2-isogenous curves + `ratpoints` on the remaining 139 eligible `151–200` covering-QC candidates |
| W3 | **Band 201–300** (4,268 / 4,551 for m ≤ 250; 283 open; 5,574 with m > 250 not started) | in progress | `R-042` settled 21 of 24 ready `201–250` fibers (3 left open); next: finish the 48 remaining large L-value jobs (`lcert_c18_large_jobs_m151_250.csv`), race Magma `TwoDescent + FourDescent` on 2-isogenous curves + `ratpoints` on the remaining 185 eligible `201–250` candidates, and start initial screens on 251–300 |
| M3 | Independent checks of ledger results | in progress | Independent review of `R-037`–`R-046` and `src/descent_cert.py` |
| M4 | Formalize the fiber reductions in Lean 4 | in progress | `R-039` (`MasterTupleReduction.lean`), `R-040` (`FaceExclusion.lean`, `CurveEquivalences.lean`), `R-041` (`CoveringExclusions.lean`), and `R-043` (`TraceCurve.lean`) proved; next: two-modulus / primitivity necessary conditions |
| M5 | Formalize a Lean 4 proof closing an individual fiber | open (side development) | Indexed in [`docs/side-developments.md`](side-developments.md). Target an elementary rank-0 2-isogeny-descent fiber first (e.g. `(2,1)` with `E_3: y^2 = x(x-9)(x+16)` or `E_uv: y^2 = x(x+9)(x+16)`), linking `MasterTupleReduction.lean` and a self-contained `src/descent_cert.py`-style 2-isogeny descent certificate to prove `¬∃` primitive perfect cuboid on that fiber with standard axioms only (`propext`, `Classical.choice`, `Quot.sound`) |
| F-A | Collect the Lean proofs into one library | in progress | Keep every new proof self-contained in `lean/PerfectCuboid/` with `#print axioms` and Golden Library referee/mutation tests |
| ETG | **Euclidean tensor geometry (ETG)** scoping & watch | watch (low priority) | Initial scoping done in [`reports/literature/2026-12-27-euclidean-tensor-geometry.md`](../reports/literature/2026-12-27-euclidean-tensor-geometry.md) (`openai2026etg`, precursor to `openai2026atg`; no direct Diophantine content). Re-check only if a human-reviewed exposition (`arXiv:2612.34058` or follow-up) produces a concrete non-asymptotic inequality |
| M1 | The 1,355 fibers with m ≤ 150 left undecided by 2-descent (L-value test) | done | Certified in `R-010`, `R-011` |

## Future (separate) research targets

Distinct future research tracks tracked separately from the perfect cuboid fiber census:

- **Semiprimes** — separate future research target (outside the perfect cuboid program).
- **"Vibe proving" and "vibe mathing"** — separate future research target examining AI-assisted informal and formal proof workflows, trust boundaries, axiom leakage, and verification failure modes.

## Conventions

Formats, file layout, commit messages and writing rules are in [conventions/](conventions/README.md).
