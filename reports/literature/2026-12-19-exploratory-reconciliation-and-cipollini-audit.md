---
kind: external-audit
title: Exploratory 28-cycle reconciliation and Cipollini 968-fiber package audit
date: 2026-12-19
baseline_commit: 4f31b26
agents:
  - Google Antigravity (Gemini Neon High, audit and independent replay)
  - ChatGPT (OpenAI, GPT-6.2, off-repository exploratory cycles audited)
status: COMPUTATIONAL
ledger_ids:
  - R-002
  - R-003
  - R-004
  - R-005
  - R-007
  - R-009
  - R-012
  - R-013
  - R-015
  - R-017
search_log_updated: true
third_party_license_check: unlicensed-cite-only-no-import
---

# Exploratory 28-cycle reconciliation and Cipollini 968-fiber package audit

Date: 2026-12-19.  
Repository baseline audited against: `AtmanInfinity/PerfectCuboid` commit `4f31b26` (`main`; superseding the stale commit `2102b8f` used when the off-repository archive was assembled).  
Produced by: Google Antigravity (Gemini Neon High), auditing off-repository exploratory work originally produced by ChatGPT (OpenAI, GPT-6.2) together with the public computational supplement of Cipollini (`mrricky22/968-fibers`, commit `f476f5c2073371117711917644cd913d926d8de7`) `[cipollinipkg2026]` and Peschmann's fiber list (`renpe/euler-brick-obstructions`, commit `358593717e23`) `[renpe2026]`.  
Every citation key refers to [`references.bib`](references.bib); the accompanying search and verification pass is logged in [`search-log.md`](search-log.md).

## Plain-language summary

This report audits and reconciles two off-repository materials against the current state of this repository (`4f31b26`, where 2,414 of 2,542 fibers in `101 <= m <= 150` are settled and 128 remain open):

1. **Twenty-eight off-repository exploratory cycles** produced by ChatGPT (OpenAI, GPT-6.2) against an older snapshot (`2102b8f`), together with a cross-disciplinary literature scan. **No new complete-fiber exclusion, theorem, or ledger result was established in those 28 cycles.** Their local numbering (`1`–`28`) is a separate off-repository namespace and must not be confused with or overwrite `reports/cycles/cycle-01.md` through `cycle-11.md`.
2. **Cipollini's 968-fiber computational archive** (`968_fiber_package.zip`) accompanying `[cipollini2026]`, downloaded directly from GitHub (`mrricky22/968-fibers`, commit `f476f5c2073371117711917644cd913d926d8de7`) `[cipollinipkg2026]`, checksum-verified byte-for-byte against the handoff manifest, unpacked in isolated scratch, and audited across all 16 method folders.

No code or data from either archive is imported into this repository. In particular, `mrricky22/968-fibers` declares **no open-source license** (default all-rights-reserved copyright applies), so its files may not be vendored or redistributed here. Only independent mathematical verification, exact reconciliation, and applicability analysis to our current 128 open fibers are recorded.

**Status tags:** `COMPUTATIONAL` (independent checksum, script reproduction, PARI 2.19.1 `[pari2191]`, and `src/lcert/` replays performed in this audit); `PROVED-PREPRINT` (external claims of `[peschmann2026b]` and `[cipollini2026]` where Magma 2.29-10 or SageMath 10.9 replay was unavailable in this environment). **No ledger entry is added or modified.**

---

## 1. Archive integrity and provenance verification

All files in the uploaded handoff archive (`PerfectCuboid-01-research-and-handoff.zip`) and the directly retrieved public external archive were verified in isolated scratch without modifying the repository working tree:

