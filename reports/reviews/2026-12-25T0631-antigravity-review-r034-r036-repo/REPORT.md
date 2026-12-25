# Independent Review of PerfectCuboid v0.3.0 (R-035, R-034, R-036)

- **Repository:** `https://github.com/AtmanInfinity/PerfectCuboid`
- **Release tag:** `v0.3.0`
- **Verified commit (`git rev-parse v0.3.0^{commit}` and `HEAD`):** `22c773a916b2bd99549f653282907de867bc066f`
- **Started:** `2026-12-25T06:31:57+00:00` (initial prompt received `2026-12-24T22:31:57-08:00`; model confirmation received `2026-12-25T06:54:02+00:00`)
- **Finished:** `2026-12-25T07:26+00:00` (ZIP timestamp: `2026-12-25T0726+0000`)

This is an independent external review of results `R-035` (main claim), `R-034`, and `R-036` from a fresh Git clone checked out at `v0.3.0`. Nothing was pushed, commented, opened as an issue/PR, or modified in the repository.

## Execution Declaration

- **Product and mode:** Antigravity (Google), remote agent (plan-execute mode)
- **Model name and version:** `Orchestrator Gemini Neon` (version/release date: `not shown`; confirmed by user)
- **Reasoning / effort setting:** `High` (user-confirmed: `Orchestrator Gemini Neon (HIgh reasoning)`)
- **Tools used:** shell command execution (`git`, `python3`, `uv`, `gcc`), local file reading and writing, web search (`google_search`), web page browsing (`google:browse`)
- **Custom instructions / memory:** Workspace `AGENTS.md` rules and Antigravity system/agent instructions were active; no external user memory or prior review context beyond the repository was used.
- **Clone verification:** Cloned directly from `https://github.com/AtmanInfinity/PerfectCuboid.git` into `/home/antigravity/review-workspace/PerfectCuboid`, checked out `v0.3.0` (detached `HEAD`). Both `git rev-parse v0.3.0^{commit}` and `git rev-parse HEAD` printed `22c773a916b2bd99549f653282907de867bc066f`.

## Summary of Verdicts

| Claim | Verdict | Scope |
| --- | --- | --- |
| **R-035** | **confirmed** | All five R-035 census stages rerun from scratch on `undecided_after_e3_m2_100.csv` / `undecided_after_isogeny_m2_100.csv` gave byte-identical sorted tables (`pair_census`, `e2_census`, `isogeny_rank`, `covering`, `covering_etr`); counts `827 / 862 / 234 / 38` and `1,961 / 2,040` (`79` not re-proved) reproduce via `src/fiber_status.py`. All 400 reduced minimal model checks, base-curve and covering-curve torsion checks, `other_classes = 0` checks, all 182 L-value row metadata checks, all 39 certified exact rational bounds, 3 direct non-C PARI+fixed-point interval replays (`uw`, `e2b`, `e_minus`), and 6 C+PARI `ellap` spot-check replays passed. Prior-work attribution (`reproduction` of [peschmann2026a]–[peschmann2026c] and [cipollini2026]) verified. |
| **R-034** | **confirmed** | All 11 generators in `generators_m101_150.csv` checked on minimal models (on curve, infinite order, unchanged up to sign by `ellsaturation(..., 500)`). Both `covering_qc_proved_r034_m101_150.csv` (8/8 rows) and the 2 excluding rows of `covering_qc_proved_r034b_m101_150.csv` (`(129, 128) X_muv p=11`, `(139, 88) X_puv p=59`) replayed identically across all 17 non-timing columns with `final_surv = 0` and `other_classes = 0`. Canonical counts `2,497 / 2,542` (`45` open, `41` conditional) verified. Conditional on the repository's p-adic series/root-count and Theorem 2.1′ local-set proofs, which were read and exercised via `tests/` rather than rederived line-by-line. |
| **R-036** | **unclear** | All 56 row metadata (conductor, required torsion, root number `+1`), all 6 certified exact rational tail/underflow bounds, covering guard `other_classes = 0`, and canonical counts (`7,580 / 8,125`, `545` open) were independently verified. However, the `> 1.3 × 10^9`-term `sjgen` partial sums were **not** re-summed in full (a capped 4-minute single-core replay of `(239, 20, e_minus)` exited with timeout status `124`). |

