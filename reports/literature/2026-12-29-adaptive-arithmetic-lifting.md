---
kind: literature-review
title: Adaptive arithmetic lifting research cycle (H1–H5)
date: "2026-12-29"
baseline_commit: "64007a8"
agents:
  - Google Antigravity, model Gemini (orchestrator); exact SymPy/Python checks and tools/sieve_projection_study.py
status: COMPUTATIONAL
ledger_ids: []
search_log_updated: true
third_party_license_check: not-applicable
---

# Adaptive arithmetic lifting research cycle (`H1`–`H5`)

- **Date:** 2026-12-29
- **Baseline commit:** `64007a8` (`2–100: 2,040/2,040`, `101–200: 6,060/6,116`, `201–300: 9,909/10,125`; `origin/main` is `58ea256`, local commits unpushed)
- **Prior study built upon:** [`2026-12-29-sieve-projections-study.md`](2026-12-29-sieve-projections-study.md), [`2026-12-24-conditional-finiteness-and-atg.md`](2026-12-24-conditional-finiteness-and-atg.md), [`2026-12-27-euclidean-tensor-geometry.md`](2026-12-27-euclidean-tensor-geometry.md), [`2026-12-26-block-universe-and-lorentz-geometry.md`](2026-12-26-block-universe-and-lorentz-geometry.md)
- **Tools used:** [`tools/sieve_projection_study.py`](../../tools/sieve_projection_study.py), [`src/mw_sieve_fast.py`](../../src/mw_sieve_fast.py), SymPy 1.14.0, Python 3.12

## 1. Purpose and scope

This cycle tests whether the sieves used in `PerfectCuboid` are projections ("shadows") of a richer common arithmetic structure that can explain existing exclusions, produce stronger certified exclusions on open fibers, or yield uniform congruence exclusions for infinitely many fibers. Per repository rules, this report separates exact computational facts, proved algebraic identities, established literature, and unverified external claims (`openai2026atg`, `openai2026etg`, `openai2026bsd_weak`, `openai2026bsd_full`).

No commits, pushes, branches, issues, or external publications were created during this cycle.

## 2. Hypothesis verdicts (`H1`–`H5`)

| ID | Hypothesis | Verdict | Evidence |
| --- | --- | --- | --- |
| **H1** | Projection information loss (`E_uv ×_X E_uw` vs. genus-5 curve `C`) | **Proved (finite mod `p`) / computationally supported** | `(3, 4, 5)` mod `13` reproduces `16` independent matched-`X` pairs vs. `3` common affine lifts (`retention = 0.1875`, `2.415 bits` lost). Across `12` open `101–200` fibers (`67` fiber×prime pairs, `p ∈ {13..43}`), median retention is `0.1875` (range `0.0385`–`0.4333`). |
| **H2** | Shared obstruction identity across pair quotients | **Proved (algebraic identity)** | Verified symbolically in SymPy: `(Y_uv * Y_uw * Y_vw)^2 = X^3 * ((X + U^2)(X + V^2)(X + W^2))^2`. With `w = y_U y_V y_W` on the genus-2 quotient `H`, `Y_uv * Y_uw * Y_vw = T^3 * w^2`. |
| **H3** | Additional lifting constraints from matched-`X` products beyond existing joint sieve | **Redundant (for matched-`X` products); inconclusive (for higher descent/torsors)** | Adding the third pair curve (`E_uv ×_X E_uw ×_X E_vw`) still admits `11` affine triples vs. `3` common lifts on `(3, 4, 5)` mod `13` and `11` vs. `3` on `(101, 42)` mod `17`. Crucially, [`src/mw_sieve_fast.py`](../../src/mw_sieve_fast.py) already maps each point of the covering curve *simultaneously* to `(Q₁, Q₂)` on `E₁ × E₂`; matched-`X` elliptic fiber products are strictly weaker than what is already implemented. |
| **H4** | Uniform congruence exclusion `F(m, n) ≡ r (mod q)` | **Refuted (for simple congruences `q ≤ 19`)** | `0 / 3` top `|z| ≥ 2.5` skews discovered on `101–200` replicated on held-out `201–300` (`n ≡ 1 mod 11`: `+3.35 → -0.29`; `m − n ≡ 4 mod 19`: `+2.83 → -0.45`; `m ≡ 3 mod 13`: `+2.69 → +0.34`). |
| **H5** | Effective adelic height inequality replacing rank-based methods | **Blocked / inconclusive** | Naive height proxies, conductors, and Selmer dimensions show null separation between closed and open medians in `101–200` and `201–300`. Existing review of ATG (`2026-12-24-conditional-finiteness-and-atg.md`) notes effective Mordell bounds of `log10 ~ 7.8170e16` on `(101, 42)`, which are not effective for sieving. |

