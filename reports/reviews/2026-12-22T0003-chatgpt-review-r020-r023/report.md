# Perfect Cuboid external review

Review completed at **2026-12-22T00:03-0500** (America/New_York). Review started at **2026-12-21T23:29:38-05:00**.

## Review conditions

ChatGPT Work Mode, agent interface. The user reported the model selector as **6 Luna** and the effort setting as **Extra High**. A separate model release or build was not shown. Project instructions, available tools and conversation memory were active. The findings below use the supplied snapshot and the checks described here.

Tools used included local file reading and Python execution [python2026, interpreter], SymPy [sympy2025, symbolic tests], GCC [gcc2026, C compilation], JSON Schema validation [jsonschema2026, response validation], web search and page reading, and the Magma online calculator [magma2026a, calculator]. Magma displayed V2.30-1. The review was read-only with respect to the repository.

I opened and hashed all 52 files listed in the request. I read the relevant code and arguments and inspected the data used in the checks. I did not read every file line by line, so `read_all_files` is false. The archive comment matches the requested commit, and all 52 file hashes and the supplied package checksums match. A ZIP comment does not authenticate a Git commit. The public commit was not independently authenticated. See `evidence/archive-check.json`.

## Findings

| Claim | Verdict | Main limit |
| --- | --- | --- |
| R-020 | unclear | Sieve replay matches, but the full rank-zero and L-value claims were not independently established. |
| R-021 | disputed | Small numerical sums do not prove exact vanishing or analytic rank at least 2. The two nonzero certificates remain incompletely checked. |
| R-022 | disputed | The 19 zero bounds replayed successfully, but the claim overstates the earlier PARI bounds for at least one test curve. |
| R-023 | unclear | Counts and sampled torsion agree. A different descent method checked the sampled rank-zero cases, but I did not rerun PARI's exact `ellrank` outputs. |

### R-020

I ran `verify_covering_classes` on all 423 fibers. The five reported sieve fields matched every stored row and `other_classes` was zero throughout. This replays the project's implementation. It does not independently prove the whole local-image algorithm. I also ran four exact identity and boundary tests, including the symbolic trace resultants, using SymPy 1.14.0 [sympy2025, selected tests in `tests/test_covering_census.py`]. The tests passed. I compared the code's roots with the formulas in the written argument for all 423 fibers and four models. An independent trial-division computation of the squarefree part of 2UV gave 1,692 matches, including the negative twist. See `evidence/covering-models.json` and `evidence/identity-tests.json`.

The written argument [perfectcuboid2026, `docs/math/covering-exclusions.md` §§2–4] explains why excluding the identity and infinity classes using rank and torsion would rule out a positive cuboid. I checked the listed algebraic tests and the model formulas, including the trace twist. I did not independently reprove the entire global argument or its positive-witness local-solubility machinery. The rank-zero and torsion hypotheses are essential. A zero count of other classes alone does not exclude every rational point.

The stored rank-zero flags give 139 plus, 117 minus and 153 trace fibers. Their union is 292, with 82 trace-only. The PARI-free flags cover 178 distinct fibers. I regenerated and verified all 215 flagged curve certificates with the project's positive-witness code [perfectcuboid2026, `src/descent_cert.py`]. This is a replay of that implementation. I did not independently rerun PARI on the remaining fibers or the three extra long L-value sums. The aggregation through `src/fiber_status.py` gives 2,414 settled and 128 open out of 2,542. See `evidence/pf-replay.json`, `evidence/r020-rank-counts.json` and `evidence/counts.json`.

Prior work overlaps the approach. Cipollini [cipollini2026, abstract] reports a bounded-fiber result using rank-zero and covering arguments. Peschmann [peschmann2026, abstract] reports a torsion-intersection approach on 1,072 fibers. I read the abstracts, not the full proofs, and did not establish that either contains these exact 423-fiber computations.

### R-021

I recomputed candidate selection from the stored tables. There were 170 eligible rows before removing 45 previously run rows, leaving 125. The 82 saved results contain two certified flags and 80 uncertified sums with absolute value below 10^-4. See `evidence/metadata-check.json`.

Magma independently returned root number +1 and conductors 564156560289315 and 2510854705336278 for the two models. Both are below 2^64. The full `Evaluate(LSeries(E),1)` attempts failed with a server error. I therefore cannot confirm either complete numerical L-value from this independent calculation. The inputs and partial checks are in `evidence/lvalue-check.json` and the manual transcription in `evidence/magma-lvalue-log.json`.

I bounded π and the square root with rational arithmetic, then bounded exp by alternating series to determine the dyadic q floor. For the two conductors the floors are 9223369596967757026 and 9223370880319785024. A rational lower bound for -log(q_h) and a positive exponential series give tail upper bounds agreeing with the archived values to the displayed precision. The general tail inequality follows from |a_n| ≤ 2n and a geometric series [perfectcuboid2026, `docs/math/certified-l-values.md`]. I inspected the C rounding argument and its checks for long-double precision and rounding mode. I did not formally verify the floating-point bound or reproduce the full sums or all input coefficients. The archived decimal T and R values are summaries, not exact machine-checkable certificates by themselves.

I counted points directly for all 303 primes up to 2,000 on each recorded model, rebuilt the coefficients and computed the first 2,000 terms. The partial sums were approximately 4.497772670902294 and 8.336501668180933. The compiled C program agreed with the independent decimal sums within 7 × 10^-18. These partial sums do not establish the full L-values.

