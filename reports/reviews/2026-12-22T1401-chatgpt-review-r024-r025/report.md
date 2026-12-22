# PerfectCuboid external review

**Finished** 2026-12-22T14:01-05:00 (America/New_York, UTC−05:00)

## Review environment

ChatGPT Work Mode, agent mode. The user reported the selector as **6 Luna**
with **Extra High** reasoning. No finer build identifier was shown. The
original review recorded a start of 2026-12-22 09:43:07 UTC−05:00. This
continuation resumed at 13:10:59 UTC−05:00. Custom instructions,
memory and project context were active. Earlier conversation was not used
as mathematical evidence.

I used shell and code execution, local file reading, web search and page
reading, a read-only GitHub commit lookup, and Library storage. I reused the
local installation of PARI/GP 2.19.1, built from its official source. The
tarball SHA-256 matched the published value in PARI/GP’s download page
[allombert2026b]
`419553b11ff8c3ecb8e9031b7d91d7cee003a5d721e685fcb499565c96fe2943`.
Python 3.12.16, pytest 9.2.0, SymPy 1.14.0 and jsonschema 4.26.0 were
available in the local environment [python2026, runtime] [laugher2026, pytest]
[sympy2025, exact arithmetic] [berman2026, schema validation]. cypari2 2.2.4
[defeo2025, Python binding] was linked to PARI 2.19.1.
Its source required a two-line compatibility patch for the changed
`initprimetable` signature. The patch is in
`evidence/cypari-compat.patch`. The tested paths did not call that
initialization wrapper. I verified the recorded Python package hashes
against PyPI metadata. See `evidence/pypi-hashes.json`.
GCC 14.2.0 (Debian 14.2.0-19) [gcc2024, C compiler] compiled the C checks.
Git 2.56.1 [git2026, rev-parse] was used
for the baseline inspection. The runtime identified itself as Python
3.12.16 built with Clang 23.1.3. Sources and exact versions are in the
response JSON.

No claim or check required Lean. I read the pins in `lean/lean-toolchain`
and `lean/lakefile.toml` and did not install or build them. The pins are
Lean 4.37.0 and Mathlib commit
`863b4fa6ef1ceaa4cc239a10006b71955bb73dcd`.

## Inputs and authority

All 26 files listed in the request were opened, decoded as UTF-8 and
SHA-256 checked. The package checksums also matched. The inventory records
the per-file results in `evidence/input-inventory.json`. This is a
programmatic full-file read, with focused inspection of the code, claims
and documents.

The archive comment declares commit
`1e66470d79235d567037b2c17e70a66ea202ee46`. The archive contains no Git
history. The earlier lookup recorded a 422 response with no commit found.
The current web lookup could not access the commit page either.
I could not authenticate the declared commit. Results apply to the
supplied snapshot [perfectcuboid2026]. The highest cycle was 17.
The ledger and novelty checks passed. The full check stopped at its
Git-dependent layout step because the archive lacks Git metadata.
Standalone report checks also could not verify historical baseline commits.
The governance inventory and check output are in `evidence/governance-inventory.json` and
`evidence/governance-checks.log`. No remote changes were made.

## R-024 — isogeny census

**Verdict** unclear.

The numerical result is checked below. The original run log cited in the
claim was absent from the archive, so its historical no-timeout statement
could not be verified directly. The independent run and its warnings are recorded separately.

I built the three models for each of the 3,102 fibers in
`data/census/jobs/undecided_after_r023_m151_250.csv`. For a pair
$(A,B)$ I used $y^2=x(x-(A-B)^2)(x-(A+B)^2)$ and checked its
minimal model against a separate quartic conversion. For E₂b I used
the original X coordinate and enumerated the rational torsion points to
test the nonzero-square condition. The GP program
`evidence/review_rank.gp` enumerates the isogeny class with
`ellisomat` and calls `ellrank` with seed 1 and a 60-second alarm on
each representative. The PARI/GP documentation
[allombert2026a, ellisomat and ellrank] describes the outputs.

All 9,306 class sizes and ordered rank-upper-bound lists matched.
There were no missing rows, errors or timeouts in this run. Of the
1,074 positive curves, 562 were E_UV, 493 E_UW and 19 E₂b. They
cover 990 distinct fibers. The canonical count is 6,013 excluded and
2,112 open among 8,125. The earlier 5,023 exclusions came from the
supplied R-023 tables.

The input and output comparison is in `evidence/rank-run/summary.json`.
The separate `*.out` and `*.err` files preserve the individual
runs. The source and comparison driver are in
`evidence/review_rank.gp` and `evidence/reproduce_rank.py`.

An isogeny preserves rank. Its dual composed with it is multiplication
by the isogeny degree. Tensoring the rational point groups with Q makes
that multiplication invertible, so the induced maps are isomorphisms.
The torsion condition belongs to the original factor curve. The maps
and exclusion argument are given in the project’s face-exclusion note
[perfectcuboid2026, docs/math/face-exclusion.md]. I counted the earlier
R-023 exclusions from the supplied tables and did not redo R-023.

