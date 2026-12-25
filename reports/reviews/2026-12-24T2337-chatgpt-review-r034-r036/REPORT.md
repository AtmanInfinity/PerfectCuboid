# Independent PerfectCuboid review

Finished 2026-12-24T23:59:35-05:00 (America/New_York). Started 2026-12-24T23:37:38-05:00.
Reviewed commit `ca5ff816d6992c646efa28764414cf81280189e8`. This is a review of the supplied snapshot and request, not a solution to the perfect cuboid conjecture.

## Execution declaration

ChatGPT Work Mode, agent. The selector was reported by the user as **6 Luna**, with **Extra High** effort. A separate model build or release date was not shown. Custom instructions and conversation memory were active. Tools used included web search, local file reading, shell and Python execution, Git, compilation, and the Library file tools. The user supplied the selector information when asked. No Lean proof or build was requested by these claims, so Lean and Mathlib were not installed or run. The repository pins Lean `leanprover/lean4:v4.37.0` and Mathlib `863b4fa6ef1ceaa4cc239a10006b71955bb73dcd` [atmaninfinity2026, lean/lean-toolchain and lean/lakefile.toml].

## Scope and verdicts

| Claim | Verdict | Scope |
| --- | --- | --- |
| R-034 | confirmed | Ten selected QC exclusions replayed, with rank and point checks. The proof relies on the repository's local-set and series arguments. |
| R-035 | unclear | The arithmetic and literature attribution agree. The two-machine history and all individual exclusions were not independently reproduced. |
| R-036 | confirmed | Counts, all row metadata and bound tests, and a sample covering the large-sum case agree. Other sums were not independently replayed. |

A verdict applies to the checks described here. No claim of an exhaustive novelty search or a formal proof is made.

## Files and integrity

The request schema validated. Git verified the supplied bundle and the checkout resolved to the requested commit. The supplied ZIP matched all 541 tracked checkout files byte for byte. The request lists 58 files. I opened and hashed 52, which matched their requested SHA-256 values. Six requested log files were absent in the checkout and archive, so I could not open or read them. Thus **read_all_files is false**. Hashing the present files is not a claim to have read every line. I read the relevant code, tests, mathematical notes, results and literature sections used below. The per-file manifest is in `evidence/file-manifest.json`.

Missing files are the following, under `data/census/`.

- `covering_qc_proved_r034_m101_150.csv.log.jsonl`
- `pair_census_m2_100.csv.log.jsonl`
- `e2_census_m2_100.csv.log.jsonl`
- `isogeny_rank_m2_100.csv.log.jsonl`
- `covering_m2_100.csv.log.jsonl`
- `covering_etr_m2_100.csv.log.jsonl`

The repository's `tools/check_all.py` passed layout and report/citation checks and failed its results-ledger check on precisely these six paths. See `evidence/check-all.log`. The new replay logs do not replace the missing historical logs.

## R-034

I recomputed the nine root numbers on all 2,542 fibers in the range and reran the 55-fiber `ellrank` scan at effort 1, with a fixed seed. The scan matched the stored JSONL row for row. The earlier records have 52 `no_rank1_pair` and one each of `surv=4`, `surv=8` and timeout. The eight fibers with all nine root numbers negative were (101,4), (107,28), (113,58), (113,80), (116,37), (127,46), (134,49), (139,28). The order in which (127,46) was completed comes from the cycle reports [atmaninfinity2026, reports/cycles/cycle-18.md and cycle-19.md]. The root-number sign alone does not prove rank.

For the ten specified fibers I reconstructed both quotient cubics, reduced their models, checked the eleven file points by exact rational substitution and PARI, and checked infinite order by `ellorder`. All eleven were unchanged up to sign by `ellsaturation(...,500)`. I checked rank upper bounds with `ellrank`, using an isogenous model when needed. A non-torsion point gives the lower bound. On (133,118), one direct upper bound was 3 and an isogenous model gave 1. At effort 1 and seed 1, both quotient searches returned points on (106,3) and (133,118). The other eight had at least one quotient without a returned point. This is a statement about this run of a randomized search.

The rerun of the proved QC and sieve produced zero survivors for each row below. The recorded initial moduli, candidate counts and final survivor counts matched the stored rows. The extra (129,128) X_pm run had two survivors and is not an exclusion. An extra X_puv job on that fiber hit the 900-second deadline. Neither was needed for the X_muv exclusion. The `covering_m101_150.csv` entry has `other_classes=0` for every selected fiber.

| Fiber | Family | p | Final survivors |
| --- | --- | ---: | ---: |
| (104,3) | X_muv | 11 | 0 |
| (104,23) | X_puv | 11 | 0 |
| (106,3) | X_pm | 11 | 0 |
| (107,84) | X_puv | 11 | 0 |
| (108,89) | X_pm | 11 | 0 |
| (113,24) | X_pm | 11 | 0 |
| (127,46) | X_pm | 11 | 0 |
| (129,128) | X_muv | 11 | 0 |
| (133,118) | X_pm | 11 | 0 |
| (139,88) | X_puv | 59 | 0 |

