# Reproducing the results

Every number in [`results/ledger.json`](../results/ledger.json) should be reproducible from the
files in this repository with the commands below. Where a step is not yet fully reproducible,
this page says so under [Known gaps](#known-gaps).

## Software

The versions used for the current data files:

| Software | Version | Used for |
| --- | --- | --- |
| PARI/GP | 2.19.1 [pari2191] | all curve computations (2-descent, torsion, root numbers, a_p, isogenies) |
| cypari2 | 2.2.9 [cypari2] | Python interface to PARI |
| Python | 3.13 | all scripts |
| gcc | 13.3.0 (x86-64, 80-bit long double) | `src/lcert/lcert.c` |
| matplotlib | 3.11.2 | `tools/make_site_figures.py` |
| Lean | 4.37.0 [lean4] | proofs in `lean/` |
| Mathlib | commit 863b4fa [mathlib2020] | proofs in `lean/` |
| ruff, pytest | 0.17.7, 9.1.1 | checks |
| commitlint | 19.2.1 (in `wagoid/commitlint-github-action` v6.2.1) | the `commits` job of `.github/workflows/checks.yml` |
| lychee | 0.25.0 (through `lycheeverse/lychee-action` v2.9.0) | the `links` job |

Every Python package of the checks and scripts is pinned in
[`tools/requirements.txt`](../tools/requirements.txt), which both `bash tools/setup_cloud.sh` and
the checks workflow install from.

Keys in square brackets are entries of
[`reports/literature/references.bib`](../reports/literature/references.bib). Random choices in
PARI's 2-descent are fixed with `setrand(1)`; see each script's docstring.

## Checks

    python3 tools/check_all.py

runs the layout, report/citation, ledger, novelty, results-page, discovery-surface,
semantic-validation (RO-Crate 1.1, W3C PROV-O SHACL, CodeMeta 2.0, CycloneDX 1.5),
REUSE licensing, data-package, lint, commit-message and test checks.
The tests include known answers from published tables (Cremona's curves, a published p-adic
height, Bianchi's local height sets).

## Fiber counts for 101 ≤ m ≤ 150 (R-013, R-015, R-016, R-020, R-021, R-022, R-025)

All counts come from one script, `src/fiber_status.py`. With `PYTHONPATH=src`:

    C="--e3-census data/census/fiber_census_m101_150.json \
       --e3-lvalues data/lvalues/e3_lvalues_ambiguous_m2_150.csv \
       --pair-census data/census/pair_census_m101_150.csv \
       --e2-census data/census/e2_census_undecided_m101_150.csv"
    python3 src/fiber_status.py 101 150 r013.csv $C                         # 1,902 settled, 640 open
    python3 src/fiber_status.py 101 150 r015.csv $C \
        --isogeny-rank data/census/isogeny_rank_m101_150_complete.csv        # 2,082 settled, 460 open
    python3 src/fiber_status.py 101 150 r016.csv $C \
        --isogeny-rank data/census/isogeny_rank_m101_150_complete.csv \
        --lcert data/lvalues/lcert_m101_150.csv                               # 2,119 settled, 423 open
    python3 src/fiber_status.py 101 150 r020.csv $C \
        --isogeny-rank data/census/isogeny_rank_m101_150_complete.csv \
        --lcert data/lvalues/lcert_m101_150.csv data/lvalues/covering_lcert_m101_150.csv \
                data/lvalues/covering_lcert_r019_m101_150.csv \
        --covering data/census/covering_m101_150.csv \
                   data/census/covering_etr_m101_150.csv                      # 2,414 settled, 128 open
    python3 src/fiber_status.py 101 150 r021.csv $C \
        --isogeny-rank data/census/isogeny_rank_m101_150_complete.csv \
        --lcert data/lvalues/lcert_m101_150.csv data/lvalues/covering_lcert_m101_150.csv \
                data/lvalues/covering_lcert_r019_m101_150.csv data/lvalues/lcert_c15_open_m101_150.csv \
        --covering data/census/covering_m101_150.csv \
                   data/census/covering_etr_m101_150.csv                      # 2,416 settled, 126 open
    python3 src/fiber_status.py 101 150 r022.csv ... (the R-021 inputs) \
        --magma-descent data/census/magma_descent_m101_150.csv               # 2,432 settled, 110 open

With all 119 L-value rows (R-025) the R-021 command gives 2,421 settled and 121 open, and the R-022
command 2,433 settled and 109 open; these are the current lists.

With the later L-value rows (R-029, R-030: `data/lvalues/lcert_c18_large_m101_150.csv`,
`data/lvalues/lcert_c18_e2b_m101_150.csv`) the open counts were 114 and 104 (lists kept in
`data/census/jobs/undecided_after_r030_m101_150.csv` and `..._conditional_m101_150.csv`). R-032 reruns
the old covering-QC exclusions on those fibers with proved root counts:

    python3 src/covering_qc_proved.py data/census/covering_qc_m101_150.csv \
        data/census/covering_qc_r020_m101_150.csv --covering data/census/covering_m101_150.csv \
        --open data/census/jobs/undecided_after_r030_m101_150.csv \
        --out data/census/covering_qc_proved_m101_150.csv --processes 2      # 59 rows, all excluded

and adding `--covering-qc-proved data/census/covering_qc_proved_m101_150.csv` to the R-030 inputs gives
2,487 settled and 55 open (50 with the Magma file; lists kept in
`data/census/jobs/undecided_after_r032_m101_150.csv` and `..._conditional_m101_150.csv`);
`tests/test_r032_counts.py` runs this. R-034 does the same on ten of those fibers whose quotients
have rank 1, seven of them with points that `ellrank` does not find, found by other routes:

    python3 src/covering_qc_proved.py data/census/jobs/covering_qc_r034_m101_150.csv \
        --covering data/census/covering_m101_150.csv \
        --open data/census/jobs/undecided_after_r032_m101_150.csv \
        --generators data/census/generators_m101_150.csv \
        --out data/census/covering_qc_proved_r034_m101_150.csv --processes 1  # 8 rows, all excluded

The points in `generators_m101_150.csv` come from 4-descent on the free Magma calculator
(`FourDescent`, `PointSearch`; for three curves with `SetClassGroupBounds("GRH")`), from ratpoints 3.2.0 on a 2-cover of an isogenous curve, and from
mwrank; each is checked again on its curve and saturated by `ellsaturation`, so only the point is
taken from the other program. The search itself is one resumable program that races the routes
and writes job rows for every family whose two quotients then have generators:

    python3 src/generator_search.py data/census/open_fibers_m101_150.csv \
        --scan data/census/jobs/rank1_scan_m101_150.jsonl \
        --log data/census/jobs/generator_search_m101_150.jsonl \
        --generators data/census/generators_m101_150.csv \
        --jobs data/census/jobs/covering_qc_candidates_m101_150.csv
    python3 src/covering_qc_proved.py data/census/jobs/covering_qc_r034b_m101_150.csv --candidates \
        --covering data/census/covering_m101_150.csv --open data/census/open_fibers_m101_150.csv \
        --generators data/census/jobs/generators_found_m101_150.csv \\
        --out data/census/covering_qc_proved_r034b_m101_150.csv

(it needs network access to the Magma calculator, or `--no-magma`, and a ratpoints 3.2.0 binary, as
`--ratpoints PATH` or the `RATPOINTS` variable). The job rows of the recorded batch are kept in
`data/census/jobs/covering_qc_r034b_m101_150.csv`; later rows go to the working file named above. The
search writes found points to
`data/census/jobs/generators_found_m101_150.csv`; `data/census/generators_m101_150.csv` holds the ones the
recorded proofs used. Adding the two proved output files (`covering_qc_proved_r034_m101_150.csv` and
`covering_qc_proved_r034b_m101_150.csv`) as further `--covering-qc-proved` inputs gives
2,497 settled and 45 open (41 with the Magma file); `tests/test_r034_counts.py` runs this.

The open fibers after R-034 are kept in `data/census/jobs/undecided_after_r034_m101_150.csv` (45,
unconditional) and `data/census/jobs/undecided_after_r034_conditional_m101_150.csv` (41, if the Magma
results of R-022 are accepted); `data/census/open_fibers_*.csv` always hold the current lists.

These commands reproduce the recorded tables (the initial 519-fiber `isogeny_rank_m101_150.csv`
gave 1,994 settled / 548 open and was used to build the `R-016` triage input below).

**Withdrawn counts (R-017, R-018, R-019, status `GAP-FOUND`).** Their published counts used a
trace curve `E_tr` that is a quadratic twist of the curve in the proof, and quadratic Chabauty
runs whose root counts are not proved complete (see the 2026-12-20 and 2026-12-21 reviews in
`reports/reviews/`). They are reproduced only for the record, by adding `--include-legacy-etr`:
the `R-017` inputs give 2,414 / 128, the `R-018` inputs 2,436 / 106, and the `R-019` inputs
(with `--covering-qc data/census/covering_qc_m101_150.csv --t2-qc data/census/t2_qc_m101_150.csv`)
2,520 / 22. None of these counts is used.

## Fiber counts for 151 ≤ m ≤ 250 (R-023, R-024, R-026)

    python3 src/pair_census.py 151 250 data/census/pair_census_m151_250.csv
    python3 src/e2_census.py data/census/jobs/undecided_after_pairs_m151_250.csv \
        data/census/e2_census_undecided_m151_250.csv
    python3 src/fiber_status.py 151 250 r023.csv \
        --pair-census data/census/pair_census_m151_250.csv \
        --e2-census data/census/e2_census_undecided_m151_250.csv            # 5,023 settled, 3,102 open
    python3 src/isogeny_rank.py data/census/jobs/undecided_after_r023_m151_250.csv \
        data/census/pair_census_m151_250.csv data/census/e2_census_undecided_m151_250.csv \
        data/census/isogeny_rank_m151_250.csv
    python3 src/fiber_status.py 151 250 r024.csv ... (the R-023 inputs) \
        --isogeny-rank data/census/isogeny_rank_m151_250.csv                  # 6,013 settled, 2,112 open
    python3 src/covering_census.py data/census/jobs/undecided_after_r024_m151_250.csv \
        data/census/covering_m151_250.csv --processes 2 --timeout 30
    python3 src/covering_census.py data/census/jobs/undecided_after_r024_m151_250.csv \
        data/census/covering_etr_m151_250.csv --etr-only --processes 2
    python3 src/fiber_status.py 151 250 r026.csv ... (the R-024 inputs) \
        --covering data/census/covering_m151_250.csv data/census/covering_etr_m151_250.csv   # 7,431 settled, 694 open

The 3,102 fibers left by R-023 are in `data/census/jobs/undecided_after_r023_m151_250.csv`; the 2,112
left by R-024 are in `data/census/jobs/undecided_after_r024_m151_250.csv`, and the 694 left by R-026
in `data/census/open_fibers_m151_250.csv`. The full pair census took about 50 minutes
on two cores, the isogenous-curve stage about 2 hours.

## Covering-class exclusions (R-020) and exploratory quadratic Chabauty

`open_423.csv` lists the 423 fibers left open by `R-016` (the `m,n` columns of
`data/census/covering_m101_150.csv`).

    python3 src/covering_census.py open_423.csv data/census/covering_m101_150.csv --processes 4 --timeout 30
    python3 src/covering_census.py open_423.csv data/census/covering_etr_m101_150.csv --etr-only --processes 2
    python3 src/descent_cert.py --certify-census data/census/pari_free_2selmer_m101_150.csv
    python3 src/lcert_census.py data/lvalues/jobs/covering_lcert_m101_150_jobs.csv covering_lcert.csv --processes 4
    python3 src/lcert_census.py data/lvalues/jobs/covering_lcert_r019_m101_150_jobs.csv covering_lcert_r019.csv --processes 4
    python3 src/covering_qc.py open_101.csv covering_qc.csv --covering data/census/covering_m101_150.csv --processes 4 --effort 2 --ell-max 15000
    python3 src/t2_qc.py open_48.csv t2_qc.csv --processes 4 --effort 2 --ell-max 8000

The quadratic Chabauty scripts (`src/covering_qc.py`, `src/t2_qc.py`, `src/cross_qc.py`) and their
outputs (`data/census/*qc*.csv`) are exploratory. Their p-adic root counts are not yet proved
complete, so no count above uses them.

## Open-fiber invariants, L-values and higher descent (R-021, R-022)

    python3 src/open_invariants.py data/census/open_fibers_m101_150.csv open_invariants.csv --processes 2
    python3 src/open_invariants.py data/census/open_fibers_m101_150.csv effort3.csv \
        --jobs data/census/jobs/open_rank0or2_m101_150.csv --effort 3 --seconds 120 --processes 1
    python3 src/lcert_census.py data/lvalues/jobs/lcert_c15_open_jobs.csv lcert_c15.csv --processes 2
    python3 src/magma_descent.py data/census/jobs/magma_descent_c15_jobs.csv magma.csv --processes 2

`open_invariants.py` was run on the 128 fibers open after R-020 (the list R-020 left; it is the
R-020 command's output). The L-value run evaluated 119 of the 125 jobs (R-021: the first 82; R-025: the rest); the other 6
need more than 10^9 terms and are refused. Run it with `--processes 1` on an 8 GB machine. `magma_descent.py` needs network access to the Magma calculator; the stored replies in
`data/census/magma_descent_m101_150.jsonl` let the tests re-check every row without it.

## Which curves were tested with certified sums (R-016)

    python3 src/triage_open.py r015.csv data/census/pair_census_m101_150.csv \
        data/census/e2_census_undecided_m101_150.csv data/census/rootnumbers_open_m101_150.csv \
        data/lvalues/pair_lvalues_numeric_m101_150.csv triage.csv
    python3 src/lcert_census.py data/lvalues/jobs/lcert_m101_150_jobs.csv lcert.csv
    python3 src/lcert_census.py data/lvalues/jobs/r016_uw_untested.csv lcert_uw_extra.csv

The job lists in `data/lvalues/jobs/` are the exact curves that were run. `triage.csv` lists every
candidate curve; its `uw` column marks the 23 curves whose numerical L-value was zero to working
precision ("L~0 numeric"). The first run skipped those 23; they were run afterwards and none was
certified.

## Fibers with m ≤ 100 with the tests used above 100 (R-035)

    python3 src/pair_census.py 2 100 data/census/pair_census_m2_100.csv data/census/jobs/undecided_after_e3_m2_100.csv
    python3 src/e2_census.py data/census/jobs/undecided_after_e3_m2_100.csv data/census/e2_census_m2_100.csv
    python3 src/isogeny_rank.py data/census/jobs/undecided_after_e3_m2_100.csv \
        data/census/pair_census_m2_100.csv data/census/e2_census_m2_100.csv data/census/isogeny_rank_m2_100.csv
    python3 src/covering_census.py data/census/jobs/undecided_after_isogeny_m2_100.csv \
        data/census/covering_m2_100.csv --processes 2 --timeout 30
    python3 src/covering_census.py data/census/jobs/undecided_after_isogeny_m2_100.csv \
        data/census/covering_etr_m2_100.csv --etr-only --processes 2
    python3 src/lcert_census.py data/lvalues/jobs/lcert_r035_jobs_m2_100.csv lcert_r035.csv \
        --processes 5 --skip-settled --cheapest-first --memory-gb 6
    python3 src/fiber_status.py 2 100 m2_100.csv --e3-census data/census/fiber_census_m2_100.json \
        --e3-lvalues data/lvalues/e3_lvalues_ambiguous_m2_150.csv \
        --lcert data/lvalues/e3_lcert_m2_150.csv data/lvalues/lcert_r035_batch1_m2_100.csv \
        --pair-census data/census/pair_census_m2_100.csv --e2-census data/census/e2_census_m2_100.csv \
        --isogeny-rank data/census/isogeny_rank_m2_100.csv \
        --covering data/census/covering_m2_100.csv data/census/covering_etr_m2_100.csv   # 1,961 settled, 79 not

`undecided_after_e3_m2_100.csv` is the list of fibers the E3 inputs alone leave (827 settled), and
`undecided_after_isogeny_m2_100.csv` the 351 left after the first three stages. The four census
stages took about 45 minutes on two cores and gave the same sorted tables on a second machine. The
L-value job list is every curve of the 117 fibers left with the required torsion, root number +1 and
at most 4 · 10⁹ terms (cheapest first); `lcert_r035_batch1_m2_100.csv` is the first 182 curves
evaluated (on six cores). `tests/test_r035_counts.py` checks the counts.

## Fifth batch of certified L-values for 151 ≤ m ≤ 250 (R-036)

The run of `R-028` on `data/lvalues/jobs/lcert_c18_large_jobs_m151_250.csv` continues;
`data/lvalues/lcert_c18_batch5_m151_250.csv` is the 56 curves evaluated since `R-033`.

## The rest of the fibers with m <= 100 (R-037)

    python3 src/lcert_census.py data/lvalues/jobs/lcert_r035_jobs_m2_100.csv lcert_r035.csv \
        --processes 5 --skip-settled --cheapest-first --memory-gb 6   # the run of R-035, finished
    python3 src/generator_search.py data/census/jobs/undecided_after_r035_m2_100.csv \
        --scan data/census/jobs/rank1_scan_m2_100.jsonl --log search.jsonl \
        --generators data/census/generators_m2_100.csv --jobs data/census/jobs/covering_qc_r037_m2_100.csv
    python3 src/covering_qc_proved.py data/census/jobs/covering_qc_r037_m2_100.csv --candidates \
        --covering data/census/covering_m2_100.csv --open data/census/jobs/undecided_after_r035_m2_100.csv \
        --out data/census/covering_qc_proved_m2_100.csv --generators data/census/generators_m2_100.csv \
        --processes 1 --deadline 1800
    python3 src/covering_qc_localsets.py data/census/covering_qc_localsets_m2_100.jsonl M,N,FAMILY ...

`lcert_r037_batch2_m2_100.csv` is the last 8 curves of the L-value job list (24 more were skipped
because their fiber was already certified). The rank scan covers the 75 fibers left after the
L-values; the generator search ran ratpoints on one machine and the Magma calculator on the other,
and only the Magma points (with ellrank's) are used here. The proved run was split across processes
on subsets of the open list (its log records each subset) and took about two hours on one core;
its last two fibers ran last, in a separate process; nine of its rows were first found on the other machine and rerun here with identical rows. The
local-set checks (one excluded family per fiber, taken from the excluding rows) took about two and
a half minutes. `tests/test_r037_counts.py` checks the counts.

## Sixth batch of certified L-values for 151 <= m <= 250 (R-038)

`data/lvalues/lcert_c18_batch6_m151_250.csv` is the 9 curves of the run of `R-028` evaluated since
`R-036`. `tests/test_r038_counts.py` checks the counts.

## Lean 4 algebraic reductions (R-039, R-040, R-041, R-043)

    cd lean && lake build
    PYTHONPATH=src python3 -m pytest -q tests/test_golden_library_pilots.py

Builds `MasterTupleReduction.lean` (`R-039`), `FaceExclusion.lean` and `CurveEquivalences.lean`
(`R-040`), `CoveringExclusions.lean` (`R-041`), and `TraceCurve.lean` (`R-043`) with zero `sorry`
and standard axioms only (`propext`, `Classical.choice`, `Quot.sound`), and runs the 14 Golden
Library cross-checks and planted-mistake tests.

## Proved covering-curve quadratic Chabauty on 151 ≤ m ≤ 250 (R-042)

    python3 src/covering_qc_proved.py data/census/jobs/covering_qc_c24_m151_200.csv --candidates \
        --covering data/census/covering_m151_250.csv \
        --open data/census/jobs/undecided_after_r038_m151_250.csv \
        --out data/census/covering_qc_proved_m151_200.csv --processes 2
    python3 src/covering_qc_proved.py data/census/jobs/covering_qc_c24_m201_250.csv --candidates \
        --covering data/census/covering_m151_250.csv \
        --open data/census/jobs/undecided_after_r038_m151_250.csv \
        --out data/census/covering_qc_proved_m201_250.csv --processes 2
    python3 src/covering_qc_localsets.py data/census/covering_qc_localsets_m151_200.jsonl M,N,FAMILY ...
    python3 src/covering_qc_localsets.py data/census/covering_qc_localsets_m201_250.jsonl M,N,FAMILY ...

Excludes 28 of 32 ready fibers in `151–200` (`696` local-set rows) and 21 of 24 ready fibers (22
specs) in `201–250` (`572` local-set rows), bringing `151 ≤ m ≤ 250` to `7,632` settled and `493`
open (`data/census/jobs/undecided_after_r042_m151_250.csv`). `tests/test_r042_counts.py` checks the counts.

## Deeper primes on m ≤ 100 (R-044)

    python3 src/covering_qc_proved.py data/census/jobs/covering_qc_c24_m2_100_deeper.csv --candidates \
        --covering data/census/covering_m2_100.csv \
        --open data/census/jobs/undecided_after_r037_m2_100.csv \
        --generators data/census/generators_m2_100.csv \
        --out data/census/covering_qc_proved_c24_m2_100.csv --processes 2
    python3 src/covering_qc_localsets.py data/census/covering_qc_localsets_c24_m2_100.jsonl 64,49,X_puv 67,66,X_muv
    python3 src/magma_descent.py data/census/jobs/magma_c24_84_47.csv data/census/magma_descent_c24_m2_100.csv

Excludes `(64, 49)` (`X_puv`, `p = 59`) and `(67, 66)` (`X_muv`, `p = 107`), bringing `2 ≤ m ≤ 100`
to `2,011` re-proved and `29` remaining (`data/census/jobs/undecided_after_r044_m2_100.csv`). The Magma 4-descent
on `(84, 47) uv` returned `bounds = 2 2 2` (inconclusive). `tests/test_r044_counts.py` checks the
counts.

## Proved covering-curve QC via isogeny-class generators on m ≤ 100 (R-045)

    python3 src/covering_qc_proved.py data/census/jobs/covering_qc_c25_m2_100.csv --candidates \
        --covering data/census/covering_m2_100.csv \
        --open data/census/jobs/undecided_after_r044_m2_100.csv \
        --generators data/census/generators_c25_m2_100.csv \
        --out data/census/covering_qc_proved_c25_m2_100.csv --ell-max 20000 --processes 3
    python3 src/covering_qc_localsets.py data/census/covering_qc_localsets_c25_m2_100.jsonl \
        40,1,X_muv 61,14,X_puv 79,58,X_puv 83,54,X_puv 87,28,X_pm

Excludes `(40, 1)` (`X_muv`, `p = 11`), `(61, 14)` (`X_puv`, `p = 11`), `(79, 58)` (`X_puv`,
`p = 11`), `(83, 54)` (`X_puv`, `p = 19`), and `(87, 28)` (`X_pm`, `p = 19`), with `108`
bad-prime local-set rows (`0` outside, `0` errors) and Claim E `q = 2` checks verified on all
five. Brings `2 ≤ m ≤ 100` to `2,016` re-proved and `24` remaining
(`data/census/jobs/undecided_after_r045_m2_100.csv`). `tests/test_r045_counts.py` checks the counts.

## Opposite-edge ratio certificates (R-046)

    python3 src/verify_ratio_certificates.py
    PYTHONPATH=src python3 -m pytest tests/test_opposite_edge_certificates.py
    cd lean && lake env lean PerfectCuboid/OppositeEdgeCertificates.lean

Replays all 11 certificates under `data/opposite_edge/` through `src/descent_cert.py` (8 excluded
ratios, 2 rank-1 generator certificates, 1 inconclusive bound) and checks the Lean 4 identities.

## Cycle 30 results (R-047 to R-052)

The commands and inputs of each result are in its ledger statement and in
`reports/cycles/cycle-30.md`. `tests/test_r047_r048_counts.py`, `tests/test_r049_r051_counts.py`
and `tests/test_r052_counts.py` rebuild the census from the committed rows and check what each
result settled.

## Cycle 31 exclusions (R-054)

Each batch reruns from the job rows committed beside it, with the same settings:

    export PC_EXTRA_GENERATORS=<generators_c31*.csv and extra_generators_c31*.csv as min_curve,x,y>
    python3 src/t2_qc_proved.py data/census/t2_qc_c31d_m101_200.csv \
        --generators data/census/generators_c31d_m101_200.csv \
        --out data/census/t2_qc_proved_c31d_m101_200.csv --processes 2
    python3 src/cross_qc_proved.py data/census/cross_qc_c31d_m151_200.csv \
        --generators data/census/extra_generators_c31d_m151_200.csv \
        --out data/census/cross_qc_proved_c31d_m151_200.csv --processes 2

A job row with `effort = 0` takes its generators from these files and fails without them. On
2027-01-01 these two batches were rerun this way from the committed rows: all 8 `t2_qc` and both
cross exclusions came out the same
(`data/census/jobs/rerun_c31d_t2_m101_200.csv`, `rerun_c31d_cross_m151_200.csv`).
    PC_EXTRA_GENERATORS=data/census/jobs/rerun_c31_extra_generators_m101_200.csv \
    python3 src/covering_qc_proved.py data/census/jobs/rerun_c31_covering_jobs_m151_300.csv --candidates \
        --covering <covering_m151_250.csv and covering_m251_300.csv joined> \
        --open <data/census/jobs/undecided_after_r052_m*.csv joined> \
        --generators <data/census/generators_c31*.csv joined> --out OUT.csv --ell-max E

with `E` the `ell_max` of each job row (30000, 100000 or 200000); the result is
`data/census/jobs/rerun_c31_covering_m151_300.csv` (all 13 fibers excluded, `final_surv = 0`),
and likewise for the other `*_qc_proved_c31*.csv` batches (the `t2_qc_c31*`, `cross_qc_c31*` and
`generators_c31*` files are their inputs). The certified L-values are in
`data/lvalues/lcert*_c31*.csv`, with PARI cross-checks in `lcert_c31*_crosscheck_*.csv`.
`tests/test_r054_counts.py` ties each of the 117 closures to its excluding or certified row and
checks `final_surv = 0` and, for covering rows, `other_classes = 0`.

## Certified E3 L-values (R-010, R-011)

    python3 src/lcert_census.py data/lvalues/jobs/e3_lcert_m2_150_jobs.csv e3_lcert.csv

## Site figures

    python3 tools/build_status.py st      # status tables from the inputs of the count tests
    python3 tools/make_site_figures.py --bands site/assets/img/fibers-bands.svg st/status_m*.csv
    python3 tools/make_site_figures.py --method-bar 2 100 100 site/assets/img/fibers-methods-m2-100.svg st/status_m*.csv
    python3 tools/make_site_figures.py --map-m100 st/status_m2_100.csv site/assets/img/fibers-map-m2-100.svg
    python3 tools/make_site_figures.py --method-bar 101 200 200 site/assets/img/fibers-methods-m101-200.svg st/status_m*.csv
    python3 tools/make_site_figures.py --band 101 200 200 site/assets/img/fibers-map-m101-200.svg st/status_m*.csv
    python3 tools/make_site_figures.py --method-bar 201 300 300 site/assets/img/fibers-methods-m201-300.svg st/status_m*.csv
    python3 tools/make_site_figures.py --band 201 300 300 site/assets/img/fibers-map-m201-300.svg st/status_m*.csv

The census is shown in bands of 100 values of m; the third number of `--band` and `--method-bar`
is the last m computed, and bins beyond it are drawn as not started. The status of 151 ≤ m ≤ 250
is built from the inputs of `R-042` (`7,632` settled, `493` open), that of m ≤ 100 from the inputs
of `R-045` (`2,016` settled, `24` not yet).

The illustration `site/assets/img/perfect-cuboid.svg` is drawn by hand (SVG source).

## Congruence-stripe and clustering scan

    python3 tools/pattern_scan.py
    python3 tools/pattern_scan.py --include-m251-300   # optional: include partial 251–300 CSVs

Read-only end-of-band check across the canonical status tables (`2 ≤ m ≤ 250`) for congruence
stripes `(m, n) mod q`, `(m ± n) mod q`, 2-adic valuations `(v2(U), v2(V), v2(W))`, and `n/m`
deciles. Reports any 100%-pure single-method classes, top open-rate skews (`|z|`), and
`chi² / df` rankings. Finite-band purity or skew is a hypothesis generator only, never a proof.

## Fiber-by-method history and relationship graph

    python3 tools/fiber_history.py --json
    python3 tools/fiber_history.py --summary-json out/fiber_history_summary.json \
        --out-csv out/fiber_history.csv --out-html out/fiber_relationship_graph.html
    python3 tools/fiber_history.py --band 2-100 --write-open out/open_m2_100.csv \
        --write-conditional out/cond_m2_100.csv

Auto-discovers all per-method CSVs and `fiber_census_*.json` files in `data/census/` and
`data/lvalues/` across all bands, joins every attempt (status, failure reason, runtime, detail,
source file, git date), computes method scorecards and overlap/complement graphs, and exports
cycle-ready `--open` / conditional-only / `--write-jobs` fiber CSVs.

Cycle workflow: start each cycle by exporting the target band's open and conditional-only lists
(`--band <B> --write-open ... --write-conditional ...`) and untried/timeout job lists
(`--write-jobs <METHOD> --skip-tried` or `--only-status timeout`); end each cycle by running
`python3 tools/fiber_history.py --json` and `pytest tests/test_fiber_history.py` so schema drift
and method-efficiency shifts are caught right away.

## Fiber metadata graph and empirical scheduler

    python3 tools/build_metadata_graph.py --funnel --audit-unused
    python3 tools/build_metadata_graph.py --rank-open cross_qc --band 101-200 \
        --skip-tried --write-csv /tmp/cross_qc_ranked.csv
    python3 tools/run_batch.py cross_qc out.csv --band 101-200 --metadata-rank --dry-run

Builds a derived, untracked SQLite graph (default `/tmp/fiber_metadata_graph.sqlite`) joining
`tools/fiber_history.py` statuses and attempts with per-run QC telemetry (`t2_qc_*.csv`,
`cross_qc_*.csv`, `covering_qc_*.csv`, `covering_qc_proved_*.csv`), curve invariants, bipartite
`(run, sieve_prime)` edges, and a column-lineage dogfooding audit across `src/` and `tools/`.
`--funnel` reports closure rates, near-misses (`0 < final_surv <= 20`), runtime percentiles, and
top sieve primes; `--rank-open` ranks open fibers by empirical expected closures per second
(using `qc_runs.seconds` when `attempts.seconds` is absent); `--audit-unused` flags census CSV
columns that are only written or never consumed by `tools/`.

## Proofs

    cd lean && lake build

Each file prints the axioms it uses.

## Known gaps

- `src/e3_census.py`, `src/e2_census.py`, `src/e3_lvalues.py`, `src/isogeny_rank.py` and
  `src/pair_lvalues.py` document their commands in their docstrings, but some of the input lists
  they were run on (lists of fibers) were made by hand and are not committed. Their outputs are
  committed and are the inputs above.
- The data files do not yet record, row by row or file by file, the software versions; the table
  above applies to the files as of 2026-12-19.
- `data/lvalues/e3_lvalues_ambiguous_m2_150.csv` holds PARI's numerical L-values. The fibers it
  settles are the same as those of the certified file `data/lvalues/e3_lcert_m2_150.csv` (all 1,150
  certified), but `fiber_status.py` still reads the numerical file.
