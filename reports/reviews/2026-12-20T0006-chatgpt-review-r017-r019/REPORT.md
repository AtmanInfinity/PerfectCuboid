# Independent review of R-017, R-018 and R-019

Finished **2026-12-20T00:06:36-05:00**. Review target `7b5cb6de67613f27689ef81bda1d6f3be2c9c258`.

## Summary

R-017's census and rank-zero counts reproduced. Some of its general mathematical justification was checked only in part. R-018's recorded numerical tests, curve metadata and one independently summed L-value reproduced. Its cumulative conclusion inherits the R-017 assumptions. R-019 contains a counterexample to a universal local-height assertion used by the unified QC code. Its 2,520/22 split is reproducible as a count of recorded flags, and is not established here as a count of proved exclusions. The counterexample does not produce a perfect cuboid. A conservative replacement for the particular faulty target still excluded the tested fiber in a conditional replay.

## Runtime and scope

ChatGPT Codex Work Mode, agent mode. The model was identified in the preceding conversation by the user as **6 Luna Extra high**. The current interface did not expose a separate release date or allow independent inspection of the effort selector. The reported model and effort are carried forward from that user-provided label. Started approximately 2026-12-19T23:51:14-05:00 (America/New_York), the first clock reading after work began. Custom instructions, project instructions and conversation memory were active. Tools included filesystem reading, shell and Python execution, GCC via the supplied tests, PARI/GP through Python, SymPy, JSON Schema validation and web search/open. No subagents were used.

The project snapshot is cited as [atmaninfinity2026]. The request listed 53 files. Every listed file was opened as bytes and its SHA-256 compared with the request. All matched. This was a complete machine read, not a line-by-line human review of every file. I examined the relevant mathematical documents, implementations, tests and data in detail. Other files were checked for integrity and used as inputs where applicable. The supplied commit could not be fetched at the requested GitHub URL. The archive is internally consistent with its manifest, but the commit identity could not be independently authenticated against GitHub. The requested SHA is the target identifier.

## R-017 — covering classes and rank zero

**Verdict — unclear for the full mathematical claim.** The reported computation and rank counts reproduced, subject to the remaining proof assumptions below.

* `evidence/replay.py` ran the supplied covering-class routine on all 423 fibers and compared dimensions, class counts and lists of good primes. No mismatches. The supplied status routine counted 2,414 settled and 128 open of 2,542. This reproduces the implementation and is not an independent implementation of its local images.
* `evidence/ranks.py` rebuilt a rank-zero argument for each of the 295 newly flagged fibers. For 187 it rebuilt and verified a PARI-free isogeny-graph certificate. For the other 108, PARI reported rank upper bound zero on at least one member of the isogeny class. I checked the required torsion on the chosen curve. The union of the recorded curve sets is 295, with 210 in the plus/minus union and 85 trace-only. The overlapping counts are 139, 117 and 177. The three example certificate checks in `samples.py` include an example where the PARI-free upper bound is 2 although PARI reports 0, so the two methods are not interchangeable.
* `algebra.py` checked the polynomial half-point identities, doubling coordinate and ordinate, the Gaussian infinity identity, one cross-cover identity and the three genus-two map identities. `covers.py` checked the displayed elliptic-to-quartic identity. Its torsion substitutions yield boundary values; the remaining torsion points give limits at poles or boundaries. `trace_map.py` checked that, writing the quartic coordinate as w, the cubic f(x) equals -8i times (w dx/dλ)^2. Thus y=(2-2i)w dx/dλ gives the required cubic ordinate. `trace.py` independently eliminated α and β. For e=8+8k the nontrivial remaining factor is kλ²+2λ⁴+2. For e=8−8k it is kλ²−2λ⁴−2. The e=−8 resultant has no permissible nonzero λ except boundary factors for k>2. These checks assume the nondegenerate chart and do not by themselves prove the complete descent argument.
* For the fixed Gaussian curve y²=x³−x, `covers.py` counted eight points at each of the split primes 5 and 13. Prime-to-residue-characteristic torsion injection gives the torsion bound 8 over Q(i). The rank-zero argument uses Fermat's square-area theorem and the quadratic-twist rank formula. The visible torsion gives x in {0, ±1, ±i}; the map from w²=μ⁴−1 has x=μ². This leaves μ in {0, ±1, ±i, ∞}, since ±i are nonsquares in Q(i). The rank formula and Fermat theorem were used as established results, with the corresponding discussion in Cipollini [cipollini2026, §2].
* I read `src/descent_cert.py`, especially the positive-witness verifier and isogeny path verification, and `src/covering_census.py`, especially the affine constraints and good-prime image routine. The verifier checks local square tests and linear independence of the prescribed dimensions. I did not independently prove the full good-prime image implementation, every cross-Kummer relation, the primality bound for every factor, or the full trace-lift argument. Consequently the rank certificates and class counts do not certify the entire geometric exclusion to my satisfaction.

