# Perfect Cuboid review

## Execution declaration

ChatGPT Work Mode, agent. The user reported selector **6 Luna**, version **6**, effort **Extra High**. The review started **2026-12-23 10:29:56 −05:00** (America/New_York). Finished **2026-12-23T10:57-0500**. Custom instructions, project instructions and supplied conversation memory were active. The review used the shell and Python, PARI/GP and cypari2, pytest, file reading and hashing, ZIP tools, web search and paper reading, and a GitHub read attempt. No project commits or changes were made. Runtime and utility versions are recorded in the JSON sources under [python2026], [pytest2026], [sympy2026], [jsonschema2026], [cypari22026], [lean2026], [git2026], [bash2026], [infozip2026] and [coreutils2026].

The installed Python was 3.12.16, pytest 9.2.0, SymPy 1.14.0, jsonschema 4.26.0, cypari2 2.2.4 and PARI/GP 2.19.1. The local cypari2 build has a two-line compatibility patch for PARI 2.19.1, included in `evidence/cypari2-pari-2.19.1.patch`. The PARI source archive SHA-256 was `419553b11ff8c3ecb8e9031b7d91d7cee003a5d721e685fcb499565c96fe2943`, matching the official download listing [parigp2026]. The cypari2 source archive SHA-256 matched the PyPI release listing [cypari22026] and was `f9f0e994a9a0b064619320411e1d9c303158847e055b58082efdade5ac97f613`. The installed Lean was 4.37.0, commit `8ace68f13a4e75a6379035dc8cb6366221ca8c1d`, and Lake was `5.0.0-src+8ace68f`. The requested checks do not use Lean. The snapshot pins Mathlib `863b4fa6ef1ceaa4cc239a10006b71955bb73dcd`; it was not installed or built for this review.

## Verdict

**R-019 — disputed as a complete repaired implementation.** The withdrawal remains appropriate. The local tail calculations agree on the 59-fiber dataset, and the principal mathematical estimates checked below are sound under their stated hypotheses. A fresh call to `run_qc_proved` fails because the intended assignment to the caller's PARI instance is inside the docstring. There is also an independently reproduced precision defect for short configurable sigma series. Neither finding establishes that the reported default (101, 4) sieve output is wrong. No fiber is counted or recertified here.

The provided archive's ZIP comment names commit `b885938bb7aceeb1b9db4ddb48bad686e907d424`. The repository ZIP SHA-256 was `27cf7f29ca608f0e1f07a7ae5e6c54a4a2e961055645f693d2ffe66e9ee26d80`. The outer upload SHA-256 was `c6e7712ca622ae1e5b71902a0021a09b5fc39330956ff47846f14867dbde723b`. The GitHub connector returned 404 for that ref, so I could not authenticate the archive against a public Git tree. All five package manifest checks passed, and all 26 request-file SHA-256 values matched. I opened and read every requested file in full programmatically as UTF-8, parsed Python files and CSVs, and inspected the passages relevant to the requested corrections. This was not a fresh proof of every historical claim in the files. `evidence/inventory.json` records the files and hashes. The supplied snapshot has no .git directory. `tools/check_all.py --no-tests` stopped at `git ls-files` in the layout check. I ran the requested tests directly. The archive's ledger marks R-019 GAP-FOUND. [atmaninfinity2026, results/ledger.json and docs/conventions/writing.md]

## Part 1 — local sets

**Lemma B confirmed with its exclusions.** For odd q and s outside {0, r1, r2, r3}, a point with x²=s requires both s and c∏(s−ri) to be nonzero squares in Qq. Conversely choose their square roots independently for x and Y. The square criterion is even valuation and square unit residue, by Hensel's lemma. At s=0 or a branch value, that equivalence in this form does not apply. At a branch value Y=0, and a square rj gives the corresponding point. The text treats s=0 by continuity on the smooth curve and the poles at the chosen rk separately. For Q1,Q2≠O, the local heights are continuous at these points. The exceptional points are limits of points away from the finite exceptional set. [atmaninfinity2026, docs/math/covering-qc-local-sets.md, Lemma B and the two exceptional-point sections]

