# Independent review of R-021

Finished 2026-12-22T01:45:01-05:00 (America/New_York). Review started 2026-12-22T00:55:51-05:00.

## Result

The R-021 counts reproduce. All 896 invariant records matched a fresh calculation using standalone PARI/GP. Independent finite sums for the two ledger curves agree with the stored sums and give nonzero intervals. The exclusion of each fiber also uses the earlier covering or face-exclusion results described below. The five additional curves are outside the ledger. Numerical intervals and direct attempt results are in results.md.

The general implementation does not by itself establish a rigorous certificate for every allowed input. Its dyadic floor and tail use approximate transcendental evaluations without a certified error enclosure. The rounding argument also assumes normal floating-point arithmetic and does not cover underflow for all allowed inputs. For the seven supplied curves, independent rational enclosures verify the dyadic floors and tail bounds, and the checked powers stay in the normal range. The long sums and diagnostics are reported separately below.

## Environment and scope

ChatGPT, Work Mode agent. The user reported the selector as 6 Luna with Extra High effort. No separate build identifier was displayed. Custom instructions, project instructions and conversation memory were active. The review used shell execution, file reading, web search and reading, Python [python2026], GCC [gccdevelopers2024], PARI/GP and libPARI [parigroup2026], cypari2 [defeo2025], pytest [krekel2026], SymPy [sympy2025], jsonschema [berman2026], and Lean version checks [leanfro2026]. GP reported GMP 6.3.0 [gmplib2023].

All 16 files listed in the request were opened and read, including the sample CSV. File hashes were computed from the supplied snapshot. The archive comment equals the requested commit. The commit was not independently authenticated against a public Git object. The supplied archive has no Git metadata, so working-tree status and the Git-based layout check could not be established. The ledger and novelty-gate checks passed. The archive contains cycle 17, while the requested claim concerns cycles 15–16. See evidence/baseline.json and the check logs. The original input package files are in the inputs directory.

The standalone GP and linked C calculations used PARI 2.19.1. The official cypari2 2.2.4 wheel used by the repository Python tests bundles PARI 2.17.2. A source build against 2.19.1 failed at the changed initprimetable C signature. The repository tests passed with the wheel. The tool provenance and wheel checksum files record the versions and published SHA-256 comparisons. The interpreter and system compiler were preinstalled and their distribution hashes were not checked.

Lean 4.37.0 matches the repository toolchain. Its release archive SHA-256 was checked against the official release metadata. No claim required a Lean proof. The pinned Mathlib revision 863b4fa6ef1ceaa4cc239a10006b71955bb73dcd was not installed or used. No Lean proof is claimed.

## R-021 accounting

The independent reconstruction in evidence/invariants.py forms the seven curve models from the Pythagorean parameters. For each it computes the conductor, root number, torsion and the intersection of rank bounds over the isogeny class with PARI 2.19.1. All 896 records matched. PARI describes these as rank bounds, which may differ [parigroup2026, ellrank]. The full inputs and outputs are in evidence/invariants.jsonl. The seven sample discriminants were also factored in proven-factor mode and their prime factors tested with isprime, as recorded in evidence/proven-metadata.json.

The hash and selection audit in evidence/audit_counts.py reproduced 128 fibers, 170 eligible curves before removing earlier runs, 125 after removing them, and the first 82 by conductor. The largest selected conductor is 3356260412414910 and the next is 3793294838178615. The stored decision rule selects two rows. The other 80 have stored absolute sums below 0.0001. Those 80 sums were not independently recomputed. Their small values do not prove vanishing.

The project status collector gives 2414 excluded and 128 open before the new rows, and 2416 excluded and 126 open after them. The open list agrees with the collector. These totals reuse earlier ledger decisions. They do not independently establish every earlier exclusion. A replay of the project covering sieve on (109,84) gave two survivors, one identity class, one infinity class and no other classes. This replay used the project's code and does not independently prove the full sieve or all covering identities. The exclusion arguments are described in the snapshot's docs/math/covering-exclusions.md, §4.1, and docs/math/face-exclusion.md, Statement and Proof [atmaninfinity2026]. The face argument uses the four rational points with t equal to zero or infinity, exhausting the curve when its rank is zero and torsion has order four. The covering argument additionally needs the earlier sieve and covering-class identities.

## Nonvanishing and numerical method

Cremona gives the rapidly convergent expansion for the relevant Fricke sign [cremona1997, §2.11, equation 2.11.2]. For root number +1 it is L(E,1) = 2 sum over n ≥ 1 of (a_n/n) q^n, with q = exp(-2π/√N). The coefficients are obtained from PARI ellap. The independent C program uses a separate smallest-prime-factor sieve and the prime-power recurrence. Its small cases were compared to GP ellan and 70-digit Decimal sums for all seven curves. At the original term counts it computed the finite sums independently of the project C program. The computations still share PARI's exact elliptic-curve algorithms.