Peschmann [peschmann2026, §4.4] uses rank-zero certification and
Cipollini [cipollini2026, §§1–3] uses related quotient-curve tests.
The project’s R-015 already used isogenous-curve rank tests on a smaller
range [perfectcuboid2026, ledger R-015]. I found no exact 151–250 census
in the sources read. This was a selective comparison.

## R-025 — L-values, counts and code

**Verdict** confirmed.

### Sixth certificate

I rebuilt E₊ on (109, 30) from its three roots and minimized the
Weierstrass equation. GP 2.19.1 returned conductor
32164244885763480, root number +1 and torsion order 8. Its minimal model
is `[0, 1, 0, -17145554294872900, 862334193250959022700000]`.
The project’s covering-class routine, rerun on this fiber, returned
`other_classes = 0`. This is a replay of the supplied covering routine.
I did not independently reprove its entire class-sieve argument.

The independent C kernel factors each block of integers, obtains prime
coefficients from PARI `ellap`, and uses prime-power recursion and
multiplicativity. It caches prime coefficients. It does not use the
project’s new bit sieve. `evidence/check_segment.py` compared 50,000
coefficients with `ellan` on five small controls. The full sum used
950,000,000 terms. The exact dyadic enclosure and tail are computed
in `evidence/intervals.py` and `evidence/check_sixth.py`.

The independent sum was split into ranges 1–529,573,709 and
529,573,710–950,000,000. Both used a separately implemented segmented
factorization kernel and PARI prime coefficients. The shifted kernel
matched PARI's coefficient lists on 15,000 control entries. The first
sum was 7.040567670021077054717e+00 and the second was -1.411522046607287301387e-09. The first agrees with
the stored value to the displayed precision.

The exact geometric tail bound is at most 4.0098886460464637680376536188851889E-7.
The rounding allowance is at most 0.0000051411924088119056432473891764906071. The resulting
enclosure for L(E,1) is [7.0405621264282815915576926474584616, 7.0405732107908284246617327497675384].
The real period lies in [0.00085944429548466794138896837893022208, 0.00085944429548466794138896837893022209].
With torsion order 8, the interval for 64 L(E,1)/Omega is
[524287.58729186123253183836293457583, 524288.41270801295329683747534385580]. Its only integer is
524288, consistent with L(E,1)/Omega = k/64. The interval alone does
not establish that exact equality. See `evidence/sixth-combined.json`.

The two implementations share PARI for prime coefficients. The sum
and coefficient reconstruction were independently implemented.
The decimal enclosures in the combined JSON are rounded outward.

For the period, I used the minimal model’s three ordered real roots
$e_1>e_2>e_3$. Integration of $dx/(2y)$ over both real components
gives
\[
 \Omega=\frac{2\pi}
 {\sqrt{e_1-e_3}\,\operatorname{AGM}(1,\sqrt{(e_1-e_2)/(e_1-e_3)})}.
\]
This follows by substituting in the integral from $e_1$ to infinity,
doubling for the return path and then doubling for the second component.
The AGM identity is given by the NIST DLMF [olver2026, §19.8(i),
Eq. 19.8.5]. Rational lower and upper bounds on square roots and AGM
iterates enclose the period. The numerical GP period agrees to the displayed
digits. The interval for $t^2 L/\Omega$ tests consistency with
an integer $k$. It does not prove an exact equality or the BSD
conjecture. The analytic nonvanishing implication for rank zero uses
the modularity and rank-zero theorem, as described by Cipollini
[cipollini2026, §3] and Peschmann [peschmann2026, §4.4].
I did not reprove those theorems.

### Counts and earlier certificates

`evidence/audit_counts.py` rebuilt the models, conductors, root numbers
and torsion for the 37 new rows and six omitted jobs. It compared the
first 82 rows with the earlier R-021 conductor cutoff, checked the
new stored inequalities against exact tail bounds, and recomputed
both open lists using `fiber_status.collect`. The 125 jobs split into
119 evaluated and six refused. All six refused jobs have the prescribed
geometric tail bound greater than 1 even at B = 10⁹. Their estimated
requested term counts range from 1,194,191,522 to 1,785,222,087.
This is a limit of this certificate’s chosen tail rule.

Six new rows certify nonzero on five fibers. The five earlier
certificates were checked here against the independent outputs in the
01:45 review stored in the snapshot as second-hand computations [perfectcuboid2026, review
`2026-12-22T0145-chatgpt-review-r021-lvalues`, `sums-rest`].
I compared their models and sums with the current rows and checked the exact
tail inequalities. I did not rerun those five sums. The 31 other
new rows have stored `|S| < 10⁻⁴` and do not certify. I checked their
stored values and classification, without independently recomputing
those 31 sums. A small truncated sum does not establish L = 0.

The counts are 2,421 settled and 121 open out of 2,542. Including
the supplied Magma results gives 2,433 settled and 109 open. Four
of the five newly settled fibers already appear in the conditional
set. The Magma runs in R-022 were not rerun. See `evidence/counts.json`.

### Exact bounds, arithmetic and remaining gaps