- **External package byte-identity closed:** `968_fiber_package.zip` downloaded directly from `https://raw.githubusercontent.com/mrricky22/968-fibers/f476f5c2073371117711917644cd913d926d8de7/968_fiber_package.zip` has exact size `90,276,716` bytes and SHA-256 `f96d1b9aa9941440e3f6d002da2a6cd0fedaeb5693a96f5a1bcf9d9d8e3dc95f`, matching the handoff manifest (`UPLOAD_MANIFEST.json`) and closing the handoff's open byte-identity gap.
- **Full handoff checksum sweep:** All 221 entries in `SHA256SUMS.txt` matched with 0 mismatches; `zipfile.testzip()` passed on `968_fiber_package.zip`.
- **All 28 local report fingerprints:** Every SHA-256 recorded in `cycle-reconciliation.csv` matched both the unpacked working-file report and its byte-preserved original `.zip` deliverable (`28/28` exact matches, 0 discrepancies).
- **Cipollini internal integrity verifier:** After inspecting `verify_package.py` and `replay.py` in full, running `python3 verify_package.py` in isolated scratch passed all structural checks: 5,584 physical payloads, 1,073 logical aliases, 6,655 expanded manifest files, 6,598 replay-map paths, 6,577 artifact-map entries, 1,109 embedded atomic/joint provenance bindings, and exact `848 + 46 + 74 = 968` method-partition accounting. Structural integrity is not mathematical replay; mathematical replays are separated in Section 5.
- **Licensing check:** `gh api repos/mrricky22/968-fibers` returned `"license": null`, and a recursive scan of all 6,024 extracted entries in `968_fiber_package.zip` found zero license or copyright-grant files. Consequently, no third-party files or code from `[cipollinipkg2026]` may be copied into this repository.

---

## 2. Reconciliation of the 28 off-repository exploratory cycles

The 28 local cycles were executed offline by ChatGPT (OpenAI, GPT-6.2) against repository baseline `2102b8f` (prior to Cycles 9–11 and ledger record `R-017`). Every cycle yielded `0` new complete-fiber exclusions. The table below reconciles all 28 local cycles against the current repository (`4f31b26`) and verified literature.

| Local cycle | Topic | Overlap with repo (`4f31b26`) and literature | Disposition and independent audit note |
| --- | --- | --- | --- |
| 1 | Modular square closure | `R-002`–`R-005`; classical `[roberts2010]`, `[vanluijk2000]` | Classical reproduction. `square_closure.py` reproduced (`rc=0`, 27 prime powers up to 256). |
| 2 | Fourier contraction of square closure | `R-005`; equivalent encoding of Local Cycle 1 | Representation variant; no new obstruction. |
| 3 | Valuation patterns | `R-003`, `R-004`, Cycle 9 `src/local_obstructions.py` | Classical reproduction (81 zero-count rows across 193 valuation patterns). |
| 4 | Local valuation certificates | `R-002`–`R-005`, Lean `Div*.lean` | Explanatory rule summary; not Lean-checked. |
| 5 | Prime-power lifting | `R-005`, `[roberts2010]`, `[plick2017]` | Classical local lifting; no global obstruction (`[vanluijk2000]` gives local solubility for all `p`). |
| 6 | Rational orthogonal completion | Negative result; `docs/math/face-exclusion.md`, `[stolltesta2010]` | Confirmed negative methodological finding (`orthogonal_lift.py` reproduced, 12,097 completions). |
| 7 | Fixed-face divisor census (`scale=1`) | `R-007`, `[peschmann2026a]` | Bounded scale-1 reproduction (`fixed_face.py` reproduced, 18 Euler bricks on `m <= 150`, 0 perfect cuboids). |
| 8 | Polynomial square certificates | `R-005`, `[plick2017]`, `[quach2023]` | Classical mod-`p` square membership; no new fiber exclusion. |
| 9 | Matrix fingerprints (normalized chart) | Unrelated to `[arias2026]` (finite curvilinear schemes) | Pilot only; cuboid chart is not finite curvilinear; no obstruction. |
| 10 | Unrestricted-scale square-class cover | `[bremner1988]`, `[stoll2019]`, `[cipollini2026]`, `R-017` | Known covering-descent formulation; see exact twist correspondence in Section 4. |
| 11 | Coupled square-class local sieve | `R-017` (`src/covering_census.py`), `[cipollini2026]` | Local sieve on 47 faces (`2 <= m <= 15`); 10,272 -> 1,195 branches, 0 fibers excluded. |
| 12 | All-one branch lifting at powers of 2 | `R-004`, `[peschmann2026a]` | Elementary 2-adic analysis on 47 faces; 0 fibers excluded. |
| 13 | Projected Boolean branch certificates | `R-005`, Local Cycles 10–11 | Mod-16 Boolean refutation reduces 1,195 -> 576 branches; 0 fibers excluded. |
| 14 | Laurent fiber elimination | `[bremner1997]`, `docs/math/face-exclusion.md` | Known genus-5 geometry (`laurent_fiber.py` reproduced, rank-3 valuation matrix at infinity). |
| 15 | Higher-order jets (`F_p[e]/(e^3)`) | `[stolltesta2010]` | Finite-field tangent/jet count; no rational obstruction. |
| 16 | Label-prime quadratic character rule | Local Cycles 10–13, `[peschmann2026a]` | Elementary quadratic-character filter (576 -> 516 branches); 0 fibers excluded. |
| 17 | Ratio-cycle holonomy | `[macleod2013]`, `[plick2017]`, Cycle 11 (`N03`) | Confirmed equivalent to ordinary face compatibility (`arithmetic_holonomy.py` reproduced). |
| 18 | Pairwise vs triple constraint gluing | Local Cycle 16, `[abramsky2011]` | Local mod-`p` (`17 <= p <= 61`) sieve (516 -> 255 branches; 182 triple-only failures). |
| 19 | Independent reconstruction (`m <= 15`) | Internal check of Local Cycles 10–18 | Independently reproduced (`reconstruct.py`, `rc=0`, 47 faces, 255 survivors). |
| 20 | Boundary branch structure | `docs/math/face-exclusion.md`, `[stolltesta2010]` | Known boundary geometry; primes `67 <= p <= 127` reduce 255 -> 226 branches. |
| 21 (+comp.) | Finite prime-testing bound (`g = 17`) | `[poonen2017, Cor. 7.2.1]`, `[stoll2019]`, `R-017` | Independently audited (Section 3.1): `g = 17` and Hasse–Weil bound verified; sharpened cutoffs `p >= 1163` / `p >= 1279`; all 11 exclusions (`10 + 1`) independently confirmed; 215 branches remain, 0 fibers excluded. |
| 22 | Coupled Pell diagonal intersections | `R-007`, `[bremner1988]`, `[leech1981]` | Bounded search `H <= 1000` on 47 faces (`pell_intersections.py` reproduced, 0 solutions). |
| 23 | Prime-power local lifts (`q <= 169`) | `R-003`, `R-004`, Local Cycle 21 | Independently reproduced (`local_lifts.py` and `verify.py`, `rc=0`; 215 -> 210 branches, 5 excluded at `q = 25`, 0 fibers excluded). |
| 24 | Noncommutative quaternion rotation order | `[bremner1988]` | Confirmed negative algebraic identity (`rotation_order.py` reproduced); no obstruction. |
| 25 | Čech augmentation obstruction | Local Cycle 18, `[abramsky2012]` | Independently audited (Section 3.2): `cohomology.py` reproduced (`182` obstructed, `420` unobstructed); strictly equivalent to triple intersection, zero extra strength. |
| 26 | Uniform rank-zero torsion gate | `R-009`, `R-012`, `R-013`, `R-015`, `[peschmann2026b]` | Independently audited (Section 3.3): exact degree-2 isogeny to `src/fiber_curves.py` pair curves (`0` mismatches); conditional on unproved rank zero. |
| 27 | Exhaustive torsion verification & CRC | Internal check of Local Cycle 26 | Independently reproduced (`audit.py`, `rc=0`: 13,623 verified, 123 omitted, 4,582 faces). |
| 28 | Rank-gate overlap review | `R-009`, `R-015`, `[peschmann2026b, Thm 1.3]` | Confirmed exact 2-isogeny overlap and direct prior art in Peschmann `[peschmann2026b, Secs. 1.3-1.4, Thm 1.3]`. |

