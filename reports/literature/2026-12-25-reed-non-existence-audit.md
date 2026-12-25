---
kind: external-audit
title: Independent mathematical, Lean 4, and Zenodo audit of Reed (2026)
date: 2026-12-25
baseline_commit: "1e0cfc1"
agents:
  - Google Antigravity, model Orchestrator Gemini Neon, reasoning High (primary audit, Lean 4.37.0 axiom checks, SymPy/Decimal verification, Zenodo version check)
status: CLAIMED-DISPUTED
ledger_ids: []
search_log_updated: true
third_party_license_check: open-license-verified
---

# Audit of `AEjonanonymous/Non-existence-of-Perfect-Cuboids` (`3ef0e4ba0b1e`) and Zenodo records

- **Date:** 2026-12-25
- **Baseline commit:** `1e0cfc1`
- **Audited repository:** `https://github.com/AEjonanonymous/Non-existence-of-Perfect-Cuboids` at pinned commit `3ef0e4ba0b1efa0f774ab9e2e09f8e9b7b171d93` [reed2026].
- **Freshness check (GitHub API, 2026-12-25):** **Unchanged** since the 2026-12-18 census (`pushed_at: 2026-10-07T12:58:49Z`, HEAD still `3ef0e4ba0b1efa0f774ab9e2e09f8e9b7b171d93`).
- **License check:** `CC-BY-4.0` (verified on GitHub API and in `README.md` line 62; `open-license-verified`).
- **Associated Zenodo & Hexagon records:**
  - Concept record: `18948630` (`https://doi.org/10.5281/zenodo.18948630`)
  - Version 1.0: `18948631` (`created: 2026-03-11T04:18:25Z`, 6 files, PDF 266,932 B, **no Lean file**)
  - Latest version: `19074228` (`created: 2026-03-17T18:57:01Z`, `updated: 2026-09-16T22:08:03Z`, 7 files including `No Perfect Cuboids.lean` 2,871 B and PDF 280,418 B)
  - Hexagon mirror: `https://hexagonmath.org/2610.00137?version=1` returned HTTP 200 on 2026-12-25.
- **Key audited file SHA-256 checksums (pinned GitHub clone vs Zenodo `19074228`):**
  - `NoPerfectCuboids.lean` (81 lines): `d9bb9d9431b6f1622de2a7f787b0d362693d5a3afd3f6493cb3efe26e44a62e3`
  - `Saunderson_P_Lift_calculator.py`: `92f71fed254b1ed241a6a53c37d651c439c49124f74826df5208bbb485faab78`
  - `Saunderson_parametric_sweep.py`: `78ddfafbb046806858988f88f7d517d83edae6b3127993c8914fd4107bead33e`
  - `README.md`: `8362f050ec90fa21fe7472f4c1635922cddee5762c8e55499fa0a6c656e12336`
  - `comparator/Challenge.lean`: `8b4b6c9e7fccf1c4c8b9cd654bc7eb320beed5af92c42f1f6891aedba8838032`; `comparator/Solution.lean`: `ce36ee81556fcd3f35cee194ae79ad0bfd488d72d4781bf2a2dc1d566c87e278`
  - `notes_src.zip` (`Research_Notes__The_Elliptic_Curve_Method.zip`): `4697e8885a7b915c69e4b336e5eaa623232ba659406842bbccb34b690ec8acff` (**byte-identical** between GitHub and Zenodo `19074228`)
  - `formal_src.zip`: GitHub `db92116b72a5446643471cfa376831b6c6c0f5290cde247714f80075914f4890` vs Zenodo `19074228` `a9a82b3ecc7ad53816644c8c6a14bfb0abdee2d76d72c703da5335c497238d27` (**differs**).

## 1. Headline verdict

**Disputed — not a proof of nonexistence; close lead as unproductive.** Successful Lean 4 compilation of `NoPerfectCuboids.lean` verifies only three tiny, disconnected lemmas under assumed hypotheses. The Lean file does **not** reduce the perfect cuboid equations to a genus-3 curve, does **not** compute any Jacobian, 2-Selmer group, or Mordell-Weil rank, does **not** derive `is_torsion_point u` from any curve, and does **not** derive `phi_perfection u = 0` from the cuboid system. The accompanying LaTeX manuscripts contain fatal mathematical errors (broken parity wall, wrong polynomial degree, wrong Eisenstein claim, wrong `Phi(-1)` expansion, false "Seventh Line Identity", uncomputed Selmer dimensions, and incorrect arithmetic on concrete seeds) and Python scripts suffer from both wrong Euler-brick formulas and IEEE-754 float64 precision loss.

## 2. Zenodo identifier discrepancy resolved