The mathematical implication from a genuinely nonzero L(E,1) to rank zero is valid for elliptic curves over Q by modularity and the Gross–Zagier/Kolyvagin results as described in [perfectcuboid2026, `docs/math/certified-l-values.md`]. I did not independently read those original papers. The unresolved step here is verification of nonvanishing from the complete sums and error bounds. The statement that the other 80 numerically small sums imply even analytic rank at least 2 is unsupported. Root number +1 gives even parity, but a small nonzero value is compatible with rank zero. No exact vanishing proof was supplied by this check.

Peschmann [peschmann2026, abstract] describes exact modular-symbol L-value certificates for earlier fibers. That is prior method work, not verification of these two sums.

### R-022

I reran the archived Magma inputs on the free calculator. All 20 rows matched the archived point-by-point bounds, including the (136,135) rank-zero control. The 19 non-control curves had at least one zero bound each, on 18 fibers. Two fibers overlap the R-021 list, leaving 16 additional fibers. The conditional aggregate is 2,432 settled and 110 open. The two positive-rank controls were checked in the archive only, and were not rerun here. See `evidence/magma-rerun.json` and `evidence/counts.json`.

The documentation for `TwoPowerIsogenyDescentRankBound` [magma2026, lines 1023–1046] states that the result is an upper bound on Mordell–Weil rank and that the supplied point must be rational 2-torsion. The inputs use the nonidentity elements returned by `TwoTorsionSubgroup`. Thus zero implies rank zero if the implementation is correct. The calculator was V2.30-1 [magma2026a, calculator]. Fisher [fisher2015, abstract] describes the higher-descent method. I did not independently verify Magma's closed-source implementation.

For each of the 20 exact curves I checked rational isomorphism by testing the common rational scaling of c4 and c6, including the sign of c6. This is stronger than comparing j alone and establishes the same rational curve up to isomorphism. I did not run a separate minimal-model reduction. I computed good-prime point counts and their gcd for each written curve. For the ten order-8 cases the gcd was 8 and a rational 2-torsion point has a rational half. For the ten order-4 cases the gcd was 4 or the gcd was 8 with no rational half of any nonzero 2-torsion point. Full rational 2-torsion gives the lower bound 4. The checks are in `evidence/torsion-r022.json` and `evidence/magma-independent.json`. The latter also contains an additional, weaker full 2-descent replay, which does not by itself prove all the zero bounds.

The opening description of the PARI bounds needs correction. In `open_rank_effort3_m101_150.csv`, both (140,137) UV and (129,80) E_tr^(-1) have bounds [0,4]. The earlier isogeny-class table already gives [0,2] for (140,137), but still gives [0,4] for (129,80). Thus the stored PARI results do not establish the stated 0-or-2 alternatives for every test curve. The later Magma bound of 2 for (129,80) resolves that upper bound if accepted. This discrepancy does not change the 19 rerun zero bounds or the conditional count. See `evidence/pari-bound-discrepancy.json`.

The conditional status of the exclusions remains appropriate. Fisher [fisher2015, abstract] and the Magma manual cover the descent method. No source I read established these exact 18 fiber results before the project.

### R-023

The project enumerator and `src/fiber_status.py` give 8,125 fibers, 3,780 pair exclusions and 1,243 further E_2b exclusions among 4,345 remaining fibers. The total is 5,023 settled and 3,102 open. The stored open list and the 127 R-012 fibers agree with the selected tests. I ran the pure count tests and the 359/468 known-answer count checks without pytest. The separate PARI-dependent tests were not run. See `evidence/count-tests.json`.

I used seed 230023 to sample 15 rows from the pair table and 15 distinct rows from the E_2 table. I checked all three pair curves on the first group and both E_2 curves on the second, for 75 curves. Good-reduction bounds and rational torsion tests confirmed the stored torsion orders on all 75. The E_2b check also exhibited 16 distinct rational torsion points. The written argument [perfectcuboid2026, `docs/math/face-exclusion.md`] explains why rank zero with the required torsion rules out the relevant positive cuboid. Its pair quartic has four obvious rational points, so torsion order 4 and rank zero exhaust them.

I used positive-witness 2-Selmer certificates on all 75 curves. The stored versus recomputed upper-bound pairs differ because this is a different method. All 10 sampled stored zeros with an independently verified zero agreed. The other five sampled stored zeros had upper bound 2 by this method. I then ran Magma higher descent on their rationally isomorphic E_2b models. All three 2-torsion choices returned 0 on each of the five. The five models and calculator outputs are in `evidence/magma-sample-r023.json`. This supports the sampled exclusions. I did not reproduce the exact PARI 2.19.1 `ellrank` upper bounds, rerun the full census, or independently verify the claimed absence of timeouts from run logs. All stored upper-bound entries in the two tables are nonnegative.

The exclusion argument overlaps de Grey, Gibbs and Helm [degrey2024, abstract] and Peschmann [peschmann2026, abstract] in method and bounded-fiber scope. I did not establish that their work contains this exact 151–250 census.

## Reviewer checklist

- **Models and twists** were compared by explicit roots on the 423 covering fibers and rational invariant scaling on all 20 Magma rows. The sampled E_2b models were also checked for rational isomorphism before the Magma runs.
- **Torsion** was checked on the actual curves used by the arguments for the 20 Magma rows and 75 sampled curves. Rank is invariant under rational isomorphism and isogeny, but torsion need not be.
- **p-adic completeness and bad-prime heights** were not used in these four claims. I did not audit the out-of-scope (147,4) argument.
- **Counts and known answers** passed the selected pure tests. I did not run the full test suite, PARI/GP or Sage. The local environment lacked those tools and pytest.
- **Prior work** above is limited to the parts actually read. The source records in `response.json` and `references.bib` identify those parts.

## Evidence and reproduction

See `README.md` for commands. Calculator inputs and observed outputs are recorded in the Magma JSON files. Calculator output is a software result, not an independently checked proof of the software. The original request and archive are included under `inputs/`.
