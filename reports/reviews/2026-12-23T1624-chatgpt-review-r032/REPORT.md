# R-032 independent review

## Execution record

ChatGPT Work Mode, agent. The user reported selector **6 Luna**, effort **Extra High**. A more specific build was not displayed. The first clock reading was 2026-12-23 16:24:57 EST (America/New_York, UTC−05:00). Finished 2026-12-23 16:42 EST (UTC-0500, America/New_York). Custom and project instructions and supplied conversation memory were active. I used shell, Python, PARI/GP, cypari2, pytest, SymPy, JSON Schema validation, file reading and hashing, web search and paper reading, GitHub and Library connectors.

I opened and read all 19 files listed in the request, decoded them as UTF-8 and checked their SHA-256 values. All matched. The package manifest also matched. The repository ZIP comment names the requested commit, but the archive has no .git directory. GitHub returned 404 for the commit, so I could not authenticate the Git tree independently. The repository ZIP SHA-256 is 76f96edb20c21a1d9b4e7a40bfa02ffb30a2b42ccccbe7e2b30f7acb3527eb36. Results below refer to the supplied snapshot. No repository changes were made.

## Verdict

**R-032 confirmed as a computational result on the supplied snapshot**, using the stated covering and local-height arguments and PARI's arithmetic guarantees. All 59 rows replayed identically apart from elapsed seconds. The computations do not constitute a kernel-checked proof, a fresh proof of the inherited covering-class classification, or a solution of the global cuboid problem. The novelty label is reasonable within the literature searched. Priority remains unproved.

## 1. Corrections and mathematical checks

I read the five corrections in [atmaninfinity2026, docs/math/covering-qc-root-counts.md, docs/math/covering-qc-local-sets.md, src/covering_qc_series.py, src/bseries.py and src/covering_qc_q2.py]. The sigma/t calculation requests NT+4 terms and composition uses NT−1 available terms. The quotient precision as well as the numerator precision is tested in refine_for_k. The sigma envelope is a rational bound using e≥2 and ln(p)≥2(p−1)/(p+1). The caller's PARI object and generators reach both disk routines. The tail test compares all three final values after the last possible breakpoint. The latter works because each fixed branch of the height difference is a polynomial of degree at most two in the tail step.

I checked the envelope argument against the integral sigma/t result in Blakestad and Grant [blakestad2023, construction of sigma at pp. 3–4] and the local-height framework in Bianchi [bianchi2020, §2] and Bianchi and Padurariu [bianchipadurariu2022, §§2–3]. These sources supply the general framework. The project-specific cancellation and precision arguments remain dependent on the formulas and assumptions in the project notes. A finite set of tests cannot prove every possible input correct.

I ran the repository tests for bseries, covering_qc_series, covering_qc_localsets, covering_qc_q2, covering_qc_proved and R-032 counts. Result was 37 passed, one warning. I also ran 100 deterministic rational polynomial, shift, composition and envelope controls, plus 175 high-precision comparisons of the rational sigma bound. All passed. See series-audit.py and series-audit.log.

For the local sets I reran the project's tail_check, q2_classes and q2_tails on all 59. There were 4,466 tails, no bad slopes or out-of-range starts, 21,244 q=2 leaves and no unresolved or outside values. The q=2 tail checks also found no outside values or failures. I independently checked that the largest odd prime in the bad-prime products was 36,871 and the largest least quadratic nonresidue was 13. Thus the search of units below 400 in tail_check includes representatives of both square classes for these primes. This replay uses the project's local-set algorithms, so it does not independently establish their general mathematical theorems. See local_audit.py and local-audit.jsonl.

## 2. Replay and hypotheses

I ran from the extracted snapshot

    PYTHONPATH=src python src/covering_qc_proved.py \
      data/census/covering_qc_m101_150.csv \
      data/census/covering_qc_r020_m101_150.csv \
      --covering data/census/covering_m101_150.csv \
      --open data/census/jobs/undecided_after_r030_m101_150.csv \
      --out ../rerun.csv --processes 4 --deadline 1200