## 3. Exact reproduction of `(3, 4, 5)` mod `13` and comparison fibers

### Fiber and quotient conventions
On the genus-5 fiber curve `C`:
- `y_U^2 = T^2 + U^2`, `y_V^2 = T^2 + V^2`, `y_W^2 = T^2 + W^2`
- Elliptic quotients: `P_UV = (T^2, T y_U y_V)`, `P_UW = (T^2, T y_U y_W)`, `P_VW = (T^2, T y_V y_W)`.
- **Points at infinity:** `C` has `8` unramified points at infinity (`y_U/T = ±1`, `y_V/T = ±1`, `y_W/T = ±1`), all mapping to `(O, O, O)`.

### Exact affine counts

| Fiber `(U, V, W)` | Prime `p` | `|E_uv|` | `|E_uw|` | `|E_vw|` | Matched-`X` pairs | Matched-`X` triples | Common `C` pairs | Common `C` triples | `ret_2` | `ret_3` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `(3, 4, 5)` | 13 | 15 | 15 | 15 | 16 | 11 | 3 | 3 | 0.1875 | 0.2727 |
| `(101, 42) → (8437, 8484, 11965)` | 13 | 12 | 12 | 12 | 22 | 18 | 10 | 18 | 0.4545 | 1.0000 |
| `(101, 42) → (8437, 8484, 11965)` | 17 | 23 | 15 | 15 | 20 | 11 | 3 | 3 | 0.1500 | 0.2727 |
| `(105, 8) → (10961, 1680, 11089)` | 13 | 7 | 12 | 12 | 6 | 1 | 1 | 1 | 0.1667 | 1.0000 |
| `(105, 8) → (10961, 1680, 11089)` | 17 | 23 | 15 | 15 | 20 | 11 | 3 | 3 | 0.1500 | 0.2727 |

- **Failure to lift at `(X, Y) = (4, 0)` on `(3, 4, 5)` mod `13`:** Both `E_uv` and `E_uw` contain `(4, 0)` because `X + U^2 = 4 + 9 ≡ 0 (mod 13)`. However, `X + V^2 = 4 + 16 ≡ 7 (mod 13)` is a **quadratic non-residue** mod `13` (`(7/13) = -1`), while `X + W^2 = 4 + 25 ≡ 3 (mod 13)` is a residue (`(3/13) = +1`). Thus no affine point on `C` lifts `(4, 0)`.
- **Affine `T` values lifting to `C` on `(3, 4, 5)` mod `13`:** `T = 0` (`X = 0`, 8 sign lifts), `T = 1` (`X = 1`, 4 sign lifts), `T = 12` (`X = 1`, 4 sign lifts) → `3` distinct common affine triples `{(0, 0, 0), (1, 1, 0), (1, 12, 0)}`.
- **Why `ret_3 = 1.0000` on `(101, 42)` and `(105, 8)` mod `13`:** Both fibers have bad reduction at `p = 13`: for `(101, 42)`, `(U^2, V^2, W^2) ≡ (0, 12, 12) (mod 13)`, so `V^2 ≡ W^2`; for `(105, 8)`, `(U^2, V^2, W^2) ≡ (4, 9, 0) (mod 13)`, leaving only `T = 0` (`X = 0`) lifting to `C`. At the good prime `p = 17`, `ret_3` drops back to `0.2727` for both fibers.

## 4. Relation to existing literature and repository methods

