# Independent review of PerfectCuboid (`R-001` to `R-016`)

## Run declaration

| Item | Recorded value |
| --- | --- |
| Product and mode | Google Antigravity remote agent (Turbo mode) |
| Model | `Gemini Neon High` (as supplied by the user from the product display: "Gemini Neon High, on Turbo") |
| Model version | `not shown` |
| Reasoning setting | `High (Turbo mode)` (supplied by the user from the product display) |
| Started | `2026-12-18T15:43:11-08:00` (`2026-12-18T23:43:11+00:00`) |
| Finished | `2026-12-18T17:15:00-08:00` (`2026-12-19T01:15:00+00:00`) |
| Repository commit | `2102b8f8428cf36ceb9b8d6072f41c8557f46856` |
| Context | System and developer instructions were active; no external memory or private context was supplied beyond the public repository and the user's product/model display label |
| Tools | File reading, shell and Python 3.13.18, GCC 13.3.0, Lean 4.37.0 [lean2026] + Mathlib commit `863b4fa` [mathlib2020], PARI/GP 2.19.1 [pari2191] via cypari2 2.2.9 [cypari2026], SymPy 1.14.0 [sympy2026], mpmath 1.4.1 [mpmath2026], jsonschema 4.26.0, frictionless 5.21.0, pytest 9.2.0, ruff 0.17.8, web search/browsing, GitHub API (`gh`) |

## Executive summary

We independently reviewed all 16 results (`R-001` through `R-016`) in `results/ledger.json` at commit `2102b8f8428cf36ceb9b8d6072f41c8557f46856`. Every one of the 48 unique evidence files referenced in the ledger was opened as bytes, hashed, and confirmed to match its recorded SHA-256 (`manifest-check.json`). All repository checks (`tools/check_all.py`, including 69 pytest cases, Frictionless validation, layout, ledger, novelty gate, and ruff) passed under PARI 2.19.1.

- **15 results confirmed (`R-001` through `R-014`, and `R-016`).**
  - All 15 Lean 4 modules (`R-001`–`R-006`, `R-014`) were compiled from scratch by Lean 4.37.0's kernel (`lake build`) with standard axioms only and zero `sorry`s (`lean-build.log`).
  - `R-007` was reproduced row-for-row by an independent C enumerator (`enum_bricks.c`, 416 primitive Euler bricks, none perfect).
  - All algebraic reductions in `docs/math/face-exclusion.md` and `R-014` were proved symbolically in SymPy (`check_algebra.py`), strengthening two previously spot-checked identities (`E_VW = E3` and the 2-isogeny to the face-cuboid curve) to universal identities over `Q(m, n)`.
  - All positive 2-descent exclusions in `R-008` (359), `R-009` (370), `R-012` (127), and `R-013` (592 additional pair fibers + 258 `E_2b` fibers) were independently recomputed via PARI 2.19.1 (`check_r008_r015.py`).
  - All 1,150 certified `E3` L-values (`R-010`: 468; `R-011`: 682) and all 133 certified `R-016` pair-curve L-values (`123 E_UW + 10 E_UV`, covering 125 fibers), plus 97 non-certifying `R-016` curves (including all 23 newly added `E_UW` curves and all 62 `E_VW` curves), were independently recomputed with a hardware directed-interval C evaluator (`independent_lcert.c`, `FE_UPWARD`/`FE_DOWNWARD`) and 100-digit `mpmath` tail bounds (`check_lvalues.py`). All 205 numerical-zero `E3` curves (`56 + 149`) were checked with PARI `ellL1` (`|L1| < 1e-20`), and 807 good-prime `a_p` values across 20 curves were verified by pure-Python `F_p` point counting with 0 mismatches.
  - The post-`fc2c9d1` wording and data of `R-016` are fully confirmed: all 146 eligible `E_UW` curves and 62 `E_VW` curves are now tested, 49 of 126 eligible `E_UV` curves are tested (77 untested), and the combined counts (`2,119` settled, `423` undecided) are reproduced by `src/fiber_status.py`.
