# Independent review of PerfectCuboid

## Run declaration

| Item | Recorded value |
|---|---|
| Product and mode | ChatGPT Work Mode, Codex agent |
| Model | 6 Luna, as supplied by the user from the product display |
| Model version | 6, from the same displayed label. No separate release identifier was visible |
| Reasoning setting | Extra high, supplied by the user from the product display |
| Start | 2026-12-17 23:49:16 America/New_York (UTC−05:00), first observed clock reading after startup |
| Context | System and developer instructions, project instructions and a supplied memory/conversation summary were active |
| Tools | File reading, shell and Python execution, GCC, SymPy, PARI/GP 2.19.1 through cypari2, pytest, jsonschema, web search and GitHub source inspection |

The exact request-arrival instant was not exposed. The timestamp is the first observed clock reading. Model and effort labels were supplied by the user. No subagents were used.

## Scope and conclusion

The supplied snapshot claims commit `e7b671874f1371de0e5a7af0ac01a5e43c5dfc9c`. The archive comment agrees. The archive does not contain Git object history sufficient to authenticate that commit independently. All 27 files listed in the request were opened as bytes, hashed, and matched against their supplied SHA-256 values. Relevant source, documentation and certificates were inspected, and the relevant data tables were parsed and tested as described below. Byte-reading every file does not mean manually reading every row. `checksums.json` records the requested comparisons and `input-sha256.json` fingerprints the full snapshot and input files.

R-010 through R-015 are confirmed within the stated computational and mathematical scope. R-016 has a scope discrepancy. Its recorded successful tests and aggregate counts agree, but 23 eligible E_UW curves were also absent from the recorded tests. The independent supplemental sums on those curves did not certify nonvanishing. The verdict is disputed for the exhaustive reading of the testing claim. Numerical failure to certify is not proof of a zero.

The work does not solve the perfect cuboid problem. It does not establish priority for an original theorem. The main mathematical exclusion arguments use known elliptic-curve results. The larger per-fiber census may be a new computation, but the literature search was selective.

## Claim verdicts

### R-010 — confirmed

Reconstructed the E3 model from the pair quartic, checked the rank-zero and ambiguous selections against fresh PARI descents, and recomputed the central sums for all 468 recorded nonzero cases using an independent C summation routine. All 468 intervals exclude zero under the numerical assumptions below. The other 56 were numerically small in a separate PARI evaluation. This is a numerical zero classification only.

Evidence includes `e3-census-check.jsonl`, `independent-e3all.jsonl`, `zero-check.jsonl`, `algebra-check.json`. Peschmann, Theorem 4.5 and §4.4, reports the same 359 descent plus 468 analytic E3 exclusions for m ≤ 100. See `sources.md`.

### R-011 — confirmed

The same independent procedure covered all 682 recorded nonzero cases for 101 ≤ m ≤ 150. The other 149 were numerically small. The 1,052 total includes the 370 rank-zero cases already recorded by R-009. Fresh PARI descents occasionally improved a historical lower rank bound from 0 to 2. This does not change which curves have rank upper bound 0. The old ambiguity labels are historical, not a claim that the strongest current descent remains ambiguous.

Evidence includes `independent-e3all.jsonl`, `zero-check.jsonl`, `e3-census-check.jsonl`, `aggregate.json`. Peschmann gives the E3 criterion and earlier-range examples. No public source containing this exact larger-range count was found in the search performed.

### R-012 — confirmed

Ran the supplied certificate verifier on both exact descent certificate files. Independently built the E3 curves and used PARI ellrank and elltors on all 127 rows. The counts are 68 and 59 in the two ranges. Enumerating coprime opposite-parity parameters gives 8,125 admissible fibers in 151 ≤ m ≤ 250, leaving 7,998 unclassified by this screen. Other methods could decide some of them.

Evidence includes `shipped-verifier.log`, `r012-pari.json`, `screen-check.json`, `screen_check.py`. Peschmann and de Grey, Gibbs and Helm use related elliptic-curve criteria. No exact 127-row result for this range was located in the sources examined.

### R-013 — confirmed

Reconstructed the admissible fibers and the disjoint incremental exclusions. The count is 1,052 E3, 592 additional pair, and 258 additional E_2b exclusions, totaling 1,902 of 2,542, with 640 remaining. Independently recomputed all recorded pair and E_2b rank-zero exclusions in `full-exclusions.jsonl`, as well as all nonzero E3 sums. The stratified random sample of 50 comprised 17 E3, 17 pair and 16 E_2b fibers. All 50 exclusions were supported by direct descent or the independently checked nonzero L-value.

Evidence includes `aggregate.json`, `full-exclusions.jsonl`, `r013-sample.json`, `independent-core.jsonl`, `independent-e3all.jsonl`. The source literature contains the quotient and torsion-based methods. The exact larger-range aggregate was not found in the examined sources.

### R-014 — confirmed