Machin’s formula and the alternating arctangent series enclose π
with rational endpoints. Integer square root bounds √N. The code
rounds the endpoints for $x=2\pi/\sqrt{N}$ outward to a dyadic grid.
For $0<x<2$, the degree-60 polynomial for $e^{-x}$ has a
Lagrange remainder at most $x^{61}/61!$. Since the exponential is
decreasing, the two endpoint evaluations enclose q. The floor of
$2^{63}q_{lo}$ is Qd. The code returns only when
$q_{hi}<(Qd+1)/2^{63}$, giving
$Qd\leq 2^{63}q<Qd+1$. A failed enclosure raises an error.

Each multiplication in `pow_up` rounds upward on its 256-bit grid.
Induction on square-and-multiply gives an upper bound for
$q_h^{B+1}$, with $q_h=(Qd+1)/2^{63}$. In the admitted range
 $11\leq N<2^{64}$, $q_h<1$. Indeed, for $x=2\pi/\sqrt N$,
$1-e^{-x}\geq x/(1+x)>2^{-63}$. Thus the returned rational T bounds
$4q_h^{B+1}/(1-q_h)$. The estimate $|a_n|\leq d(n)\sqrt n\leq
2n$ gives this geometric tail bound for the L-series.

Write $u=2^{-64}$ and $q_d=Qd/2^{63}$. On the C program’s admitted
range $q_d\geq 1/8$, so $q/q_d<1+16u$.
For $B\leq10^9$, the relative change of a term from replacing
$q_d^n$ with $q^n$ is at most $(1+16u)^B-1$.
The rounding of the repeated products, division and summation is
bounded by $\gamma_{2B+2}$, with $\gamma_k=ku/(1-ku)$. Combining the two
bounds and allowing for the computed absolute sum leaves room in
$32(B+2)u\widehat A$, with the printing allowances in `certify`.
The independent kernel uses 20 in place of 32. If $A_d$ is the exact
absolute sum at $q_d$, then the sum rounding error is at most
$\gamma_{2B+2}A_d$ and the computed absolute sum differs from $A_d$
by at most the same amount. Dividing the total bound by
$1-\gamma_{2B+2}$ still gives a factor below $20(B+2)u$ over the
admitted range, since $(1+16u)^B-1$ is less
than $16.000001 Bu$ there.

The underflow guard checks the computed final power against
$2^{64}\mathrm{LDBL\_MIN}$. Its relative error is much smaller
than that safety factor. With monotone powers and
$|2a_n/n|\geq2/B$ for nonzero terms, accepted powers and terms
stay normal. Cancellation of representable values into the subnormal
range is exact. The synthetic boundary test accepted B = 5439 and
rejected B = 5440 at $q_d=1/8$ on this platform. The guard checks
the rounded power, so it does not prove a literal exact-power
comparison at the threshold. It supplies the needed normal-range
margin. See `evidence/preflight.json`.

The bit sieve marks multiples from $p^2$, leaving precisely primes.
For each prime it computes $a_{p^e}$ by the standard good-prime
recursion or $a_p^e$ at a bad prime. Each integer j is visited once
per distinct prime divisor and multiplied by the matching prime-power
coefficient. Multiplicativity proves the result. For $n\leq10^9$,
$|a_n|\leq d(n)\sqrt n\leq2n<2^{31}-1$.
The partial products are coefficients of divisors of n, so they obey
the same bound. The 64-bit products and prime-power recursion fit
in signed 64 bits under these bounds. The code also checks the
32-bit range before storing. The arrays use about 4.125 bytes per
term, excluding other allocations. An instrumented copy under
undefined-behavior sanitization matched 60,000 `ellan` coefficients
on six curves. See `evidence/coefficients-result.json`.

The Python cap rejects B > 10⁹ before coefficient preparation or
the C build. It first computes the root number, conductor and B,
so some work occurs before rejection. The selected B is based on
floating-point estimates, while the certificate uses the recomputed
exact bound. The six refused cases were exercised with a stub that
fails if coefficient preparation is reached.

The targeted pytest run passed 26 tests. Its exact-bound test visits
all 1,318 stored certified rows and rechecks `|S| > T + R` using
the stored S and R. It also compares the stored tail with a relative
tolerance of 10⁻⁶. It does not recompute every sum or prove the
stored rounding allowance. My stricter audit found 664 stored
decimal tails below the exact rational upper bound by at most
1.59 × 10⁻¹⁶ relative. All 1,318 strict inequalities still passed
with the exact tail and stored R. A further check allowing conservatively for binary64 serialization
left all inequalities positive, with minimum margin
0.004225952190750832. See `evidence/serialization-audit.json`. Four of the six new stored tails round below
the exact bound. Conversion to binary64 loses the outward-bound
property. Store rational bounds or round exported bounds outward and
allow for S serialization. This issue did not change the six new
certification decisions. See `evidence/stored-audit.json`.

## Verification scope

The calculations use the supplied archive and PARI arithmetic.
No unrestricted perfect-cuboid proof follows from these bounded
censuses. The project snapshot supplies the project-specific
evidence and earlier review [perfectcuboid2026]. The bibliography
and source details are in `review-response.json` and
`references.bib`. I read the cited paper sections and software
documentation. I did not independently reproduce the papers’
larger results.
