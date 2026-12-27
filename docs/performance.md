# Performance notes

What was tried to make the computations faster, what each change gave, and what did not help.
Timings are wall-clock seconds on the project's 2-core cloud machine, measured on 2026-12-23 while
other jobs were running, so they vary by about 20%. Every change listed as adopted gives the same
output as the code it replaced (checked by the tests named, or by a before/after run).
The practical rules that follow from these notes are in [`AGENTS.md`](../AGENTS.md).

## Adopted

| Change | Where | Effect |
| --- | --- | --- |
| Caches for the sigma series and disk set-ups; series products and Taylor shifts as GP loops | `src/covering_qc_series.py`, `src/bseries.py` | proved root counts on (101, 4) X_pm: 71 s → 13.6 s |
| σ/t from the Weierstrass ℘ recursion; shifts shared by every target of a disk; cheapest disk settings first | same | (101, 56) X_puv: 275 s → 33 s |
| σ/t built once per curve, not once per disk; the series reversal on Weierstrass disks over Z_p instead of Q | `src/covering_qc_series.py` | (101, 4): 10.0 s → 5.7 s; (113, 58) X_pm: 152 s → 117 s |
| Coefficient valuations in one PARI call; cached floor(log_p) and envelope minimum; cached `O(p^k)` | `src/bseries.py`, `src/covering_qc_series.py` | (101, 56): 33.3 s → 29.5 s |
| Taylor sum of exp(−x) over one common denominator; pi bounds cached | `src/lcert/__init__.py` | 52 ms → 16 ms per call; the stored-certificate test 144 s → 42 s |
| One shared module for point reduction and the generator tables | `src/qc_common.py` | no speed change; removes two copies (`tests/test_qc_common.py`) |
| a_p chunks from 1.5 · 10⁸ on counted by smalljac through `src/lcert/sjgen.c` (same arguments and bytes as apgen; vendored sources in `src/vendor/smalljac/`), apgen below and as fallback | `src/lcert/__init__.py` | 2 · 10⁶ integers at 2 · 10⁸: 1.57 s → 1.18 s; at 10⁹: 2.2 s → 1.1 s; near 4 · 10⁹: 4.3 s → 1.5 s (2026-12-24, other jobs running); byte-identical on census curves (`tests/test_lcert_sjgen.py`) |
| `BSeries.head_vals()` cached (no in-place `.c[0]` mutation in `inv()` / `log_unit()`); `O(log m)` memoized division-polynomial recurrence in `lam_and_log()`; per-curve cache (`short_model`, `ellcard`, `check_c_models`, `ellformallog`, `psi_1..4`); cached `build_W_targets` with exact Strassmann modular bucket pre-filter; GP `zero_digits` pre-filter in `verify_roots`; Hensel step prediction in `refine_for_k` | `src/bseries.py`, `src/covering_qc_series.py` | 2026-12-26 (4 vCPUs, 14 GiB RAM): `(64, 49) X_puv p = 59` `lam_and_log`: 22.773 s → 0.104 s warm / 0.554 s cold (219.4×, exact match); `(83, 54) X_puv p = 19` Weierstrass disk `x0 = 1`: 263.934 s → 79.738 s (3.3×; full `run_qc_proved` 79.341 s, `8,136` candidates); `(40, 1) X_muv p = 11` `prove()`: 5.712 s → 4.011 s (`tests/test_covering_qc_series.py`) |
| Optional `--no-compare` / `compare=False` skipping the withdrawn R-019 approximate root finder on production runs | `src/covering_qc_proved.py` | `(40, 1) X_muv p = 11`: 4.011 s → 2.866 s (same `M1, M2, candidates, final_surv, excluded`; `tests/test_covering_qc_proved.py`) |
| GP-batched Mordell–Weil sieve (batched `ellcard`, GP closure curve image, cross-pass prime cache, skip unchanged `(g1, g2)`); R-019-pinned `src/covering_qc.py` untouched | `src/mw_sieve_fast.py`, `src/covering_qc_proved.py` | `(40, 1) X_muv p = 11 ell = 5000`: 0.279 s → 0.227 s (1.23×); `(83, 54) X_puv p = 19 ell = 20000`: 0.354 s → 0.282 s (1.26×); exact match (`tests/test_mw_sieve_fast.py`) |
| Align `CHUNK_PRIMES_SPAN = SMALLJAC_FROM = 100_000_000`, support `LCERT_WORKERS` / `--apgen-workers`, and stat-cache `settled_fibers()` | `src/lcert/__init__.py`, `src/lcert_census.py` | `(64, 49) uv`, `B = 4 · 10⁸`: 93.825 s (2w) → 65.201 s (4w, 1.44×), exact match (`tests/test_lcert.py`, `tests/test_lcert_sjgen.py`) |
| Iterate `IsogenousCurves(E)` inside one Magma `TwoDescent + FourDescent` call, tighten ambiguous rank bounds via `ellisomat` in `scan()`, and auto-detect `ratpoints` | `src/generator_search.py` | Algorithmic win on rank `(1, 1)` curves missed on base models (`tests/test_generator_search.py`) |
| Lazy `lam_p(Q_i)` cache, local quasi-parallelogram law in `rho()` when `x(P) - x(Q)` is a unit, and `disks(use_symmetry=True)` | `src/bielliptic_qc.py` | Bianchi Ex. 6.3 `p = 11`: 1.923 s → 0.594 s (3.24×, exact match; `tests/test_bielliptic_qc.py`) |
| `mp.Pipe` + `multiprocessing.connection.wait` (with `conn.poll(0)` exit-race guard) replacing `mp.Queue` + `sleep(0.2)`; add `--processes` to initial census scripts | `src/fiber_curves.py`, `src/pair_census.py`, `src/e2_census.py`, `src/isogeny_rank.py` | 20 `m = 251` fibers in `pair_census`: 3.810 s (1w) → 2.221 s (2w, 1.72×) → 1.329 s (4w, 2.87×, 0 retries; `tests/test_run_resumable.py`) |
| Parallel test execution with `pytest-xdist` (`-n auto`) when installed | `tools/check_all.py`, `tools/setup_cloud.sh`, `.github/workflows/checks.yml` | Full suite (`tests/`): 141.99 s sequential → ~50 s on 4 vCPUs (2.8×); fixed missing `pari.setrand(1)` in `tests/test_cross_qc.py` |
| Isogeny-rank prescreen (`ellisomat + ellrank(1)` with early exit) and `--open` filter skipping already-settled fibers | `src/isogeny_rank.py`, `src/lcert_census.py`, `src/parity_triage.py` | Live `lcert_c18_large_jobs_m151_250.csv` (48 unfinished): `--open` skips 7 settled curves; `--prescreen` catches 80/80 `L ≈ 0` completed rows (0/14 false positives) and skips 31/41 open curves in 7.39 s, leaving 10/48 remaining (79.2% eliminated; `tests/test_lcert_prescreen.py`) |
| Target congruence collapsing (`t_rep + O(p^K)`, splitting on precision loss or inexact zero) and cached integer `head_vals()` in `refine_for_k()` | `src/covering_qc_series.py` | `(83, 54) X_puv p = 19` Weierstrass disk `x0 = 1` (82,944 targets): 79.738 s → 5.264 s cold / 4.355 s warm (18.3× on top of Wave 1; 60.6× over original 263.934 s), exact match (`360` unique `k_pairs`, `unproved = 0`; `tests/test_covering_qc_series.py`) |
| Short-circuit modes for initial censuses: `--fast` (PARI-free 2-Selmer first + `stop_on_zero`), `--e2b-only`, `--stop-on-exclude` / `--skip-vw`, `--stop-on-zero` | `src/covering_census.py`, `src/e2_census.py`, `src/pair_census.py`, `src/isogeny_rank.py` | 10 `m = 251` fibers (identical verdicts): `covering_census` 18.76 s → 7.09 s (2.64×, 7/10 excluded); `e2_census` 0.92 s → 0.50 s (1.85×); `pair_census` 1.60 s → 1.26 s (1.26×; `tests/test_census_shortcuts.py`) |
| Generalize Weierstrass ℘-function recursion to arbitrary `[a1,a2,a3,a4,a6]` models (`p > 3`, `u = 1` shift, `_sigma_series_ref` fallback for `p ≤ 3`); `padic_zero` in `plog`/`lambda_p_kernel` | `src/local_heights.py` | `sigma_series` 32.6–37.6× faster (`pair_uv_min`: 0.463 s → 0.013 s; `e2b_min`: 0.532 s → 0.014 s; `DualT2QC` init: 0.702 s → 0.033 s = 21.3×); exact coefficient match (`tests/test_local_heights.py`) |
| Deduplicate `CrossQC` and `DualT2QC` into `_BasePoleQC`, precompute disk valuations once per disk in `roots_of_series`, and replace `O()`/`Mod()` strings with `padic_zero`/`pari.Mod` | `src/cross_qc.py`, `src/bielliptic_qc.py` | `CrossQC (104, 23) e_plus × uv p = 11`: 2.551 s → 1.980 s (with fast `sigma_series`) → 1.622 s (1.57× total, exact match on `raw_roots`/`init_surv`/`final_surv`; `tests/test_cross_qc.py`) |
| Add `--processes` (`argparse`) to `e3_lvalues.py` and `pair_lvalues.py`; replace `time.sleep(2)` polling with `proc.wait(timeout=2)` | `src/e3_lvalues.py`, `src/pair_lvalues.py`, `src/generator_search.py` | Operational polish: scalable worker counts and immediate wake-up on fast `ratpoints` finishes |
| Pure-integer local square-class helpers (`_is_qv_square_int`, `_qv_class_int`) and `try_add_int` in `find_local_image_witnesses` | `src/descent_cert.py` | 2026-12-26: 110 calls across 11 `R-046` ratios: 2.041 s → 0.135 s (15.15×, exact match; `tests/test_opposite_edge_certificates.py`) |
| Delegate `ratio_descent.py` directly to `descent_cert.certify_isogeny_graph_2selmer` and shared helpers | `src/ratio_descent.py` | 2026-12-26: removes ~150 lines of duplicate code; `256:16383:16385`: 106.19 ms → 2.98 ms (35.6×); `128:4095:4097`: 65.87 ms → 2.14 ms (30.8×; all 11 verified) |
| Pure-integer `vq`/`is_sq` fast paths, hoisted `realised_reps` invariants, cached GP `subst` closure (no string parsing), and `--processes` | `src/covering_qc_localsets.py` | 2026-12-26: `enum(40, 1, 'X_muv')`: 3.526 s → 0.619 s (5.70×, byte-identical JSON on all 20 rows) |
| Stat-cache excluded fibers in `skip(job)` and preserve already-found `G1`/`G2` across `extra` effort iterations | `src/covering_qc_proved.py` | Removes `O(N²)` CSV re-reads in candidate batches and redundant `find_saturated_generator` calls |
| Even-poly Horner over Q_p in `_sigma_over_t` (using `G(-z) = G(z)`), fused `mul_nzv`/`shift_nzv` GP closures with `_vals` cached in `_SHIFT_MEMO`, and `O(1)` bit-length `vp(n, 2)` | `src/covering_qc_series.py`, `src/bseries.py`, `src/descent_cert.py` | 2026-12-26: `_sigma_over_t` 0.2881 s → 0.0483 s (5.96×); `cs.run_qc_proved(40, 1, 'X_muv', p=11)` 1.711 s → 1.101 s (1.55×, exact match on all 1,424 candidates) |
| Fused `compose_small` GP closure using `Polrev`/`Vecrev`, `type(...) is Fraction` guard in `BSeries.__init__`, precomputed `vlgs`/`needs` + early skip in `refine_for_k()`, cached `(need, lbok)` metadata in `_class_vals()`, `padic_zero` in `local_heights.py`, and `pari(num) / pari(den)` in `cross_qc.py` | `src/bseries.py`, `src/covering_qc_series.py`, `src/covering_qc_q2.py`, `src/local_heights.py`, `src/cross_qc.py` | 2026-12-26: eliminates 1,744 of 2,074 `BSeries.__mul__` calls (84.1%); `cs.run_qc_proved(40, 1, 'X_muv', p=11)` 1.101 s → 0.857 s cold / 0.873 s warm (1.28× vs Wave 4, 2.00× vs Wave 3, exact match on all 1,424 candidates) |
| Move `valuation` into GP closure in `covering_qc_localsets.lam_x()`, replace GP shift loops with C-level `Vecrev(subst(Polrev(g),'x,p^j*'x+a),N)`, integer deficit check in `BSeries._check_head()`, `e == 0` `tail_min` fast path in `strassmann_err`/`refine_for_k`, and remove `short_model` f-string | `src/covering_qc_localsets.py`, `src/bseries.py`, `src/covering_qc_series.py` | 2026-12-26: `enum(40, 1, 'X_muv')` 0.619 s → 0.401 s (1.54× vs Wave 3, 8.79× vs original, byte-identical JSON); `shift_nzv` 0.2093 s → 0.0725 s (2.89×); `cs.run_qc_proved(40, 1, 'X_muv', p=11)` 0.857 s → 0.770 s cold / 0.702 s warm (exact match on all 1,424 candidates) |
| Pure-integer precomputed `X1m_int`/`X2m_int` in `covering_qc_localsets.enum()`, integer cross-multiplied envelope checks (`_lt_frac_int`/`_le_frac_int`/`_env_lin_lt`/`_env_lin_le`) in `strassmann_err`/`refine_for_k`, and cached `_pari_c` in `bseries.shift()` for `zero_digits` | `src/covering_qc_localsets.py`, `src/covering_qc_series.py`, `src/bseries.py` | 2026-12-26: `enum(40, 1, 'X_muv')` 0.401 s → 0.279 s (1.44× vs Wave 6, 12.64× vs original, byte-identical JSON on all 20 rows); `cs.run_qc_proved(40, 1, 'X_muv', p=11)` 0.770 s → 0.750 s cold / 0.753 s warm (2.28× vs Wave 3, exact match on all 1,424 candidates) |
| `t²`-compressed even-series evaluation (`w = t²`, length `(N+1)//2`) in `_sigma_over_t()`, native PARI `t_SER` multiplication in `compose_small` GP closure, and integer-numerator set accumulation (`lcm_d`) in `covering_qc_localsets.enum()` | `src/covering_qc_series.py`, `src/bseries.py`, `src/covering_qc_localsets.py` | 2026-12-26: `_sigma_over_t` 0.2732 s → 0.1406 s (1.94×, `eq = True`); `compose_small` 0.5061 s → 0.3603 s (1.40× vs `Polrev`); `enum(40, 1, 'X_muv')` 0.279 s → 0.245 s (14.39× vs original, byte-identical JSON); `cs.run_qc_proved(40, 1, 'X_muv', p=11)` 0.750 s → 0.657 s cold / 0.663 s warm (2.60× vs Wave 3, exact match on all 1,424 candidates) |

