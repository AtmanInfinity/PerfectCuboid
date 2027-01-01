# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html).
Release notes for each version live in [`docs/releases/`](docs/releases/).

## [Unreleased]

## [0.10.0] - 2027-01-01

### Added

- Cycle 31 (`reports/cycles/cycle-31.md`): `R-054` (extension), 117 more fibers with
  `101 ≤ m ≤ 300` excluded by proved `t2_qc` (42), proved cross QC (42), proved covering QC (13) and
  certified L-values (22), two of them by two methods; 105 fibers remain open (12 in 101–200, 93 in
  201–300), none conditional. Novelty review `reports/literature/2027-01-01-novelty-review-r054.md`.
- Certified L-value sums up to 8 · 10⁹ terms in `src/lcert` (64-bit segment remainders, a PARI fallback
  above 2³², error bound in `docs/math/certified-l-values.md`).
- The blind C4 to C8 descent solver `src/fisher_c8_v4.py`.
- `tools/curve_preflight.py` and `docs/math/curve-triage-order.md` (root number, catalog twist,
  `ellrank` over the isogeny class and its easiest member before long searches, and 14 rules from the
  cycle's runs); `tools/catalog_twist_check.py` (Cremona and LMFDB lookups through the minimal twist).
- `tools/gate_patch.py` (checks a handed-back patch in a temporary worktree), `tools/intake_points.py`
  (moves handed-back points to minimal models and verifies them), `tools/sync_bundle.py` (one shared
  branch as checksummed incremental bundles), `tools/check_all.py --changed` and
  `tools/hooks/pre-commit` (checks that rerun only what a change touches, before every commit).
- Rule 8 of `docs/conventions/agent-citizenship.md`: every agent works on the shared branch.
- Seeds for randomized point searches: PARI's `ellrank` is seeded through `fiber_curves.seed_rand` with the run's
  `--seed` (default 1, which reproduces every earlier run). `run_resumable` records the seed in each start event of
  its log and reuses the logged seed when a run is resumed or rerun without `--seed`; `src/generator_search.py`
  records it in every `--scan` row.

- `R-053` (known): Plick's constraint ([plick2017], Theorem 1), proved in Lean 4 in
  `lean/PerfectCuboid/Div25.lean`: one of the seven lengths of a perfect cuboid is divisible by 25,
  and either another is too or two others are divisible by 5.
- `lean/Palomar/Plick/`: statement, proof, comparator configuration and metadata for registering
  `R-053` with the Palomar registry (library `Palomar`, built with `lake build Palomar`).

### Changed

- The census tests of `R-047` to `R-052` bound their counts instead of pinning them, so later
  closures do not break them; R-052's open lists are kept under `data/census/jobs/`, and the current
  open lists, census figures, README and site pages give the Cycle 31 counts.
- `tests/test_parity_triage.py` counts 23 fibers beyond the certified-sum limit at 8 · 10⁹ terms
  (24 at 4 · 10⁹).
- The Lean files in `lean/PerfectCuboid/` use the Lean module system (a `module` header, public
  imports and a public section). Proofs and axiom reports are unchanged; the evidence checksums of the
  12 results that cite them were refreshed and the rebuild is recorded in `checked_by`.
- The five files of `lean/apcheck/` use the module system too, so every `.lean` file in the repository
  does, as the Palomar registry requires. Rebuilt with its own pins; the 12 axiom reports are
  unchanged (standard axioms only).

## [0.9.0] - 2026-12-30

### Added

- Cycle 30 (interim; `reports/cycles/cycle-30.md`): `R-047` (every fiber with m ≤ 100 re-proved),
  `R-048` (310 fibers rerun with proved t2 / cross root counts, and `(246, 161)` by H-QC), `R-049`
  (269 fibers by covering QC), `R-050` (113 fibers by rank 0 of `E_VW` through its isogeny class or a
  certified L-value), `R-051` (`(248, 153)` and `(199, 44)`) and `R-052` (56 fibers by proved
  covering and cross QC with generators first found through the Magma calculator and checked in
  PARI), with novelty reviews. Census: `2–100` 2,040 / 2,040, `101–200` 6,075 / 6,116, `201–300`
  9,944 / 10,125; 222 open, none conditional.
- The Google Antigravity branch of cycle 30 (`b265f9f`) is joined: its 56 closures (with the
  generators, job rows, local-set and q = 2 checks they lacked), the clean-room 4-descent and C_8
  quadric search side developments (`src/fisher_*`, `src/qi_*`), `tools/magma_qc_watcher.py`,
  `tools/shared_queue.py`, `tools/lean_export_check.py`, the C_4 benchmark suite
  (`data/benchmarks/`) and a reproducer of a cypari2 `idealred` double free.
- `src/quadric_intersection.py`: minimisation and reduction of 4-coverings after [cfs2010].
- `src/qi_point_search.py` builds its C sieve (`src/qi_search_c.c`) into the user's cache folder
  instead of expecting a prebuilt `/tmp/qi_search_c`; tests that need ratpoints are skipped where
  it is not installed.
- Handoffs between agents (`docs/conventions/reviews.md`) and rule 7 of
  `docs/conventions/agent-citizenship.md` (one project, not parallel forks); review requests may
  name the agent that built them (`prepared_by`).
- `data/census/open_fibers_m251_300.csv`; the earlier open lists are kept as
  `data/census/jobs/undecided_after_r034_*`, `_r042_*`, `_r045_*` and `_r051_*`.
- The bibliography entry `kraitchik1945` (the R-005 source), from the joined branch.
- Five returned reviews filed under `reports/reviews/` with responses, and their verdicts in the
  ledger.
- External-package audit against `58ea256` (`reports/literature/2026-12-28-external-package-audit.md`)
  and the bibliography entries `fisher2022` and `bryant2026`.
- Patch reviews: the review prompt asks for a patch to be checked against the repository's own
  rules, and `tools/make_review_package.py` adds the patch and its note to a package (`ATTACH`).
- Appendable packages: `tools/append_review_package.py` adds numbered, checksum-chained folders to a
  sealed review or handoff package without rewriting it, and verifies the chain
  (`docs/conventions/reviews.md`, "Appendable packages").

### Changed

- More of the conventions are checked automatically:
  - `tools/check_reports.py` checks citations, local links, image alt text and figure captions in
    every Markdown file outside `reports/reviews/`, the structure of bibliography entries (required
    fields, DOI form, no repeated DOI), and every `review-response.json` against its schema;
  - `tools/check_census_sync.py` compares the counts drawn in the bands chart with the census;
  - `tools/check_release_sync.py` compares novelty labels in the README, the census page and the
    newest release notes and post with the ledger;
  - `tools/check_layout.py` checks the word separators in file names (`_` for data and code, `-`
    for documents);
  - `tools/check_private_words.py` (new, a 15th check) fails on a private word in a tracked file
    or an unpushed commit, where the owner's private-word list is present.
- `docs/program.md` W2 and W3 give the current `101–200` and `201–300` counts; the Euclidean tensor
  geometry note has a dated correction.
- `tools/check_census_sync.py` compares the newest release notes and post with the current counts
  only while that release is being prepared (before it is tagged).
- The check tools are pinned once, in `tools/requirements.txt`, which `tools/setup_cloud.sh` and the
  checks workflow both install from; the workflow's commit and link checkers are pinned to exact
  releases (commitlint 19.2.1, lychee 0.25.0), and the SBOM records each pinned version.
- The review prompt names every pinned version (Python and its packages, PARI/GP, Lean and Mathlib),
  which `tools/make_review_package.py` reads from the pin files.
- `R-005` says where it is published: the merged formal-conjectures pull request carries the
  conditions for 7, 13 and 19; those for 17, 29 and 37, and `R-003`, `R-004` and `R-006`, are
  submitted in pull request 13221.
- The README and census page footnotes describe Cycle 30, and `R-047` is listed with the `2–100`
  results.
- `sutherland2026bsd` cites the verification page itself rather than a second-hand report, and
  `cypari2` gives its year.
- The `2–100` method chart no longer names an author beside a count of zero, and the census page
  says "re-proved" as the README does.
- The claim-owning job queue (`tools/shared_queue.py`) is listed as a side development.

### Fixed

- The census bands chart (`site/assets/img/fibers-bands.svg`, Figure 2 of the README) stopped at
  `m = 250` and drew 5,574 bins of `201–300` as not started; it now counts every `m` in the status
  tables, and a test guards it.
- `tools/shared_queue.py` no longer reads an earlier run's output or a failed command as a closure,
  and a worker whose stale claim was taken over no longer removes the new claim (review of
  2026-12-30).
- `tools/lean_export_check.py audit` says it is not a proof gate, and `--solution` fails on any
  `sorry` or `admit`.
- `src/generator_search.py` finds ratpoints by `RATPOINTS` or `PATH` only.
- `site/results.md` has no lines of trailing spaces; a literature report's baseline commit names a
  commit in this history.
- `lean/PerfectCuboid/Div37.lean` is split into per-residue lemmas, so it builds in under 1 GB
  (63 s on Lean v4.37.0, standard axioms only).
- `rathbun2001` has the right title (the rational cuboid table of Kraitchik).
- Run logs paired with committed census CSVs are tracked (`docs/conventions/layout.md`).
- The current open lists (`data/census/open_fibers_*.csv`, `not_reproved_m2_100.csv`) are rebuilt
  from the census; they had not changed since `R-034`, `R-042` and `R-045`.
- `data/datapackage.json` describes every tracked data file (62 had no entry).
- `tools/make_site_figures.py` writes SVGs without trailing spaces; `src/t2_qc_series.py` no longer
  ends with a blank line.
- `tools/make_review_package.py` dates the request in UTC, like the package name, and keeps
  `origin/main` in the bundle of a detached clone.
- `src/fisher_two_power_descent.py`: a 2-isogeny Selmer candidate that the local point search rejects
  is now decided by an exact Hensel test; the search could miss `Q_p` points (for example at `p = 2`
  with `u` divisible by 8), so `Sel^(phi)` could come out too small and the rank bound too low. No
  ledger result used the module's rank bounds.
- `(32, 15)` was counted as settled by earlier work only while no code in `src/` reproduced its
  recorded `(e_minus, e2b)` exclusion; Cycle 30 then settled it by quadratic Chabauty on the
  genus-2 quotient of `E_2a × E_2b`.
- Exact local-square test in `src/fisher_ct_pairing.py` (a fixed `O(p^16)` precision misread
  high-valuation inputs).
- The real place is passed as `"real"` to the Hilbert symbol in `src/fisher_2power_tower.py`.
- `tools/check_census_sync.py` fails when `tools/fiber_history.py` fails or prints no valid output.
- Review-package bundles from `tools/make_review_package.py` carry the tags and the `main` branch, so
  `tools/check_all.py` runs offline in a clone of them.

## [0.8.0] - 2026-12-27

### Added

- Cycle 28–29 census closures (`101–200`: `5,967 / 6,116` closed, `149` open; `201–300`:
  `9,612 / 10,125` closed, `513` open; `101–300` total: `15,579 / 16,241` closed, `662` open;
  awaiting independent review before ledger entry).
- Seven new Lean 4 proof modules (`E2bTorsionExt.lean`, `FiberFilters.lean`,
  `CrossQCSoundness.lean`, `FiberClosureTemplate.lean`, `FisherDescentCert.lean`,
  `MWSieveSoundness.lean`, `TwoTorsionRankBound.lean`; zero `sorry`/`admit`, standard axioms only).
- Clean-room speed and verification helpers: `src/lcert/apverify.c`, `src/omega_set_fast.py`,
  `src/qc_eval.py`, `src/t2_qc_fast.py`, `src/covering_qc_fast.py`, `src/bielliptic_qc_fast.py`,
  `src/padic_height_safe.py`, `src/generator_cache.py`, and `tools/run_batch.py`.
- Fisher 2-power-isogeny descent modules: `src/pari_descent_adapter.py`,
  `src/fisher_two_power_descent.py` (Levels 1–2), `src/fisher_ct_pairing.py` (Theorem 3.1 CT
  pairing on `Sel^(2)`), and `src/fisher_2power_tower.py` (Stages 1–3 conic/quadric tower, Stage 2
  LLL reduction, Stage 4 `C_4` builder from `L`-conic parametrization, Theorem 5 dual quadric
  solver over `Q`, and Sylvester-resultant odd-prime local point finder).
- Automated pre-push and pre-release gates: `tools/check_census_sync.py` and
  `tools/check_release_sync.py` wired into `tools/check_all.py`.
- Release notes `docs/releases/v0.8.0.md` and post `site/_posts/2026-12-27-release-v0-8-0.md`.

### Fixed

- Fixed trailing-underscore label matching in `tools/make_site_figures.py` (`t2_qc_` / `cross_qc_`
  → `t2_qc` / `cross_qc`), reconciling 30 Cycle 28–29 closures in `101–200` (`5,937 / 179` →
  `5,967 / 149`, matching `tools/build_status.py` and `tools/fiber_history.py`).
- Fixed `tools/fiber_history.py --cheapest-first` ordering preservation (`preserve_order`).
- Reconciled `README.md`, `site/index.md`, `site/census.md`, all 7 census SVGs, and discovery
  surfaces with `tools/build_status.py`.

## [0.7.0] - 2026-12-27

### Added

- Cycle 27 census extension (`2–100`: `2,039 / 2,040` unconditionally re-proved, `1` conditional
  `(65, 12)` `e_tr`; `101–200`: `5,910 / 6,116`, `206` open; `201–300`: `9,428 / 10,125`, `697`
  open, `0` not started).
- Adaptive fiber-by-method relationship graph (`tools/fiber_history.py`,
  `tests/test_fiber_history.py`).
- Literature review `reports/literature/2026-12-27-euclidean-tensor-geometry.md`.
- Pre-push and release checklist in `docs/conventions/releases.md` and `AGENTS.md` rule 13.
- Release notes `docs/releases/v0.7.0.md` and post `site/_posts/2026-12-27-release-v0-7-0.md`.

## [0.6.0] - 2026-12-26

### Added

- `R-045` (`COMPUTATIONAL`, `reproduction`): proved covering-curve quadratic Chabauty re-proves 5
  more fibers with `m ≤ 100` (`(40, 1)`, `(61, 14)`, `(79, 58)`, `(83, 54)`, `(87, 28)`), bringing
  `2 ≤ m ≤ 100` to `2,016 / 2,040` re-proved (`24` remaining, all from Cipollini).
- `R-046` (`COMPUTATIONAL`, `extension`): opposite-edge ratio certificates excluding 8 explicit
  ratios (`c:d:g = 3:4:5, 4:3:5, 5:12:13, 12:5:13, 8:15:17, 16:63:65, 64:1023:1025, 128:4095:4097`;
  0 canonical `(m, n)` fibers closed), with 14 JSON certificates under `data/opposite_edge/`,
  `src/opposite_edge_curve.py`, `src/local_square_classes.py`, `src/ratio_descent.py`,
  `src/verify_ratio_certificates.py`, Lean 4 module
  `lean/PerfectCuboid/OppositeEdgeCertificates.lean` (zero `sorry`, standard axioms only), tests in
  `tests/test_opposite_edge_certificates.py`, report
  `reports/literature/2026-12-26-opposite-edge-certificates.md`, and novelty review
  `reports/literature/2026-12-26-novelty-review-r046.md`.
- Block-universe and Lorentz cuboid geometry investigation
  (`reports/literature/2026-12-26-block-universe-and-lorentz-geometry.md`,
  `tests/test_lorentz_cuboid_analysis.py`), establishing that no nonzero rational boost preserves the
  cuboid ideal and mapping `R_3` and boost quartics to existing pair curves.
- Restored per-band stacked horizontal method-breakdown bar charts with matching Paul Tol colours
  across all three bands (`site/assets/img/fibers-methods-m2-100.svg`,
  `fibers-methods-m101-200.svg`, `fibers-methods-m201-300.svg`) in `README.md` and `site/census.md`.
- Added bibliography entries `delsantogisin2021`, `kocik2007`, `minkowski1909`, `cremona2025`, and
  `kloosterman2007` to `reports/literature/references.bib` (133 entries total) and logged both
  2026-12-26 searches in `reports/literature/search-log.md`.

### Changed

- Waves 1–12 performance, reuse, and shortcut improvements (all output-identical, measured in
  `docs/performance.md`):
  - `src/covering_qc_series.py` / `src/bseries.py`: cached `head_vals()`, `O(log m)` memoized
    division-polynomial recurrence, per-curve/target caches, target congruence collapsing
    (`t_rep + O(p^K)`), `--no-compare` in `src/covering_qc_proved.py`, even-poly Horner and
    `t²`-compression in `_sigma_over_t()`, fused `mul_nzv`/`shift_nzv` (`libpari` `subst`),
    `compose_small` (`t_SER` + optional `python-flint 0.9.0` `fmpz_mod_poly` backend), fused
    `compose_unit_series()`, integer envelope checks, `_K_CLASS_CACHE` (caching both `True` and
    `None`), and zero-allocation `strassmann_shift_base()` (`(83, 54) X_puv p = 19`:
    `263.934 s → 3.082 s`; `(101, 56) X_puv p = 11`: `275 s → 1.040 s`; `(40, 1) X_muv p = 11`:
    `1.711 s → 0.465 s`).
  - `src/descent_cert.py` / `src/ratio_descent.py`: pure-integer local square-class helpers
    (`15.15×` across 110 calls), `O(1)` bit-length `vp(n, 2)`, and delegating `ratio_descent.py`
    to `descent_cert.certify_isogeny_graph_2selmer` (`30.8–35.6×`).
  - `src/covering_qc_localsets.py` / `src/covering_qc_q2.py`: pure-integer `X1m_int`/`X2m_int`,
    integer-numerator set accumulation (`lcm_d`), GP-batched `lam_x_batch` (`enum(40, 1, 'X_muv')`:
    `3.526 s → 0.200 s`, `17.63×`), `--processes`, and cached `_class_vals()` metadata.
  - `src/mw_sieve_fast.py`: GP-batched Mordell–Weil sieve leaving R-019-pinned
    `src/covering_qc.py` untouched.
  - `src/lcert_census.py` / `src/isogeny_rank.py` / `src/parity_triage.py`: `ellisomat + ellrank(1)`
    `--prescreen`, `--open` filter, `LCERT_WORKERS` / `--apgen-workers`, aligned
    `CHUNK_PRIMES_SPAN = SMALLJAC_FROM = 100_000_000`, and `--stop-on-zero` (`38 / 48` remaining
    large `lcert` jobs eliminated immediately).
  - `src/covering_census.py`, `src/e2_census.py`, `src/pair_census.py`: `--fast` (PARI-free-first),
    `--e2b-only`, `--stop-on-exclude`, and `--skip-vw` short-circuit modes (`2.64×` / `1.85×` /
    `1.26×` on 10 `m = 251` fibers).
  - `src/local_heights.py`, `src/cross_qc.py`, `src/bielliptic_qc.py`: generalized Weierstrass
    ℘-recursion `sigma_series` (`32.6–37.6×` faster), deduplicated `_BasePoleQC` with precomputed
    disk valuations, local quasi-parallelogram law and symmetry in `bielliptic_qc.py` (`3.24×`),
    and `padic_zero` / `pari.Mod` cleanup.
  - `src/fiber_curves.py`, `src/generator_search.py`, `src/e3_lvalues.py`, `src/pair_lvalues.py`,
    `tools/check_all.py`: `mp.Pipe` wakeup in `run_resumable` (`2.87×` on 4 vCPUs),
    `proc.wait(timeout=2)` replacing sleep polling, `--processes` flags, and parallel
    `pytest-xdist` (`141.99 s → ~43 s`).
- Registered all 14 `data/opposite_edge/*.json` files in `data/datapackage.json` (150 resources
  total) and rebuilt `site/results.md` (46 results) and all 17 discovery/interoperability surfaces.

## [0.5.0] - 2026-12-25

### Added

- `R-039` (`PROVED-LEAN`, `known`): Lean 4 formalization of the master-tuple reduction
  (`lean/PerfectCuboid/MasterTupleReduction.lean`, Theorem 2.4 and Lemma 2.5 of Peschmann
  `arXiv:2604.28072`).
- `R-040` (`PROVED-LEAN`, `known`): Lean 4 formalization of the algebraic face-exclusion reduction
  and curve equivalences (`FaceExclusion.lean`, `CurveEquivalences.lean`).
- `R-041` (`PROVED-LEAN`, `known`): Lean 4 formalization of covering-class exclusions
  (`CoveringExclusions.lean`: Gaussian-rational infinity class and `E_± → C_±`).
- `R-042` (`COMPUTATIONAL`, `extension`): proved covering-curve quadratic Chabauty excludes 49 more
  fibers in `151 ≤ m ≤ 250` (`28` in `151–200`, `21` in `201–250`), bringing the range to
  `7,632 / 8,125` settled (`493` open).
- `R-043` (`PROVED-LEAN`, `known`): Lean 4 formalization of the `ℚ(i)`-trace curve `E_tr`
  reduction and twist invariance (`TraceCurve.lean`, 14 theorems).
- `R-044` (`COMPUTATIONAL`, `reproduction`): deeper primes in proved covering-curve QC re-prove 2
  more fibers with `m ≤ 100` (`(64, 49)` at `p = 59`, `(67, 66)` at `p = 107`), bringing
  `2 ≤ m ≤ 100` to `2,011 / 2,040` re-proved (`29` remaining, all from Cipollini).
- Rank-1 covering quotient scans across the 542 open fibers in `151 ≤ m ≤ 250`
  (`data/census/jobs/rank1_scan_m151_200.jsonl`, `rank1_scan_m201_250.jsonl`).
- External audits of Peschmann (`2026-12-25-peschmann-2604-28072-audit.md`), Umpolungfish
  (`2026-12-25-umpolungfish-perfect-cuboid-audit.md`), and Reed
  (`2026-12-25-reed-non-existence-audit.md`), plus novelty review
  `2026-12-25-novelty-review-r042-r044.md`.
- `tests/test_golden_library_pilots.py` (14 cross-checks, planted-mistake tests, and static Lean
  auditor), `tests/test_r042_counts.py`, and `tests/test_r044_counts.py`.

### Changed

- Moved `https://github.com/google-deepmind/formal-conjectures/pull/10686` (merged 2026-12-25 at
  `681f312c376c`) from `submitted_in` to `published_in` for `R-001`, `R-002`, and `R-005`.
- Rewrote Rule 6 in `AGENTS.md` to scale worker concurrency to each machine's CPU and RAM budget;
  refreshed `docs/program.md` (with separate future research targets: *Semiprimes* and *"Vibe
  proving" and "vibe mathing"*), `docs/methods.md`, `docs/reproduce.md`, and `site/methods.md`.
- Registered all 19 new Cycle 23–24 data files in `data/datapackage.json` and added
  `data/census/magma_descent_c24_m2_100.jsonl` to `REUSE.toml` and `docs/license-content.md`.
- Updated `references.bib` (`reed2026` concept DOI `10.5281/zenodo.18948630`, `umpolungfish2026`,
  `formalconjectures2026`, and Peschmann audit sources).

### Fixed

- Aligned the triangle width of `site/assets/img/fibers-map-m2-100.svg` with the `101–200` and
  `201–300` maps and corrected its final legend label to `literature only (Cipollini)`.

## [0.4.0] - 2026-12-25

### Added

- `R-037`: 48 more fibers with m ≤ 100 re-proved by certified L-values (5) and covering-curve
  quadratic Chabauty (43); 2,009 of 2,040 now checked by the project's own code (reproduction).
- `R-038`: certified L-values exclude 3 more fibers with 151 ≤ m ≤ 250; 7,583 of 8,125 excluded.
- The independent review of `v0.3.0` from the public repository
  (`reports/reviews/2026-12-25T0631-antigravity-review-r034-r036-repo/`).
- `tools/build_status.py`, and figures in bands of 100 values of m: a progress chart and one map
  per band, larger, with the bins not yet started shown apart.
- A literature review of symbolic regression, program evolution (FunSearch, AlphaEvolve), Lean
  proof automation and parametric search on the cuboid surface
  (`reports/literature/2026-12-25-ai-search-and-proving.md`), with three exact methods queued in
  `docs/methods.md`.
- `src/modular_scan.py`: an exhaustive residue scan for divisibility conditions; up to q = 997 it
  finds only the ten moduli already proved in Lean (`data/conditions/modular_scan_q1000.jsonl`).
- `tools/release_check.py` and a rule in `AGENTS.md`: before each push, agents say whether the
  unreleased work holds a `new` or `extension` result, which calls for a release.

### Changed

- The census is reported in bands of 100 values of m (2–100, 101–200, 201–300) in the README and on
  the site; the earlier per-range charts are replaced.
- `tools/setup_cloud.sh` checks for Python 3.13 (needed by cypari2 2.2.9) and installs SymPy;
  `tools/file_review.py` names review folders by the product's first word.

## [0.3.0] - 2026-12-25

### Added

- `R-035`: the tests used above m = 100 (pair curves, E_2b, isogenous curves, covering classes,
  certified L-values) re-prove 1,134 more of the fibers with m ≤ 100, all already settled by
  Peschmann and Cipollini: 1,961 of 2,040 now checked by the project's own code, 79 not
  (`data/census/not_reproved_m2_100.csv`). An independent reproduction, not a new exclusion.
- `R-036`: (213, 68), (217, 120), (222, 203), (238, 211), (239, 20) and (244, 189) excluded by
  certified L-values (fifth batch). 151 ≤ m ≤ 250: 7,580 of 8,125 excluded, 545 open; 101 ≤ m ≤ 250:
  10,077 of 10,667, 590 open.
- smalljac's genus-1 code (GPL-2.0-or-later) vendored in `src/vendor/smalljac/` and used through
  `src/lcert/sjgen.c` for large primes in the certified L-value sums (2–3 times faster, same output).
- README: badges, a method diagram, BibTeX, a map of the bins with m ≤ 100 and one of 101 ≤ m ≤ 250,
  and the same colour for the same method in every figure.
- `R-034`: (104, 3), (104, 23), (106, 3), (107, 84), (108, 89), (113, 24), (127, 46), (129, 128), (133, 118) and (139, 88) excluded by covering-curve quadratic Chabauty, with
  generators found by `ellrank` at effort 1 or, on seven of them, by 4-descent on the Magma calculator and by ratpoints and checked in PARI
  (`src/covering_qc_proved.py --generators`, `data/census/generators_m101_150.csv`). 101 ≤ m ≤ 150:
  2,497 of 2,542 excluded, 45 open (41 with Magma); 101 ≤ m ≤ 250: 10,071 of 10,667, 596 open.
- `src/generator_search.py`: one resumable program that races Magma 4-descent and ratpoints for
  generators and writes job rows for `src/covering_qc_proved.py --candidates`; `tools/run_status.py`
  for one-line checks of long runs.
- Rules that a long step races the other routes and keeps the fastest, and that no more heavy jobs
  run than there are cores (`AGENTS.md`).

### Changed

- `tools/setup_cloud.sh` installs with uv where it is present (pip otherwise).
- `R-032` now cites the open lists as they stood after it (`data/census/jobs/undecided_after_r032_*`).

- Returned reviews are kept as the ZIP they arrived in (`received.zip`) plus the reviewer's report,
  response JSON and checksums for reading; the folders filed before were packed the same way, with
  every checksum checked by `tests/test_review_archives.py`. A release archive now holds about 530
  files, under the 1,000 that Zenodo's preview lists.
- Every run that may take more than about ten minutes resumes after an interruption, one-off checks
  included (`AGENTS.md`, `docs/conventions/code.md`).

- `docs/conventions/reviews.md`: a prompt for reviewers who work from a clone of the public
  repository at a release tag, instead of a review package.

### Fixed

- `references.bib`: the ISBN of `cremona1997`, and the DOI of the English translation of
  `kolyvagin1988`. All 41 DOIs in the bibliography resolve on OpenAlex; none is retracted.
- Six log files cited as evidence by `R-034` and `R-035` were excluded by `.gitignore`; they are
  now tracked, and `tools/check_ledger.py` fails on an evidence file that Git does not track
  (found by the independent review in `reports/reviews/2026-12-24T2337-chatgpt-review-r034-r036/`).

## [0.2.0] - 2026-12-24

Release notes: [`docs/releases/v0.2.0.md`](docs/releases/v0.2.0.md).

### Added

- `R-033`: a fourth batch of certified L-values on the largest curves with 151 ≤ m ≤ 250 excludes
  4 more fibers (7,574 of 8,125 settled, 551 open).
- `R-032`: covering-curve quadratic Chabauty with proved root counts (`src/bseries.py`,
  `src/covering_qc_series.py`) and bad-prime target sets checked by complete enumeration
  (`src/covering_qc_localsets.py`, `src/covering_qc_q2.py`), run by `src/covering_qc_proved.py`,
  excludes 59 more fibers with 101 ≤ m ≤ 150 (2,487 of 2,542, 55 open, 50 with Magma), seven of them
  among the eight with no root-number +1 curve. These are the two steps for which `R-019` was
  withdrawn; the review of `R-032` confirmed the corrected versions.
- `R-031`: a third batch of certified L-values on 151 ≤ m ≤ 250 excludes 22 more fibers (7,570 of
  8,125 settled, 555 open).
- Certified L-values on E_2b (`src/lcert_census.py`, `src/fiber_status.py`); `R-030`: 5 more fibers
  with 101 ≤ m ≤ 150 excluded (2,428 of 2,542, 114 open, 104 with Magma).
- Parity triage of the 119 open fibers with 101 ≤ m ≤ 150 (`src/parity_triage.py`,
  `docs/math/parity-triage.md`): 8 have no curve with root number +1, so no rank-0 argument can
  close them.
- `tools/setup_cloud.sh`: one command sets up a new machine with the pinned packages; `AGENTS.md`
  holds the working rules for every agent.
- Checkpoints for long certified sums: a_p counted in chunks kept on disk until the sum ends, and
  crash-safe rows and logs in the shared job runner.
- The Lean check of a_p certificates as its own package with its own pins, `lean/apcheck/`.
- Property tests of the a_p counter, known-answer tests with a nontrivial Tate–Shafarevich group,
  an independent a_p cross-check against Sagebrush and PARI (`src/ap_crosscheck.py`), and a mutation
  test of the a_p counter (`tools/mutate_apgen.py`).
- Zenodo DOI for v0.1.0 in `CITATION.cff`, `codemeta.json` and the README.
- `R-021`: certified L-values exclude 2 more fibers (2,416 of 2,542 settled, 126 open).
- `R-022` (conditional on Magma): higher 2-power isogeny descent excludes 16 more fibers
  (110 open if accepted).
- Verification gates: every curve the code builds is checked against its formula
  (`tests/test_curve_models.py`), and published counts are reproduced
  (`tests/test_known_answers.py`); rules in `docs/conventions/code.md`, reviewer checklist in
  `docs/conventions/reviews.md`.
- Invariants of every test curve on the open fibers (`src/open_invariants.py`) and the Magma
  descent client (`src/magma_descent.py`).
- A correction post on the withdrawal of `R-017`–`R-019`.
- `R-023`: the five factor curves on all 8,125 fibers with 151 ≤ m ≤ 250 (5,023 settled,
  3,102 open); `src/pair_census.py` takes an optional list of fibers.
- `R-024`: 2-descent on isogenous curves settles 990 more of those fibers (6,013 settled, 2,112 open).
- `R-029`: certified L-values on the six largest test curves with 101 ≤ m ≤ 150 (now within the
  4 · 10^9 cap) exclude (127, 106) and (149, 142) without Magma (2,423 settled, 119 open; 109 if the
  Magma results are accepted, unchanged).
- `R-028`: certified L-values on 132 more curves settle 20 more fibers with 151 ≤ m ≤ 250
  (7,548 settled, 577 open).
- `R-027`: certified L-values on the first 246 of 496 candidate curves settle 97 more fibers with
  151 ≤ m ≤ 250 (7,528 settled, 597 open).
- `R-026`: covering classes settle 1,418 more fibers with 151 ≤ m ≤ 250 (7,431 settled, 694 open).
- `R-025`: certified L-values on the rest of the open-fiber curves exclude 5 more fibers with
  101 ≤ m ≤ 150 (2,421 settled, 121 open; 109 if the Magma results are accepted). Four of the five
  were already excluded by Magma, so the methods agree there.
- `src/lcert`: a segmented coefficient sieve and streamed input, about 1.1 bytes per term instead of
  12, with the same output; curves needing more than 10^9 terms are refused at once; stored bounds
  are rounded upward (external review of 2026-12-22, 14:01). The term cap is raised from 10^9 to
  4 · 10^9, which the rounding proof and the number types allow.
- `src/lcert/apgen.c`: a_p by baby-step giant-step with the torsion congruence and the quadratic
  twist, keeping only a value proved unique; it matches PARI on 1.4 million primes and is 50 to 100
  times faster than PARI's `ellap` above 2^31; a second round of small changes made it 2 to 3 times
  faster again with the same output. With rational 2-torsion it also uses #E(F_p) modulo 8, from the
  halving criterion [zarhin2016], a further 8–20% on torsion-4 curves. The C programs are now
  compiled from a hashed snapshot of their source, so a running job cannot pick up a later edit.
- The largest sums use both cores (two counting processes, same output), 1.7–1.8 times faster.
- Census runs: cheapest curves first, curves of fibers certified during the run are skipped, a
  memory budget keeps two large sums from exceeding the machine, and a run stops after ten failures
  in a row (one broken build had failed 176 jobs one by one; those jobs were rerun). `src/lcert_census.py --skip-settled` skips curves of
  fibers that already have a certificate.
- A partial audit of an off-repository argument for the fiber (147, 4); the fiber stays open.

### Changed

- Public text names the agents as the subject of findings and checks ("What the agents found"),
  each post gives a verification status, and the About page explains the voice; the rule is in
  `docs/conventions/writing.md`.
- Website: a Census page (the per-range table, both charts and the open-fiber lists), a page that
  explains each test in plain words, and a post for this release.
- A second progress chart, for 151 ≤ m ≤ 250 (`site/assets/img/fibers-151-250.svg`), on the README
  and the website; `tools/make_site_figures.py` takes the range as an optional argument.
- The README opens its status section with the census at a glance: a table of fibers, settled
  and open per range, and a chart of the share settled.
- The code-style check names its Python version (`ruff check --target-version py313`).
- Faster proved computations with the same output: exact exponentials over one denominator in
  `src/lcert`, cached series and one PARI call per vector in the covering-curve code
  (`docs/performance.md`).
- Data tables in `data/` are dedicated to the public domain (CC0 1.0) from this release on; the
  tables with LMFDB data are CC BY-SA 4.0, as the LMFDB licenses its data, and the raw Magma replies
  stay CC BY 4.0 (`docs/license-content.md`, `REUSE.toml`). Text and the results ledger stay
  CC BY 4.0.
- The open-fiber lists `data/census/open_fibers_*.csv` are current lists; the list each result
  started from is kept in `data/census/jobs/undecided_after_*.csv` (`docs/conventions/data.md`).

### Fixed

- The notice of the vendored Denis Simon scripts gives each file's copyright year, credits Peter
  Bruin's 2014 adaptation in `ell.gp`, and points to the README and `REUSE.toml` for the licenses of
  the rest of the repository.
- `src/lcert`: the dyadic q and the tail bound are now proved by exact rational arithmetic, and the
  C sum refuses inputs whose powers could underflow; every stored certificate still holds
  (external review of 2026-12-22, 01:45).
- `R-021`: the 80 L-value sums below 10^-4 no longer claim analytic rank at least 2; the test
  simply could not decide them (external review of 2026-12-22).
- `R-022`: two of the 38 curves had PARI bound 0 to 4, not 0 or 2; no count changes (same review).
- Mordell–Weil sieve citations now point to Bruin–Stoll 2010 (`bruinstoll2010`); two notes on
  curve names and the E_B/E_2b relation corrected.

## [0.1.0] - 2026-12-22

Archived on Zenodo: [doi:10.5281/zenodo.25508226](https://doi.org/10.5281/zenodo.25508226).

### Added

- **Machine-checked Lean 4 proofs (`R-001`–`R-006`)**: Halcke brick non-perfection,
  classical divisibility conditions (3, 5, 9, 11, 16, 7, 13, 17, 19, 29, 37), and Korec's
  theorem on prime factors `4k + 3` of the space diagonal (Lean 4.37.0 / Mathlib).
- **Euler brick and fiber censuses (`R-007`–`R-020`)**:
  - Primitive Euler bricks with odd edge `< 1,000,000` (`R-007`).
  - Reproduction of Peschmann's `m ≤ 100` E3 census (`R-008`, `R-010`) and extension to
    `101 ≤ m ≤ 150` (`R-009`, `R-011`) plus 127 exact E3 certificates for `151 ≤ m ≤ 250` (`R-012`).
  - Five-curve census (`R-013`), E_2b torsion check (`R-014`), complete 640-fiber isogeny
    2-descent (`R-015`), and certified central L-values (`R-016`).
  - Covering-class 5-curve coupled 2-Selmer sieve with rank 0 on E_+, E_- or the corrected trace
    curve E_tr, plus three certified covering L-values (`R-020`, +295 fibers), reaching
    **2,414 of 2,542 fibers settled (94.96%, 128 open)** in `101 ≤ m ≤ 150`.
- **Research and verification tools**:
  - `src/lcert/` certified `L(E, 1)` partial-sum evaluator with proved tail and rounding bounds.
  - `src/descent_cert.py` PARI-free positive-witness 2-Selmer rank-0 certificate generator/verifier.
  - `src/covering_census.py` covering-class 2-Selmer and rank-0 census tool.
  - Exploratory quadratic Chabauty code (`src/covering_qc.py`, `src/t2_qc.py`, `src/cross_qc.py`);
    not used in any count until its p-adic root counts are proved complete.
  - `src/fiber_status.py` canonical combiner reproducing all fiber counts.
- **Literature reviews, external audits, and cycle reports**:
  - Worldwide 2021–2026 literature census, 28-cycle reconciliation, Cipollini archive licensing
    audit (`unlicensed-cite-only-no-import`), and Cycles 01–13 including kill-tests of `N01`–`N20`.
  - Independent reviews filed under `reports/reviews/` with structured responses.
- **Governance, interoperability, and FAIR / licensing / validation standards**:
  - JSON Schema 2020-12 contracts for ledger, posts, cycle/literature reports, external review
    requests/responses, ARD manifest, and Integration Surface Registry (`schemas/`).
  - Multi-agent stewardship policy (`docs/conventions/agent-citizenship.md`) and generator
    (`tools/build_discovery.py`) producing synchronized `site/.well-known/ard.json`,
    `site/integration-surface.json`, `site/okf/` (OKF v0.3), `site/provenance/prov.jsonld`
    (W3C PROV-JSONLD), `site/ro-crate-metadata.json` (RO-Crate 1.1), `codemeta.json`
    (CodeMeta 2.0), and `site/sbom.cdx.json` (CycloneDX 1.5 SBOM).
  - Formal semantic validation (`tools/check_semantics.py`) via `rocrate-validator`
    (`ro-crate-1.1` at `RECOMMENDED` severity) and `rdflib` + `pyshacl` against
    `schemas/prov-shapes.ttl` (W3C PROV-O SHACL).
  - REUSE 3.3 SPDX license and copyright compliance (`REUSE.toml` + `LICENSES/`), covering
    Apache-2.0 code/proofs, CC-BY-4.0 text/data, and GPL-2.0-or-later vendored Denis Simon scripts.
  - Frictionless Data Package CSV dialects, primary keys, 21 cross-table foreign keys, and
    field-level range/enum/required constraints across all 32 CSV tables (`data/datapackage.json`).
  - Community health files in `.github/` (`SECURITY.md`, `CODE_OF_CONDUCT.md`,
    `PULL_REQUEST_TEMPLATE.md`, and `ISSUE_TEMPLATE/`).

### Changed

- Completed the 640-fiber isogeny rank table for `R-015` (superseding the initial 519-fiber run)
  and updated `R-016` wording following independent review.
- Aligned `docs/releases/v0.1.0.md` with the current ledger through `R-020`.

### Removed

- Withdrew `R-017`, `R-018` and `R-019` (status `GAP-FOUND`): wrong twist of the trace curve, and
  quadratic Chabauty root counts not proved complete. Valid exclusions moved to `R-020`
  (`reports/cycles/cycle-14.md`).
