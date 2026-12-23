# Independent review of R-028 and R-029

Finished **2026-12-22 23:17:25 EST** (America/New_York, UTC-0500). Started **2026-12-22 22:23:30 EST** (UTC−05:00).

## How this review ran

ChatGPT Work Mode, agent. The selector showed **6 Luna** and **Extra High**. No separate build version was shown. The user supplied the selector values when asked. Project instructions, application context and conversation memory were active. I used web search and source reading, shell and code execution, file and archive reading, Python, PARI/GP, GCC, Git, and Lean and Lake.

The supplied snapshot identifies commit `4078237889061f5a1bfb58ecdc35dad3bb23f2cd` in the Git archive comment. I opened and read all 26 files listed in the request programmatically, decoded their text, parsed the CSV files and compiled the Python files for syntax. All requested SHA-256 values and all five package checksum entries matched. I read the relevant code, documents and ledger entries directly. Reading every file does not mean a line-by-line manual review of every data row. The archive has no Git object database. Git history and the commit identity could not be independently authenticated. See [input audit](evidence/input-audit.json) and [governance audit](evidence/governance.json).

## Verdicts

| Claim | Verdict | Scope |
| --- | --- | --- |
| R-028 | disputed | The counts and numerical checks support the exclusions. The literal claim that the two selected large jobs are the first two in the supplied list is false. Original execution chronology was unavailable. |
| R-029 | confirmed | Both certified curves and the unconditional and conditional counts were checked. The rank-zero implication uses established theorems. |

The verdicts concern the stated bounded census. They do not settle the full perfect cuboid problem. The checks use the earlier project census as input and do not reprove every earlier exclusion.

## R-028: jobs and counts

I ran `evidence/audit_counts.py` and `audit_jobs.py`. I compared full curve keys `(m,n,curve)`, checked duplicates and overlap, and used the project's `fiber_status.collect` alongside independent set differences. I reconstructed the 142 large-job models with PARI, computing conductors, root numbers and torsion, and sorted by the term requirement. See [counts](evidence/counts.json), [jobs](evidence/jobs.json) and [job output](evidence/jobs.log).

Batch 1 has 246 curves and batch 2 has 132 distinct curves with zero overlap. Of the 132, 130 belong to the open-job list outside batch 1 and two to the large-job list. The 120 open-list entries absent from both batches include 34 on fibers already settled in batch 1, seven on fibers settled only in batch 2, and 79 on still-open fibers. These are curve counts. The latter entries need not have been evaluated yet. The source records do not establish when individual jobs ran.

The first two entries in the large-job file, and the first two after my independent sort, are `(212,105,e_minus)` and `(161,120,e_plus)`. Batch 2 contains the first and `(212,135,e_plus)`, the third. Their conductors are 111996020277002715, 112547224073848830 and 112657105235783955 respectively. The second is absent from batch 1 and is not explained by a previously settled fiber in the supplied data. The batch can be described as two members of the list, with the rest of the run outstanding. I cannot establish the actual scheduler order without its logs. This discrepancy does not change the reported 20 new excluded fibers.

The 20 certified rows give 9 E_UV, 6 E_minus and 5 E_plus, on 20 distinct fibers. Starting from 7,528 exclusions, the union yields 7,548 of 8,125 and 577 open. I reconstructed all 132 batch-2 models, as well as the six R-029 models, and compared minimal models' conductor, root number and torsion with the records using PARI. See [model audit](evidence/certificate-audit.json). All 22 positive margins survive a deliberately larger rounding allowance and an independently bounded tail, using the stored sums. See [margin audit](evidence/margin-audit.json).

### Independent sums

I recomputed ten batch-2 certificates, choosing the ten smallest term counts, and both R-029 certificates. The separate C program `independent_sum.c` uses its own prime sieve, factorization and coefficient recurrence, and sums in increasing n. It receives prime coefficients from the project's `apgen`. The independent PARI comparisons below provide evidence for that input, and the mathematical argument explains why a unique surviving candidate is correct. The independent sum is therefore not a fully independent generation of every prime coefficient.

For root number +1, Cremona [cremona1997, Prop. 2.11.1, eq. 2.11.2] gives `L(E,1) = 2 sum(a_n q^n/n)`, with `q = exp(-2 pi/sqrt(N))`. I enclosed pi and the exponential with rational series, rounded powers outward and used `|a_n| <= d(n) sqrt(n) <= 2n` to bound the omitted tail by `4 q_hi^(B+1)/(1-q_hi)`. The separate sum uses 64-bit-significand long double. The error allowance is `64(B+2)u A`, with `u=2^-64`, plus output rounding. It covers the dyadic approximation and summation under the usual round-to-nearest model, with the underflow guard. The stored-margin audit instead uses `A <= 4 sqrt(B) H_B`, enlarged with integer bounds, and a binary64 output allowance. See [independent intervals](evidence/combined-lvalues.json), [sum code](evidence/independent_sum.c), [interval code](evidence/intervals.py) and [margin code](evidence/audit_margins.py).