On (113, 58) the proved counts cost about 10 times the old approximate root finder; on the residue
disks the remaining time is in proving the root classes (`verify_roots`) and k mod p² (`refine_for_k`).

## Tried, not adopted

| Change | Result |
| --- | --- |
| a_p program (`src/lcert/apgen.c`): Legendre symbol by the binary Jacobi algorithm instead of a power | 6.1 s → 6.2 s (window at 10⁸), 10.1 s → 9.6 s (at 2·10⁹): no clear gain |
| apgen with profile-guided optimisation (`-fprofile-use`) | slower: 7.9 s and 11.0 s on the same windows |
| 3-torsion information in apgen (smalljac's trick) | estimated about 900 field multiplications per prime to test, about 550 saved on average: a net loss here |
| q = 2 class search: one GP call per class instead of one per coefficient | 217 s → 213 s on (128, 27) X_pm; the time is in PARI's substitutions, not in Python. Kept (same output, fewer calls) |
| gp2c (GP compiled to C; Ubuntu package, PARI 2.15.4) | pure integer GP loops about 2 times faster, a p-adic series product about 15% faster; links only against PARI 2.15, not the 2.19.1 inside cypari2, so usable for stand-alone GP scripts only |
| PARI threads (`parapply`, `parfor`; our PARI has `nbthreads` = 2) | not useful on 2 cores already busy with the census; worth trying on a larger machine |

## External tools compared

| Tool | Licence | Result |
| --- | --- | --- |
| smalljac (from the psage repository) | GPL-2.0-or-later | a_p identical to apgen; 9.4 s against apgen's 9.3 s (window at 10⁸), 5.8 s against 10.0 s (at 2·10⁹). First its ideas were ported instead (Kedlaya–Sutherland); remeasured on 2026-12-24 the gap was still 2–3× above 10⁹, so it is now used for those chunks (Adopted, above) |
| Sagebrush `sagebrush-ap` 0.10.10 | MIT OR Apache-2.0 | slower than smalljac by its own benchmarks (1.23× at 10⁷, 1.6× at 10⁸); used as an independent check instead (below) |
| FLINT, python-flint | LGPL-2.1+, MIT | not needed so far |

## Independent check of the census a_p

`src/ap_crosscheck.py` compares apgen's a_p with Sagebrush's (written separately) and, for the first
300 primes of each window, with PARI's `ellap`. On 20 random census curves (seed 20261223) and the
windows starting at 10⁶, 10⁸ and 2·10⁹: 491,920 a_p checked against Sagebrush and 18,000 against
PARI, with no disagreement (42 s).
