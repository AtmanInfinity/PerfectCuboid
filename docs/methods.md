# Methods register

Every method tried or proposed for the open fibers, by any agent, with what has been checked and
what comes next. A method's results count only after the gates in
[conventions/code.md](conventions/code.md#gates-before-a-fiber-counts-as-excluded) pass. Reviews
are recorded in the ledger's `checked_by`, but they never block anything
([conventions/reviews.md](conventions/reviews.md)). Updated 2026-12-28.

Status words: **in use** (gates passed, results in the ledger); **conditional** (in the ledger with
status `CONDITIONAL`); **queued** (next test named); **screened** (tried, settles nothing alone);
**withdrawn** (a gate failed).

## Rank zero

| Method | From | Status | Evidence or next test |
| --- | --- | --- | --- |
| 2-descent on the five factor curves and their isogenous curves | Claude | in use | R-013, R-015 |
| Certified L(E, 1) ≠ 0 (`src/lcert`) | Claude | in use | R-016, R-020, R-021, R-025, R-027–R-031, R-033, R-035–R-038; exact bounds and underflow guard; `smalljac` (`sjgen.c`) extends sums past 10⁹ terms |
| Covering-class sieve with E_+, E_- and the trace curve E_tr | Neon (Antigravity) | in use | R-020, R-026, R-035; formal review 2026-12-21 |
| Anti-trace curve E_tr^(−1) | Neon | in use, settles none | Cycle 14; argument checked, no curve of rank 0 among the 423 fibers |
| PARI-free 2-Selmer certificates (`src/descent_cert.py`) | Neon | in use as a second implementation | 178 of R-020's fibers; **queued:** an independent review of the certificate checker |
| Rank 0 of E_VW through its isogeny class | Claude, cycle 30 (interim) | unconditional | 110 fibers in 101–300: `src/isogeny_rank.py` now tries E_VW (= E_3); ellrank bound 0 on an isogenous curve with full rational 2-torsion (no class group: PARI 2.19.1 `ellrank.c` calls `Buchall` only for an irreducible 2-division cubic), E_VW torsion 4; re-checked by the main gate (`gate_vw.py`). The four fibers whose bound uses a curve with one rational 2-torsion point, (214, 13), (250, 167), (269, 2), (293, 24), count by certified L(E_VW, 1) ≠ 0 (`src/lcert_census.py`, `data/lvalues/lcert_vw_c30_*.csv`); (214, 13) and (269, 2) also have class-group certificates (Q(i), h = 1). Needs a ledger record |
| Higher 2-power isogeny descent (Magma) | Cipollini's method; run by Claude | conditional | R-022; LMFDB known-answer test (32 of 32 curves match), controls, isogenous-curve check; certified L-values and covering QC agree on 12 of its 16 new fibers; 4 rest on Magma alone |
| Lean formalization of algebraic reductions & rank-zero certificates | Antigravity / research report | **in use** (reductions); queued (rank-0) | `R-039` (`MasterTupleReduction.lean`), `R-040` (`FaceExclusion.lean`, `CurveEquivalences.lean`), `R-041` (`CoveringExclusions.lean`), and `R-043` (`TraceCurve.lean`) kernel-checked in Lean 4.37.0; next: two-modulus / primitivity necessary conditions. Per-fiber rank-0 certificates remain long-term (`[yachi2026]`) |

## Rank one and two (p-adic and sieve methods)

| Method | From | Status | Evidence or next test |
| --- | --- | --- | --- |
| Proved covering bielliptic quadratic Chabauty (`src/covering_qc_proved.py`, `src/covering_qc_series.py`, `src/covering_qc_localsets.py`) | Neon (prototype), Claude (proved rebuild), ChatGPT (reviews) | **in use** | `R-032`, `R-034`, `R-037`, `R-042`, `R-044`, `R-045` (168 fibers excluded: 69 in 101–150, 49 in 151–250, 50 in 2–100); replaces withdrawn `R-019` prototype (`src/covering_qc.py`); explicit root-count tail bounds and Theorem 2.1′ local sets confirmed in review. **Next:** race Magma `TwoDescent + FourDescent` on 2-isogenous curves + `ratpoints` on the remaining 139 (`151–200`) and 185 (`201–250`) eligible candidates; add proved minimal-model local-height bounds to `src/bielliptic_qc.py` for the 6 remaining `E_2a`/`E_2b` rank-(1,1) `m ≤ 100` fibers |
| Unified X = T² quadratic Chabauty (`src/t2_qc.py`; proved rebuild `src/t2_qc_proved.py`, `src/t2_qc_series.py`, `src/t2_targets.py`) | Neon (prototype), Claude (proved rebuild) | **in use** (cycle 30, interim) | Prototype withdrawn with `R-019`. Cycle 30 reran all 303 excluding rows counted in cycles 26–29 with proved root counts ([note](math/t2-qc-root-counts.md)) and corrected one bad-prime target set (I_n, n ≥ 4, at q \| U² − V²; 22 rows rerun with it): all 303 still excluded (`t2_qc_proved_c30_m2_300.csv`, `t2_qc_proved_c30fix_m2_300.csv`); `R-047`, `R-048` |
| Cross-curve and dual quadratic Chabauty (`src/cross_qc.py`; proved rebuild `src/cross_qc_proved.py`, `src/cross_qc_series.py`) | Neon (prototype), Claude (proved rebuild) | **in use** (cycle 30, interim) | The prototype's root counts were unproved. Cycle 30 reran the 31 excluding rows with proved counts ([note](math/cross-qc-root-counts.md)): 29 excluded at their own settings, (131, 96) with a longer sieve (`--ell-max 60000`); (32, 15) `cross_2b` is not excluded; `R-047`, `R-048` |
| Quadratic Chabauty on the genus-2 quotient H of `E_2a × E_2b` (`src/h_qc.py`, `src/h_qc_localsets.py`) | Claude (cycle 30) | **in use** (cycle 30, interim) | [Note](math/h-quotient-qc.md); proved root counts, Bianchi's Example 6.3 as positive control. Settles (32, 15) at p = 19, 43, 59 and (246, 161) at p = 43; sampled q-adic points stay inside every target set; `R-047`, `R-048` |
| Fisher's Θ₄ pairing for rank 0 (`src/fisher_theta4.py`) | [fisher2015]; Claude (cycle 30) | **in use** (cycle 30, interim) | Exact check of a certificate (`data/census/fisher_theta4_c30_*`), replayed with a second 4-covering: `e_tr` of (65, 12) has rank 0, replacing the Magma-conditional re-proof; `R-047` |
| Pair quadratic Chabauty with a written tail bound and a boundary-disk argument | Luna (ChatGPT), off-repository cycles 22–28 | **queued: highest priority for non-covering-QC fibers** | Cycle 28 gives a conditional exclusion of (147, 4) with an explicit coefficient bound, which gate 4 asks for. Saved checks replayed (Cycle 16); inputs checked, see [the partial audit](../reports/literature/2026-12-21-audit-off-repository-147-4.md). Needed for the 22 fibers in `not_reproved_m2_100.csv` without a rank-1 covering curve and the remaining open fibers in 101–150 |
| Mordell–Weil sieve | standard [bruinstoll2010] | **in use** | Integrated into `src/covering_qc_proved.py` (`R-032`, `R-034`, `R-037`, `R-042`, `R-044`, `R-045`) |
| Saturation and a conditional height bound for (149, 18) | Luna, cycles 73–77 | screened | Conditional on full generation; (149, 18) is now excluded unconditionally by R-025 |
| Projective-image sieve, B-map Selmer and direct-quotient restrictions, prime-factor obstructions, local tests on 27 quartics | Luna, cycles 29–56 | screened | Branch restrictions only; no exclusion claimed by their author. Kept in the off-repository archive |
| Constraint register (`constraint_register.py`, proposed patch to `fiber_status.py`) | Luna | queued | Review before adopting: it changes no count, but adds a second record of assumptions |
| Concordant-form route; rank-one height sieve; 8-descent | Cipollini [cipollini2026] | queued | Not yet tried on m > 100 |
| Geometric quadratic Chabauty on the genus-3 quotients `D_U`, `D_V`, `D_W` of the fiber curve (Jacobian factors `E_X × E_A × E_B`) | research report 2026-12-28, after [edixhovenlido2023], [duquerosero2023] | queued | Needs total rank ≤ 4 on one `D_X`; 184 of the 662 fibers with m > 100 open at v0.8.0 qualified by rank bounds ([report](../reports/literature/2026-12-28-family-wide-exclusion-methods.md)). First: prove the decompositions (explicit maps), then reproduce a published hyperelliptic example |
| 6-, 8- and 12-descent for generators of large height | research report 2026-12-28, after [fisher2008] | queued | Magma only; 3-descent class groups exceed the calculator's 300 s; try on the rank-1 curves still without generators |
| Dem'yanenko–Manin on fibers with two Q-isogenous quotient curves | research report 2026-12-28, after [hernandez2026] | queued | Needs the current cycle's count of curve coincidences; cheap when the common curve has rank 1 |

## Other screens

| Method | From | Status | Evidence |
| --- | --- | --- | --- |
| Twenty structural methods N01–N20 (tropical, automata, matroids, SOS, and others) | Neon, Cycle 11 | screened | `src/method_screen.py`, `reports/cycles/cycle-11.md`; none gives an obstruction on its own |
| Block-universe relativity, Minkowski null-cone Lorentz boosts, and alternative Stoll–Testa fibrations ($R_3$, Type III split rank-$4$) | Orchestrator Gemini Neon & Codex (GPT-6 Luna), 2026-12-26 | screened (`R-046` for 8 $R_3$ ratios) | [`reports/literature/2026-12-26-block-universe-and-lorentz-geometry.md`](../reports/literature/2026-12-26-block-universe-and-lorentz-geometry.md), [`reports/literature/2026-12-26-opposite-edge-certificates.md`](../reports/literature/2026-12-26-opposite-edge-certificates.md), `tests/test_lorentz_cuboid_analysis.py`, `tests/test_opposite_edge_certificates.py`; zero nonzero rational boosts preserve $I(\overline{S})$, Type III has generic rank $\ge 1$, $\operatorname{Br}_1(S)/\operatorname{Br}(\mathbb{Q}) = 0$; $R_3$ excludes 8 opposite-edge ratios (`R-046`, 0 canonical `(m,n)` fibers closed) |

## Search and proof automation

From the review of 2026-12-25 (`reports/literature/2026-12-25-ai-search-and-proving.md`). These are
tools for finding or checking; any fiber they help settle still passes the gates above.

| Method | From | Status | Evidence or next test |
| --- | --- | --- | --- |
| Lean built-in automation sweep (`omega`, `decide`, `grind`, `linear_combination`, Aesop) over necessary-condition lemmas | research report | **in progress** | Step 1 done: an exhaustive residue scan (`src/modular_scan.py`, `data/conditions/modular_scan_q1000.jsonl`) finds conditions mod q only for q = 2, 3, 5, 7, 11, 13, 17, 19, 29 and 37 among the primes up to 997 and the prime powers up to 150, all already proved in `lean/PerfectCuboid/` by `decide +kernel`; so no new divisibility lemma of this kind exists in that range. Next: conditions that combine two moduli, or that use primitivity (as `Sixteen.lean` does), each closed by the built-in tactics |
| Exact strategy search for the open fibers (which covering curve, Chabauty prime and sieve to try, in which order) | research report, after FunSearch [romeraparedes2024] and [gideoni2026] | **queued (second)** | Evaluator: the existing certified pipeline under a time limit; score: fibers certified per CPU-hour; tuned on settled fibers, then run on the open ones; no language model at first |
| Bounded-degree hunt for curves of genus ≤ 1 on the cuboid surface | research report; open question in [stolltesta2010] | **queued (third)** | Exact evaluator in PARI/GP: polynomial identities, genus of the remaining condition, rank when genus 1; must first reproduce van Luijk's conics and genus-1 curves [vanluijk2000]; expected outcome a documented negative result |
| Monsky-matrix 2-descent theorems for infinite families of fibers | research report 2026-12-28, after [das2026], [dasmondal2026], [mokrani2020] | queued | Direction 2 of `docs/program.md`; settles no census fiber; start from the patterns of fibers settled by 2-descent (`tools/pattern_scan.py`) |
| Symbolic regression and conjecture mining on fiber data | research report | parked | Heuristics only; reconsider after the three items above |
| Evolving polynomial families that satisfy all conditions identically ("symbolic progression") | proposal of 2026-12-25 | rejected as a primary goal | Ruled out for two parameters and tightly constrained for one by [vanluijk2000], [stolltesta2010], [freitagsalvatimanni2016]; survives only as the curve hunt above |
| LLM program evolution (OpenEvolve, ShinkaEvolve) or open-weight provers on top of the above | research report | parked | Needs many model calls or a GPU; only after the exact versions show where a language model would help |
