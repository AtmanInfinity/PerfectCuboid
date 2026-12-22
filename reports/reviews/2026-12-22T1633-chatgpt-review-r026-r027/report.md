# Independent review of R-026 and R-027

Finished 2026-12-22 16:33 EST (UTC-0500). Started 2026-12-22 16:06:52 EST (UTC−05:00).

## Review environment

ChatGPT Work Mode, agent. The selector showed **6 Luna**, **Extra High**. No separate build version was shown. Project instructions, application context and conversation memory were active. Tools used were web search and reading, shell execution, file reading, Python, PARI/GP, GCC and Git. No Lean check was involved.

The installed versions were PARI/GP 2.19.1, cypari2 2.2.4, Python 3.12.16, pytest 9.2.0, SymPy 1.14.0, jsonschema 4.26.0, GCC 14.2.0, Git 2.56.1, cysignals 1.12.6 and mpmath 1.3.0. The PARI build used GMP 6.3.0. The cypari2 source needed a local two-line change for PARI's changed `initprimetable` signature. It is recorded in `evidence/cypari-compat.diff`. The official PARI tarball SHA-256 was `419553b11ff8c3ecb8e9031b7d91d7cee003a5d721e685fcb499565c96fe2943`. The cypari2 source SHA-256 was `f9f0e994a9a0b064619320411e1d9c303158847e055b58082efdade5ac97f613`. Both matched their published values [pari2026a, defeo2025].

I opened and read all 24 files listed in the request. CSVs were parsed and compared programmatically. The package checksums and all 24 file hashes matched. The supplied archive's ZIP comment names the requested commit. It has no Git object database, so I could not independently authenticate the commit identity from Git history. The archive SHA-256 is in `evidence/input-audit.json`. The earlier source came from the supplied `1e66470` archive [atmaninfinity2026a].

## Verdicts

| Result | Verdict | Scope |
| --- | --- | --- |
| R-026 | unclear | All numerical results reproduced. The original historical run logs were unavailable, so their reported absence of timeouts or errors could not be verified. |
| R-027 | confirmed | The candidate list and counts match. Twenty independent sums agreed. All 101 recorded certificates retained a positive margin with independently conservative bounds. |

### R-026

I independently constructed the five split curves, found local Kummer images using rational witnesses, solved the coupled affine system and enumerated the good-prime images. The Python implementation uses PARI for factorization and primality. Independent GP code then repeated the affine elimination and sieve using the separately generated local images. All 2,112 rows matched the stored dimensions and class counts. Every row had zero other classes. See `evidence/coupled.gp`, `coupled-gp-input.gp`, `coupled-results.jsonl` and `coupled-gp.out`. The generated GP input can be rebuilt with `export_gp.py` and is omitted from this ZIP.

For good primes the local computation enumerated unit values of T and the two limiting valuation cases using Hensel lifts. The project uses the same three cases [atmaninfinity2026, covering-exclusions §2]. I checked the infinity and cross-cover identities symbolically in the quotient by the defining quadrics. I also checked rank zero over Q for y² = x³ − x by 2-descent. Its eight explicit Q(i) torsion points exhaust the torsion bound from reductions at split primes 5 and 13, each of order 8. The curve is isomorphic over Q(i) to the quartic used in the infinity argument. The trace roots scale to 0, −d(U−V)² and d(U+V)², with d the squarefree part of 2UV. I checked the trace resultants and curve models with the repository's symbolic tests. These checks support the supplied reduction [atmaninfinity2026, covering-exclusions §§3–4].

My GP script constructed the four curves from the integer roots, minimized them, obtained torsion, enumerated the Q-isogeny class and ran `ellrank` with a 30-second alarm on each class member. All 8,448 curve records matched the stored torsion, class size and rank upper bounds. There were no timeouts or errors in this rerun. The eight GP stderr files contain only the stack-limit warning. PARI documents the unconditional upper bound in `ellrank` [pari2026, ellrank]. Independently computed 2-Selmer bounds along rational 2-isogeny paths verified all 1,089 positive PARI-free curve flags, on 887 fibers. I compared both trace tables row by row.

The counts were 669 via E+, 640 via E− and 673 via Etr, with overlap. Etr alone settled 322. Its negative twist settled none. The union contained 1,418 new exclusions. The total was 7,431 of 8,125, leaving 694. See `evidence/census-summary.json` and `rank-summary.json`. The historical no-timeout statement remains unverified.

### R-027

I constructed the five candidate models on each of the 694 open fibers and used GP to compute the conductor, root number and torsion. Of 3,470 curves, 2,558 had root number −1 and 416 exceeded the term limit. The remaining 496 curves were on 356 fibers. The stored order was nondecreasing in conductor and the batch was the first 246 entries. See `evidence/job-audit.json` and `jobs-gp-*.out`.

