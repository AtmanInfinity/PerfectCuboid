# Independent review of R-019 repair

Finished **2026-12-23 09:37 EST (UTC-05:00)** (America/New_York). Started **2026-12-23 09:03:14 EST** (UTC−05:00).

## Execution declaration

ChatGPT Work Mode, agent. The user reported the selector as **6 Luna**, **Extra High**. The model label is the version information supplied by the selector. Custom instructions and memory were active, including project context. Tools used were web search and page reading, shell and code execution, local file reading, PARI/GP through cypari2, Python, SymPy, pytest, jsonschema, Git, and Lean/Lake version commands. No Lean proof was checked.

## Result and scope

**Disputed as written.** The literal realisability equivalence in Lemma B is false at branch values. The finite local target inclusion for the 59 specified fibers was confirmed after separating those exceptional points. The tail argument's 200-step justification needs a bound. The independent breakpoint audit supplies one for these fibers. These findings concern the repair of gap (b) only. No fiber is newly excluded here. The root-tail gap (a) remains open.

R-019 is withdrawn in the supplied ledger. I read its historical statement and data, but did not recompute its L-values, twist correction, 79 exclusions, or total census. The original exclusions remain unestablished by this review. In particular the p-adic root code still checks only finitely many coefficients without a bound on the omitted series [atmaninfinity2026, `src/covering_qc.py`, `roots_of_series`]. This is a separate unresolved issue.

## Inputs and identity

I opened and read all **16** files listed in the request. The five entries in the supplied manifest and the 16 file hashes matched. The request passed its schema. See `out/evidence/input-verification.json` and `verify_inputs.py`. The repository archive comment was `70dd96c7b0cd62791b44e4df8c4ececee1af3276`. The archive lacked Git objects, so I could not authenticate the commit tree independently. I used the supplied snapshot [atmaninfinity2026, requested files and conventions]. Its stated commit was not independently fetched.

The included `source/` is a **review subset** of that snapshot. It contains the requested files and the extra dependencies and configuration used by the review. The original archive is needed to reproduce the full-project layout check. `python tools/check_all.py` from the extracted original snapshot stopped at `git ls-files` because the archive had no Git metadata. See `check-all.log`. The two requested pytest modules passed, 5 and 4 tests respectively. No full-project or Lean build was completed.

## Toolchain

| Tool | Version and installation |
|---|---|
| PARI/GP [parigroup2026] | 2.19.1, compiled from the upstream source tarball obtained via Debian's mirror. SHA-256 `419553b11ff8c3ecb8e9031b7d91d7cee003a5d721e685fcb499565c96fe2943` matched the checksum shown in the official download page’s indexed excerpt. The direct download endpoint was unavailable. |
| cypari2 [defeo2026] | 2.2.4, built from PyPI source against PARI 2.19.1. Source SHA-256 `f9f0e994a9a0b064619320411e1d9c303158847e055b58082efdade5ac97f613` matched PyPI metadata. The included two-line compatibility patch adjusts the new `initprimetable` signature. Runtime `version()` returned `[2,19,1]`. |
| Python [python2026] | 3.12.16, already available |
| pytest [pytest2026] | 9.2.0 |
| SymPy [sympy2026] | 1.14.0 |
| jsonschema [jsonschema2026] | 4.26.0 |
| Lean and Lake [lean2026] | Lean 4.37.0, commit `8ace68f13a4e75a6379035dc8cb6366221ca8c1d`; Lake `5.0.0-src+8ace68f`. Official release archive SHA-256 `7b808df6098591a7f3ce1d473e7a6d55043683fc9fb35242db744ce871f25a43` matched the release asset digest. |
| Git [git2026] and GCC [gcc2026] | 2.56.1 and 14.2.0 |