Saturation through 500 suffices for the index condition used here. In rank one, the remaining index is coprime to each initial modulus when all its prime factors are below 500. I factored the recorded M1 and M2 for every selected row, obtaining only 2, 3, 11 and 59 as possible factors. The code checks p and the factors of the reduction orders at p against 500, and lifts only by 2, 3, 5, 7 or 11. At another sieve prime, multiplication by d/g with g=gcd(M,d), d the finite group order, annihilates M times the group. Thus it descends to the quotient without requiring full saturation at that sieve prime [atmaninfinity2026, docs/math/covering-bielliptic-qc.md §4, src/covering_qc.py]. No full Mordell–Weil basis is asserted. PARI's manual describes the finite saturation guarantee and unconditional descent bounds [parigroup2026, usersch3 §ellrank and §ellsaturation].

Magma, ratpoints and mwrank were not run here. The retained points and rank bounds suffice for this replay without GRH or Magma, provided the repository's proved local root-count and local-set arguments hold. I read those arguments and exercised their tests, but did not independently rederive every p-adic lemma or verify how the original point searches were conducted. The count is 2,497 excluded of 2,542 and 45 open. The optional Magma-based accounting gives 2,501 and 41, which remains conditional. See `evidence/generator-checks.json`, `qc-rerun.csv`, `qc-139.csv`, `claim-tables.json`, and `root-numbers-all.json`.

## R-035

I reran the E_2b census stage on the 1,213 input fibers. All columns of all 1,213 rows matched the stored table. The repository status aggregation and independent set counts give 827 initially settled, 862 additional pair/E_2b/isogeny exclusions, 234 additional covering exclusions, and 38 further fibers from 39 certified L-values. Hence 1,096 of the 1,213 are settled before the new L-values and 1,134 afterward. The totals are 1,961 of 2,040 re-proved, with 79 relying on literature in the project's accounting. The stored covering rows have `other_classes=0`.

The face argument uses a genus-one curve with four boundary points. Rank zero and the required torsion exclude a non-boundary point. Related face-ratio and elliptic-curve constructions appear in de Grey, Gibbs and Helm [degrey2024, §§6 and 7.1.3]. The E_2b argument uses 2-divisibility and the torsion structure, while the covering argument also requires exclusion of the other classes. The code only adds covering L-value and QC exclusions to fibers with `other_classes=0`. I read the relevant arguments [atmaninfinity2026, docs/math/face-exclusion.md §§1–2 and docs/math/covering-exclusions.md §§1–4], ran the curve-model, descent, covering and QC tests, and checked the metadata described below. The rank-zero implication from nonvanishing uses modularity and Gross–Zagier/Kolyvagin, as summarized in the repository's certified-L-values note. Those original theorem papers were not independently read for this review. I did not rerun all four census stages, all old results, or every L-value sum. Therefore I cannot independently certify every individual exclusion or the claimed identical two-machine runs. The missing logs also prevent checking that historical claim.

The label **reproduction** is appropriate for the bounded family. Peschmann [peschmann2026b, §§1.2–1.3, 4.7 and Appendix A] states 1,072 fibers, and Cipollini [cipollini2026, §§1–4, Theorem 2 and Corollary 3] covers the complementary 968 and states the combined 2,040-fiber result. These concern master-tuple fibers with coprime opposite-parity parameters, not a finite search over edge lengths. Together they suffice for that attribution. Peschmann [peschmann2026a, §§3–6] supplies the earlier reduction. His later paper [peschmann2026c, §§4–6] addresses a related blocker conjecture and is not needed for the 2,040-fiber coverage. I did not independently certify the papers' lengthy computational proofs. The project's own implementation is a separate reproduction claim.

## R-035 and R-036 L-values

I recomputed conductor, torsion order and root number for all 182 R-035 and 56 R-036 rows with PARI. All agreed with the listed conductor and required torsion and sign +1. For all 45 certified rows I checked the recorded sum against a recomputed rational tail bound plus the stored rounding allowance. I checked the bound calculation and ran the exact-bound tests. This does not independently recompute all 238 sums or independently establish the stored rounding allowance for every row.

The following sample used rational enclosures for pi, square roots, the exponential and the tail. For the first two rows I computed coefficients with PARI `ellan` and a directed integer fixed-point sum. For the last row I replayed the repository's C summation using smalljac coefficients and independently bounded q and the tail. That last calculation shares the repository summation implementation. Values shown are rounded for display. The exact bounds and method are in `evidence/lvalue-checks.jsonl`.

| Fiber and curve | N | B | Torsion order | Root | S | Tail upper < |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| (24,1) E_2b | 130714439730 | 710442 | 16 | +1 | 15.1106666642 | 1 |
| (57,56) E_+ | 3740719152030 | 4316744 | 8 | +1 | 31.1933388816 | 1 |
| (239,20) E_- | 183874378207050195 | 1325684704 | 8 | +1 | 4.64016202564 | 1 |