All 59 unique rows matched every column except seconds. There were 31 X_pm, 16 X_puv and 12 X_muv. All had zero final survivors. The four rows marked different from the old candidates were (113,58), (121,42), (124,41), (131,100). The counts on the two sides agree in these four rows while the sets differ.

I reconstructed the two quotient equations from the sextic coefficients and compared minimal-model c4 and c6 for all 118 models. The identities for the two maps were checked by polynomial evaluation. All 59 covering rows have other_classes=0. The independent audit checked good ordinary reduction, PARI rank bounds, non-torsion saturated generators, and that the prime factors of p, #E(F_p), M1 and M2 are strictly below sat_B. It also checked the moduli computed from its own generators. Different valid generators can change their reduction orders. See model-audit.py, audit.py and their logs. Rank and saturation checks use PARI ellrank and ellsaturation, with the project isogeny search as a dependency. The sieve principle is Bruin and Stoll [bruinstoll2010, §§2–3] and the project-specific argument is [atmaninfinity2026, docs/math/covering-bielliptic-qc.md §4].

On (121,42), I compared the old and proved target lists on every disk and used direct scalar p-adic heights and logarithms to lift 146 roots from the changed targets. All 146 resulting k pairs matched the proved pairs. The minimum residual valuation after lifting was 12. See residues_all.py and residues_all.log.

The code rerun checks all four changed rows. Scalar p-adic evaluations use a separate local-height route but share PARI and the project's height normalization. They do not provide a second implementation of the complete QC pipeline.

## 3. Census and novelty

I enumerated coprime opposite-parity pairs and compared the R-030 open set, the 59 new pairs and both stored final open lists. The canonical fiber_status calculation and independent set subtraction agree. There are 2,542 pairs, 114 open before R-032, 2,487 settled and 55 open after it. Accepting the conditional Magma rows leaves 50. These counts inherit earlier certificates and the Magma assumption for the conditional count. I recomputed 64 root numbers on the eight all-negative fibers. Seven are in the new set and (127,46) remains. See census.py and census.log.

Bianchi [bianchi2020, §2] and Bianchi and Padurariu [bianchipadurariu2022, §§2–3] provide prior bielliptic QC and precision methods. Bruin and Stoll [bruinstoll2010, §§2–3] provide the sieve. Peschmann [peschmann2026b, §1.3] and Cipollini [cipollini2026, Theorem 2 and Corollary 3] state results in the range m≤100. I read those sections and searched for the project range and method. The project already recorded the withdrawn R-019 and exploratory R-020 computations. I found no independent prior publication of these 59 exclusions in the search. That is a limited search, not a priority proof. The project’s extension label is supported in that scope.

## Environment and limits

PARI/GP 2.19.1 [pari2026] and cypari2 2.2.4 [cypari2026] were already installed. The cypari2 build has the local PARI 2.19.1 signature patch recorded in the preceding review. Python 3.12.16 [python2026], pytest 9.2.0 [pytest2026], SymPy 1.14.0 [sympy2026] and jsonschema 4.26.0 [jsonschema2026] were used. Lean 4.37.0 [lean2026] was present, with toolchain matching lean/lean-toolchain. The pinned Mathlib revision is 863b4fa6ef1ceaa4cc239a10006b71955bb73dcd. No Lean claim or check was required, and I did not install or build Mathlib.

The repository-wide check_all.py stopped at layout because git ls-files requires a Git checkout. I ran the targeted tests directly. The ZIP's commit comment and manifest establish internal consistency only. The full earlier certificate chain was not independently replayed. No claim of exhaustive literature priority or formal verification is made.

The response JSON contains the source records and exact versions. Evidence scripts and outputs accompany this report. To rerun the scripts, extract the supplied repository ZIP as snapshot beside the evidence directory, copy the Python scripts from evidence to the parent of snapshot and set PYTHONPATH to snapshot/src and snapshot/tests. The local audit can be slow. The test and rerun commands use the supplied snapshot and installed dependencies.
