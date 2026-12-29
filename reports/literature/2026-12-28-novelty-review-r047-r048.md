---
kind: novelty-review
title: Novelty review of R-047 (2-100 re-proved in full) and R-048 (311 fibers in 101-300 by proved t2, cross and H-quotient QC)
date: "2026-12-28"
baseline_commit: "4422551"
agents:
  - Claude (Anthropic), model Claude Opus 5.5 (claude-opus-5-5), reasoning setting not shown in its interface; cycle-30 main session
status: COMPUTATIONAL
ledger_ids:
  - R-047
  - R-048
search_log_updated: true
third_party_license_check: not-applicable
---

# Novelty review of R-047 and R-048

Date: 2026-12-28 (cycle 30, provisional, interim). Continues
[the review of R-042 to R-044](2026-12-25-novelty-review-r042-r044.md) and
[of R-046](2026-12-26-novelty-review-r046.md), and the project's literature record; only work that
appeared since those reviews was searched.

| Result | Verdict | Closest prior work |
| --- | --- | --- |
| R-047: the last two fibers with m ≤ 100, (32, 15) and (65, 12), and the 22 fibers with m ≤ 100 that the census counted only through unproved t2 / cross QC, re-proved with proved methods; every fiber with m ≤ 100 re-proved | `reproduction` | All 2,040 fibers were settled in [peschmann2026b] and [cipollini2026]; methods [bianchi2020], [bruinstoll2010], [fisher2015]. |
| R-048: 311 fibers with 101 ≤ m ≤ 300 excluded by t2 and cross QC with proved root counts (310, counted since cycles 26–29 without a ledger record; for 290 of them no other test in the census applies) and (246, 161) by QC on the genus-2 quotient of $E_{2a} \times E_{2b}$ | `extension` | Methods [bianchi2020], [bruinstoll2010]; no per-fiber exclusions with m > 100 other than this project's were found. |

## Searches (2026-12-28)

One OpenAlex search from 2025 on, with six wordings: "perfect cuboid"; "perfect cuboid" with
(quadratic) Chabauty; "Euler brick" with elliptic curve or rational points; "perfect cuboid" with fiber,
fibre or census; perfect cuboid or perfect box with genus 2 or bielliptic; "rational cuboid" with
elliptic curve or descent. 89 works; those not already in the project's record:

- Ostex, *Perfect Cuboid v12.0* (Zenodo, 2026-12-18): claims closure for $S = u^2 + v^2 \le 300$
  (71 coprime pairs). That index bounds only small parameters (it does not reach m > 100 in this
  project's master-tuple indexing); the release is unreviewed.
- Sun, *Perfect Cuboid Research: Computational Exclusions and Lean Formalization* (Zenodo,
  2026-12-27): a bound on the tangent parameter $t = m/n^2$ ($n \ge 10001$); no fiber census.
- Cespedes, *Arithmetic Investigation of the 41-Fiber* (figshare, 2026-08-04): the arithmetic of one
  fiber, with no exclusion claimed.

## Verdict

R-047 reproduces fibers already settled in the literature: `reproduction`. R-048's exclusions with
m > 100 were not found in the literature searched: `extension`, with no priority claimed. The methods
are known (quadratic Chabauty for bielliptic curves, the Mordell–Weil sieve, Fisher's Θ₄ pairing).