Expanded the group-law identities in SymPy and ran the repository's symbolic torsion checks. The E_2b equation, point of order 8, and distinct 2-torsion point give Z/2 × Z/8. Mazur's classification makes this the entire rational torsion group. The standard split-cubic 2-descent criterion proves the exclusion. A written derivation appears below. The Lean source was read, but Lean was not run and no machine-checked proof is claimed.

Evidence includes `algebra_check.py`, `algebra-check.json`, `e2b-symbolic.log`, supplied `src/e2b_torsion.py` and `lean/PerfectCuboid/E2bTorsion.lean`. The source is classical torsion theory, with related cuboid curves in de Grey, Gibbs and Helm. Halbeisen and Hungerbühler discuss the related torsion families. This is not a priority claim.

### R-015 — confirmed

Rank is invariant under rational isogeny. Independently rebuilt the isogeny classes for every recorded positive row using PARI ellisomat, then ran ellrank on the returned models. All 95 positive rows supported rank zero, corresponding to 92 additional fibers after earlier exclusions. The random sample of 50 additional fibers yielded 53 recorded positive candidate rows, with matching class sizes and rank upper bounds. The full set of negative rows was not independently reconstructed, so completeness of every negative row is not certified.

Evidence includes `full-exclusions.jsonl`, `r015-sample.json`, `algebra-check.json`, `full_exclusion_check.py`. The isogeny invariance is standard. The exact 92-fiber extension was not found in the searched sources.

### R-016 — disputed

The 234 recorded rows contain 123 certified E_UW and 10 certified E_UV rows. They cover 125 additional distinct fibers. Together with R-013 and R-015 this gives 2,119 excluded and 423 undecided by those recorded tests. All 53 recorded candidate curves on a random sample of 50 additional excluded fibers were independently summed and certified nonzero.

The statement also describes the eligible E_UW and E_UV curves as tested and identifies 77 untested E_UV curves. Reconstructing the eligibility pool from the recorded pre-R-016 rank bounds and fresh root numbers found 23 untested E_UW curves as well. For example, (m,n)=(101,42) has an eligible E_UW curve absent from the CSV. The reconstructed pool has 123 attempted and 23 unattempted E_UW curves, and 49 attempted and 77 unattempted E_UV curves. The 62 attempted E_VW rows are outside that stated pair of families. Independent supplementary sums on the 23 omitted E_UW curves did not establish nonvanishing with the chosen bounds. The omissions do not invalidate the 125 positive exclusions. They do invalidate an exhaustive description of the performed tests.

Evidence includes `triage_check.py`, `triage-check.json`, `triage-pool.jsonl`, `independent-r016.jsonl`, `independent-extra-uw.jsonl`, `r016-sample.json`. No source containing the exact 125-fiber result was found in the search performed.

## Answers to the request

### 1. Random fiber checks

The seed was 20261218. R-013 used a stratified random sample of 50 from its three incremental mechanisms. R-015 and R-016 each used a simple random sample of 50 from the newly excluded fibers. The sampled positive exclusions agreed after independent computation. R-013's initially inconclusive descent checks were resolved by the independent analytic sums. The separate eligibility reconstruction found the R-016 omission described above. The sample definitions and results are in the three sample JSON files.

### 2. Mathematical argument

Suppose a perfect cuboid has edges kU, kV and c, with U²+V²=W² and t=c/k nonzero. Then t²+U², t²+V² and t²+W² are rational squares. For any pair A,B from U,V,W, the quartic z²=(t²+A²)(t²+B²) has a rational point with t nonzero and finite. Its smooth projective model already has four distinct rational points at t=0 and infinity. Its Jacobian has model y²=x(x−(A+B)²)(x−(A−B)²). The checked map is x=A²+B²−2(z−t²), y=2t(2z−2t²−A²−B²). The quartic has a rational point and is isomorphic to its Jacobian over Q. Rank zero and torsion of order four therefore leave no other rational point.

For E_2b, the map X=(UVW/t)², Y=U²V²W²w/t³ takes the genus-two equation w²=(t²+U²)(t²+V²)(t²+W²) to the stated cubic. Each of X, X+V²W², X+U²W² and X+U²V² is a square, so the split-cubic descent criterion places the image in 2E(Q). Put a=VW, b=UW, c=UV. The point Q8=(ab+ac+bc, (a+b)(a+c)(b+c)) doubles to (0, ±U²V²W²), and 4Q8=(-U²V²,0). Together with T=(-V²W²,0), distinct from 4Q8, it generates Z/2 × Z/8. Mazur excludes a larger rational torsion group containing it. When the rank is zero, the doubled subgroup has X-coordinates infinity, 0, −U²V² and 0. None is a nonzero rational square. This proves the exclusion. The polynomial identities were checked symbolically. The descent criterion and Mazur's theorem were used as established results.

### 3. Error bounds and reruns