Python packages were installed from PyPI where missing. Lean's toolchain agrees with `lean/lean-toolchain`. The Mathlib revision in `lean/lakefile.toml` is `863b4fa6ef1ceaa4cc239a10006b71955bb73dcd`. I did not install or build Mathlib because this review has no Lean claim. No alternate Lean proof is asserted. See `versions.txt`, `source-sha256.txt`, and the compatibility patch.

## Part 1 · Lemmas A and B, Claim C

**A confirmed with the stated exclusion.** On the minimal model, write `x([n]Q)=A(X)/B(X)` with `B=ψ_n²`. The Tamagawa index `n` kills the component quotient. Bianchi [bianchi2020, §2.1.1, property (iv) and Lemma 2.1] gives the multiplication law and the identity-component height. Thus, for `nQ ≠ O`,

`n² λ(Q)/log(q) = max(0,−v_q(A/B)) − v_q(B) = −min(v_q(A),v_q(B))`.

Here `λ/log(q)` denotes the real normalization. In the p-adic setting replace the real logarithm by `log_p(q)` for `q ≠ p`. No factor of two is added. Cremona, Prickett and Siksek [cremonaprickettsiksek2005, equations (7)–(8), Proposition 5] use the matching real normalization for `Q_q`, where the local degree is one. A nonminimal model can shift the local height, so the minimal-model change matters [bianchi2020, equation (4)].

**B needs a correction.** For `s ∉ {0,r1,r2,r3}`, the two nonzero square tests are necessary and sufficient. Odd-prime Hensel lifting makes valuation parity and the residue square class decisive. At a branch value `s=rk` which is a rational square, the point `(±√rk,0)` exists, although the second factor is zero. In particular `X_pm` on (101,4) has this example with `s=r1=(U+V)²`. Allow zero squares in the existence statement, or restrict the lemma to nonbranch values. The enumeration deliberately skips zero factors and the exceptional points require the separate argument in Part 4.

**C confirmed in its stated odd multiplicative setting.** On the minimal model the three 2-torsion roots are integral. Modulo an odd prime the double root is the node. An integral point is singular precisely when its x-coordinate reduces to that root, since the completed-square y-coordinate then vanishes. Nonintegral x reduces to O. This proves C1. On the Tate curve, subtract the x-series from twice the y-series as appropriate to obtain
`2y+x = Σ_n w_n(1+w_n)/(1−w_n)³`, `w_n=q_T^n u`. Silverman [silverman1986, Appendix C §14] gives the uniformization series. Its parameter satisfies `v(q_T)=m`. For component `0<i<m`, the two least term valuations are `i` and `m−i`. They are unequal unless `i=m/2`, so the sum has valuation `min(i,m−i)` in the unequal case and at least `m/2` in the equal case. The unramified quadratic splitting extension preserves valuations and a minimal-model unit change preserves this valuation. The middle component therefore needs the inequality, exactly as in the note. The identity component and other components use [cremonaprickettsiksek2005, Proposition 5(b),(c)]. Taking `M=min(Σv(X−ej)/2,m/2)` recovers the symmetric component index, and `−M(m−M)/m` is the normalized height off the identity component. At 2 the odd-prime proof does not apply.

## Part 2 · Claim D

The rational coordinate maps have the form `Xi=ai+bi/(s−rk)`. Each `Xi−ej` is a linear numerator divided by `s−rk`. For the curves checked, its numerator is constant or has root in `{0,r1,r2,r3}`; `audit_breakpoints.py` verifies this by rational arithmetic. Thus for `s=z+q^t u`, `t>vmax`, every factor has valuation `t` or a fixed root-distance valuation. For `v(s)<−vmax`, each `s−rj` has valuation `v(s)`. The resulting `wj` are exactly affine in `t` on each tail. The two square classes depend on the unit modulo q and parity of t. Testing representatives of the two unit square classes suffices. For the project's finite primes the least nonresidue was at most 13, so its search over units below 400 does not miss a class.