**Cross-disciplinary literature review (`cuboid-literature`, topics `N27`–`N38`):** Evaluated ten external sources at abstract/summary level and recorded zero new cuboid exclusions or theorems. Topic `N32` (`arXiv:2612.06579`), marked unrecovered in `cuboid-literature`, was recovered and verified in this audit as Arias, Quintero Vélez, and Vélez `[arias2026]` (finite curvilinear schemes; does not apply to the cuboid variety).

---

## 3. Independent mathematical and computational audits of key cycles

### 3.1 Local Cycle 21 (`prime-testing-bound` and completion)

- **Cover geometry and genus (`g = 17`):** For fixed primitive face lengths `(A, B, D)` and squarefree `d_t | 2t`, eliminating `k, c` from `d_t r_t s_t = k t` and `d_t (r_t^2 - s_t^2) = 2c` over an algebraic closure of odd characteristic `p` not dividing `Delta = 2 A B D (A^2 - B^2)(A^2 - D^2)(B^2 - D^2)` yields `d_t u_t^2 = 2(c + i k t)` and `d_t v_t^2 = 2(c - i k t)` with `u_t = r_t + i s_t`, `v_t = r_t - i s_t`. Projectively in `P^5` (identifying `(u, v) ~ (-u, -v)`), the cover of `P^1_{[k:c]}` has degree `2^6 / 2 = 32` (five independent square classes in the function field, verified by the rank-5 valuation matrix at the six distinct branch points `c/k = +- i t`), unramified at `k = 0`, and inertia index `e = 2` at each of the 6 branch values (16 points above each). Riemann–Hurwitz gives `2g - 2 = 32(-2) + 6 * 16 * 1 = 32`, hence `g = 17` (consistent with an étale degree-4 cover of the genus-5 base curve `C_5`: `2g - 2 = 4(2*5 - 2) = 32`).
- **Hasse–Weil cutoff verification:** By `[poonen2017, Cor. 7.2.1]`, `#X(F_p) >= p + 1 - 34 sqrt(p)`. Independent arithmetic confirms:
  - `#X(F_p) > 0` for every good odd prime `p >= 1163` (giving `4.51 > 0`, guaranteeing a nonzero primitive `(k, c) mod p` because `c = k = 0` forces all six homogeneous coordinates to vanish);
  - `#X(F_p) > 64` (strictly exceeding the at most `32 + 32 = 64` points on the boundary fibers `k = 0` and `c = 0`) for every good odd prime `p >= 1279` (giving `64.05 > 64`), tightening the handoff's unoptimized cutoff `p > 1369`.
