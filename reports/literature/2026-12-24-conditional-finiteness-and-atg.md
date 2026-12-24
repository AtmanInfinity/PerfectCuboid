---
kind: literature-review
title: Arithmetic tensor geometry, conditional finiteness of perfect cuboids, and effective Mordell
date: 2026-12-24
baseline_commit: "cb1dcd6"
agents:
  - Claude (Anthropic), model Claude Opus 5.5, literature check and one computation
status: COMPUTATIONAL
ledger_ids:
  - R-034
search_log_updated: true
third_party_license_check: not-applicable
---

# Arithmetic tensor geometry, conditional finiteness, and effective Mordell

Date: 2026-12-24. Produced by Claude (Anthropic), model Claude Opus 5.5, from a web research report of
the same day and a check of the `openai/math` repository at commit `25d68c0` (19 December 2026). A
selective review, not an exhaustive search. Everything below except the classical background is less
than a month old and not refereed.

## What "arithmetic tensor geometry" is

A framework in AI-generated preprints of OpenAI's `openai/math` repository [openai2026atg]: an
extension of Strassen's asymptotic spectrum of tensors with adelic data, used in that repository's
claimed proofs of abc, an effective Vojta inequality and strong Bombieri–Lang [openai2026vojta]. Lean
statements are checked; the papers are not refereed, and a passing Lean check does not show that a
statement says what the paper claims. It gives no algorithm for the rational points of a given curve.

## What it would mean for the problem

- **Finiteness, not existence.** With a classification of the curves of genus at most one on the
  cuboid surface [sato2026cuboid] (itself labelled AI-generated and not checked by a human), strong
  Bombieri–Lang would give finitely many perfect cuboids up to scaling. A conditional bound on the
  space diagonal, below a tower of nine 2s, is [asiryan2026c] (three unrefereed inputs; its author
  calls enumeration impractical). Neither decides whether a perfect cuboid exists, so the
  fiber-by-fiber exclusions keep their purpose.
- **No help on the open fibers.** The 32 open fibers with 101 ≤ m ≤ 150 that have no covering
  family with two rank-1 quotients need a method that works when the rank is too large for
  Chabauty on those covers (elliptic Chabauty over number fields on étale covers, two-cover descent,
  higher-rank Mordell–Weil sieving).
- **The project's own conditional work** ([`docs/math/`](../../docs/math/)) is unaffected: its results
  use modularity, Gross–Zagier and Kolyvagin, not these claims.

## Effective Mordell on one open fiber (computation)

Statement 14 of [alpoge2026statements] (Rubinstein's transcription; the Lean files were not compiled
here) bounds the height of every point of a plane curve of degree δ over Q with coefficient height η by
90^(2·10⁹)·(1 + η) + 90^(4·10¹⁶) for δ = 6. On the covering curve X_pm of the open fiber (101, 42),
Y² = 2(x² − 286320241)(x² + 286320241)(x² − 2209), η = log max |coefficient| = 47.339, and the base-10
logarithm of the bound is 7.8170 · 10¹⁶ (the second term dominates; the first is 10^(3.9085·10⁹)).
This bounds the logarithmic height, so the coordinates of a point could have about 10^(7.8·10¹⁶)
digits. For comparison, the largest generators found for this project's quotient curves have canonical
height about 150. The bound cannot be used for a search or a sieve.

## Watch list

Refereeing of [openai2026vojta]; human checking of [sato2026cuboid]; new versions of
[asiryan2026c]; withdrawals in `openai/math` (`history.md` records one, on Weil classes, in
October 2026). The daily literature watch now checks these, and every entry of
[`references.bib`](references.bib), for retractions and withdrawals.