The sentence inferring a last piece from `|wj|≤100` alone is insufficient. Breakpoints also involve `m` and sums of slopes. Furthermore the height formula is generally quadratic in `M`; piecewise affinity of the difference does not follow from Claim C alone. The audit includes roots of `wj=0`, pairwise differences `wj=wk`, and `Σwj=m`, then checks the final polynomial at three consecutive integer steps. On the 4,466 soluble tails, the largest starting absolute valuation was 14, the largest multiplicative index was 12, and all breakpoints were passed by step 7. Every final difference was constant and already within the enumeration range. No nonaffine integer-step differences occurred in these runs. The finite 200-step scan is therefore sufficient **for this data**. It is not a general proof for arbitrary fibers.

`odd_classes_audit.py` independently enumerates the integral s-domain with a root trie, tests square classes on the off-root children, and evaluates heights from the component formula. It also treats negative valuations. The 1,248 odd-prime/translate rows had no value outside the proposed sets. The greatest root-distance valuation was 6, so the negative range to −7 overlaps the infinite tail. `breakpoint-audit.jsonl` and `odd-classes-audit.jsonl` contain the results. The note's “1,366 odd-prime rows” includes 118 rows at 2, giving 1,248 + 118 = 1,366.

## Part 3 · Claim E

The Taylor test is sufficient by the ultrametric inequality. For an integral variable `h`, if the constant coefficient has valuation `v0` and all positive-degree coefficients have valuation greater than `v0`, the polynomial has valuation `v0` throughout the ball. A minimum is fixed if one side has a fixed valuation and the other has lower bound at least that valuation. The code's stronger three-digit test on `s` and `c∏(s−ri)` fixes unit classes modulo 8, which is the square criterion over `Q_2`. These are sufficient tests, so unresolved balls must be reported rather than discarded.

The bounded domain is `2^-7 Z_2`. Each omitted root disc is covered by the matching `q2_tails` check, and `v_2(s)<−7` is the infinity chart `w=1/s ∈ 2^8 Z_2` apart from its center. Each shrinking 2-adic disc splits into its central half and the single outer annulus. A pole disc uses the common factor `s−rk`. Since the degrees of A and B are `n²` and `n²−1`, the expression becomes
`v(D)−min(v(Ã),v(B̃)+v(D))/n²`. Once `v(D)>v(Ã)−v(B̃)`, the minimum is `v(Ã)`, and the two `v(D)` terms differ by the fixed valuation of their leading-coefficient ratio. This gives the pole-disc difference. Centers with `Qi=O` are outside the height domain.

I ran `q2_classes` and `q2_tails` on all 59 fibers. The (128,27) class run needed about 198 seconds after an earlier 180-second timeout. Combined results were **21,244 classes, zero unresolved, zero outside values, zero failed tail discs**. The requested 5 and 4 unit tests passed. I did not repeat the note's four brute-force `K` runs. They are not needed for the exact ball argument. The original run outputs and their aggregation are in `q2-batch.jsonl`, `q2-remainder.jsonl`, `q2-128-classes.log`, `q2-tails-128.log`, and `summary.json`.

There is also a shorter independent inclusion argument. Write `h=v(s−rk)`, `Ai=v(bi)`, with `ai,bi` as above. For all 118 translates, `ai` is integral, `Ai≥0`, and `v(rk)=0`. If `h≤min(A1,A2)`, both x-coordinates are integral. Bianchi [bianchi2020, Proposition 2.4 and Table 1] bounds their heights by the respective minimal-model sets with zero adjoined. If `h>max(A1,A2)`, both are nonintegral and their height difference is `A2−A1`. If `A1<h≤A2`, the first height is `h−A1`, an integer in `1,…,A2−A1`, and the second belongs to its integral-coordinate set. The reverse inequality gives the symmetric case. These are exactly the branches included by the project's target construction. `q2_table_proof.py` independently transcribes the table, checks integrality, and verifies inclusion for all 118 translates. This supplies a proof of target inclusion without relying on the class counts.

