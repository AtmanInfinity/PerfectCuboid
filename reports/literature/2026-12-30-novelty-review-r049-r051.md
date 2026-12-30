---
kind: novelty-review
title: Novelty review of R-049 (cycle-30 covering QC), R-050 (E_VW isogeny class) and R-051 (two single exclusions)
date: "2026-12-30"
baseline_commit: "5fbccf7"
agents:
  - Claude (Anthropic), model Claude Opus 5.5 (claude-opus-5-5), reasoning setting not shown in its interface; reconciliation session of 2026-12-30
status: COMPUTATIONAL
ledger_ids:
  - R-049
  - R-050
  - R-051
search_log_updated: true
third_party_license_check: not-applicable
---

# Novelty review of R-049, R-050 and R-051

Date: 2026-12-30 (cycle 30, provisional, interim). Continues
[the review of R-047 and R-048](2026-12-28-novelty-review-r047-r048.md); only work that appeared
since it was searched.

| Result | Verdict | Closest prior work |
| --- | --- | --- |
| R-049: 269 fibers with 101 ≤ m ≤ 300 excluded by the cycle-30 batches of covering-curve QC with proved root counts (268 settled by no other test) | `extension` | Methods [bianchi2020], [bruinstoll2010], the project's R-032 and R-034; no per-fiber exclusions with m > 100 other than this project's were found. |
| R-050: 113 fibers with 101 ≤ m ≤ 300 excluded by rank 0 of the face curve $E_{VW}$, through its isogeny class (109) or a certified $L(E_{VW}, 1) \ne 0$ (4) | `extension` | Rank is an isogeny invariant [silverman2009]; certified L-values [cremona1997], [grosszagier1986], [kolyvagin1988]; face exclusions by rank-0 aspect-ratio curves are known in general [degrey2024]; no per-fiber exclusions with m > 100 were found. |
| R-051: (248, 153) by certified $L(E_{UV}, 1) \ne 0$ and (199, 44) by QC on the genus-2 quotient H | `extension` | As R-038 and R-048. |

## Searches (2026-12-30)

- OpenAlex, works published from 2026-12-26 on, five wordings ("perfect cuboid"; "Euler brick" with
  elliptic curve, rational points or isogeny; perfect cuboid or perfect box with fiber, fibre, census or
  Chabauty; "rational cuboid" with elliptic curve, descent or L-function; "perfect Euler brick"):
  4 works. New since the last review: Ercan, *Perfect cuboids with perfect reciprocals and failures of
  the Hasse principle* (Hexagon 2612.10202, Zenodo 10.5281/zenodo.25711870, 2026-12-28, not peer
  reviewed): perfect cuboids over totally real biquadratic fields and Hasse-principle failures on a
  related surface; it excludes no rational fiber. Sun (Zenodo, 2026-12-27) was already noted; the two
  other hits are general essays with no fiber result.
- General web search for perfect cuboid and Euler brick preprints of December 2026: only items
  already in the project's record.

## Verdict

The exclusions with m > 100 in R-049, R-050 and R-051 were not found in the literature searched:
`extension`, with no priority claimed. The methods are known; R-050 applies the project's own
rank-zero test through the isogeny class to a face curve that earlier cycles did not test that way.
