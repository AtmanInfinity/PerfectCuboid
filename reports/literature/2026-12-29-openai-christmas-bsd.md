---
kind: literature-review
title: OpenAI December 2026 BSD manuscripts ("Christmas papers") and applicability to PerfectCuboid
date: "2026-12-29"
baseline_commit: "231d5d3"
agents:
  - Google Antigravity, model Gemini (orchestrator); web search review of video metadata and secondary reporting on openai/math PR #11
status: CLAIMED-UNVERIFIED
ledger_ids: []
search_log_updated: true
third_party_license_check: open-license-verified
---

# OpenAI December 2026 BSD manuscripts ("Christmas papers")

- **Date:** 2026-12-29
- **Baseline commit:** `231d5d3` (cycle 30 interim census, local merge ahead of `origin/main` `58ea256`)
- **Video reviewed:** *The Number OpenAI Found Hiding Inside Zero* (Bizarre Studios, YouTube `https://www.youtube.com/watch?v=FwmPSx2Iy-Y`, published 2026-12-27). Note: the full transcript could not be fetched directly in this sandbox; the review is grounded in the video's indexed snippet and primary/secondary reporting on the underlying manuscripts.

## 1. Underlying papers and verification status

The video discusses two December 2026 additions to `openai/math` (Apache-2.0, unreviewed AI-generated preprints described by OpenAI as raw research data):

| Family | Release date | Claimed scope | Size | Independent check status (as of 2026-12-29) |
| --- | --- | --- | --- | --- |
| **Family 386** [openai2026bsd_weak] | 2026-12-19 | Rank part of BSD for elliptic curves over `Q`; finiteness of Tate–Shafarevich groups `Sha` over number fields; symmetric-power RH; Tate conjecture for divisors in char `p` | 4 papers, 2,569 pp. + Lean | Andrew Sutherland (MIT) reported 48/48 Comparator checks passing (2026-12-20 and 2026-12-24) [sutherland2026bsd] (second-hand). No human peer review; Clay still lists BSD as unsolved pending its 2-year rule. Prop. 18.3 was corrected in PR #11. |
| **Family 387** [openai2026bsd_full] | 2026-12-25 (PR #11 merged 2026-12-27) | Full BSD leading-coefficient formula for every abelian variety over a number field (including elliptic curves over `Q` via Paper V) and four papers on synthetic arithmetic cohomology | 8 papers, 2,478 pp. + Lean | Early: a University of Waterloo run (`mrubinst`) reported compilation using only Lean's 3 standard axioms, with kernel replay and statement correspondence still running as of 2026-12-27. Not covered by [sutherland2026bsd]. Not peer-reviewed. |

## 2. Applicability to the Perfect Cuboid project

- **Governance rule — no unconditional reliance yet:** Because neither family has passed peer review (and Family 387 lacks completed independent kernel replay and statement correspondence review), **no ledger result in this repository may rely unconditionally on [openai2026bsd_weak] or [openai2026bsd_full].** Our existing rank-0 exclusions already rely on unconditional theorems (Kolyvagin / Gross–Zagier for analytic rank 0, exact 2-descent, proved `Theta_4` Fisher descent on `(65, 12)`, and proved QC with Mordell–Weil sieving).
- **Where the work *is* relevant as a research/tooling target:**
  1. **Parity and rank-1 existence for open fibers (`393` open in `101–300`):** our H-QC and covering-QC routes need verified rational generators on curves where 2-descent gives `[0, 2]` or `[1, 3]` and root number `-1`. If the local descent / synthetic arithmetic cohomology lemmas in Family 386/387 yield reusable Lean statements or explicit local obstruction bounds, they could reduce reliance on Magma point searches.
  2. **Lean formalization architecture:** `openai/math` uses Lean Comparator statement files plus isolated machine checks. Our own Lean suite (`lean/PerfectCuboid/`) can adopt the same lightweight statement-separation pattern when submitting standalone theorems (e.g., `Div7`–`Div37` and `OppositeEdgeCertificates`).
  3. **Analytic-rank-0 certification (`src/lcert/`):** if Family 386's weak-BSD formalization holds up under full audit, it becomes relevant only as a theoretical cross-check on analytic-rank-0 / `Sha`-order heuristics; practically, our exact C99 `a_p` certificate verifier (`src/lcert/apverify.c`) already settles `L(E, 1) != 0` unconditionally.

## 3. Next-cycle research and test task

- **Cycle 31 task (queued, HYPOTHESIS / non-blocking):**
  1. Monitor independent kernel replay and statement-correspondence audits of Family 387 [openai2026bsd_full] and human reviews of Family 386 [openai2026bsd_weak].
  2. Inspect the Apache-2.0 Lean statement files for **local descent lemmas** added in PR #11 (specifically the local descent edit linked to Family 386's Prop. 18.3 correction) to see whether any self-contained algebraic lemma applies to our open rank-2+ elliptic curve fibers in `101–300`.
  3. If a concrete algorithmic test emerges (e.g., sharper `Sha` / leading-term consistency checks or faster local solubility tests), prototype it in `tests/` as an isolated regression check against known LMFDB curves without adding external dependencies to `results/ledger.json`.