- **Cross-method orthogonality:** From Experiment 3 of [`2026-12-29-sieve-projections-study.md`](2026-12-29-sieve-projections-study.md), pairwise shared closures are tiny (`covering_census ∩ t2_qc = 7`, `covering_qc ∩ t2_qc = 4`, `covering_qc ∩ cross_qc = 3`, `t2_qc ∩ cross_qc = 1`), with `covering_qc` achieving an `81.9%` hit rate.
- **External frameworks (context only, not dependencies):**
  - OpenAI ETG (`openai2026etg`) is a field-independent tensor-rank theory with no Diophantine/adelic content (`2026-12-27-euclidean-tensor-geometry.md`).
  - OpenAI ATG (`openai2026atg`) is unrefereed AI-generated work with no effective algorithm for a given curve (`2026-12-24-conditional-finiteness-and-atg.md`).
  - Block-universe / Lorentz symmetries (`2026-12-26-block-universe-and-lorentz-geometry.md`) yield no new obstruction; `Br_1(S)/Br(Q) = 0`.
  - No Lean formalization or new theorem is claimed from this cycle.

## 5. What changed the research direction

1. **Matched-`X` elliptic projections (`H3`) are ruled out as an upgrade to `mw_sieve_fast.py`**, because our existing Mordell–Weil sieve already enforces simultaneous curve images on the covering curve `X_δ`.
2. **Simple congruences (`H4`) and naive conductor/height thresholds (`H5`) show no signal** separating closed and open fibers across `101–200` and `201–300`.
3. **Practical bottleneck on the `56` open `101–200` fibers is missing rank-1 generators**, not loose sieve matching: Wave 2 (`covering_qc` at `p = 19, 31` and short `120s` `--no-magma` `gen_search`) closed `0` of `56` fibers across `391` jobs.

## 6. Summary of deliverables and outcomes

- **Established:** Exact verification of `(3, 4, 5)` mod `13` (`16 → 3`, `ret_2 = 0.1875`, `ret_3 = 0.2727`), explicit `(4, 0)` lift failure, exact SymPy proof of the `H2` product identity, and direct audit confirming `src/mw_sieve_fast.py` already enforces joint curve images.
- **Refuted or redundant:** Simple congruence exclusions `q ≤ 19` (`H4`), matched-`X` elliptic fiber products vs. existing joint sieve (`H3`), and naive conductor/height separation (`H5`).
- **Uncertain / open:** Whether genuinely higher coverings (beyond the bielliptic genus-2 covers `X_δ`) or a derived adelic height inequality from future work yield exclusions when `rank_upper >= 2` on all three pair curves.
- **New certified exclusions from this study:** `0` (this is a structural/diagnostic research cycle).
- **Uniform theorem established:** None.
- **Next highest-value investigation:** Deeper generator search on the `56` open `101–200` fibers (higher budget `generator_search.py` and/or Magma 4-descent calculator queue via `src/magma_descent.py` with unconditional PARI verification & saturation), while Wave 3 (`201–300`, `648` `covering_qc p = 11` jobs) finishes on all 4 cores.

## 7. Copyable handoff prompt for the next agent / reviewer

```text
Read AGENTS.md first and follow its links to README.md, docs/conventions/README.md, results/ledger.json, reports/literature/search-log.md, and reports/literature/references.bib. Do not duplicate or override repository governance.

Baseline:
- Local main HEAD: 64007a8 (origin/main: 58ea256; local commits are unpushed — do NOT commit, push, create branches, or publish without explicit owner authorization).
- Census on 64007a8: 2–100: 2,040/2,040; 101–200: 6,060/6,116 (56 open); 201–300: 9,909/10,125 (216 open).
- Prior findings: reports/literature/2026-12-29-adaptive-arithmetic-lifting.md and reports/literature/2026-12-29-sieve-projections-study.md.

Unresolved questions and next experiments:
1. Check Wave 3 status (tools/shared_queue.py status --state-dir /tmp/pc_shared_queue_w3) and independently re-verify any closures in closures_covering_qc.csv before requesting owner authorization to fold/commit.
2. Prioritize deeper generator search (higher-budget PARI / 4-descent via src/magma_descent.py, verifying and saturating all candidate points unconditionally in PARI) on the 56 open 101–200 fibers.
3. For independent review of H1–H5: re-run tools/sieve_projection_study.py and verify the H2 identity (Y_uv * Y_uw * Y_vw)^2 = X^3 * ((X+U^2)(X+V^2)(X+W^2))^2 and the joint-image loop in src/mw_sieve_fast.py (lines 46–64).
4. Change direction if a generator search yields points on the 10 all-rank-2+ fibers or if a genuinely new higher-covering obstruction is derived that beats src/mw_sieve_fast.py on at least one open fiber.
```