- **Independent exclusion check:** All 10 exclusions in `cycle21/data/exclusions.csv` (`127 < p <= 200`) and the sole exclusion in `cycle21-completion` (`(15, 8, 161, 2, 1)` at `p = 401`) were independently re-verified by brute-force `(r, s)` enumeration (`11/11` confirmed empty). Note that `cycle20/src/classify.py` exceeded a 30 s timeout under unoptimized Python re-execution, whereas the downstream Cycle 21 exclusions and Cycle 23 prime-power lifts were verified directly.
- **Limitation:** Even after completing all primes up to the Hasse–Weil bound and prime powers up to 169, 210 branches survive across all 47 faces (`2 <= m <= 15`) with zero complete fibers excluded, because purely local congruence checks cannot capture global elliptic-curve obstructions.

### 3.2 Local Cycle 25 (`cech-obstructions`)

- **Reproducibility:** Running `cycle25/src/cohomology.py` in isolated scratch exited cleanly (`rc=0`) and matched `cohomology.csv` across all 602 rows (`182` triple-only failures from Cycle 18 gave `augmentation_obstruction = 1`; all `420` tests of Cycle 23 survivors at `q = 17, 25` gave `augmentation_obstruction = 0`).
- **Exact equivalence:** Because restriction maps are coordinate inclusions `F_2[S_i] -> F_2[U]`, `H^0(F) = F_2[S_A cap S_B cap S_D]`, so an augmented global section exists if and only if the triple intersection is nonempty. The Čech connecting class in `H^1(K)` has strictly identical decision power to direct triple intersection (Local Cycle 18) and provides no new arithmetic obstruction.

### 3.3 Local Cycles 26–28 (`uniform-rank-gate`, verification, and overlap)

- **Exhaustive torsion-gate verification:** Running `cycle27/src/audit.py` in isolated scratch passed completely (`verified 13623, missing 123, faces 4582`).
- **Exact 2-isogeny equivalence verified in PARI 2.19.1:** For all 37 primitive fibers with `2 <= m <= 13`, comparing Frobenius traces `a_p` (`p in {7, 11, 13, 17, 19, 23, 29, 31}`) of Cycle 26's curves `E_{a,b}: y^2 = x(x + a^2)(x + b^2)` against this repository's `src/fiber_curves.py` pair curves gave an exact bijection with **0 mismatches**: `AB <-> uv`, `AD <-> uw`, `BD <-> vw`. Thus Cycle 26 introduces no new elliptic-curve family beyond `R-009`, `R-012`, `R-013`, and `R-015`.
- **Conditional nature and current 128-fiber check:** Although all 128 currently open fibers in `101 <= m <= 150` pass Cycle 26's torsion gate on at least one pair curve, the gate is strictly conditional on proving rank zero; all pair curves whose rank zero was accessible to 2-descent or isogeny-class 2-descent were already settled in `R-012`, `R-013`, and `R-015`.

### 3.4 Bibliography discrepancies preserved from the off-repository archive

Auditing all `.bib` additions and inline citations across Local Cycles 1–28 and `cuboid-literature` identified the following concrete citation issues (preserved here rather than silently altered):