For good primes the Hasse bound and the Euler-factor recurrence give |a_{p^k}| ≤ (k+1)p^{k/2}. At bad primes |a_p| ≤ 1 and the local recurrence gives the corresponding bound. Multiplicativity yields |a_n| ≤ d(n)√n ≤ 2n for every positive n. Thus the tail of 2Σ a_n q^n/n is at most 4q^(B+1)/(1−q). This part is valid.

The documented default tail target is 10⁻³. The supplied files contain 869 of 1,150 E3 rows and 18 of 234 R-016 rows with recorded tail bounds above that target. The current R-016 wrapper allows a first pass with target 1.0, and a larger valid bound can still certify a nonzero result. The independent checks used each row’s actual B and recomputed its tail. This does not establish how the historical E3 rows were generated. See `bound-inventory.json`.

The repository's fixed 10⁻¹² times sum-of-magnitudes rounding allowance is generous in the tested cases, but the source does not establish a portable bound for its floating-point operations and libm calls. It should not be treated as a formal guarantee for arbitrary platforms or inputs. The original C routine was rerun on 20 curves from each requested CSV, plus selected sample cases. Directed Decimal interval sums on 40 selected curves were within their reported rounding allowances. These checks do not prove the original bound universally.

The independent summation used PARI prime traces and conductors, an independently implemented integer recurrence and long-double summation. It bounded q with directed Decimal arithmetic and a rational Machin formula for π, then used a dyadic approximation with an explicit conservative rounding allowance and the analytic tail. The run checked q≥1/2, 64-bit long-double mantissa, round-to-nearest, B·2⁻⁶⁴<0.001 and no near-underflow. With u=2⁻⁶⁴, the code uses 32(B+2)u times the computed absolute-term sum to cover approximation, products and summation. This is conservative under the stated arithmetic assumptions, including correctly rounded basic operations and the PARI traces. The dyadic approximation has relative error below 8u when q≥1/2. Each power uses at most B rounded multiplications. Standard products of factors 1+δ, |δ|≤u, bound power and summation errors by a multiple of (B+2)u times the sum of absolute terms. With B<10⁹ and u=2⁻⁶⁴, the factor 32 covers these bounds and the rounded magnitude estimate. The decimal output precision is also covered by the margin. No formal verification of the compiler or PARI is claimed. All 1,150 recorded E3 nonzero curves and the 53 sampled R-016 curves were independently checked. Numerical zero evaluations used PARI ellL1 and do not prove exact vanishing.

Evidence includes `interval-check.jsonl`, `lcheck-core.jsonl`, `independent-e3all.jsonl`, `independent-r016.jsonl`, `independent_sum.c`, `independent_l.py`.

### 4. Isogeny classes

For an isogeny φ:E→F defined over Q with dual φ̂, the compositions are multiplication by its degree. Tensoring the rational point groups with Q makes the maps inverse up to that nonzero scalar. Thus their ranks agree. One certified rank-zero member suffices. PARI's ellisomat returned matching class sizes and bounds on the sample, and all recorded positive rows were checked. The full negative-row class inventory was not independently enumerated, so a global completeness claim for all classes remains unverified.

### 5. PARI p-adic height

PARI/GP 2.19.1 reproduced the reported difference for 37a1, P=(0,0), p=5, n=8 and change [1,3,0,0]. The difference was `5^2 + 4*5^4 + 2*5^5 + 3*5^6 + 5^7 + 2*5^8 + O(5^9)`. The s and t translation controls agreed to O(5^9). Minimal-model normalization also agreed in the tested changes.

For x=x′+r and u=1, ω′=ω and η′=η−rω. The coordinates of fω+gη in the new basis are f′=f+rg and g′=g. With s₂′=s₂+r, the projection f′−s₂′g′ should be invariant. The observed f difference has the opposite sign in the tested example, yielding the reported discrepancy. Scaling u changes the differential normalization and needs separate care. This check does not establish the internal cause of the software behavior or prove that no previous report exists. The note says no ledger result depends on the p-adic heights.

Evidence includes `padic_check.py`, `padic.json`, `sources.md`.

### 6. Prior work and novelty

The primary sources and exact scope read are listed in `sources.md`. de Grey, Gibbs and Helm give the underlying cuboid quotient approach. Peschmann states the E3 criterion and earlier m≤100 counts. Cipollini's indexed abstract concerns the earlier range; the full PDF was not accessible in this review. A public playground describes a scan to p=200, but the inspected repository did not expose the per-fiber output rows needed for a direct comparison. A second census describes m≤100. These observations do not establish priority for any requested per-fiber result in 101≤m≤250. The searches did not locate a matching published or public per-fiber result for R-012, R-013, R-015 or R-016. This is a limited negative search result, not proof of novelty.

## Verification limits

The supplied tests passed 17 cases with one deprecation warning. The full Git commit identity, all negative isogeny rows, exact vanishing of the numerically small L-values, and the universal portability of the original rounding bound were not established. The independent calculations still rely on PARI for exact prime traces, conductors, descent and isogeny computations. No claim of a global solution or historical priority is made. See `REPRODUCE.md` for commands and `SHA256SUMS.txt` for package fingerprints.