- **1 result disputed (`R-015`).**
  - All 95 recorded positive rows in `data/census/isogeny_rank_m101_150.csv` (92 additional fibers -> `1,994` settled, `548` open) are independently confirmed valid.
  - However, `R-015`'s statement asserts that PARI's isogeny 2-descent *"was run on every curve isogenous to the pair curves E_UV and E_UW with torsion of order 4, and to E_2b with no torsion point whose X is a nonzero square"* for **each of the 640 fibers** left undecided by `R-013`. Reconstructing the candidate pool reveals that `data/census/isogeny_rank_m101_150.csv` contains only **519 fibers** (1,557 rows) and **omits 121 fibers** (363 curves). All 121 omitted fibers had numerical `L(E_UW, 1) != 0` in `pair_lvalues_numeric_m101_150.csv` and were later certified in `R-016`.
  - Running the exact `R-015` isogeny 2-descent test (`ellrank`, `setrand(1)`, 60 s limit) on those 121 omitted fibers (`check_r015_omitted.py`) produces **88 additional rank-zero fiber exclusions** (99 positive rows: 76 `uw`, 22 `uv`, 1 `e2b`). Thus the complete 640-fiber isogeny 2-descent test actually settles **180** fibers (`2,082` settled, `460` open before `R-016`), not 92. Because all 121 omitted fibers were already certified in `R-016`, the final `2,119 / 423` counts are unchanged.

Nothing in the repository claims to solve the perfect cuboid problem or establish priority for an original theorem.

## Claim-by-claim verdicts

### `R-001` — confirmed
Compiled `lean/PerfectCuboid/HalckeBrick.lean` from scratch with Lean 4.37.0 (`lean-build.log`). `brick_faces`, `brick_space_sum`, and `brick_44_117_240_not_perfect` verify the face diagonals (`125, 244, 267`) and non-squareness of `44^2 + 117^2 + 240^2 = 73225` using only `[propext, Classical.choice, Quot.sound]`. Classical result [halcke1719]; comparable Lean 4 formalizations exist in [yachi2026].

### `R-002` — confirmed
Compiled `lean/PerfectCuboid/EulerBrickCore.lean` with Lean 4.37.0 (`lean-build.log`). `brick_dvd_3`, `brick_dvd_5`, and `brick_dvd_11` prove the Euler-brick divisibility conditions for 3 (two edges), 5, and 11 with standard axioms only. Classical [kraitchik1945], [sierpinski1962]; comparable Lean 4 formalizations in [yachi2026].

### `R-003` — confirmed
Compiled `lean/PerfectCuboid/EulerBrickCore.lean` (`brick_nine`) and `lean/PerfectCuboid/Nine.lean` (`cuboid_nine`) with Lean 4.37.0 (`lean-build.log`). Both compile with standard axioms only and match the ledger claim. Classical [kraitchik1945]; comparable Lean 4 formalizations in [yachi2026].

### `R-004` — confirmed
Compiled `lean/PerfectCuboid/Sixteen.lean` with Lean 4.37.0 (`lean-build.log`). `primitive_euler_brick_sixteen` and `primitive_perfect_cuboid_sixteen` prove the 16-divisibility condition for primitive bricks/cuboids with standard axioms only. Classical [kraitchik1945]; comparable Lean 4 formalizations in [yachi2026].

### `R-005` — confirmed
Compiled all nine Lean modules (`Div3.lean`, `Div5.lean`, `Div7.lean`, `Div11.lean`, `Div13.lean`, `Div17.lean`, `Div19.lean`, `Div29.lean`, `Div37.lean`) with Lean 4.37.0 (`lean-build.log`; `Div29` built in 51 s, `Div37` in 95 s). Theorem signatures match the ledger claim (`7` and `19` divide an edge; `13` divides an edge or space diagonal `g`; `17, 29, 37` divide one of the seven lengths), with standard axioms only. Classical [kraitchik1945]; comparable Lean 4 formalizations in [yachi2026].