1. `cycle26` cited `[peschmann2026a]` from abstract only; `cycle28` correctly verified Peschmann's 1,072-fiber theorem `[peschmann2026b, Secs. 1.3-1.4, Thm 1.3]` (confirmed in this audit: Theorem 1.3 / Theorem 4.5 establishes rank-zero quotient + 8-point torsion-lift exclusion).
2. `cycle17/references-addition.bib` gave an incorrect URL (`https://hrcak.srce.hr/en/file/221046`) and omitted volume/pages for `[macleod2013]` (verified record: *Glasnik Matematički* 48(1), 2013, pp. 23–29, `https://hrcak.srce.hr/file/151844`).
3. `cycle22/references-addition.bib` listed pages `105--121` for `[bremner1988]` (verified publisher record: `105--122`) and omitted issue/pages for `[leech1981]` (verified: vol. 24, no. 3, pp. 377–378).
4. `cycle25/references-addition.bib` listed year `2011` for EPTCS vol. 95 of `[abramsky2012]` (the arXiv preprint `1111.3620` is 2011; EPTCS vol. 95, DOI `10.4204/EPTCS.95.1`, was published in 2012).
5. `cycle14/references-addition.bib` cited an unverified, authorless Hexagon AI preprint (`decidability2026`, `hexagon:2612.00860v1`) unrelated to perfect cuboids; `cycle7` cited `matson2015` from abstract only with unverified year (`unsolvedproblems.org/S58.pdf`). Neither unverified entry is promoted to `references.bib`.
6. `cuboid-literature` marked `arXiv:2612.06579` (`N32`) unrecovered; it was recovered in this audit as `[arias2026]` (matching `cycle9`).

---

## 4. Cohort reconciliation and exact twist-label correspondence

### 4.1 Complete reconciliation of the 47-face cohort (`2 <= m <= 15`)

Fetching Peschmann's `paper3/data/proven_fibers.csv` from `renpe/euler-brick-obstructions` at commit `358593717e23` `[renpe2026]` (1,072 rows) and comparing against Cipollini's `FIBER_METHOD_INDEX.json` `[cipollinipkg2026]` (968 rows) confirms:

- Peschmann (1,072) and Cipollini (968) have **0 overlap** and union **2,040** (all admissible primitive fibers `m <= 100`).
- Every one of the **47 cohort faces** (`2 <= m <= 15`) in `working-files/external-audit/cohort.csv` is accounted for with **0 missing**:
  - **33 fibers** appear verbatim in Peschmann's 1,072-fiber exclusion table `[renpe2026]`.
  - **14 fibers** appear in Cipollini's 968-fiber index `[cipollinipkg2026]`: 12 in Method 01 (`01_CORE_585_CONCORDANT_CPM`), 1 in Method 02 (`(8, 5)`), and 1 in Method 03 (`(14, 1)`).
  - **Independent replay of all 14 Cipollini cohort fibers (`COMPUTATIONAL`):** Running our own Cycle 10 `src/covering_census.py` (`evaluate_fiber`) and `isogeny_class_bounds` with PARI 2.19.1 `[pari2191]` independently certified all **14/14** unconditionally: 11 via `e_plus`, `e_minus`, or `e_tr` rank zero, and the remaining 3 via pair-curve isogeny rank zero (`(8, 7)` on `E_uv`, `(10, 1)` on `E_uw`, `(11, 4)` on `E_uv`).

### 4.2 Exact twist-label correspondence

Inspecting `00_COMMON/artifacts/baseline_842/890/selmer_full2.py`, `full5_exact.py`, and Method 08's `gaussian_filtered_p_*.py` establishes the exact mathematical relationship among the three covering formulations:

