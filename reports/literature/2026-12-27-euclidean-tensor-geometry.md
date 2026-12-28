---
kind: literature-review
title: Euclidean tensor geometry (ETG) and relevance to the perfect cuboid problem
date: 2026-12-27
baseline_commit: "a4f0518"
agents:
  - Google Antigravity, model Orchestrator Gemini Neon, literature check and task registration
status: COMPUTATIONAL
ledger_ids: []
search_log_updated: true
third_party_license_check: not-applicable
---

# Euclidean tensor geometry (ETG) and relevance to the perfect cuboid problem

Date: 2026-12-27. Produced by Google Antigravity (`orchestrator-gemini-neon`) from web search
results on 2026-12-27 and comparison against the project's prior review of arithmetic tensor
geometry ([`2026-12-24-conditional-finiteness-and-atg.md`](2026-12-24-conditional-finiteness-and-atg.md)).
This is a selective scoping review, not a full line-by-line audit of the external manuscripts.

## What Euclidean tensor geometry is

On November 24, 2026, OpenAI released Family 379 in `openai/math` (*Euclidean tensor geometry and
its applications to complexity and combinatorics*), led by *"Euclidean geometry in the asymptotic
spectrum of tensors"* [openai2026etg]. A follow-up preprint titled *Euclidean Tensor Geometry and
Diversity Theory* (`arXiv:2612.34058`, submitted December 21, 2026; author list not directly
retrieved in this search) appeared shortly after.

From the available release summary and secondary expositions (MathOverflow question 519908 and
Wikipedia's *Arithmetic tensor geometry* entry, read via search snippets only):

- **Core object:** A field-independent Hilbert-space and convex-hull mean-width pricing theory for
  **Strassen's asymptotic spectrum of tensors** (unrelated to differential geometry / metric tensors
  in physics).
- **Main use:** Proving lower bounds on exact tensor rank in arithmetic complexity and
  combinatorics (e.g., matrix multiplication exponent, Valiant's hierarchy, circuit lower bounds,
  sunflowers).
- **Relation to ATG:** *Arithmetic tensor geometry* [openai2026atg], released December 12, 2026 and
  already reviewed in [`2026-12-24-conditional-finiteness-and-atg.md`](2026-12-24-conditional-finiteness-and-atg.md),
  extends ETG by adding number-field, adelic, and Hodge-filtration machinery to bound tensors under
  Archimedean and `p`-adic perturbations.

## Relevance to the perfect cuboid program

- **No direct Diophantine content.** By itself, ETG works over abstract fields without adelic or
  height machinery. It provides no algorithm for rational points on a curve and no known link to
  Euler bricks or perfect cuboids.
- **No effect on open fibers.** The remaining open fibers in `2 ≤ m ≤ 100` (`12` left after Cycle
  27's `cross_qc.py` and Magma 4-descent runs) and `101 ≤ m ≤ 300` require explicit arithmetic
  obstructions (`cross_qc`, `t2_qc`, `covering_qc_proved`, higher descent, or `BiellipticQC`), not
  asymptotic tensor-rank lower bounds.
- **Relationship to existing project work.** Our earlier review of ATG [openai2026atg] already
  captured the Diophantine descendant of ETG. Neither ETG nor ATG changes any fiber status or
  ledger result.

## Research task and watch criteria

Tracked as task `ETG` in [`docs/program.md`](../../docs/program.md):

1. **Completed in this scoping check:** Distinguish ETG [openai2026etg] from ATG [openai2026atg]
   and from differential-geometry tensor formulations; confirm zero direct application to Euler
   bricks or perfect cuboids found in public sources on 2026-12-27.
2. **Open (low priority / watch):** If a peer-reviewed or human-checked exposition of ETG
   (`arXiv:2612.34058` or `openai2026etg`) appears, check whether its convex-hull mean-width or
   spectral-point machinery yields any concrete non-asymptotic inequality usable on small-degree
   Diophantine systems or `F_2`/mod-`p` incidence structures in the fiber sieve. Until then, do not
   divert compute from the fiber census or Lean formalizations.

## Limitations

- Neither the full PDF/HTML of `openai2026etg` nor `arXiv:2612.34058` was downloaded or audited
  here; claims about their contents rely on OpenAI's release history and secondary search snippets
  (second-hand).
- `openai2026etg` is AI-generated and not peer reviewed.

## Correction (2026-12-28)

- The authors of `arXiv:2612.34058` are David Bryant and Paul F. Tupper [bryant2026], as listed by
  the OpenAlex record of the preprint (read 2026-12-28); the paper itself was not read for this
  correction.
- The count of `12` open fibers in `2 ≤ m ≤ 100` above predates the end of Cycle 27; the current
  counts are in [`site/census.md`](../../site/census.md).