For the periods I used the real-root AGM formula and outward rational bounds. The interval for `t^2 L/Ω` tests compatibility with an integer k. It does not by itself prove the exact rational value or the BSD formula. A tighter rerun for (156,125,E_plus) gave a single possible integer, 393216, under this integer-grid test. The other intervals need not isolate a single integer. See [tighter run](evidence/lvalue-tight.json). I did not independently sum the remaining ten R-028 certificates. The 112 uncertified rows do not establish vanishing.

## R-029: six curves and open lists

The large-job list and result file contain the same six distinct curve keys. I reconstructed the models and checked the conductors, root numbers, torsion and recorded certificate decisions. Two curves certify nonzero L-values, E_minus at (127,106) and E_plus at (149,142), each with torsion 8 and root number +1. Their conductors are 158845331839445160 and 323933485745475480. The independent intervals and agreement with stored sums are in [combined intervals](evidence/combined-lvalues.json). The other four stored sums do not certify nonzero and do not prove zero.

For rank zero, Breuil, Conrad, Diamond and Taylor [breuil2001, Theorem A] give modularity over Q. Ono [ono1996, Theorem 1] states the rank-zero implication for modular curves with nonzero central L-value. The result applies to both reconstructed curves. Their `other_classes = 0` covering data and the project's face and covering exclusions then remove the two fibers, conditional on the earlier covering computations. The result for (127,106) removes dependence on the R-022 Magma descent result for that fiber. The same applies to (149,142).

The project status code and independent set calculations give 2,423 of 2,542 excluded and 119 open. Accepting the Magma descent results gives 2,433 excluded and 109 open. The two newly unconditional fibers were already excluded in the conditional list, so that list is unchanged. Both open lists match the corresponding computed sets. This review did not rerun the full earlier covering or Magma computations.

## Part 3: modulo 8 and a_p

Zarhin [zarhin2016, introduction] gives the halving criterion and attributes it to earlier work. For an odd good prime with three distinct rational roots, the 2-primary subgroup of E(F_p) has rank two. Its order is divisible by 8 exactly when it contains a point of order four, equivalently when some nonzero 2-torsion point is twice another point. For `(e_i,0)`, the criterion reduces to both nonzero differences `e_i-e_j` being squares. If there is no such point, the 2-primary subgroup has order four, so the full order is 4 modulo 8.

For a nonsquare d, the twist has roots `d e_i`. Each nonzero difference is multiplied by d and its Legendre symbol flips. This does not imply that the two divisibility tests are always logical complements. Both sets of symbols must be evaluated. The trace candidates lie in the Hasse interval, and the torsion and congruence restrictions retain the true order. For each point, the baby-step giant-step search enumerates the compatible annihilating candidates. Intersecting the lists and accepting a singleton gives the trace if the inputs and arithmetic are correct. Failure to isolate a candidate causes failure and a PARI fallback. Random point selection affects progress.

I compiled the supplied `apgen.c` and compared it with PARI `ellap` on five curves, four ranges per curve, including primes near 2^32. All 12,525 range comparisons matched. I also searched for small-exponent examples with `ellgroup` on E and its twist and checked nine such primes. One of the five curves yielded no qualifying twist in the searched range. See [a_p results](evidence/ap-results.json) and [script](evidence/check_ap.py). This is a sample and a mathematical argument, not a rerun of the historical 1,405,629-prime test.

I also compiled `apcert.c` and independently checked its point witnesses with Python modular arithmetic. Of 1,263 sampled primes, 1,169 witnesses passed and 94 were skipped. See [witness results](evidence/witness-results.json). Skipped witnesses provide no trace certificate.

## Part 4: split streams and builds

I tested five bounds from 100 to 1,000,000 with three forced splits each. Single-process, split-process and PARI outputs matched. The driver sends the lower stream to the sum, waits for both counters and appends the upper stream from the temporary file. The intervals `[2,M]` and `[M+1,B]` partition the prime range in order. If either counter fails, the partial attempt is discarded. See [driver results](evidence/driver-results.json) and [audit script](evidence/audit_driver.py).

In a temporary copy I edited both C files after the first builds. The parent and a child reused the original binaries. A fresh unpinned process failed on the invalid edit. The hash includes source bytes and flags. The process snapshots each file on its first request, and children inherit the binary paths through environment variables. This establishes the normal running-census behavior after those builds. Existing environment overrides and writable temporary binaries can bypass the source hash, and the two sources are not captured atomically. I did not test hostile tampering.