1. **Cipollini's `full5_exact.py` (`00_COMMON`) and this repository's Cycle 10 (`src/covering_census.py`, `R-017`):** Exact match of the 5-curve 2-Selmer quotient map `C_{U,V,W} -> E_A x E_B x E_P x E_Q x E_Z` with split roots `(0, -U^2, -V^2)`, `(0, V^2, U^2)`, `(0, W^2, U^2)`, `(0, W^2, V^2)`, and `(0, -V^4, -U^4)`, followed by good-prime image sieving that collapses the Selmer survivors to the rank-3 degenerate subgroup (8 elements, reducing modulo sign automorphisms to `{id, inf}`).
2. **ChatGPT's Local Cycles 10–23 `(d_A, d_B, d_D)` vs `Q(i)` norm-square twists:** Over `Q(i)`, the local-cycle equations `d_t r_t s_t = k t`, `d_t(r_t^2 - s_t^2) = 2c` rewrite as `2(c + i k t) = d_t(r_t + i s_t)^2`, so `c + i k t = 2 d_t mod (Q(i)^x)^2`. Because `-1 = i^2` and `2 = i(1 - i)^2` in `Q(i)`, the natural map from positive rational square classes `Q_{>0}^x / (Q_{>0}^x)^2` into `ker(N : Q(i)^x / (Q(i)^x)^2 -> Q^x / (Q^x)^2)` is an **exact group isomorphism**: any positive squarefree rational integer is a square in `Q(i)` only if it equals `1`, and every norm-square Gaussian class is represented by a positive rational squarefree integer (via `2(a + bi) = d(r + is)^2` whenever `a^2 + b^2 = w^2`).
3. **Why ChatGPT's local sieve is strictly weaker than Cipollini's Methods 01 and 08:** Although ChatGPT's triples `(d_A, d_B, d_D)` with `d_t | 2t` are in bijection with norm-square `Q(i)` covering twist triples supported on `2 A B D`, ChatGPT's scripts only intersect **local** `(k, c) mod q` residue sets without enforcing global 2-Selmer constraints on the five elliptic quotients (Cipollini Method 01 / our Cycle 10) or global Mordell–Weil generator / Kummer-image CRT constraints (Cipollini Method 08). Hence the frameworks are mathematically related via `ker(N)`, **not** algorithmically equivalent.

---

## 5. Audit of Cipollini's 16 methods and independent replays

All 16 method folders, `METHOD.json` files, `PROOF.txt` notes, `proofs/PROOF_UNIFORM_HEIGHT_UPGRADES.md`, and representative producer/verifier scripts in `[cipollinipkg2026]` were inspected. **Environment disclosure:** This VM provides Python 3.13, PARI/GP 2.19.1 `[pari2191]`, `cypari2` 2.2.9 `[cypari2]`, SymPy 1.14.0, and this repository's C-certified `src/lcert/`. **SageMath 10.9, Magma 2.29-10, and Lean 4 are not installed in this environment**; no Sage or Magma replay is claimed where those tools were absent.