Prior work includes Cipollini [cipollini2026, §2] for the same direct genus-five curve, correlated halves, identity/infinity splitting and trace curve. Stoll [stoll2019, abstract] describes diagonal genus-five curves and elliptic quotients in a different setting. The specific 101–150 dataset extends the bounded range in the supplied project. I did not establish priority for every row.

## R-018 — central L-values

**Verdict — unclear for the full claim.** The recorded numerical comparisons and curve metadata are confirmed with the scope below. The cumulative geometric conclusion depends on R-017.

`lcheck.py` opened the two relevant CSVs, checked all 39 rows, recomputed conductors, torsion orders and root numbers using PARI, and compared the recorded decimals as exact Fractions. It bounded exp(−2π/√N) using rational alternating series and square-root bounds, and verified every recorded tail bound by upward-rounded fixed-point exponentiation. All 39 inequalities matched their flags. The R-018 file has 31 rows and 22 passing, with 20 trace, one plus and one minus. Nine have |S|<10⁻⁶. The largest N in that file is 480694514681056, below 4.807×10¹⁴. The R-019 file has eight rows, five passing (four trace and one minus); its largest N is 1824215430505830. All these fibers have `other_classes=0` in the reproduced covering table, independently joined by `guards.py`. The full candidate-selection logic and original root-number/rank-lower-bound triage were not independently reconstructed from raw prior computations.

For (102,43), E_tr, B=2620016, I independently rebuilt coefficients by multiplicativity and prime-power recurrence and summed at 96-bit fixed-point precision. PARI supplied a_p. The result was approximately 2.970499134154838 versus recorded 2.9704991341548346. The absolute difference was about 3.33×10⁻¹⁵, with a fixed-point error bound 3.47×10⁻¹⁶, well within the recorded rounding bound 1.70×10⁻⁹. I did not recompute the other 38 sums independently or formally verify the C floating-point error proof. I used the standard modularity and Gross–Zagier/Kolyvagin implication from nonvanishing to rank zero as established mathematics. Recorded status arithmetic gives 2,436 settled and 106 open. These are bounded parameter fibers and do not settle the global conjecture.

## R-019 — QC and sieving

**Verdict — disputed.** Theorem 3.1(1) in `docs/math/covering-bielliptic-qc.md` and the branch at `src/t2_qc.py:162–166` return zero for a class of primes dividing U²−V². The asserted identity-component argument fails.

A counterexample on the actual fiber (107,84) uses U=4393, V=17976, W=18505, q=17 and T=975. Here v₁₇(U²−V²)=2. The valuations of T²+U², T²+V² and T²+W² are 2,2,0. Their unit residues are 9,4,15, all squares modulo 17. Hensel lifting produces a point of C(Q₁₇). On the minimal E_UV model its image R has integral x, v₁₇(ψ₂(R))=2, and 2R has integral x and nonsingular reduction. The local-height duplication identity gives λ₁₇(R)/log(17)=(0−2·2)/4=−1. The E_VW image is on a good minimal model with integral x and local height 0. The difference is −1, while the code returns {0}. `counterexample.py` and its log give the valuations, including the unit derivative at 2R. A doubled point need not reduce to the identity component merely because the component group has order two. Bianchi [bianchi2020, Prop. 2.4 and Table 1] supplies the local-height background.

The affected row is flagged excluded via uv_vw with p=11. `repair_replay.py` substitutes at q=17 a superset of differences from the two full minimal-model local-height tables. This replay still reports `final_surv=0` for (107,84). This addresses that target on that run alone. It does not repair the theorem generally or certify the other rows. Other concerns remain about completeness of `roots_of_series` in both QC implementations. I observed a check on the last three retained coefficients, but found no all-order bound in the code proving the omitted analytic tail cannot change the root set. Finite precision and possible multiple roots also require an explicit coverage argument. I did not find a demonstrated counterexample to the other 53 covering-QC rows.

### Responses to the requested checks