## Environment, Installed Tools, and `tools/check_all.py`

System Python on the VM was `3.12.16`, which cannot satisfy `cypari2==2.2.9` (`Requires-Python >= 3.13`). I therefore installed CPython `3.13.18` via `uv` into an isolated virtual environment (`/home/antigravity/review-workspace/venv`), installed the exact pinned package list from `tools/setup_cloud.sh` plus `sympy==1.14.0`, and verified the official PyPI SHA-256 digests of the four core wheels (`evidence/pypi_wheel_sha256.json`):

| Tool / Package | Version | Official SHA-256 Verified | Notes |
| --- | --- | --- | --- |
| Python | `3.13.18` | — | Installed via `uv python install 3.13` (matches R-035 log Python version) |
| `cypari2` [cypari2026] | `2.2.9` | Yes (`c9fca7c5489799d4d4bb4fd6a6a0c9fde8eb733b6b169d8e523e5815de7a453c`) | Wheel ships PARI/GP `2.19.1` |
| PARI/GP [pari2191] | `2.19.1` | Bundled in `cypari2==2.2.9` | Verified via `cypari2.Pari().version()` -> `(2, 19, 1)` |
| `pytest` | `9.1.1` | Yes (`37a86b45efb9a47a61a36449063e8e18d0cab3161329fc099eb21783169c4f0c`) | Pinned in `tools/setup_cloud.sh` |
| `jsonschema` | `4.26.0` | Yes (`d489f15263b8d200f8387e64b4c3a75f06629559fb73deb8fdfb525f2dab50ce`) | Pinned in `tools/setup_cloud.sh` |
| `sympy` | `1.14.0` | Yes (`e091cc3e99d2141a0ba2847328f5479b05d94a6635cb96148ccb3f34671bd8f5`) | Installed separately (`setup_cloud.sh` omits it) |
| `gcc` | `13.3.0` (`Ubuntu 13.3.0-6ubuntu2~24.04.1`) | System package | Used to compile `lcert.c`, `apgen.c`, and `sjgen.c` |
| `libgmp-dev` | `2:6.3.0+dfsg-2ubuntu6.1` | System package | Used to compile `sjgen.c` with vendored `smalljac` |
| Lean 4 / Mathlib | Not installed | N/A | None of `R-034`, `R-035`, `R-036` involve Lean |
| `ratpoints` 3.2.0 | Not installed | N/A | Not needed: `R-034` point searches were not rerun; stored generators were checked directly in PARI |

Other pinned packages installed from `tools/setup_cloud.sh`: `ruff==0.17.7`, `reuse==6.3.0`, `frictionless==5.21.0`, `pyshacl==0.40.2`, `rdflib==7.6.0`, `roc-validator==0.14.0`, `PyYAML==6.0.3`, `matplotlib==3.11.2`.

**`python3 tools/check_all.py` at `v0.3.0`** (`evidence/check_all.log`): exited with status `0` — all 12 checks passed:
- `layout`: `checked 553 files: OK`
- `reports and citations`: `OK`
- `results ledger`: `checked 36 results: OK`
- `novelty gate`: `OK`
- `results page is up to date`: `OK`
- `discovery surfaces are up to date`: `OK`
- `semantic validation`: `OK`
- `REUSE licensing`: compliant with REUSE 3.3
- `data package`: validated
- `code style`: `All checks passed!`
- `commit messages`: `checked 0 commit message(s): OK`
- `tests`: `444 passed, 2 skipped, 3 warnings in 146.40s` (skipped: `test_ap_crosscheck.py` without Sagebrush, and `test_generator_search.py::test_ratpoints_route_finds_a_known_generator` without `ratpoints`). Minor doc note: `docs/releases/v0.3.0.md` line 57 states `"447 tests"`, whereas `pytest --collect-only` at `v0.3.0` collects 445 tests plus 1 file-level skip (`test_ap_crosscheck.py`), totaling 446.

## Files Read and SHA-256 Verification