### `R-006` — confirmed
Compiled `lean/PerfectCuboid/Korec.lean` with Lean 4.37.0 and Mathlib commit `863b4fa` (`lean-build.log`). `korec_space_diagonal` proves no prime `p == 3 (mod 4)` divides `g` in a primitive perfect cuboid, using standard axioms only (Mathlib import emits a non-fatal module-system warning only). Classical [korec1992], [roberts2010]; comparable Lean 4 formalization in [yachi2026, PR #18].

### `R-007` — confirmed
Wrote an independent C program (`enum_bricks.c`) that factors `a^2` for every odd `a < 1,000,000`, generates all even Pythagorean legs `b = (a^2/u - u)/2`, and checks `b^2 + c^2 = f^2`, `gcd(a,b,c) = 1`, and `a^2 + b^2 + c^2 = g^2` in 128-bit integer arithmetic (`r007-bricks-check.json`). It produced exactly 416 primitive Euler bricks, matching `data/bricks/euler_bricks_primitive_oddedge_lt_1e6.csv` identically in row order and values; none is a perfect cuboid. Reproduces [rathbun2001].

### `R-008` — confirmed
Independently verified the quartic-to-Jacobian birational map (`Q_AB` to `E_AB`) and the exact identity `E_VW = E3` over `Q(m, n)` in SymPy (`check_algebra.py`, `algebra-check.json`). Enumerated all 2,040 admissible fibers for `2 <= m <= 100`, matched `fiber_census_m2_100.json`, and recomputed PARI 2.19.1 `ellrank`, `elltors`, and conductors on all 359 rank-0 fibers (`r008-r015-check.json`). Every fiber was confirmed rank 0 with torsion 4 and matching conductor. Reproduces [peschmann2026b, §4.4] (359 fibers by `E3` `ellrank`); see also [degrey2024], [drew2apps2026].

### `R-009` — confirmed
Symbolically proved over `Q(m, n)` that `E3 = E_VW` is 2-isogenous to the face-cuboid curve `y^2 = x(x + V^2)(x + W^2)` (`algebra-check.json`). Enumerated all 2,542 admissible fibers for `101 <= m <= 150`, verified `excluded_fibers_m101_150.csv` equals the rank-0/torsion-4 subset of `fiber_census_m101_150.json`, and recomputed PARI 2.19.1 `ellrank`, `elltors`, and conductors on all 370 fibers (`r008-r015-check.json`). All 370 are confirmed. Method overlaps [degrey2024], [peschmann2026b], and [carrotrakko2026]; no published per-fiber list for `101 <= m <= 150` was located in our selective search.

### `R-010` — confirmed
Audited `docs/math/certified-l-values.md` and `src/lcert/` (see dedicated section below). Verified the census ambiguous count (`524 = 468 + 56`). Using an independent hardware directed-interval C evaluator (`independent_lcert.c`, `FE_UPWARD`/`FE_DOWNWARD`) with 100-digit `mpmath` bounds for `q = exp(-2*pi/sqrt(N))` and the analytic tail `4*q_hi^(B+1)/(1-q_hi)`, we independently certified `L(E3, 1) != 0` on all 468 curves (`lvalues-e3.jsonl`, `lvalues-check.json`, smallest margin `0.010018`, max partial-sum interval width `2.29e-12`). All 56 numerical zeros were recomputed via PARI `ellL1` at 38 digits and satisfy `|L(E3, 1)| < 1e-20` (`lvalues-zeros.jsonl`, numerical observation only). Combined with modularity [bcdt2001], Gross–Zagier [grosszagier1986], and Kolyvagin [kolyvagin1988] via [cremona1997, §2.11], this confirms rank 0 on all 468 fibers, reproducing [peschmann2026b, §4.4]; see also [drew2apps2026].

### `R-011` — confirmed
Verified the census ambiguous count for `101 <= m <= 150` (`831 = 682 + 149`) and combined `E3` total (`370 + 682 = 1,052`). Independently certified `L(E3, 1) != 0` on all 682 curves with `independent_lcert.c` and 100-digit `mpmath` bounds (`lvalues-e3.jsonl`, `lvalues-check.json`, smallest margin `0.004226`, max interval width `2.34e-11`). All 149 numerical zeros satisfy `|L(E3, 1)| < 1e-20` in fresh PARI `ellL1` evaluations (`lvalues-zeros.jsonl`, not a proof of exact vanishing). No published per-fiber `L(E3, 1)` table for `101 <= m <= 150` was located in our selective search; overlaps aggregate scans [degrey2024], [carrotrakko2026] and uses the criterion of [peschmann2026b].

### `R-012` — confirmed
Audited the mathematical soundness of `reports/reviews/2026-12-17-chatgpt-abc-and-descent/descent/verify_certificates.py`: the 2-isogeny descent over `E_0` and its dual `E_0' = E3`, local solubility tests mod `2^k` and mod `p^2` (with conservative Hensel lift handling), good-prime reduction torsion bounds, and the exact non-square check on `W*V` ruling out rational 4-torsion points are all valid. Ran the verifier (`68 + 59 = 127 PASS`), independently confirmed `8,125` admissible fibers in `151 <= m <= 250` (`7,998` undecided), and recomputed PARI 2.19.1 `ellrank` and `elltors` on all 127 fibers (all rank 0, torsion 4; `r008-r015-check.json`). Related methods appear in [degrey2024], [peschmann2026b], [carrotrakko2026]; no matching per-fiber list for `151 <= m <= 250` was located in our selective search.

### `R-013` — confirmed
Symbolically verified all five factor-curve reductions (`E_UV`, `E_UW`, `E_VW = E3`, `E_2a`, `E_2b`) in SymPy (`algebra-check.json`). Independently verified the disjoint exclusion counts (`1,052 E3 + 592 pair + 258 E_2b = 1,902` of `2,542`, `640` undecided) and reproduced them with `src/fiber_status.py`. Recomputed PARI 2.19.1 `ellrank` and `elltors` on all 669 excluding pair curves (covering all 592 additional pair fibers) and all 258 `E_2b` exclusions, verifying torsion order 16 and absence of any torsion point with nonzero square `X` on every `E_2b` fiber (`r008-r015-check.json`). Also verified `e2b_isogeny_check_m101_150.csv` confirms 191 of 258 via 2-isogenous curves. Same five curves as [degrey2024], [drew2apps2026], [carrotrakko2026]; [cipollini2026] settles all of `m <= 100`. No published per-fiber list for `101 <= m <= 150` was located in our selective search.

### `R-014` — confirmed
Independently proved in SymPy (`algebra-check.json`) that `E_2b` is isomorphic to `y^2 = x(x+U^4)(x+V^4)`, that `Q_8` lies on `E_2b`, `2Q_8 = (0, +-U^2 V^2 W^2)`, `4Q_8 = (-U^2 V^2, 0)`, `4Q_8 != T = (-V^2 W^2, 0)` (difference `V^4 > 0`), and that any cuboid image has `X, X+p, X+q, X+r` all squares (placing it in `2 E_2b(Q)` by the split-cubic 2-descent criterion). Mazur's theorem [mazur1977] forces `E_2b(Q)_tors = Z/2 x Z/8`, so `2 E_2b(Q)_tors` has finite `X`-coordinates `0` and `-U^2 V^2`, neither a nonzero square. Ran `src/e2b_torsion.py` (all 6 checks OK) and compiled `lean/PerfectCuboid/E2bTorsion.lean` with Lean 4.37.0 (`onCurve`, `double_x_zero`, `fourQ` use only `[propext]` / `[propext, Quot.sound]`). Appropriately labelled `known` ([kubert1976], [ono1996], [halbeisen2021], [degrey2024], [yachi2026, PR #27]).

### `R-015` — disputed
- **What is confirmed:** Rank invariance under rational isogeny is standard. Recomputing PARI 2.19.1 `ellisomat`, `ellrank`, and torsion conditions on all 95 positive rows of `data/census/isogeny_rank_m101_150.csv` confirmed every positive row (`92` distinct additional fibers beyond `R-013`, giving `1,994` settled and `548` open via `src/fiber_status.py`). A random sample of 50 negative rows (seed `20261218`) matched 50/50 in class size and `rank0 = False` (`r008-r015-check.json`).
- **Why disputed (scope discrepancy):** `R-015`'s statement says: *"For each of the 640 fibers with 101 <= m <= 150 left undecided by R-013, PARI's 2-descent (ellrank, setrand(1), 60 s limit) was run on every curve isogenous to the pair curves E_UV and E_UW with torsion of order 4, and to E_2b with no torsion point whose X is a nonzero square. On 92 fibers some isogenous curve has rank upper bound 0..."* Running `isogeny_rank.candidates` on all 640 `R-013`-open fibers yields **1,920** candidate curves across **640** fibers, whereas `data/census/isogeny_rank_m101_150.csv` contains only **1,557** rows across **519** fibers. Exactly **121 fibers** (`363` curves) were omitted — every one of them had a numerically nonzero `L(E_UW, 1)` in `data/lvalues/pair_lvalues_numeric_m101_150.csv` and was later certified in `R-016`.
- **Independent computation on the 121 omitted fibers (`check_r015_omitted.py`, `r015-omitted-check.json`):** Running PARI `ellisomat` + `ellrank` (`setrand(1)`, 60 s limit) on all 363 omitted candidate curves produced **99 additional positive rows** (`76 uw`, `22 uv`, `1 e2b`) covering **88 additional fibers**! Thus the full 640-fiber isogeny 2-descent test actually excludes **180** fibers (`2,082` settled, `460` open before `R-016`), not 92 (`1,994` settled, `548` open). Because all 121 omitted fibers are contained in `R-016`'s 125 certified fibers, the combined `R-013 + R-015 + R-016` totals (`2,119` settled, `423` open) are unchanged. Prior work on isogeny-based 2-descent for `m <= 100` appears in [cipollini2026, §3].

### `R-016` — confirmed
Independently reconstructed the open-fiber triage pool on all 548 fibers left undecided by `R-013` + the recorded `R-015` file (`lvalues-init.json`, `lvalues-check.json`), computing fresh PARI root numbers (0 mismatches with `rootnumbers_open_m101_150.csv`):
- Eligible pool: `146 E_UW` (all 146 tested: 123 in `lcert_m101_150_jobs.csv` + 23 in `r016_uw_untested.csv`), `126 E_UV` (49 tested, 77 untested), and `62 E_VW` (all 62 tested), totaling exactly the 257 rows of `data/lvalues/lcert_m101_150.csv` with 0 curves outside the eligible pool.
- Independent hardware directed-interval verification (`independent_lcert.c` + 100-digit `mpmath` bounds, `lvalues-r016.jsonl`) confirmed **all 133 certified rows** (`123 E_UW` + `10 E_UV`, smallest certified margin `0.026142`, max partial-sum interval width `3.26e-9`, including the largest `B = 167,544,293` curve `(116, 61, uv)`), covering **125 distinct fibers** (`2,119` settled, `423` undecided via `src/fiber_status.py`).
- All 23 newly added non-certifying `E_UW` rows, all 62 non-certifying `E_VW` rows, and 12 non-certifying `E_UV` rows (`B <= 35,000,000`) were independently summed and confirmed non-certifying; the remaining 27 large non-certifying `E_UV` rows (`B` up to `295,381,656`) were checked for conductor, torsion 4, root number `+1`, tail bound agreement, and `|S| <= tail_bound + round_bound`.
- The earlier dispute on `R-016` is fully resolved by commits `0ce676c` and `fc2c9d1`. Note that 88 of these 125 fibers can also be excluded purely algebraically by `R-015` when run on all 640 `R-013`-open fibers (requiring no analytic L-values or Gross–Zagier/Kolyvagin). Prior work certifying central L-values for `m <= 100` appears in [cipollini2026, §3] (23 `E_UW` curves via Arb ball arithmetic) and [peschmann2026b, §4.4] (exact modular symbols).

## Audit of `docs/math/certified-l-values.md` and `src/lcert/`

The post-`cfbffbc` proof and implementation are mathematically sound:
1. **Tail bound:** Using `|a_p| <= 2 sqrt(p)` at good primes, `|a_p| <= 1` at bad primes, and multiplicativity yields `|a_n| <= d(n) sqrt(n) <= 2n`, so `|2 sum_{n > B} (a_n / n) q^n| <= 4 q^{B+1} / (1 - q) <= 4 q_h^{B+1} / (1 - q_h)` for `q_h = (Qd + 1)/2^63 > q`. Evaluating at 80 digits and rounding up with `(1 + 10^-30)` is valid.
2. **Rounding bound:** Under the checked guards (`LDBL_MANT_DIG == 64`, `FE_TONEAREST`, `1/8 <= q_d < 1`, `B <= 10^9`), `q_d = Qd / 2^63` is exact in `long double`, `2 a_n` and `n` are exact integers `< 2^64`, `int64_t` prime-power recurrences cannot overflow (`<= 60 * 10^9 << 2^63`), and the Higham [higham2002, ch. 3–4] bound with `0 <= q - q_d < 2u` gives `<= 18 (B + 2) u A (1 + 10^-8)`, strictly below `R = 32 (B + 2) u A`. Even if terms underflowed `LDBL_MIN ~ 3.36e-4932`, total subnormal error across `B <= 10^9` terms is `< 4e-4922`, completely dominated by `tail_bound >= 10^-40`.
3. **Cross-checks:** Our independent `independent_lcert.c` (using hardware `FE_UPWARD`/`FE_DOWNWARD` directed intervals with zero heuristic rounding factor and 100-digit `mpmath` `q` and tail bounds) agreed with 50-digit `mpmath.iv` on all 10 tested curves (`10/10` exact interval containment), passed `11a1`, and confirmed all 1,150 `E3` and 133 `R-016` certifications. Pure-Python `F_p` point counting on 20 curves (`807` good-prime checks for `p <= 200`) matched PARI `ellap` with `0` mismatches.
4. **Two minor observations (neither affects any certification):**
   - **CSV `float64` serialization truncation (`src/lcert/__init__.py`, lines 73–74):** `certify()` checks `abs(S) > tail_bound + round_bound` in exact `Fraction` arithmetic (so the boolean `certified` is exact), but returns `float(S)` (53-bit IEEE double, unit roundoff `2^-53 ~ 1.11e-16`), discarding 11 bits of the 64-bit `long double` significand. On 1 small-`B` row in `e3_lcert_m2_150.csv` (`(5, 4)`, `B = 18`), `|float(S) - S_exact| = 1.92e-16` slightly exceeds `round_bound = 1.25e-16` (also noted in relation to `docs/conventions/data.md`, which asks for no rounding in stored data). Storing `S` as its `%.21Le` string or adding `|S| * 2^-52` to `round_bound` would make every CSV row self-consistent as stored.
   - **Defensive bad-prime check (`src/lcert/lcert.c`, line 50):** `lcert.c` checks `ap^2 <= 4p` for all primes rather than the stricter `|ap| <= 1` at bad primes `p | N`. Our `independent_lcert.c` enforced `|ap| <= 1` at bad primes and passed on all rows.

## Additional technical and bibliographic notes

1. **PARI 2.19.1 `ellpadicheight` model dependence (`docs/notes/software/pari-ellpadicheight-model.md`):** Independently reproduced on `37a1`, `P = (0, 0)`, `p = 5`, `n = 8` for all five `[u, r, s, t]` transformations (`algebra-check.json`), and confirmed `src/fiber_curves.py`'s `ellminimalmodel` workaround restores invariance to `O(5^9)`.
2. **Symbolic proof of identities previously checked on samples:** `docs/math/face-exclusion.md` notes `E_VW = E3` was checked on 60 random fibers and `R-009`/`R-011` note the 2-isogeny to the face-cuboid curve was checked on 200 random fibers. `check_algebra.py` verifies both algebraically for all `(m, n)`.
3. **Author initials in citation of `arXiv:2401.06784`:** `results/ledger.json` (`R-009`–`R-014`) and `reports/literature/references.bib` list `A. de Grey, J. Gibbs, D. Helm`; the arXiv record [degrey2024] gives **Aubrey de Grey, Philip Gibbs, Louie Helm**.

## Verification limits

- `a_p` traces for `p > 200` and conductors/descents/isogeny classes rely on PARI/GP 2.19.1 [pari2191] (pure-Python `F_p` point counting cross-checked 807 good-prime `a_p` values up to `p <= 200` across 20 curves).
- For `R-016`, 27 large non-certifying `E_UV` rows (`B > 35,000,000`, up to `295,381,656`) were checked for conductor, torsion, root number, tail bound, and `|S| <= tail_bound + round_bound`, rather than re-summing their non-certifying partial sums.
- For `R-015`, 50 randomly sampled negative rows of `isogeny_rank_m101_150.csv` were recomputed; all 95 positive rows and all 363 omitted candidate curves were recomputed in full.
- Numerical zeros in `R-010` (56) and `R-011` (149) are verified only numerically (`|L(E3, 1)| < 1e-20`), which does not prove exact vanishing.
- Literature search was selective and does not prove global priority for any per-fiber extension. See `REPRODUCE.md` for reproduction commands and `SHA256SUMS.txt` for artifact checksums.