**Claim D confirmed as a piecewise-polynomial argument.** If wj=αj+βj h, the only branch changes of `lam_formula` occur at wj=0, wj=wk and Σwj=m. Away from these values the chosen minimum and cap are fixed, so each height is affine or −M(m−M)/m with affine M. The difference has degree at most two. A polynomial of degree at most two taking the same value at three distinct steps is constant. The same argument handles min(w)<0, where the selected minimum is affine. This is a statement on a fixed final piece and does not follow from three samples before the last breakpoint.

The project implementation computes the rational breakpoints. Its `slope_tail` expression in `src/covering_qc_localsets.py:327` can return zero when the first two values agree and the third differs. Thus its literal condition does not implement the stated three-value test for arbitrary quadratics. On a genuine unbounded final piece of this particular formula the result is actually affine or constant. If a w becomes negative, the eventual minimum is affine. Otherwise all slopes are nonnegative, and Σw either eventually exceeds the cap or is constant. Consequently this particular final-piece case is safe when the w functions really are affine. A direct three-way equality check would match the proof more clearly.

I reran `tail_check` on the 59 open fibers selected from the two covering-QC CSVs. It returned 4,466 tails, no bad slopes and no out-of-range starts. A separate implementation factored each linear numerator and denominator of Xi−ej, checked that finite roots belong to {0, r1, r2, r3}, and derived the valuations along each tail from those factors. It tested square classes using 1 and a quadratic nonresidue. The largest least nonresidue was 13. The independent check found 4,466 tails and no failures. Its largest first-final-piece index was 6 and every tail was constant from its starting step. The project search over u<400 is therefore adequate on these data. This does not establish that cap for arbitrary primes. [atmaninfinity2026, src/covering_qc_localsets.py, tail_check and lam_formula]

Prior work for the local-height formula is Bianchi [bianchi2020, Lemma 2.1, Proposition 2.4 and Table 1] and Cremona, Prickett and Siksek [cremonaprickettsiksek2005, Proposition 5]. I found no prior source for this project's particular tail enumeration or fiber count.

## Part 2 — sigma bound

**The bound is confirmed given the integral canonical sigma hypothesis.** For a good ordinary integral model at p>3, Blakestad and Grant [blakestad2023, §3] give the integral sigma in the parameter t. They attribute the construction to Mazur and Tate. The invariant differential has integral coefficients, so the coefficient of t^d in L(t) has valuation at least −v_p(d)≥−log_p d.

A term in the coefficient of t^k in (δL²/2)^j/j! has 2j positive degrees d_i summing to k. Its valuation is at least jD−v_p(j!)−Σlog_p d_i. Since v_p(j!)≤j/(p−1) and ∏d_i≤(k/(2j))^(2j), this is at least j[A−2log_p(k/(2j))], A=D−1/(p−1). For y=k/(2j), minimize (A−2log_p y)/(2y) over positive y. The stationary point is y=e p^(A/2), and the minimum is −1/(e ln(p) p^(A/2)). The j=0 term is 1. Multiplication by the integral canonical sigma/t preserves this bound. This gives the stated −εk bound for the code's sigma/t when the difference in c has valuation at least D. The sign in the exponential does not affect the bound.

`sigma_envelope` rounds to a rational upper bound in the tested range. `compose_small` receives a_s=−ε in both disk routines. Its advertised availability of NT−1 coefficients has a separate problem described in Part 4. The floating-point rounding margin in `sigma_envelope` is not itself a formal certificate for every possible input. A rational conservative bound would remove that dependency.

## Part 3 — change of c