`README.md` line 70 cites `https://doi.org/10.5281/zenodo.18948631` (v1.0, created `2026-03-11`, no Lean file, PDF 266,932 B), even though the GitHub repository itself ships the later PDF (280,418 B) and `NoPerfectCuboids.lean` (2,872 B). Querying Zenodo's API confirms that `18948631` and `19074228` share the same concept record **`18948630` (`doi:10.5281/zenodo.18948630`)**, with `19074228` being the later revision carrying `No Perfect Cuboids.lean`. The bibliography entry `reed2026` was already pointed at the right version (`19074228`); its note is now updated to also record concept DOI `10.5281/zenodo.18948630` and v1.0 `18948631`.

## 3. Claim-by-claim verdicts

| Claim | Source location | Verdict | Reason |
| --- | --- | --- | --- |
| Parity wall `(x², y², z²) ≡ (4, 0, 1) mod 8` proves `g² ≡ 5 mod 8` impossible | `NoPerfectCuboids.lean` lines 11–34; `formal_src/main.tex` lines 51–81 | **Disputed** (vacuous hypothesis) | Lean checks only that `4 + 0 + 1 = 5` is not a square mod 8. In `formal_src/main.tex`'s table (lines 74–76), `(4, 0, 1)` and `(0, 4, 1)` **already violate the face-diagonal condition** because `4 + 1 ≡ 5 mod 8` is not a quadratic residue mod 8. The valid primitive case `(0, 0, 1) mod 8` gives `d1² = 0, d2² = 1, d3² = 1, g² = 1 mod 8`, all squares mod 8. |
| Halcke brick `(44, 117, 240)` counterexample to "parity blocks face-diagonal bricks" | Checked independently in Python/SymPy | **Confirmed** | Face diagonals are `125, 244, 267` (`44² + 117² = 125²`, `44² + 240² = 244²`, `117² + 240² = 267²`); `edges² ≡ (0, 1, 0) mod 8`, `face² ≡ (1, 0, 1) mod 8`, `g² = 73225 = 5² · 29 · 101 ≡ 1 mod 8` (non-square). |
| Reduction to genus-3 curve `y² = f(x)` (degree 8) and `dim_F2 Sel⁽²⁾(J/Q) = dim_F2 J(Q)[2] = 6 ⇒ r = 0` | `formal_src/main.tex` lines 101–161 | **Disputed** (missing proof) | No explicit polynomial `f(u)` is ever written (`a_8 … a_0` are unnamed symbols), no local-global 2-descent computation is performed, and `J(Q)[2] = 6` / `Sha[2] = 0` are bare assertions. Completely absent from `NoPerfectCuboids.lean`. |
| Torsion exhaustion gives `u ∈ {-1, 0, 1}` | `formal_src/main.tex` lines 144–155; `NoPerfectCuboids.lean` lines 42–47 | **Disputed** (unjustified) | Nagell-Lutz applies to elliptic curves, not genus-3 Jacobians; `NoPerfectCuboids.lean` simply *defines* `is_torsion_point u` as `u = 0 ∨ u = 1 ∨ u = -1` and takes it as a hypothesis. |
| `phi_perfection u = 2(u - 1)² + 1` represents a degree-4 irrational singularity | `NoPerfectCuboids.lean` lines 55–80; `formal_src/main.tex` lines 307–329 | **Disputed** | `2(u - 1)² + 1 = 2u² - 4u + 3` has **degree 2** (not 4), discriminant `-8`, complex roots `1 ± i√2/2`, and is `≥ 1` for **every** integer `u` — independent of `is_torsion_point u` (verified unconditionally in Lean 4.37.0). Moreover, it bears no derivation from `Phi(p) = α p⁴ + β p³ + γ p² + δ p + ζ` in `formal_src/main.tex`. |
| `Phi(p)` irreducibility via LLL, Eisenstein `p = 2`, and Rational Root Theorem | `formal_src/main.tex` lines 163–254 | **Disputed** (multiple errors) | (1) `p_0 ≈ 161.145` is taken from a **3-point linear regression** `(61, 0.88), (101, 0.49), (149, 0.11)` in `notes_src/main.tex` Phase VI (`-1.41 / -0.00875 = 161.1429`), not from any cuboid curve. (2) For `k_1 = k_2 = 1`, `α = k_1² + k_2² = 2` is **even**, contradicting both the "odd `α`" statement (line 241) and Eisenstein at `p = 2` (line 188). (3) SymPy confirms `Phi(-1) = 2k_1² + 4k_1 k_2 + 2k_1 + 2k_2² + 2k_2 + 1`, whereas line 246 prints `2(k_1 + k_2)² + 4k_1 k_2 + 2(k_1 + k_2) + 1 = 2k_1² + 8k_1 k_2 + ...` (mismatch of `4k_1 k_2`). (4) No LLL output vector `(α, β, γ, δ, ζ)` is ever reported. |
| "Seventh Line Identity" `g² = (u² + v²)(u² + w²)(v² + w²)` | `README.md` line 30; `notes_src/main.tex` line 376; both Python scripts | **Disputed** | For the edges in `Saunderson_P_Lift_calculator.py` (`a = u|v² - w²|`, `b = v|u² - w²|`, `c = w(u² + v²)`), SymPy shows `(a² + b² + c²) - (u² + v²)(u² + w²)(v² + w²) = -4 u² v² w²`. Worse, none of `a² + b²`, `a² + c²`, `b² + c²` is a square at Level P `(27, 44, 96)` or Level 2P `(2665, 9945, 11152)` — the script does not even generate Euler bricks! |
| `Saunderson_P_Lift_calculator.py` demonstrates Jacobian doubling `P → 2P` | `Saunderson_P_Lift_calculator.py`; `README.md` lines 44–46 | **Disputed** | Hard-coded `u2, v2, w2 = 2665, 9945, 11152` are just pairwise sums of squares (`27² + 44²`, `27² + 96²`, `44² + 96²`), not elliptic-curve or Jacobian doubling. At Level 2P, `sum_sq = 2762153049047493119125250` has **82 bits** (exceeds IEEE-754 float64's 53-bit significand), so `math.sqrt(sum_sq) % 1` prints `0.694091796875` instead of exact Decimal `0.6941253294562511...`. |
| `Saunderson_parametric_sweep.py` (`limit = 128`) shows `δ ≈ 10⁻¹⁸` lower bound | `Saunderson_parametric_sweep.py`; `README.md` lines 40–42 | **Disputed** | Running the script verbatim for `1 ≤ u < v < w < 128` finds **8** hits `< 10⁻⁴`, culminating in `(27, 44, 96)` where `(27² + 44²)(27² + 96²)(44² + 96²) = 295,566,195,600 = 543,660²` (**exact residue `0`**, not `10⁻¹⁸`!). That is merely an identity artifact of the false Seventh Line product, not a cuboid. Max `g²` bit-length for `limit = 128` is 45 bits (exact in float64, though subtraction `abs(g - round(g))` still loses digits: e.g. `(4, 69, 118)` prints `1.793029e-6` vs exact `1.792975837856e-6`). |
| Sample arithmetic in `notes_src/main.tex` Phases IV and VI | `notes_src/main.tex` lines 224–225, 351–355 | **Disputed** | Phase IV claims `196729` (from Halcke's second brick `(275, 252, 240)`) is prime; in fact `196729 = 13 · 37 · 409`. Phase VI `(163, 167, 173)` prints `c = 9,419,134` and `g = 9,441,714.961...`, whereas exact values for the script's formula are `c = 9,421,234` and `g = 9,443,785.0085...` (and none of the three face diagonals is a square). |

## 4. Independent Lean 4 check and missing implications

Checking a copy of `NoPerfectCuboids.lean` under the project's Lean 4.37.0 [lean4] / Mathlib [mathlib2020] (`lake env lean` in `/tmp/ext_audit/lean_checks/ReedCheck.lean`, exit code `0`):

- `parity_wall_consistency` → axioms `[propext, Classical.choice, Quot.sound]`
- `perfection_locus_empty` → no axioms
- `no_perfect_cuboid_final` → no axioms
- Added independent check `theorem phi_perfection_ne_zero_unconditional (u : Int) : phi_perfection u ≠ zero_z` (proved via `mul_self_nonneg (u - 1)` and `linarith`, without `is_torsion_point`) → axioms `[propext, Classical.choice, Quot.sound]`.

To turn `no_perfect_cuboid_final` into a proof that no perfect cuboid exists, every one of the following **missing implications** would have to be proved (none exists in the repository or its manuscripts):

1. A theorem mapping an arbitrary positive integer solution `(x, y, z, d1, d2, d3, g)` of the four cuboid equations to a rational point on an explicitly written smooth curve `C` of genus 3 (or equivalent).
2. A proof that `rank J(C)(Q) = 0` for the entire family (not a single assertion of `6 = r + 6 + 0`).
3. A proof classifying all rational points `C(Q)` and deriving `u ∈ {-1, 0, 1}` (not defining `is_torsion_point`).
4. A proof deriving a true necessary condition `P(u) = 0` for perfection from the cuboid equations (replacing the unrelated quadratic `2(u - 1)² + 1`).

## 5. Comparison with PerfectCuboid repository and recommendation

- **Overlap / value:** None. The true modular statements are elementary mod-8 checks already surpassed by `lean/PerfectCuboid/Sixteen.lean` and `EulerBrickCore.lean`, and Halcke's brick is already formalized in `lean/PerfectCuboid/HalckeBrick.lean`. Nothing in [reed2026] bears on any open fiber in `m ≤ 100`, `101 ≤ m ≤ 200`, or `201 ≤ m ≤ 250`.
- **Inaccessible / unverified items:** Google Antigravity did not run the external comparator binary (`comparator.live.lean-lang.org`), though `comparator/Challenge.lean` and `comparator/Solution.lean` were hashed locally. The audit inspected the authoritative Zenodo `19074228` LaTeX zips directly rather than re-extracting text from the compiled PDFs.
- **Recommendation:** **Close this lead as unproductive.** Do not adopt any lemma or script; preserve all current fiber statuses. No repository governance update is required.