The numerical criterion is |S| > T + R. The first two fixed-point intervals exclude zero after the tail is included. The last replay also satisfies the criterion with the documented C rounding allowance of approximately 0.00002548. The analytic implication to rank zero is the theorem summarized in [atmaninfinity2026, docs/math/certified-l-values.md, Statement used and Error bounds]. The face or covering conditions must also hold to exclude a fiber. A noncertified row does not prove vanishing.

## R-036

The 56 rows contain six certified curves, three E_UV, two E_- and one E_+, on (213,68), (217,120), (222,203), (238,211), (239,20), (244,189). The other 50 do not certify. The six fibers were among the 551 previously open. The status calculation gives 7,580 of 8,125 settled and 545 open. I verified `other_classes=0` for covering exclusions through the status guard and examined the stored relevant rows. The large sample above was replayed. The remaining five certified sums were checked against their stored values and recalculated tails, not recomputed from coefficients. The batch's historical completion status was not independently established.

## smalljac and credit

`tests/test_lcert_sjgen.py` compared bytes from `sjgen` and `apgen` for three curves in four prime windows, including large primes. The outputs agreed for those arguments. This finite test is not a universal equivalence proof. I compared the vendored files against the pinned upstream psage directory at commit `5adc61d280c949343b4ef661654611f01d8dcb19`. All 33 files present upstream matched byte for byte. The vendored `COPYING` was absent at that upstream path and contains GPL version 2 text. The source headers, REUSE annotation and `sjgen.c` identify GPL-2.0-or-later. The README credits Andrew V. Sutherland and Kedlaya–Sutherland. The source comparison used the pinned psage directory [psage2017, psage/libs/smalljac]. The author's smalljac page requests citation of the paper [smalljac2008, citation notice] and the paper is listed [kedlayasutherland2008, §§2–4]. See `evidence/vendor-check.json`. The GPL-linked wrapper and vendored code are identified in the repository [atmaninfinity2026, src/vendor/smalljac/README.md and src/lcert/sjgen.c]. This is a source and license-text check, not legal advice.

## Public counts

I compared the requested public files, release note, post and results ledger with the status tests. The full sets of numbers agree where stated. `site/index.md` does not print every number in the request. No contradiction was found there. The test summaries are in `evidence/compare.log` and `evidence/public-counts.log`. The three request statements also match their ledger entries exactly. The tests aggregate stored evidence and do not independently establish all underlying computations.

| Range | Total | Settled | Open |
| --- | ---: | ---: | ---: |
| 2 ≤ m ≤ 100 | 2,040 | 1,961 | 79 |
| 101 ≤ m ≤ 150 | 2,542 | 2,497 | 45 |
| 151 ≤ m ≤ 250 | 8,125 | 7,580 | 545 |

## Environment and reproduction

PARI/GP 2.19.1 was built from the upstream source tarball mirrored at Debian. The SHA-256 `419553b11ff8c3ecb8e9031b7d91d7cee003a5d721e685fcb499565c96fe2943` matched the Debian source descriptor. The checksum was read from the Debian source descriptor [debian2026, Checksums-Sha256]. The official Bordeaux site was unavailable for direct download. cypari2 2.2.4 was built from the PyPI source archive, SHA-256 `f9f0e994a9a0b064619320411e1d9c303158847e055b58082efdade5ac97f613`, matched against PyPI metadata [cypari22026, 2.2.4 distribution]. The unmodified source did not compile against PARI 2.19.1. I changed the Cython declaration and call for the renamed, two-argument prime initializer to `pari_init_primes(ulong maxnum, ulong factorlimit)` and `pari_init_primes(M, min(M, 1048576))`. The imported module reported PARI 2.19.1. This is a locally patched build.

Python 3.12.16, pytest 9.2.0, SymPy 1.14.0, jsonschema 4.26.0, GCC 14.2.0, GMP 6.3.0 and Git 2.56.1 were used. Build support included Cython 3.3.2, Meson 1.13.1 and meson-python 0.22.1. Version records are keyed in the JSON sources [parigroup2026, usersch3], [cypari22026], [python2026], [pytest2026], [sympy2026], [jsonschema2026], [gcc2026], [gmp2026], [git2026], [cython2026], [meson2026] and [mesonpython2026]. The compatibility diff is in `evidence/cypari2-compatibility.patch`. Lean was not needed.

The first pytest run passed 24 tests. A further 191 curve-model, covering, descent and QC tests passed. Both emitted one pytest plugin deprecation warning. Commands and scripts are in `evidence/`. The large replay uses substantial CPU, temporary disk and RAM. The evidence scripts assume a checkout at `current/repo` and the supplied package at `current/review-package-2026-12-25T0435Z`, relative to the working root. Set `ROOT`, `PYTHONPATH`, `PATH` and `LD_LIBRARY_PATH` for the installed tools before running. The original checkout is not duplicated in this ZIP. Some scripts write their outputs to `audit/` and the large replay appends to its JSONL output. Use a clean working directory for a new run.