Every evidence entry across all 36 results in `results/ledger.json` (325 entries total) exists, matches its recorded SHA-256 digest, and is tracked by Git (`Missing: 0, Bad SHA-256: 0, Untracked: 0`). For `R-034` (18 entries), `R-035` (27 entries), and `R-036` (12 entries), all 48 unique evidence files were opened, inspected, and summarized (`evidence/q5_and_evidence_manifest.json`), so `read_all_files` is `true` for the evidence files of the claims. Full source/doc reads covered `docs/math/face-exclusion.md`, `docs/math/covering-exclusions.md`, `docs/math/certified-l-values.md`, `docs/reproduce.md`, `reports/cycles/cycle-20.md`, `reports/literature/2026-12-25-novelty-review-r035-r036.md`, `reports/literature/references.bib`, `reports/reviews/2026-12-24T2337-chatgpt-review-r034-r036/REPORT.md` and `response.md`, and the core scripts (`src/pair_census.py`, `src/e2_census.py`, `src/isogeny_rank.py`, `src/covering_census.py`, `src/fiber_curves.py`, `src/fiber_status.py`, `src/lcert_census.py`, `src/lcert/__init__.py`, `src/lcert/lcert.c`, `src/lcert/sjgen.c`, `src/covering_qc_proved.py`). Note: large source files `src/lcert/apgen.c`, `src/covering_qc_series.py`, `src/bseries.py`, `src/covering_qc_localsets.py`, `src/generator_search.py`, and the p-adic notes `docs/math/covering-qc-local-sets.md` and `docs/math/covering-qc-root-counts.md` were read in their header/core sections rather than every line.

All 5 stored R-035 census log code digests match `v0.3.0` exactly (`pair_census.py`: `eb9394ae07562eac`, `e2_census.py`: `98a7ac35a8fba307`, `isogeny_rank.py`: `14d24d22d1e66ec1`, `covering_census.py`: `6609ef78fe7f78d9`, `fiber_curves.py`: `b9bbdc40cd8b317c`). For `R-034`, `covering_qc_proved_r034_m101_150.csv.log.jsonl` records `covering_qc_proved.py`: `6075f21e993459ab` (commit `1fa0b03`), whereas `v0.3.0` has `7277936513991cc1` (updated in commit `cb1dcd6` to add `--candidates` and `--ell-max`); replaying at `v0.3.0` reproduces all 8 rows identically.

## Checklist for Reviewers (`docs/conventions/reviews.md`)

1. **Curve models and quadratic twists (reduced minimal models, not just j-invariants):** Verified independently in `evidence/scripts/check_validity_and_models.py` (`evidence/q2_validity_and_models.json`). Constructed `uv`, `uw`, `vw` pair Jacobians (`y^2 = x(x-(A-B)^2)(x-(A+B)^2)`), Peschmann's `E_3`, `E_2b` and its isomorphic model `X(X+U^4)(X+V^4)`, and `E_+`, `E_-`, `E_tr`, `E_tr^{(-1)}` directly from `docs/math/face-exclusion.md` and `docs/math/covering-exclusions.md` across 40 sampled fibers with `m <= 100`. Compared full canonical `ellminimalmodel` tuples `(a1, a2, a3, a4, a6, c4, c6, disc)` against `src/fiber_curves.py` and `src/covering_census.py`: **400 checks, 0 mismatches** (and confirmed `E_tr` vs `E_tr^{(-1)}` are distinct quadratic twists).
2. **Torsion conditions on exact curves:** Verified on every single row of every R-035 table (`evidence/q2_validity_and_models.json`):
   - `pair_census_m2_100.csv`: all 1,213 rows checked; 0 bad exclusions; 0 rank-0 extra-torsion flags.
   - `e2_census_m2_100.csv`: all 1,213 rows have `e2b_torsion = 16` and `e2b_square_torsion_x = ""`; 0 bad exclusions.
   - `isogeny_rank_m2_100.csv`: all 235 rows with `rank0 = True` have their **original base curve's** torsion recomputed in PARI (`4` for `uv`/`uw`/`vw`, `16` for `e2b`); 0 bad. (Note: `src/fiber_status.py` trusts `isogeny_rank.py`'s candidate filter and `lcert_census.py`'s torsion/root-number filter rather than re-checking torsion at aggregation time; every stored row satisfies them.)
   - `covering_m2_100.csv` and `covering_etr_m2_100.csv`: all 351 rows have `other_classes = 0` (`id_classes = 1`, `inf_classes = 1` in `covering_m2_100.csv`), and all 442 excluded covering-curve torsion orders (`8` for `e_plus`/`e_minus`, `4` for `e_tr`/`e_tr_m1`) were recomputed directly in PARI; 0 bad.
   - `lcert_r035_batch1_m2_100.csv` (182 rows) and `lcert_c18_batch5_m151_250.csv` (56 rows): every row's conductor, required torsion, and root number `+1` recomputed in PARI (`evidence/q3_lcert_checks.json`); 0 mismatches.