## Part 5: proposed Lean checker

The plan in `docs/math/ap-certificates.md` is sound if the proposed equivalence is proved with the same types, model and hypotheses as the imported checker. An implication from acceptance by the new checker to acceptance by `pointOrderTraceCheck` also suffices. Wilson [wilson2026, SparsePointCount, pointOrderTraceCheck_sound] assumes a prime p, nonzero discriminant, and successful checking of the integral model. It concludes that the coefficient of that model's L-function at p equals the claimed integer. The checker also tests good reduction. The proof uses TauCeti [tauceti2026, HasseBound, hasse_bound] and Mathlib [mathlib2026a] group-order facts.

The point's exact order m divides the actual group size. If N is a multiple of m and its adjacent multiples N−m and N+m lie strictly on opposite sides of the Hasse interval, no other multiple can be the group size. The actual size is then N. The imported checker explicitly checks the side conditions, so merely comparing two arbitrary Boolean functions is insufficient. The bridge from the integral model and p to the intended a_p must be justified. Bad primes need separate treatment.

I read the specification and the pinned upstream theorem and definitions. I compiled a small project-toolchain check of a Mathlib order-divisibility lemma. I installed the optional release candidate and pinned sources, but did not compile the proposed checker, prove `fastCheck_eq`, or independently build the upstream soundness theorem. The scratch implementation described by the project is absent from this snapshot. See [Lean check](evidence/CheckPin.lean) and [output](evidence/lean-stable.log).

Even a proved checker equivalence would establish only individual accepted prime coefficients. It would leave the sieve's completeness, primality of every listed p and factor of N, uniqueness and ordering of primes, coverage of bad primes, coefficient recurrence, summation, error bounds and final exclusion logic to be justified. The C sum and its connection to the analytic series remain outside this Lean result.

## Environment and reproducibility

PARI/GP 2.19.1 was built from the official source with GMP 6.3.0. The published SHA-256 matched. cypari2 2.2.4 matched its PyPI source hash and needed a local compatibility change to the `initprimetable` signature. The patch is in [cypari-compat.diff](evidence/cypari-compat.diff). Python 3.12.16, pytest 9.2.0, SymPy 1.14.0, jsonschema 4.26.0, cysignals 1.12.6, mpmath 1.3.0, GCC 14.2.0 and Git 2.56.1 were used. The project pin is Lean 4.37.0 and Mathlib `863b4fa6ef1ceaa4cc239a10006b71955bb73dcd`. The optional upstream pin is Lean 4.37.0-rc1, Mathlib `31ce06eaadf4a200c0e1407c5f10953cf606b8f8`, TauCeti `e0e414ce57522ba17560057ad0d7f2edab91bf0c` and verified-lcalc `38ab3f34f4b680d801b9f9ce926fafcecc5c38bd`. Both Lean release archive hashes matched the GitHub release asset digests. Exact versions and hashes are in [toolchain.json](evidence/toolchain.json).

Six selected pytest files passed 46 tests. The full layout check could not run its Git-tracked-file step because the supplied snapshot has no Git metadata. See [pytest](evidence/pytest.log) and [check-all](evidence/check-all.log). The 16 small independent-sum tests passed against the project sum with PARI coefficients. An initial optional `ellL1` cross-check overflowed the PARI stack; I reran those three sums without that optional call. No `ellL1` result is claimed. All 12 completed independent sums agreed with the stored values within the combined bounds.

To reproduce, unpack the supplied repository archive as `repo` beside `evidence`. Set `REPO` to its absolute path, `PATH` and `LD_LIBRARY_PATH` to the PARI installation, and install the Python versions above. Compile `src/lcert/apgen.c` and `src/lcert/apcert.c` as `evidence/apgen` and `evidence/apcert`, and `evidence/independent_sum.c` as `evidence/independent-sum` using GCC and `-lm`. Run the audit scripts in `evidence`. The long sum run can take tens of minutes or more and several GB of RAM. Set `REPO` before running scripts that import project modules. The scripts write result files, so use a fresh copy of this archive. The input-audit script also needs the original supplied package and repository ZIP. The long sums were run with three workers. Run `summarize_values.py` after the sum and retry runs.

## Prior work and sources

Stoll [stoll2019, §2] developed related covering methods. Peschmann [peschmann2026, Theorem 4.5] and Cipollini [cipollini2026, §§1–2] treat bounded families of cuboid fibers. They do not contain these exact new census totals in the sections I read. The project [atmaninfinity2026, R-022, R-025, R-027–R-029] supplies the particular data and prior conditional exclusions. Cremona and Zarhin supply the analytic series and halving criterion respectively. Source keys, identifiers, dates and software versions are in `review-response.json`. I used the cited statements and did not reproduce the full proofs of modularity or the rank-zero theorem.
