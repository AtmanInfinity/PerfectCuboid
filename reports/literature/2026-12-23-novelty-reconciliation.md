---
kind: reconciliation
title: Reconciliation of the 2026-12-23 literature delta with the project's literature record
date: 2026-12-23
baseline_commit: 61e8140
agents:
  - Claude (Anthropic), model Claude Opus 5.5, reconciliation against the literature record
status: COMPUTATIONAL
ledger_ids: []
search_log_updated: true
third_party_license_check: not-applicable
---

# Reconciliation of the 2026-12-23 literature delta

Date: 2026-12-23. Produced by Claude (Anthropic), model Claude Opus 5.5. A web search for work new
since the last review was checked item by item against [`references.bib`](references.bib), the
[search log](search-log.md) and the earlier reviews in this folder. Sources are cited by key.

## Correction

The delta search listed arXiv 2612.17510 and 2610.10643 as new. Both were already in the record:
2612.17510 is [asiryan2026c] and 2610.10643 is [asiryan2026b], cited in
[the first novelty review](2026-12-17-novelty-review.md) and in later reviews. They are not new.
The search was briefed without the record, which is the error that rule 12 of `AGENTS.md` now
prevents.

## Items not in the record before this note

Each was checked against its OpenAlex record (title, author, date, abstract). None is peer reviewed.

| Key | arXiv | Claim (from its abstract) | Bearing on the fibers |
| --- | --- | --- | --- |
| [asiryan2026d] | 2601.04240 | No 5 + 5 factorization of Sharipov's second cuboid polynomial | None: cuboid-polynomial line |
| [asiryan2026e] | 2601.04241 | No 1 + 4 factorization of the associated quintic (Magma, Chabauty on a genus-2 curve) | None: cuboid-polynomial line |
| [asiryan2026g] | 2610.25319 | Q_{p,q}(t) is irreducible over Q (rank-one Chabauty–Coleman at 3) | None; if correct it settles the second cuboid conjecture and contains [asiryan2026a], [asiryan2026d] and [asiryan2026e] |
| [asiryan2026h] | 2611.10012 | Excludes 54 of the 76 nontrivial factorization patterns of the third cuboid polynomial | None: cuboid-polynomial line |
| [asiryan2026f] | 2609.38650 | Finitely many perfect cuboids in each square class N, with a bound in the rank of y² = x³ − N²x; the abstract calls the argument unconditional | None: a different parametrization, so it settles no (m, n) fiber |

## AI-produced foundational claims (OpenAI; Alpöge and coauthors)

The record already holds these: [cycle 5](../cycles/cycle-05.md), section 3, and the
[abc audit of 2026-12-17](../reviews/2026-12-17-chatgpt-abc-and-descent/). Reported since then, by
secondary sources that this note did not check: Lean proofs for the Alpöge–Anonymous–Claude
statements (18 December) and OpenAI claims of the BSD rank conjecture and related results (19–20
December). What they would change here:

- **Rank-0 exclusions:** nothing. L(E, 1) ≠ 0 gives rank 0 unconditionally
  [grosszagier1986], [kolyvagin1988].
- **Magma results (`CONDITIONAL`):** nothing. They are conditional because Magma is closed source
  (`docs/methods.md`), not because of GRH, so a claimed proof of ERH does not lift them.
- **Effective Mordell bounds:** finite in principle, far too large to search.

None is used as a premise, and no ledger entry changes.

## Open

A link that was shared earlier, said to concern items 218 and 219, was not found in the
repository; its relevance review waits until it is located.