3. **p-adic methods:** `R-035` and `R-036` do not use p-adic methods. `R-034` uses `src/covering_qc_proved.py` with `src/covering_qc_series.py`, `src/bseries.py`, and `src/covering_qc_localsets.py` (Theorem 2.1′); I read the proof outlines and core modules and ran the full test suite (`tests/test_bseries.py`, `tests/test_covering_qc_proved.py`, `tests/test_covering_qc_localsets.py` all passed), plus replayed all 10 excluding rows identically. I did not independently rederive every p-adic lemma in `docs/math/covering-qc-root-counts.md` or `docs/math/covering-qc-local-sets.md`.
4. **Canonical counts and known-answer tests:** All counts reproduce through `src/fiber_status.py`, and all published known-answer tests in `python3 tools/check_all.py` pass (`444 passed, 2 skipped`).

## Answers to Questions 1–5

### Question 1 — R-035 full rerun and comparison

I reran all five census stages (`src/pair_census.py`, `src/e2_census.py`, `src/isogeny_rank.py`, `src/covering_census.py`, and `src/covering_census.py --etr-only`) into `/home/antigravity/review-workspace/reruns/` using the exact inputs and settings in `docs/reproduce.md` (with `isogeny_rank.py` and `covering_census.py` cleanly resumed from checkpoint after hitting the VM's ~10-minute command cap). Sorted by key, **all five rerun tables are 100% identical row-for-row and column-for-column** to the stored tables in `data/census/` (`evidence/q1_rerun_compare.json`):

| Table | Rows × Cols | Sorted Canonical SHA-256 | Stored / Rerun Jobs | Identical |
| --- | --- | --- | --- | --- |
| `pair_census_m2_100.csv` | `1213 × 16` | `a54a6cd62dcbd3290df172fe5a90baebea93f74b8f05667159f58337abf4bba7` | `1213` / `1213` (`ok`, 0 err/to) | Yes |
| `e2_census_m2_100.csv` | `1213 × 13` | `6475224f7d113871b7dbae48ce43b0830e285c8beca83cd853cc7617bb1e77a2` | `1213` / `1213` (`ok`, 0 err/to) | Yes |
| `isogeny_rank_m2_100.csv` | `2602 × 6` | `e29c5ace275f35b024430abd21dee953a4aabd0dd55dbc5d453eb3e38a8229e2` | `2602` / `2602` (`ok`, 0 err/to) | Yes |
| `covering_m2_100.csv` | `351 × 30` | `711395f80db2268fca04241f0514178e189624348f08afd1e61fa3a9a80693b4` | `351` / `351` (`ok`, 0 err/to) | Yes |
| `covering_etr_m2_100.csv` | `351 × 15` | `7646359df850dab9d3543db4a7a03b6cab2a7baac4a211405f8ed018ed933de3` | `351` / `351` (`ok`, 0 err/to) | Yes |

Running `src/fiber_status.py` on these rerun tables (plus stored E3 inputs and `lcert_r035_batch1_m2_100.csv`) reproduces the exact stage counts and all three open/remaining lists:
- E3 alone: **827** settled, **1,213** remaining (exact match with `undecided_after_e3_m2_100.csv`)
- `+ pair + E_2b + isogeny`: **+862** settled (1,689 cumulative), **351** remaining (exact match with `undecided_after_isogeny_m2_100.csv`)
- `+ covering + covering_etr`: **+234** settled (1,923 cumulative; **1,096** from R-035 descent stages), **117** remaining
- `+ lcert_r035_batch1`: **+38** settled (from 39 certified curves), **1,961 of 2,040** total (**1,134** newly re-proved in R-035), **79** not re-proved (exact match with `not_reproved_m2_100.csv`).

### Question 2 — Validity of every R-035 exclusion

Yes. Every exclusion satisfies the cited arguments in `docs/math/face-exclusion.md`, `docs/math/covering-exclusions.md`, and `docs/math/certified-l-values.md`:
- Pair curves (`uv`, `uw`, `vw`) require rank 0 and torsion 4 on the quartic Jacobian.
- `E_2b` has torsion `Z/2 × Z/8` (order 16) with no torsion point having nonzero square X-coordinate on all 1,213 rows (relying on [mazur1977], cited second-hand via `docs/math/face-exclusion.md`).
- Isogeny-class rank-0 exclusions keep the torsion check on the original base curve (all 235 verified in PARI).
- Covering exclusions and covering L-value exclusions all have `other_classes = 0` (`351/351` rows) and verified torsion (`8` on `E_+`/`E_-`, `4` on `E_tr`/`E_tr^{(-1)}`). I also independently checked the algebra for Case 2 (`v_p(T) > 0`) and Case 3 (`v_p(T) < 0`) in `src/covering_census.py:good_prime_image` (lines 233–265).
- L-value rank-0 implications follow from modularity [bcdt2001], Gross–Zagier [grosszagier1986], and Kolyvagin [kolyvagin1988] (standard theorems cited second-hand via `docs/math/certified-l-values.md`). I independently checked the Higham [higham2002] rounding derivation in `docs/math/certified-l-values.md` (`(17n + B + 1)u <= 18(B + 2)u`, well below the program's `32(B + 2)u`, plus the `q_d^B >= 2^64 * LDBL_MIN` normal-number guard and `%.21Le` digit allowance).

### Question 3 — Independent exact-bound recheck and L-value replay for R-035

Using an independent pure-Python exact rational implementation (`evidence/scripts/check_lcert_independent.py`, no `src/lcert` import for bounds), I checked **all 182 rows** of `data/lvalues/lcert_r035_batch1_m2_100.csv` (and all 56 rows of `lcert_c18_batch5_m151_250.csv`):
- **Metadata:** 182/182 match PARI conductor, exact required torsion order, and root number `+1` (0 mismatches).
- **Exact bounds:** All 39 certified rows pass independent rational enclosures for `π` (Machin), `√N` (`isqrt`), `q = exp(-2π/√N)` (Taylor degree 70), `Q_d = floor(q·2^63)`, tail `T <= 4 q_h^(B+1)/(1-q_h)`, normal-number guard `q_d^B > 2^-16318`, and `|S| - ulp(S) > T_indep + R_stored + ulp(R_stored)` (`evidence/q3_lcert_checks.json`).
- **Independent non-C PARI `ellan` + 128-bit directed integer fixed-point interval replays:**
  - `(71, 64, uw)` (`B = 52,296`, torsion `4`, root `+1`): `S = 9.850668943464` (diff `1.125e-15`), `L(E,1) ∈ [8.85089, 10.85045]` (excludes 0, `0.05 s`).
  - `(24, 1, e2b)` (`B = 710,442`, torsion `16`, root `+1`): `S = 15.110666664211` (diff `7.769e-15`), `L(E,1) ∈ [14.11070, 16.11063]` (excludes 0, `0.75 s`).
  - `(57, 56, e_minus)` (`B = 4,235,646`, torsion `8`, root `+1`): `S = 15.783545275472212` (stored `15.783545275472166`, diff `4.580e-14`), `L(E,1) ∈ [14.78355, 16.78354]` (excludes 0, `4.42 s`; `evidence/q3_covering_direct_replay.json`).
- **C replays (`lcert.c` + `apgen.c`) with ~1,000 PARI `ellap` spot-checks each:** `(71, 64, uw)`, `(24, 1, e2b)`, `(32, 13, e2b)`, `(57, 56, e_minus)`, `(57, 56, e_plus)`, and `(56, 41, uv)` all reproduced with `diff = 0.000e+00`, `0` `ellap` mismatches, and `certified = True`.

### Question 4 — Git tracking fix from prior review

- **All evidence files tracked:** Across all **36** results and **325** evidence entries in `results/ledger.json`, **0** are missing, **0** have bad SHA-256, and **0** are untracked by Git. All six `*.log.jsonl` files that were missing at commit `ca5ff81` are now tracked (`data/census/pair_census_m2_100.csv.log.jsonl`, `e2_census_m2_100.csv.log.jsonl`, `isogeny_rank_m2_100.csv.log.jsonl`, `covering_m2_100.csv.log.jsonl`, `covering_etr_m2_100.csv.log.jsonl`, `covering_qc_proved_r034_m101_150.csv.log.jsonl`).
- **Negative test of `tools/check_ledger.py`** (`evidence/q4_untracked_test.log`): In a temporary clone of `v0.3.0`, baseline `check_ledger.py` exited `0` (`checked 36 results: OK`). After `git rm --cached data/census/pair_census_m2_100.csv.log.jsonl` (leaving the file intact on disk), `check_ledger.py` exited **`1`** with:
  `PROBLEM: R-035: data/census/pair_census_m2_100.csv.log.jsonl is not tracked by Git (check .gitignore; git add -f)`.

### Question 5 — Cross-document count consistency

Checked `README.md`, `site/index.md`, `site/census.md`, `results/ledger.json`, `docs/releases/v0.3.0.md`, and `site/_posts/2026-12-25-release-v0-3-0.md` (plus `site/results.md` and `tools/make_site_figures.py` buckets) against `src/fiber_status.py` (`evidence/q5_and_evidence_manifest.json`, `evidence/r034_generators_and_counts.json`). Every count agrees wherever it appears — no discrepancies found:

- `m ≤ 100`: `2,040` total; `1,961` re-proved (`827` E3 [`359` descent + `468` L-values] + `862` pair/`E_2b`/isogeny + `234` covering + `38` certified L-values; `1,096` descent, `1,134` new in R-035); `79` not re-proved.
- `101 ≤ m ≤ 150`: `2,542` total; `2,497` excluded (`98.2 %`); `45` open (`41` conditional on `R-022` Magma). Exact `make_site_figures.py` 8-method breakdown matches `site/index.md`: E3 `1,052`, pair `592`, `E_2b` `263` (incl. `5` L-cert), isogenous `180`, pair L-values `39`, covering descent `292`, covering L-values `10`, quadratic Chabauty `69`.
- `151 ≤ m ≤ 250`: `8,125` total; `7,580` excluded (`93.3 %`); `545` open.
- Combined `101 ≤ m ≤ 250`: `10,667` total; `10,077` excluded (`94.5 %`); `590` open.

## Prior Work Verification

I directly inspected the arXiv abstract pages for [peschmann2026a], [peschmann2026b], [peschmann2026c], [cipollini2026], and [degrey2024] on `2026-12-25` (all at `v1`, none withdrawn or retracted):
- [peschmann2026b] establishes nonexistence on 1,072 explicit master-tuple fibers with `max(m, n) <= 100` (building on [peschmann2026a]; [peschmann2026c] studies exponent-one blockers and Mordell–Weil generation, not needed for the 2,040 count).
- [cipollini2026] eliminates the remaining 968 hard fibers with `max(m, n) <= 100`, giving all 2,040 admissible fibers with `m <= 100`.
- Therefore `R-035` is accurately labelled `reproduction`.
- For `R-034` and `R-036`, the methods are classical/known (face-ratio curves relate to [degrey2024], covering-class framework to [stoll2019] and [cipollini2026], certified L-values to [cremona1997], [bcdt2001], [grosszagier1986], [kolyvagin1988]). I did not perform an exhaustive new priority search beyond verifying these cited sources and the repository's novelty review (`reports/literature/2026-12-25-novelty-review-r035-r036.md`).

## Sources

Key citations are listed in full in `review-response.json` (`sources`). Standard theorems cited without reading the original papers directly (`bcdt2001`, `grosszagier1986`, `kolyvagin1988`, `cremona1997`, `higham2002`, `mazur1977`, `silverman2009`, `stoll2019`) are explicitly marked as secondary citations taken via `docs/math/*.md` and `reports/literature/references.bib`.
