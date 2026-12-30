---
kind: literature-review
title: Anonymous constantterm/gln Lean repository (Langlands reciprocity for GL_n) and MIT verification audit
date: "2026-12-29"
baseline_commit: "512b8de"
agents:
  - Google Antigravity, model Gemini (orchestrator); direct browse of primary sources (math.mit.edu/~drew/gln/ and github.com/constantterm/gln) and AI Weekly alert
status: CLAIMED-UNVERIFIED
ledger_ids: []
search_log_updated: true
third_party_license_check: open-license-verified
---

# Anonymous `constantterm/gln` Lean repository and MIT verification audit

- **Date:** 2026-12-29
- **Baseline commit:** `d0089ab` (local `main`, ahead of `origin/main` `58ea256`)
- **Primary sources inspected directly:**
  1. GitHub repository: <https://github.com/constantterm/gln> (Apache-2.0 license, commit `2e2c0bfdd88e`, dated `12/25/66–12/25/26`, unsigned/anonymous; 129,496 Lean files, 18,164,373 lines, Lean v4.34.1 + Mathlib tag v4.34.1) [constantterm2026gln].
  2. Independent verification page: Andrew V. Sutherland (MIT), *Verification files for Lean proofs of Langlands reciprocity for GL_n and related results*, <https://math.mit.edu/~drew/gln/> (last updated 2026-12-29 15:31 UTC) [sutherland2026gln].
- **Secondary news alert reviewed:** AI Weekly, *MIT's Sutherland audits anonymous Langlands proof on GitHub* (<https://aiweekly.co/alerts/mits-sutherland-audits-anonymous-langlands-proof-on-github>, 2026-12-29 19:59 UTC, summarizing *Scientific American*). Note: the AI Weekly alert speculates on authorship ("reminiscent of Levent Alpöge"); the repository itself is unsigned and [sutherland2026gln] makes no authorship claim.

## 1. Exact verification status (as of 2026-12-29 15:31 UTC)

