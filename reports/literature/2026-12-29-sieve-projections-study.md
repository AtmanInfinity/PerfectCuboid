---
kind: literature-review
title: Five computational experiments on cuboid sieves as projections of higher-dimensional arithmetic structures
date: "2026-12-29"
baseline_commit: "946646e"
agents:
  - Google Antigravity, model Gemini (orchestrator); reproducible implementation in tools/sieve_projection_study.py
status: COMPUTATIONAL
ledger_ids: []
search_log_updated: true
third_party_license_check: not-applicable
---

# Cuboid sieves as projections ("shadows"): five experiments

- **Date:** 2026-12-29
- **Baseline commit:** `946646e` (`2–100: 2,040/2,040`, `101–200: 6,060/6,116`, `201–300: 9,909/10,125`)
- **Tool:** [`tools/sieve_projection_study.py`](../../tools/sieve_projection_study.py) (tests: [`tests/test_sieve_projection_study.py`](../../tests/test_sieve_projection_study.py))

## Summary of results

### Experiment 1 — Projection information loss (`E_uv ×_X E_uw` vs. genus-5 curve `C`)
- **Benchmark `(U, V, W) = (3, 4, 5)` mod `13`:** `indep_pairs = 16`, `common_lifts = 3`, **`retention_ratio = 0.1875` (`2.415 bits` lost)**.
- **Real open fibers (`12` fibers in `101–200`, `67` fiber×prime pairs across `p ∈ {13, 17, 19, 29, 31, 41, 43}`):**
  - Median retention ratio: **`0.1875`** (median **`2.415 bits` lost** per prime).
  - Range: **`0.0385`** (`96.2%` lost) to **`0.4333`**.
- **Interpretation:** Independent matched-`X` elliptic projections lose substantial joint curve information. Our existing Mordell–Weil sieve already enforces joint images from the fiber curve; the next research step is testing whether additional covering/descent compatibility constraints remain lost after that joint sieve.

### Experiment 2 — Lift-level survival funnel (`A → E`)
| Band | Total | After A (single-quotient 2-descent / isogeny) | After B (+ covering descent) | After C (+ L-values) | After D (+ proved QC heights) | Currently open (incl. H-QC & `Θ₄`) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `2–100` | 2,040 | 819 | 585 | 74 | 2 | **0** |
| `101–200` | 6,116 | 1,764 | 835 | 321 | 57 | **56** |
| `201–300` | 10,125 | 2,623 | 803 | 638 | 217 | **216** |

Every richer lift level eliminates a large fraction of the remaining pool, with proved QC heights (`D`) cutting `C` by `66–97%`.

### Experiment 3 — Cross-method obstruction overlap
| Method | Succeeded | Unique closures | Hit rate |
| --- | ---: | ---: | ---: |
| `covering_census` | 2,983 | 2,975 | 67.6% |
| `isogeny_rank` | 2,203 | 2,005 | 30.9% |
| `covering_qc` | 448 | 440 | **81.9%** |
| `t2_qc` | 303 | 284 | 30.2% |
| `cross_qc` | 30 | 25 | 27.3% |

Shared closures between pairs are very small (`covering_census ∩ t2_qc = 7`, `covering_qc ∩ t2_qc = 4`, `covering_qc ∩ cross_qc = 3`, `t2_qc ∩ cross_qc = 1`), indicating that these methods act as **complementary projections** rather than redundant checks.

### Experiment 4 — Empirical height and conductor terms (null separation)
- **`101–200` (closed vs. open medians):** `v2(2mn)` `3.0` vs `3.0`, `log10(m²+n²)` `4.505` vs `4.553`, `E_3` conductor digits `12` vs `12`, best pair conductor digits `12.0` vs `12.0`, `selmer_dim` `2` vs `2.0`.
- **`201–300` (closed vs. open medians):** `v2(2mn)` `2` vs `3.0`, `log10(m²+n²)` `4.919` vs `4.955`, `E_3` conductor digits `14` vs `14`, best pair conductor digits `14` vs `14`, `selmer_dim` `2` vs `2.0`.
- **Interpretation:** Naive conductor, height-proxy, or Selmer-dimension thresholds do not separate stubborn open fibers; any adelic height inequality must use finer arithmetic structure than these summary statistics.

### Experiment 5 — Congruence scan (`101–200` discovery → `201–300` held-out)
- Discovery baseline open rate (`101–200`): `0.92%`; held-out baseline (`201–300`): `2.13%`.
- Top `|z| ≥ 2.5` skews on `101–200` (**`0 / 3` replicated** on `201–300`):
  - `n ≡ 1 (mod 11)`: `disc_z = +3.35`, `held_z = -0.29` (did not replicate)
  - `m − n ≡ 4 (mod 19)`: `disc_z = +2.83`, `held_z = -0.45` (did not replicate)
  - `m ≡ 3 (mod 13)`: `disc_z = +2.69`, `held_z = +0.34` (did not replicate)
- **Interpretation:** No simple congruence `F(m, n) ≡ r (mod q)` for `q ≤ 19` predicts stubbornness out of sample.

## Caveat
These five experiments test concrete arithmetic hypotheses using this repository's finite-band data (`m ≤ 300`). They do not prove the unrestricted perfect-cuboid conjecture, nor do they rely on unverified external claims regarding absolute shtukas or tensor-geometry frameworks [openai2026bsd_weak].