## Part 4 · Exceptional points

If `nQ=O` with `Q≠O`, the quotient `A/B` has `B=0` but `A≠0`, since multiplication on the elliptic curve is a morphism and its x-coordinate numerator and denominator are coprime. In the minimum formula the extension is `−v(A)/n²`. This is also the limit of nearby nonexceptional values. Local height is continuous away from O [bianchi2020, §2.1.1]. Nonbranch points are locally dense on the smooth curve near any local point. The same continuity applies to `x=0`, infinity, and the non-pole branch centers once their images are finite and nonzero.

The translated maps have `Qi=O` precisely at `s=rk` on the relevant affine chart. There `Y=0`. The rational cuboid points covered by [atmaninfinity2026, `docs/math/covering-bielliptic-qc.md`, Proposition 1.1] have `Y≠0` under its nondegeneracy hypotheses. Thus these poles do not enter the intended application. I checked the translation formula and the nonzero factors in those maps. For X_pm, a zero of the Y factor with nonzero s and q+ would force x²=R+². Then q−²=q+² forces s²=1, excluded. For X_puv and X_muv, x²=W² would force the corresponding u_∓²=1, impossible since UV≠0. The other rational root x²=R_∓² would force s²=2, impossible for rational s. The remaining possible root x²=2W² is not rational. I did not reprove the preceding global covering-class reduction. The phrase “isolated points” in the note should refer to exceptional locations of these maps, not isolated points of the local curve.

## Part 5 · Independent examples

`independent_local.py` constructs the division polynomials with SymPy recurrences, uses homogeneous polynomials in two coordinate charts, and splits p-adic balls by exact valuation and square-class bounds. PARI provides minimal models and Tamagawa numbers. This calculation does not use the project's height enumeration. The resulting sets are compared with the project outputs in `local-comparison.jsonl`, `q2-comparison.jsonl`, and `odd-project-comparison.log`.

| Fiber and family | Prime | Both translates, independent normalized values |
|---|---:|---|
| (101,4), X_pm | 17 | {0} |
| (101,4), X_pm | 2 | {0} |
| (106,39), X_puv | 29 | {0} |
| (106,39), X_puv | 2 | {−2, −3/2} |

The independent sets lie in the project target sets. For the last row the project target is larger. These are local comparisons, with no conclusion about rational points.

## Prior work and reproducibility

The local-height multiplication law and component values predate this project in Cremona, Prickett and Siksek [cremonaprickettsiksek2005, Proposition 5] and Bianchi [bianchi2020, Lemma 2.1, Proposition 2.4, Table 1]. The Tate uniformization used in C2 is in Silverman [silverman1986, Appendix C §14]. I did not find the specific 59-fiber audit or paired-tail check in the sections read. The repository's attribution to Silverman 1988 and 1994 is reported second-hand here. I did not read those editions.

All paths below are relative to the ZIP root. Install the versions above, apply the included cypari2 patch when building against PARI 2.19.1, and set `PYTHONPATH=source/src`. Run from the root

```sh
python out/evidence/verify_inputs.py
python -m pytest -q source/tests/test_covering_qc_localsets.py source/tests/test_covering_qc_q2.py
python out/evidence/odd_classes_audit.py
python out/evidence/audit_breakpoints.py
python out/evidence/q2_table_proof.py
```

The source subset permits these checks. The staged test run also passed all nine tests. The manifest check of the original repository ZIP requires the supplied archive in the original `incoming/` directory. Batch outputs and the aggregation are included. `run_batch.py q2` and `q2_remaining.py` rerun project classes, with a time limit in the latter. For the slower (128,27) case use the command in `reproduce-128.sh`. `summarize.py` aggregates the saved runs. Evidence is a finite computation, conditional on the cited height and uniformization results and the supplied snapshot.

The JSON response contains the complete source register and validates against the supplied response schema.