For 20 certificates I independently generated the coefficients with PARI's `ellanQ_zv`, summed them in a separate C program and enclosed the tail and rounding error. I computed real periods using rational AGM bounds [olver2010, §19.8(i)]. The sample deliberately favored smaller sums and included 17 Euw and one each Euv, E+ and E−. All 20 intervals excluded zero and contained exactly one integer after multiplying L/Ω by the square of the torsion order. All agreed with the stored sums within their enclosures. The exact intervals and integers are in `evidence/lvalue-sample.json`.

The central series is Cremona's formula [cremona1997, Prop. 2.11.1]. Modularity is reported in [edixhoven2002, Thm. 1.3]. Gross and Zagier [grosszagier1986, §7] and Kolyvagin [kolyvagin1989, Cor. 2] provide the cited rank implications with their hypotheses. Kolyvagin's corollary has auxiliary-twist hypotheses. Ono [ono1996, Thm. 1] states the rank-zero implication for modular curves. These established results were used without reproducing their full proofs.

I recomputed the tail for every batch row. All 101 certified rows have positive margins even with an independent, deliberately larger rounding bound. For this bound, `A ≤ 4 (floor(√B) + 1) (1 + ceil(log₂ B))` follows by bounding the divisor sum `2 sum(d(n)/sqrt(n)) ≤ 4 sqrt(B) H_B`. I used 64(B+2)·2⁻⁶⁴ times this upper bound, with a printed-sum allowance. This check uses the stored sums for the 81 certificates outside the independent sample. The 145 uncertified sums were below 10⁻⁴ in magnitude. They do not establish vanishing.

The 101 certificates split into 89 Euw, 3 Euv, 6 E− and 3 E+. They settle 97 distinct fibers. The total is 7,528 excluded and 597 open. I did not inspect the live state of the remaining 250 jobs.

## C program and stored bounds

I compiled the old and new C programs with optimization and with undefined-behavior sanitization. The 84 input cases matched byte for byte in S and ABSUM. They included B below 30, prime powers, bad primes and both sides of segment boundaries through B = 1,000,000. Instrumented versions also matched every coefficient against an independent factorization recurrence on nine selected bounds. Six actual curves at ten bounds matched with four driver chunk sizes. Missing, extra and out-of-range prime coefficients were rejected by the new program. The tests do not exhaust B up to 10⁹.

The segment algorithm removes every prime up to floor(sqrt(B)), or 30 if larger. At most one larger prime can remain, and it has exponent one. Its residue is coprime to 30 and has a wheel slot. Small prime powers use the same good- and bad-prime recurrences as the old program. Both programs visit n in increasing order and use the same power, term, S and ABSUM operations. The index and integer ranges are sufficient for valid elliptic coefficients at B ≤ 10⁹. The code also refuses unsafe underflow. See `evidence/differential.py`, `driver_audit.py` and their outputs.

**Stored-bound gap.** The new `float_up` implementation rounds nonnegative finite fractions upward to binary64. However, all 246 stored tail values match nearest rounding, and 116 are below the independently computed exact tail bound, including 42 certified rows. The largest shortfall is 0.498 ulp. The new code's exact decision does not depend on the rounded stored tail. The conservative recalculation above preserves all 101 certificates. I recommend regenerating the stored tail fields with `float_up` and checking the stored rounding fields from the original ABSUM values. The latter were not stored, so I could not verify every original rounding field exactly. Decimal text may also be interpreted differently from binary64. See `evidence/bounds-audit.json`.

## Prior work and limits

Stoll [stoll2019, §2] develops the covering-collection method. Cipollini [cipollini2026, §§1–2] uses related cuboid covers and trace arguments for a smaller range. I found no prior source for these exact new census totals. The project snapshot [atmaninfinity2026] contains the specific calculations reviewed here. The L-series method predates this project [cremona1997, §2.11]. Source details and versions are in the JSON `sources` array.

The targeted project tests passed 26 cases. The identity and curve-model test selection passed 163 cases. These are selected tests. No claim of a proof of the full perfect cuboid conjecture follows from this bounded census. The first, more expensive stratified L-value pilot was stopped after one result and replaced by the 20-case sample described above. An initial inefficient differential test was also stopped and rerun with a faster factor lookup. Neither interruption was a mathematical failure.

## Reproduction

The request and schemas are in `inputs/`. Extract the user-supplied `repository-ebe76c3.zip` to a directory named `repo` beside `evidence`. Source archives are not duplicated here. The prior C source is preserved as `evidence/old.c`. Set PATH and LD_LIBRARY_PATH to the PARI 2.19.1 installation and install the versions listed above. The scripts in `evidence/` record the actual computations. `run_coupled.py` and `run_pf.py` take the repo path. `run_ranks.py` takes the repo path and GP executable. `job_audit.py` takes the same arguments. Compile `lvalue_sum.c` with GCC, the PARI include and library paths and `-lpari -lm` before running `check_lvalues.py REPO PARI_PREFIX`. The differential script compiles its own C programs using the preserved old source and the current repository. The full calculations can take several minutes and significant memory. Work in a fresh copy when rerunning so the preserved outputs remain intact.