**Confirmed under the height normalization used.** With sigma = z exp(−G(z)), G''=x(z)−z⁻²+c. Changing c by δ changes G by δz²/2, and −2 log sigma changes by +δz². For Q with mQ in the formal group, division by m² gives +δ Log(Q)². For PARI's height vector (f,g), the second coordinate is −Log(Q)² in this normalization, so f−c g changes by +δ Log(Q)². Hence h(G)/Log(G)² changes by δ and the two changes in λ−c_i Log(Q)² cancel. If separate values of c are used, the residual is (δ1−δ2)Log(Q)². The valuation bound is at least min(D1,D2)+v(Log(Q)²); the two terms in the difference need not be independent.

I checked the model transformation numerically on both (101, 4) quotients. The short-model translation r was −1/12. The valuation of c_short−c_min−r was at least 18, as was that of g/Log(G)²+1. The relative log precision was 18 on both quotients. `c_error` shifts the L² coefficient envelope by D and adds a ball for each quotient. This is conservative for those inputs, assuming PARI's stated absolute precision. [atmaninfinity2026, src/local_heights.py, sigma_series and src/covering_qc_series.py, c_error and short_model]

## Part 4 — implementation and tests

The omitted-term bound in `compose_small` follows from ord((u^n)_k)≥sk+nb and the outer coefficient bound. For m≥n_stop, the inequality ln(m/n_stop)≤(m−n_stop)/n_stop gives the stated bound once β n_stop ln p≥a_e, β=b+a_s>0. The code checks that condition and attaches O(p^floor(omit)) to every output coefficient. `env_min_from` checks the start of each power-of-p block until the successive block minima can only increase. Its exact minimum covers all k≥K for s>0. The shift tail error follows by expanding (a+p^jU)^k with integral binomial coefficients. `refine_for_k` now checks the constant's precision as well as the nonconstant coefficients and omitted tail.

**Fresh entry point fails.** In `src/covering_qc_series.py:443–453`, the lines `global pari` and `pari = qc.pari` are text inside the triple-quoted docstring. A fresh process calling `run_qc_proved` on a real CoveringQC raises `AttributeError: 'NoneType' object has no attribute 'ellinit'`. The test first calls `configure`, which masks the defect. Move the declaration and assignment after the docstring. The disk calls now pass `gens=qc.G` to both routines, which is the needed generator alignment. Intercepted calls with negated generators at p=43 passed the caller’s generator object to both disk types. [atmaninfinity2026, src/covering_qc_series.py, run_qc_proved]

**Short configurable sigma series can overstate precision.** The code computes sigma inputs to `4*N+20` terms, pads a truncated series to NT, then passes `n_avail=NT−1` to `compose_small`. Padding does not establish the missing coefficients. In a standalone reproduction with p=11, E:y²=x³−x+1, N=4, PREC=100, NT=120, the 36-term construction first differs from a 180-term construction at coefficient 36. Composing with u=11+121T (a valid input envelope) gives a difference in the constant coefficient of valuation 33, while the short path reports precision 64. The input and short/long constructions are in `evidence/diagnostics.py sigma`. This is a counterexample to the general configurable precision claim. It is not a counterexample to the default N=18, PREC=30 fiber results. Compute sufficient true sigma terms for every outer coefficient used, or cap `n_avail` at a justified number of true coefficients and carry the omitted error. The same concern applies wherever a truncated series is padded. For the four reported examples at p=11, I compared the 92- and 180-term constructions on both short models. The first differing coefficient was 92, and the minimum observed n+v(error_n) over n=92,…,118 was 84. The ordinary-disk configuration’s stopping threshold is 78. The sampled default calculations showed no effect from this issue.

**A further guard is missing in the standalone quotient helper.** `refine_for_k` checks the precision of the numerator but does not check the denominator's relative precision before taking k mod p². With L(0)=11+O(11¹⁰) and logG=11+O(11²), it returns 1. Exact denominators 11 and 132 both fit that ball and give 1 and 111 modulo 121. The actual sample logG values had 18 relative digits, so this example does not establish a failure on the sample fibers. Check `padicprec(logG,p)−v(logG)≥2`, or check the quotient's precision before lifting.