1. **R-017.** The algebra, resultants, sample certificates, all rank-zero rows and full class-output replay are described above. The independent checks are incomplete for the entire class-reduction proof.
2. **L-values.** All 39 Fraction inequalities, torsion, conductor, root number and recorded other-class guards were checked. One sum was independently reconstructed. The requested five new R-019 L-value flags were reproduced.
3. **Proposition 1.1 and Theorem 2.1.** The three map identities passed symbolic reduction in `algebra.py`. For X_pm the leading coefficient 2 and for X_puv/X_muv the leading coefficient −1 preclude rational infinity; evaluation at x=0 gives a nonsquare, and the extra nonrational roots cannot yield rational x. This supports the absence of the listed non-Weierstrass boundary points. The 2-torsion translation identity passed symbolically. I did not establish all shared odd-prime cancellations, the q=2 target-set coverage, or the full Weierstrass-disk and symmetry arguments independently. The supplied positive controls and symmetry test passed.
4. **Theorem 3.1 and sieve.** The q=17 calculation above disputes the claimed universal cancellation. I checked the half-point identities, and the basic formal-group pole cancellation follows from a common local parameter and unit leading terms. The general odd-bad-prime bounds and every infinity-chart implementation were not independently established. For the sieve, if d is the finite group exponent and g=gcd(M,d), multiplication by d/g kills M E(F_ell) since d divides M(d/g). This proves the stated factorization through the quotient. An index coprime to M lets a saturated subgroup represent the same quotient, provided the torsion and index assumptions hold. This algebra does not establish completeness of the p-adic root computation.
5. **Replays and controls.** `samples.py` reran covering exclusions (101,36) X_puv and (101,84) X_pm, and unified exclusions (104,3) uv_vw and (101,84) uw_vw. All returned zero final survivors using the project implementation. The supplied test suite passed 14 tests, including its two covering positive controls, a symmetry comparison, and the T=12 positive control on C_{5,9,16}. That last control is not a Pythagorean triple. `replay.py` reproduced the status sequence 2119/423, 2414/128, 2436/106, 2441/101, 2494/48, 2520/22 (settled/open). The R-019 flags split 5 L-values, 53 covering QC and 26 unified QC. Treat the final total as recorded status until the QC proof gaps are resolved.
6. **Novelty and clean-room.** The range extension is plausible for individual rows, with the above qualifications. No global priority or new general theorem was established. Cipollini [cipollini2026, §§2–3] already describes the same family, rank-zero arguments, bielliptic QC and correlated height sieves. Bianchi [bianchi2020, §2] develops local-height tables, and Bruin and Stoll [bruinstoll2009, §§2–3] describe the Mordell–Weil sieve. The identified local-height issue prevents endorsing the full QC novelty claim. I inspected imports and selected source files in the request; no obvious pasted third-party implementation was identified in those files. A full repository history, dependency provenance and license audit was unavailable. Clean-room compliance remains unverified. The inspected source references optional vendored Simon scripts in a separate directory, outside the requested file list.

## Reproduction and evidence

The `evidence/` directory contains the scripts and their outputs. Extract the supplied package to `review20/` in the working directory. Run scripts from that directory's parent, for example

```sh
python evidence/replay.py > replay.json
python evidence/algebra.py
python evidence/covers.py
python evidence/trace.py
python evidence/trace_map.py
python evidence/guards.py
python evidence/ranks.py
python evidence/lcheck.py
python evidence/counterexample.py
python evidence/repair_replay.py
python evidence/samples.py
PYTHONPATH=review20/src python -m pytest -q review20/tests
```

Dependencies used here are Python 3.12.16 [python2026], PARI/GP 2.19.1 [pari2026] through the cypari2 interface supplied by passagemath-pari 10.8.17 [passagemath2026], SymPy 1.14.0 [sympy2026], pytest 9.2.0 [pytest2026] and GCC 14.2.0 [gcc2026]. The actual run used additional local Python dependency paths. The project tests also require the supplied files, a C compiler and compatible extended precision. The review JSON validates against the supplied schema. Source keys below identify the works actually consulted. Software keys use the observation year, and identify the installed versions.

## Sources

* [atmaninfinity2026] AtmanInfinity/PerfectCuboid contributors, repository snapshot, commit as identified above, 2026. [Repository](https://github.com/AtmanInfinity/PerfectCuboid), accessed 2026-12-20. Read the attached snapshot; the specified commit was unavailable remotely.
* [cipollini2026] Ricky Cipollini, *Elimination of René Peschmann’s 968 Remaining Hard Fibers for the Perfect Cuboid Problem*, 2026, [arXiv:2609.14526v1](https://arxiv.org/abs/2609.14526v1), §§1–3, read 2026-12-20.
* [bianchi2020] Francesca Bianchi, *Quadratic Chabauty for (bi)elliptic curves and Kim’s conjecture*, 2020, [arXiv:1904.04622v2](https://arxiv.org/abs/1904.04622v2), §2, Proposition 2.4 and Table 1, read 2026-12-20.
* [bruinstoll2009] Nils Bruin and Michael Stoll, *The Mordell-Weil Sieve: Proving Non-Existence of Rational Points on Curves*, 2009, [arXiv:0906.1934](https://arxiv.org/abs/0906.1934), §§1–3, read 2026-12-20.
* [stoll2019] Michael Stoll, *Diagonal genus 5 curves, elliptic curves over Q(t), and rational diophantine quintuples*, 2019, [DOI 10.4064/aa180416-4-10](https://doi.org/10.4064/aa180416-4-10). Read the publisher’s abstract only, 2026-12-20.

The installed JSON Schema validator [jsonschema2026] validated `review-response.json` against the attached schema.