The Hasse bound [sutherland2015, Theorem 8.1] and multiplicativity give |a_n| ≤ d(n)√n ≤ 2n. Thus the absolute omitted tail is at most 4q^(B+1)/(1-q), and is bounded above by 4q_h^(B+1)/(1-q_h) for q ≤ q_h < 1. The bound uses the ordinary Hasse theorem and the standard Euler-factor recurrence. The project code uses this formula [atmaninfinity2026, docs/math/certified-l-values.md, Error bounds].

The exact rational check in evidence/cert_bounds.py encloses π using the alternating arctangent series and Machin's identity. It encloses √N with integer square roots at scale 10^80, and exp(-x) with alternating Taylor bounds. Both endpoints give the same floor after multiplication by 2^63 for each sample. Directed integer exponentiation at 256 bits gives an upper bound on the tail. The project's exact fractional tail is at least this bound in all seven cases. This is an independent check of these inputs. The caller's 80-digit PARI evaluations do not provide a general certified enclosure of exp, log or π. Adding a small margin does not by itself prove correct rounding of the floor or upper bound for all inputs.

For the finite sum, let u = 2^-64, t = (B+2)u, D = t/(1-t), and H = 16t/(1-16t). With nearest rounding and normal arithmetic, the n-th computed term has relative error at most D with respect to its dyadic version. Since q/qd < 1+16u, its replacement error relative to the dyadic term is at most H. Summing computed terms adds at most D times their absolute sum. The computed absolute sum Ahat is at least (1-D) times the exact sum of the absolute computed terms. Hence the total error is bounded by ((H+D)/(1-D)+D)/(1-D) times Ahat. For B ≤ 10^9 the factor is below 19t, as checked using rational arithmetic in evidence/rounding_check.py. The code uses 32t, with extra allowances for printing the sum and absolute sum. At the sample bounds qd^B > 2^-200, so powers and nonzero terms stay normal in the tested 64-bit-significand long double format. The terms and their sums also stay far from the underflow threshold. The implementation checks the significand and rounding mode, but does not exclude subnormal powers for every admitted B and qd. The relative-error argument therefore does not establish its advertised general guarantee without an underflow allowance or a range guard.

For the seven curves the independently checked bounds and long sums can be used without assuming the generic floor computation is certified. This analysis assumes correct PARI coefficients, the standard floating-point model and the stated mathematical theorems. It is not a formal verification of PARI or the C compiler.

## Rank and exclusion

Breuil, Conrad, Diamond and Taylor prove modularity for elliptic curves over Q [breuil2001, Theorem A]. Darmon states the Gross–Zagier–Kolyvagin rank theorem for elliptic curves over Q with analytic rank at most one [darmon2004, Theorem 3.22]. This is a secondary account of the Gross–Zagier and Kolyvagin results. In particular L(E,1) ≠ 0 gives rank zero unconditionally for these curves. No full Birch–Swinnerton-Dyer conjecture is needed. The period ratio is a numerical sanity check only. The exclusion of (144,137) uses the pair-curve argument. The exclusion of (109,84) also uses the covering-class argument and its replayed sieve result.

## Direct PARI attempts

Each ellL1 attempt used realprecision 38, a 3,000,000,000-byte maximum PARI stack, a 4 GiB address-space limit and a 300-second wall limit. Curves were scheduled in increasing conductor order, two at a time. A timeout is not an L-value. Exact GP input, stdout, stderr and elapsed time are in evidence/pari-lvalues. The alternative finite sums in results.md give bounded estimates of L(E,1). Periods were computed with E.omega on a minimal model and multiplied by the number of real components. These periods are numerical diagnostics, without certified intervals.

## Prior work

The formula and coefficient computation are established in Cremona [cremona1997, §2.11]. Modularity and the rank implication are prior results [breuil2001, Theorem A] and [darmon2004, §§3.7–3.9]. The supplied project cycles 15 and 16 describe the same ledger counts [atmaninfinity2026, reports/cycles/cycle-15.md and cycle-16.md]. I found no independently checked publication containing these exact finite census counts. This is not a comprehensive novelty search.

## Reproduction

See README.md for commands. The input snapshot is included in inputs/repository-e4de306.zip. All evidence scripts are in evidence. Stored command paths describe the actual execution environment and should be replaced by local paths when reproducing. The bibliography is references.bib and the machine-readable source list is review-response.json.