The 22 targeted tests passed. In isolated copies, I injected a one-digit shift error, dropped the composition error, replaced the infinite envelope search by a 400-index window, and removed the numerator precision guard. Each corresponding added test failed. Replacing both `gens=qc.G` calls by `gens=None` left the pipeline test passing. The test does not exercise a caller with different generators. No test caught the fresh-instance problem. The sigma test checks only that ε is small and positive. Add tests for these three cases and the denominator precision example.

## Part 5 — example pipeline

After explicit configuration, the (101, 4) X_pm calculation at p=11 gave the same 84 candidates and moduli (484, 121) as the old implementation. The sieve left zero survivors. Its successive counts were 84 → 36 → 12 → 8 → 4 → 0 at primes 929, 947, 167, 2909 and 2963. The targeted pytest run also passed the ordinary and Weierstrass disk comparisons. [atmaninfinity2026, src/covering_qc.py and src/covering_qc_series.py]

I ran the disk routines on all four examples in the note at p=11. Using one Y branch per x residue, the results were as follows.

| Fiber and family | Disks | Targets | Unproved | Different from old |
| --- | ---: | ---: | ---: | ---: |
| (101, 4), X_pm | 8 | 126 | 0 | 0 |
| (101, 56), X_puv | 4 | 1,944 | 0 | 0 |
| (101, 84), X_pm | 8 | 396 | 0 | 0 |
| (104, 53), X_pm | 8 | 528 | 0 | 0 |

The comparison is against the old truncated-series code, which is not an independent proof of completeness. Per-disk output is in `evidence/disks.jsonl`. The sample comparisons and the separate mathematical estimates address different questions.

The sieve computation is conditional on the covering-class, rank, saturation and local-set hypotheses. I did not independently re-prove the historic L-value certificates or the T² exclusions in the withdrawn statement. No new exclusion is asserted.

## Reproduction

The included `snapshot/` contains all 26 requested files and the additional CSVs needed for the tail selection. It is a partial copy of the supplied archive. The original full repository ZIP is omitted from this response. The original request, schemas and package checksum manifest are in `input/`. All paths below are relative to this response. Use Python 3.12 with the versions above and set `PYTHONPATH=$PWD/snapshot/src`.

```sh
python evidence/inventory.py snapshot input/review-request.json
python -m pytest -q snapshot/tests/test_bseries.py snapshot/tests/test_covering_qc_localsets.py snapshot/tests/test_covering_qc_q2.py snapshot/tests/test_covering_qc_series.py
python evidence/independent_tails.py snapshot/data/census
python evidence/tails.py snapshot/data/census/covering_qc_m101_150.csv
python evidence/diagnostics.py entry
python evidence/diagnostics.py quotient
python evidence/diagnostics.py sigma
python evidence/diagnostics.py model
python evidence/generator_forwarding.py
python evidence/sigma_default.py
python evidence/pipeline.py
python evidence/all_disks.py
```

The disk and sieve runs can take several minutes. The `run_qc_proved` example explicitly calls `configure` to reproduce the existing test. The unconfigured failure is a separate check. Logs and mutation results are in `evidence/`. The mutation experiments used temporary source copies. Run `python evidence/mutations.py shift compose precision env gens` to repeat them. The gens mutation takes longer. The response schema was validated with jsonschema Draft 2020-12 and format checking.

## Prior work and sources

The JSON `sources` list gives the complete keys and identifiers. Bianchi and Padurariu [bianchipadurariu2022, §§3.3–3.5] develop precision estimates for logarithms and local-height terms in bielliptic quadratic Chabauty. Their bounds provide related prior work. I did not find the exact project-specific epsilon, implementation or tail enumeration in that paper. Blakestad and Grant [blakestad2023, §3] describe the integral sigma function and attribute it to Mazur and Tate. This attribution to Mazur and Tate is second-hand. The local-height facts used here are in Bianchi [bianchi2020, Lemma 2.1 and Proposition 2.4] and Cremona, Prickett and Siksek [cremonaprickettsiksek2005, Proposition 5]. The numerical counterexamples and code observations are from this review.