[sutherland2026gln] runs isolated two-machine Lean verification (build machine `us-east-1b`, network cut; fresh check machine `us-east-1f`, 1.5 TB RAM, never receiving the library's sources) against `Challenge.lean` (37,779 lines, sha256 `7192667d…`) and `comparator.json` (3,858 theorems: 29 in namespace `Results` + 3,829 auxiliary, permitted axioms `propext`, `Classical.choice`, `Quot.sound`). The uncompressed proof export `Results-solution.ndjson` is **99.7 GB** (12.2 GB zstd-compressed, 2,314,919 declarations, 1.71 billion lines).

| Check | Tool / version | Status | Notes |
| --- | --- | --- | --- |
| Challenge export | `lean4export` v4.34.0 | **PASS** (exit 0, 28 Dec 19:19 UTC) | 1.08 GB uncompressed challenge export |
| `con-leche --compare` | Lean v4.37.0-rc2 | **PASS** (exit 0, 28 Dec 19:29 UTC) | Matches challenge statements & checks both exports |
| `Lean paranoid` | Lean v4.36.0 | **PASS** (exit 0, 29 Dec 15:27 UTC) | 132 GB RAM steady; rechecks all 2,314,919 declarations |
| `nanoda` | Lean v4.36.0 | **PASS** (exit 0, 28 Dec 21:01 UTC) | Independent kernel recheck |
| `con-leche` | Lean v4.37.0-rc2 | **PASS** (exit 0, 28 Dec 19:29 UTC) | Independent kernel recheck |
| `comparator` | Lean v4.36.0 | **RUNNING** (105 GB RAM at 15:25 UTC) | Started 28 Dec 19:22 UTC |
| `con-ron` / `con-ron --compare` | Lean v4.37.0-rc2 | **NO VERDICT** (exit 2, arena capacity) | Accepted first 69% (1,598,150 / 2,314,919 decls, 61.3 GB) before hitting expression-arena limit |

**Critical scientific caveat (quoted directly from [sutherland2026gln]):**
> "The statements checked are those of the author's challenge file. Whether they say what their names suggest is a separate question, which these checks do not answer: the challenge defines everything its statements use on top of Mathlib, in 37,779 lines."

Accordingly, the status in this repository is **`CLAIMED-UNVERIFIED`**: 5 of 8 kernel/export checks pass with zero rejections, `comparator` is still running, `con-ron` gave no verdict on the full export, there is no human peer review, and **statement correspondence** for the 37,779-line `Challenge.lean` has not been established.

## 2. Repository contents relevant to PerfectCuboid

Inspecting the top-level directory listing of [constantterm2026gln] and the 29 `Results.*` theorem names in [sutherland2026gln] reveals **five** areas that intersect directly with PerfectCuboid's mathematics and verification methodology (all Apache-2.0):

| Module / Theorem in `constantterm/gln` | Concrete connection to PerfectCuboid | Current status / utility |
| --- | --- | --- |
| `AbcConjecture/` | The `abc` conjecture implies finiteness of primitive Euler bricks / perfect cuboids (previously analyzed in `reports/literature/2026-12-24-conditional-finiteness-and-atg.md`). | **Theoretical / conditional only.** No ledger entry in this repo may rely on it unconditionally; even if true and correctly formalized, `abc` yields finiteness (non-effective or astronomically large bounds) rather than excluding individual fibers `m > 100`. |
| `AnabelianGeometry/` (`Results.section_conjecture_theorem`, line 37,699, 62 clauses) | Grothendieck's section conjecture characterizes `C(Q)` for smooth projective hyperbolic curves `g >= 2` (our fiber curves `C_{(m,n)}` have genus `5`). | **Conceptual / non-algorithmic.** Does not directly supply an effective point-enumeration or exclusion algorithm for `m > 100` (our `covering_qc`, `cross_qc`, and `mw_sieve_fast` remain the effective tools). Worth monitoring for any explicit finite-descent / étale-cover obstruction lemmas. |
| `ZilberPink/` | Unlikely intersections on Shimura varieties / Siegel modular threefolds. Damiano Testa described the cuboid surface as a divisor in a Siegel modular threefold (special torsion structures on abelian surfaces). | **Conceptual / long-horizon.** Might inspire uniform/infinite-family exclusion arguments (`H4` in `2026-12-29-adaptive-arithmetic-lifting.md`), but no effective bound for `m > 100` is currently extracted. |
| `AbelianVarieties/`, `Motives/` (`weights_zero_one_iff_abelian_varieties`, `hasse_weil_smooth_proper`, `grandRiemann`), `PadicHodgeTheory/`, `Results.shtukas_definition` | Connects to our earlier Adaptive Arithmetic Lifting cycle (`2026-12-29-adaptive-arithmetic-lifting.md`) and `src/lcert/` (`L(E, 1) != 0` certification). | **No practical replacement for `src/lcert/` or `src/fisher_c4_descent.py`.** Note: `constantterm/gln` is an 18-million-line theoretical Lean library (99.7 GB export), whereas our project needs concrete arithmetic certificates and fast explicit `C_4`/`C_8` descent. |
| **Isolated two-machine Lean verification protocol** (`build-vm` network-cut → `ndjson` export → fresh `check-vm` multi-kernel replay + `Challenge.lean` separation) | Directly applicable to our own Lean 4 verification stack (`lean/PerfectCuboid/`, `lean/apcheck/`) when packaging standalone conjectures/lemmas for external review. | **Immediately actionable engineering pattern.** Zero dependency on the mathematical claims of `constantterm/gln`. |

## 3. Governance and evidentiary assessment

- **No unconditional reliance:** Per repository rules, **zero** ledger entries, **zero** census closures, and **zero** proof steps in `PerfectCuboid` may cite [constantterm2026gln] as proving any theorem until (a) `comparator` and independent kernels complete cleanly, (b) independent mathematicians complete a statement-correspondence audit of `Challenge.lean`, and (c) community/peer review settles the claims.
- **License:** Apache-2.0 (`LICENSE` present in `constantterm/gln`), compatible with this repository's Apache-2.0 license. No code or proofs were copied or vendored.
- **Distinction from existing records:** Distinct from OpenAI Family 386/387 (`openai2026bsd_weak`, `openai2026bsd_full` in `2026-12-29-openai-christmas-bsd.md`) and from Rubinstein's transcription of Alpöge's 41 statements (`alpoge2026statements`). Note the shared verifier methodology across both efforts ([sutherland2026bsd], [sutherland2026gln]).

## 4. Recommended next actions (non-blocking)

1. **Monitor [sutherland2026gln]** until `comparator` exits and any statement-correspondence reviews of `Challenge.lean` appear (especially for `AbcConjecture/`, `ZilberPink/`, and `Results.section_conjecture_theorem`).
2. **Adopt the lightweight verification pattern** from [sutherland2026gln] (`lean4export` + separate challenge file + hash-pinned manifest) if we submit standalone Lean 4 theorems from `lean/PerfectCuboid/` for external review.
3. **Do not divert compute** from our active census (`201–300`) or clean-room `fisher_c4_descent.py` work to downloading/building the 100 GB export.

<!-- Baseline note (2026-12-30): written on the Google Antigravity branch at d0089ab; when that
branch was joined, its commit headers were reworded and a machine path was removed, so the same
commit is 512b8de here. -->