| Method folder | Fibers | Core mathematical mechanism | Software recorded by author | Independent check performed in this audit |
| --- | ---: | --- | --- | --- |
| `01_CORE_585_CONCORDANT_CPM` | 585 | Full-5 2-Selmer + concordant forms + `C_+-` identity rank 0 + `E_0(Q(i))` | Sage, PARI, Magma | **Spot-replayed (12/12 cohort fibers)** via our `covering_census.py` + `isogeny_class_bounds` (PARI 2.19.1). |
| `02_QI_TRACE_RANK_ZERO` | 96 | `Q(i)`-trace elliptic rank-zero obstruction (`E_tr`) | Sage, PARI, Magma | **Replayed `(52, 51)`** via `gp` 2.19.1 (`ellrank=[0,0,2,[]]`, `factor_proven=1`), **SymPy trace theorem** (`ALL CHECKS PASSED`), and cohort `(8, 5)` via `covering_census.py`. |
| `03_CONCORDANT_ONO_RANK_ZERO` | 93 | Exact concordant / Ono-type `[ono1996]` rank-zero certificates | Sage, PARI, Magma | **Spot-replayed cohort `(14, 1)`** via `covering_census.py` (PARI 2.19.1). Full 93-fiber Sage script not run (Sage absent). |
| `04_CPM_EXACT_RANK_ZERO` | 34 | `C_+-` exact rank-zero + uniform `E_0(Q(i))` infinity obstruction | PARI, Magma | Mechanism matches our `R-017` `e_plus`/`e_minus` + `E_0(Q(i))`; full 34-fiber replay not run. |
| `05_NEGATIVE_BRANCH_GENUS2` | 12 | Negative-branch genus-2 companion `E_{2b}` rank 0 + 16-torsion pullback | Sage, PARI, Magma | **Full 12/12 independent replay** in PARI 2.19.1 (`rank_ub = 0`, `tors = 16`, `hits = 0`); verified isogeny identity `E_comp == e2_curve('e2b')`. |
| `06_BIELLIPTIC_QUADRATIC_CHABAUTY` | 15 | Bielliptic QC `[bianchi2020]`, `[bianchipadurariu2022]` + MW sieve | Sage, PARI, Magma | Code and 1,109 embedded atomic/joint bindings audited; **not mathematically replayed** (SageMath 10.9 absent). |
| `07_EUV_EXACT_RANK_ZERO` | 1 | `E_UV` exact PARI/Cassels rank zero on `(81, 28)` | Sage, PARI, Magma | **Full 1/1 independent replay** in PARI/GP 2.19.1 (`ellrank=[0,0,2,[]]`, `factor_proven=1`). |
| `08_GAUSSIAN_MORDELL_WEIL_CRT` | 12 | `Q(i)` 2-cover classes + MW generators + Kummer/CRT sieve | Sage, PARI, Magma | Implementation audited (`gaussian_filtered_p_*.py`); **not replayed** (Sage absent). |
| `09_CORRELATED_PADIC_HEIGHT_KUMMER_VARIANTS` | 44 | Correlated `p`-adic height / Kummer / Omega-tree variants `[bianchi2020]`, `[naskrecki2022]` | Sage, PARI, Magma | Proof notes & all-order tail bound audited; **not replayed** (Sage/Magma absent). |
| `10_POSITIVE_THREE_SQUARE_ALGEBRAIC` | 2 | Positive-three-square algebraic rank-0 target on `(80, 33)`, `(94, 93)` | Sage, PARI, Magma | **Pure-Python algebraic/torsion check passed** (`ADVERSARIAL_PURE_OK`, `tors = 16`, `candidate_t2` non-square); Magma higher-descent rank step **not replayed** (Magma absent). |
| `11_EUV_HIGHER_2_ISOGENY_DESCENT` | 35 | Magma higher 2-isogeny descent `[fisher2015]` on `E_UV` + torsion bound | Sage, PARI, Magma | `PROOF.txt` & dual-seed transcripts inspected; **not replayed** (Magma 2.29-10 absent). |
| `12_EUW_CENTRAL_LVALUE_RANK_ZERO` | 23 | Certified central `L(E_UW, 1) > 0` + `[bcdt2001]` + `[kolyvagin1988]` + explicit half-point | PARI, Magma (Arb via Sage) | **Full 23/23 independent replay** using this repository's C-certified `src/lcert/` + PARI 2.19.1 (`w = 1`, `tors = 8`, `certified = True` on all 23 fibers, conductors up to `7.25e11`). |
| `13_CPM_HIGHER_DESCENT_CM` | 6 | `C_+-` higher 2-isogeny descent `[fisher2015]` + `E_0(Q(i))` CM bridge | Sage, PARI, Magma | `PROOF.txt` inspected (6 fibers); **not replayed** (Sage/Magma absent). |
| `14_RANK_ONE_HEIGHT_KUMMER` | 8 | Uniform rank-one `p`-adic height / Kummer same-disk sieve (`PROOF_UNIFORM_HEIGHT_UPGRADES.md`) | PARI, Magma (Sage/Arb) | All-order tail bound (`v_p >= -4 - 2 floor(log_p(N+1))`, mod `p^20`) & division-polynomial Omega construction `[naskrecki2022]` audited; **not replayed** (Sage/Magma absent). |
| `15_TWO_PRIMARY_2ADIC_71_64` | 1 | Exact 2-primary component/Kummer projection at `q = 2` for `(71, 64)` | PARI, Magma (Sage) | `PROOF.txt` inspected (avoids 5-saturation on split `I_20`); **not replayed** (Sage/Magma absent). |
| `16_ALGEBRAIC_8_DESCENT_89_40` | 1 | Full algebraic 8-descent `[fisher2015]` on `E_UW` for `(89, 40)` + torsion bound | Sage, PARI, Magma | `PROOF.txt` inspected (`7757^2 < 60182241 < 7758^2`); **not replayed** (Magma 2.29-10 absent). |

**Independent replay tally:** **50 distinct fibers** in `[cipollinipkg2026]` (`23` full Method 12 + `12` full Method 05 + `1` full Method 07 + `1` Method 02 `(52, 51)` + `13` additional cohort fibers across Methods 01–03, plus pure-Python algebraic verification of Method 10) were independently verified unconditionally using PARI 2.19.1 `[pari2191]` and `src/lcert/` with **0 discrepancies**. The remaining fibers that rely on SageMath 10.9 or Magma 2.29-10 remain `PROVED-PREPRINT` as reported by `[cipollini2026]`.

---

## 6. Applicability to the 128 currently open fibers (`101 <= m <= 150`)

Using the repository's current data (`data/census/covering_m101_150.csv` at `4f31b26`, NOT the stale 423-fiber count from `2102b8f`), **2,414 of 2,542 fibers** are settled and **128 remain open**. On all 128 open fibers, `other_classes = 0`: the 5-curve 2-Selmer + good-prime sieve has already eliminated every covering class except `{id, inf}`, and `inf` is uniformly excluded by `E_0(Q(i))`.

