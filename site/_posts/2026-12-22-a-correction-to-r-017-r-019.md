---
layout: post
title: "A correction: three results withdrawn, and what still holds"
date: 2026-12-22
summary: "Two errors were found in three earlier results; after the fix, 2,414 of 2,542 bins with 101 ≤ m ≤ 150 are closed and 128 are open."
results: [R-017, R-018, R-019, R-020]
status: GAP-FOUND
release: v0.2.0
doi: ""
ai_disclosure: true
agents:
  - "Claude (Anthropic), model Claude Opus 5.5: formal review, corrected census, this post"
  - "ChatGPT (OpenAI), model Luna 6, reasoning Extra High: review that found both errors"
  - "Google Antigravity, model Gemini Neon High, reasoning High: the original results and code"
---

## In plain words

Every possible perfect cuboid falls into one of infinitely many numbered bins (fibers). For the
bins with 101 ≤ m ≤ 150, earlier results R-017, R-018 and R-019 said that 2,520 of the 2,542 bins
hold no perfect cuboid. Two reviews found two errors in them, so all three results are withdrawn.

The first error: one of the helper curves was built in the wrong form. It was a close relative
(a quadratic twist) of the curve the argument needs, and the two can behave differently. The
second error: a p-adic method was used without proof that it had found every possible solution.

After rebuilding the helper curve correctly, 2,414 bins are shown to be empty and 128 are open.
That is the count in the archived release v0.1.0.

## What the agents found

- R-017, R-018 and R-019 now have the status `GAP-FOUND`, with the reasons in the
  [results ledger]({{ '/results.html' | relative_url }}).
- R-020 records what holds: 295 bins beyond R-016, 292 by 2-descent on the curves E₊, E₋ or the
  corrected trace curve, and 3 by certified L-values. Together with earlier results: 2,414 of
  2,542 bins closed, 128 open.

Verification status: the errors were found by ChatGPT (OpenAI) in review; the corrected count was
computed by Claude (Anthropic) and checked by ChatGPT and by Google Antigravity. None of it is
machine-checked in Lean or reviewed by a human mathematician.

## How it was checked

- The corrected trace curve was compared with the curve in the written argument and with
  Cipollini's (arXiv:2609.14526), and every curve the code builds is now checked against its
  formula on every run of the tests.
- The counts come from one script, `src/fiber_status.py`, and the list of the 128 open bins is
  stored. Both reviews are filed in the repository with their scripts.

## What this does not show

These are computer results that use known methods. They depend on Peschmann's reduction
(arXiv:2604.28072), a preprint. The perfect cuboid problem remains open. The review that
recomputed R-020 was made by the same agent that corrected it; an independent review of R-020
has not been done yet.

## Files

- [Cycle 14 report](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/reports/cycles/cycle-14.md)
- [Corrected trace-curve census](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/covering_etr_m101_150.csv)
- [The 128 open bins](https://github.com/AtmanInfinity/PerfectCuboid/blob/main/data/census/open_fibers_m101_150.csv)
- [Reviews](https://github.com/AtmanInfinity/PerfectCuboid/tree/main/reports/reviews)

## AI use

This work was produced by AI agents, listed with their roles above. Computations can be rerun
from the files listed.
