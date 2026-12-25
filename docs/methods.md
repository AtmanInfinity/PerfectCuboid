# Methods register

Every method tried or proposed for the open fibers, by any agent, with what has been checked and
what comes next. A method's results count only after the gates in
[conventions/code.md](conventions/code.md#gates-before-a-fiber-counts-as-excluded) pass. Reviews
are recorded in the ledger's `checked_by`, but they never block anything
([conventions/reviews.md](conventions/reviews.md)). Updated 2026-12-25.

Status words: **in use** (gates passed, results in the ledger); **conditional** (in the ledger with
status `CONDITIONAL`); **queued** (next test named); **screened** (tried, settles nothing alone);
**withdrawn** (a gate failed).

## Rank zero

| Method | From | Status | Evidence or next test |
| --- | --- | --- | --- |
| 2-descent on the five factor curves and their isogenous curves | Claude | in use | R-013, R-015 |
| Certified L(E, 1) ≠ 0 (`src/lcert`) | Claude | in use | R-016, R-020, R-021, R-025; exact bounds and underflow guard since the review of 2026-12-22; curves needing more than 10⁹ terms (6 of the 125 open-fiber candidates) are out of reach |
| Covering-class sieve with E_+, E_- and the trace curve E_tr | Neon (Antigravity) | in use | R-020; formal review 2026-12-21 |
| Anti-trace curve E_tr^(−1) | Neon | in use, settles none | Cycle 14; argument checked, no curve of rank 0 among the 423 fibers |
| PARI-free 2-Selmer certificates (`src/descent_cert.py`) | Neon | in use as a second implementation | 178 of R-020's fibers; **queued:** an independent review of the certificate checker |
| Higher 2-power isogeny descent (Magma) | Cipollini's method; run by Claude | conditional | R-022; LMFDB known-answer test (32 of 32 curves match), controls, isogenous-curve check; certified L-values (R-025, R-029) agree on 6 of its 16 new fibers; 10 rest on Magma alone |
| Lean check of rank-zero certificates | research report | queued, long term | First-descent certificates have been kernel-checked elsewhere for small fibers [yachi2026], at a cost of several GB of memory per fiber; higher descents and the L-value route need results (modularity, Kolyvagin) not in Mathlib |

## Rank one and two (p-adic and sieve methods)

| Method | From | Status | Evidence or next test |
| --- | --- | --- | --- |
| Covering bielliptic quadratic Chabauty (`src/covering_qc.py`) | Neon | withdrawn | R-019: root counts not proved complete; local-height set wrong at q = 17 on (107, 84). **Queued:** rebuild under gate 4 |
| Unified X = T² quadratic Chabauty (`src/t2_qc.py`) | Neon | withdrawn | Same root finder as above. **Queued** with it |
| Cross-curve and dual quadratic Chabauty (`src/cross_qc.py`) | Neon | not counted | Same root finder; 2026-12-21 data kept as exploratory. **Queued** with it |
| Pair quadratic Chabauty with a written tail bound and a boundary-disk argument | Luna (ChatGPT), off-repository cycles 22–28 | **queued: highest priority** | Cycle 28 gives a conditional exclusion of (147, 4) with an explicit coefficient bound, which gate 4 asks for. Saved checks replayed (Cycle 16); inputs checked, see [the partial audit](../reports/literature/2026-12-21-audit-off-repository-147-4.md). Next: bad-prime local heights as a set, the coefficient bound, the boundary argument, positive controls [bianchi2020], [bdhs2024] |
| Mordell–Weil sieve | standard [bruinstoll2010] | queued | With the rebuilt Chabauty layer |
| Saturation and a conditional height bound for (149, 18) | Luna, cycles 73–77 | screened | Conditional on full generation; (149, 18) is now excluded unconditionally by R-025 |
| Projective-image sieve, B-map Selmer and direct-quotient restrictions, prime-factor obstructions, local tests on 27 quartics | Luna, cycles 29–56 | screened | Branch restrictions only; no exclusion claimed by their author. Kept in the off-repository archive |
| Constraint register (`constraint_register.py`, proposed patch to `fiber_status.py`) | Luna | queued | Review before adopting: it changes no count, but adds a second record of assumptions |
| Concordant-form route; rank-one height sieve; 8-descent | Cipollini [cipollini2026] | queued | Not yet tried on m > 100 |

## Other screens

| Method | From | Status | Evidence |
| --- | --- | --- | --- |
| Twenty structural methods N01–N20 (tropical, automata, matroids, SOS, and others) | Neon, Cycle 11 | screened | `src/method_screen.py`, `reports/cycles/cycle-11.md`; none gives an obstruction on its own |

## Search and proof automation

From the review of 2026-12-25 (`reports/literature/2026-12-25-ai-search-and-proving.md`). These are
tools for finding or checking; any fiber they help settle still passes the gates above.

| Method | From | Status | Evidence or next test |
| --- | --- | --- | --- |
| Lean built-in automation sweep (`omega`, `decide`, `grind`, `linear_combination`, Aesop) over necessary-condition lemmas | research report | **in progress** | Step 1 done: an exhaustive residue scan (`src/modular_scan.py`, `data/conditions/modular_scan_q1000.jsonl`) finds conditions mod q only for q = 2, 3, 5, 7, 11, 13, 17, 19, 29 and 37 among the primes up to 997 and the prime powers up to 150, all already proved in `lean/PerfectCuboid/` by `decide +kernel`; so no new divisibility lemma of this kind exists in that range. Next: conditions that combine two moduli, or that use primitivity (as `Sixteen.lean` does), each closed by the built-in tactics |
| Exact strategy search for the open fibers (which covering curve, Chabauty prime and sieve to try, in which order) | research report, after FunSearch [romeraparedes2024] and [gideoni2026] | **queued (second)** | Evaluator: the existing certified pipeline under a time limit; score: fibers certified per CPU-hour; tuned on settled fibers, then run on the open ones; no language model at first |
| Bounded-degree hunt for curves of genus ≤ 1 on the cuboid surface | research report; open question in [stolltesta2010] | **queued (third)** | Exact evaluator in PARI/GP: polynomial identities, genus of the remaining condition, rank when genus 1; must first reproduce van Luijk's conics and genus-1 curves [vanluijk2000]; expected outcome a documented negative result |
| Symbolic regression and conjecture mining on fiber data | research report | parked | Heuristics only; reconsider after the three items above |
| Evolving polynomial families that satisfy all conditions identically ("symbolic progression") | proposal of 2026-12-25 | rejected as a primary goal | Ruled out for two parameters and tightly constrained for one by [vanluijk2000], [stolltesta2010], [freitagsalvatimanni2016]; survives only as the curve hunt above |
| LLM program evolution (OpenEvolve, ShinkaEvolve) or open-weight provers on top of the above | research report | parked | Needs many model calls or a GPU; only after the exact versions show where a language model would help |