Evaluating root numbers `w` and minimal conductors `N` in PARI 2.19.1 across the six primary elliptic quotients (`E_uv`, `E_uw`, `E_vw`, `e_plus`, `e_minus`, `e_tr`) plus `e2b` on all 128 open fibers gives an exact operational partition:

| Stratum of the 128 open fibers | Count | Share | Directly applicable Cipollini method class | Feasibility in this repo's CI toolchain (PARI 2.19.1 + `src/lcert/`) |
| --- | ---: | ---: | --- | --- |
| At least one of the 6 quotients has `w = +1` (even parity) | **116** | 90.6% | Methods 11, 12, 13, 16 (central `L`-values or higher 2-isogeny descent) | **High for small/medium `N`:** `46` have min `N <= 10^12` (smallest `5.08e9` on `(136, 135)`), `61` have `N <= 10^13`, and `78` have `N <= 10^14` — directly testable via `src/lcert/` (Method 12 extended to `E_uv`, `E_uw`, `E_vw`, `e_plus`, `e_minus`, `e_tr`!). Higher-`N` fibers need 4-descent / 8-descent `[fisher2015]`. |
| `e2b` (Method 05 companion) has `w = +1` | **44** | 34.4% | Method 05 + `lcert` / higher descent | `0/128` fall to direct PARI `ellrank(0)` (already exhausted by `R-013`), so `e2b` requires `lcert` or higher descent where `w = +1`. |
| All 6 primary quotients have `w = -1` (all-odd parity) | **12** | 9.4% | Methods 06, 08, 09, 14, 15 (bielliptic QC, Gaussian MW-CRT, rank-1 correlated `p`-adic height / Kummer sieve) | Requires rank-1 generators + local height target set `Omega` `[naskrecki2022]` + `p`-adic sigma/height expansions `[bianchi2020]` (clean-room implementation feasible in PARI/Python without Sage/Magma, noting PARI's model-dependence caveat documented in `docs/notes/software/`). |

Breakdown of `w = +1` counts across the six curves on the 128 open fibers: `e_plus`: 43, `E_uv`: 42, `e_minus`: 41, `e_tr`: 36, `E_vw`: 34, `E_uw`: 28 (and 127 of 128 have at least two odd-rank candidate curves).

**Takeaway for future cycles (preserving both project goals):**
- **Individual fiber exclusions (`101 <= m <= 150`):** Applying this repository's existing `src/lcert/` across all six `w = +1` quotients (`N <= 10^13`–`10^14`) is the highest-yield zero-dependency next step, immediately targeting up to 61–78 of the 128 open fibers without needing Sage or Magma, before tackling the 12 all-odd-rank fibers with clean-room rank-1 height/Kummer/QC methods.
- **Infinite families:** Neither the 28 off-repository exploratory cycles nor `[cipollini2026]` establish an unconditional infinite family of excluded fibers; Local Cycle 26's infinite congruence family `m = 2 + 154h, n = 1` satisfies only the torsion gate and remains conditional on unproved rank zero.

---

## Limits and non-claims

- This document is an audit and reconciliation report only; it adds **no** ledger result (`R-xxx`), **no** data file, **no** external code, and **no** governance change.
- SageMath 10.9, Magma 2.29-10, and Lean 4 were not available during this audit; external claims in `[cipollini2026]` relying on Sage or Magma were audited at the proof/code/binding level rather than re-executed, and remain `PROVED-PREPRINT`.
- All 28 off-repository local cycles (`1`–`28`) established `0` new complete-fiber exclusions; earlier chat transcripts not bundled in the handoff archive could not be inspected.

## AI use

ChatGPT (OpenAI, GPT-6.2) produced the 28 off-repository exploratory cycles, the cross-disciplinary literature scan, and the initial handoff package. Google Antigravity (Gemini Neon High) verified all archive checksums, downloaded and verified `[cipollinipkg2026]` byte-for-byte from GitHub, reconciled all 28 local cycles against commit `4f31b26`, audited bibliography metadata, matched all 47 cohort faces against `[renpe2026]` and `[cipollinipkg2026]`, proved the exact `ker(N)` twist-label correspondence, independently replayed 50 Cipollini fibers in PARI 2.19.1 and `src/lcert/`, classified all 128 currently open fibers, and wrote this report.
