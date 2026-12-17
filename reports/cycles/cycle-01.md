# PerfectCuboid program — Cycle 1 Report

Cycle 1 | 2026-12-15 | Lean toolchain: UNAVAILABLE in this workspace (download blocked, HTTP 403)

## 1. Status
Perfect cuboid problem: **OPEN**. Nothing this cycle changes that.

## 2. New accepted results
None at the §5 level: no Lean kernel check was possible here.

Computational results (status COMPUTATIONALLY_VERIFIED is pending: §5 needs a second, independent implementation):
- **R0 worked example.** (44,117,240) has face diagonals 125, 244, 267 (exact integer check).
  44²+117²+240² = 73225 = 5²·29·101; isqrt = 270; 270² = 72900 < 73225 < 73441 = 271². Not a perfect cuboid.
- **K1 known-answer test.** Exhaustive enumeration of primitive Euler bricks with odd edge < 10^6
  (method: every leg b of a Pythagorean triple with odd leg a, from the divisors u < a of a²; every pair of legs
  tested for b²+c² square; gcd(a,b,c)=1): **416 bricks**, matching Rathbun's corrected count (arXiv math/0111229).
  Every brick has exactly one odd edge. **No perfect cuboid** among them (expected; far below known bounds).
  Euler-brick facts hold on all 416: ≥2 edges divisible by 3, ≥2 by 4, ≥1 by 11, ≥1 by 16 (0 violations each).
  Data: `euler_bricks_primitive_oddedge_lt_1e6.csv`.

## 3. Necessary conditions (§3.3) checked by exact residue analysis
Method: enumerate all (a,b,c) mod m and all square roots d,e,f,g mod m of the four sums; a condition is
FORCED if no residue tuple violates it. Forced mod m means proved for all integer solutions (a local argument).

| Condition (perfect cuboid) | Modulus | Result |
|---|---|---|
| two edges divisible by 3 | 3 | FORCED |
| one edge divisible by 5 / 7 / 11 / 19 | p | FORCED (each) |
| an edge or the space diagonal divisible by 13 | 13 | FORCED |
| some edge, face diagonal or space diagonal divisible by 17 / 29 / 37 | p | FORCED (each) |
| exactly one odd edge (not all edges even) | 16, 32, 64 | FORCED |
| some edge ≡ 0 mod 16 (not all edges even) | 16, 32, 64 | NOT forced by residues |

The mod-16 edge condition is **not refuted**: residues cannot see primitivity or 2-adic valuations of the
diagonals, so it needs a valuation argument. Logged as an open formalization task (F2), not as a confirmed fact.
"At least one of the two 3-divisible edges is divisible by 9" and Korec's space-diagonal conditions were not tested.

## 4. Audits
Not run in this compute cycle. Yelle, Lloyd, Maiti, Wyss, Sato, Peschmann and Cipollini are queued for the Auditor.

## 5. Search
Range covered: primitive Euler bricks, odd edge in [1, 10^6): exhaustive, single implementation (Python, exact integers), 35 s.
This is a regression test only; it is far below the known bounds (odd edge > 2.5×10^13, space diagonal > 2^53).

## 6. Literature watch
Not run this cycle (queued).

## 7. Failures and pivots
- FR-001: Lean/Mathlib unavailable here. Formalization backlog F1–F8 blocked in this workspace; needs a machine with Lean 4 + Mathlib.
- FR-002: mod-16 condition not provable by residue enumeration; route to 2-adic valuation proof.

## 8. Citations added
None new; Rathbun arXiv math/0111229 used as the known answer (from the program's starting notes, not re-fetched this cycle).

## 9. Next-cycle plan
1. Replication: re-implement K1 in C (GMP) and confirm 416; extend the regression to odd edge < 2^32 (target 12,517).
2. Formalize F1–F4 and the residue lemmas above (decide over ZMod) on a Lean machine.
3. 2-adic proof of the edge ≡ 0 mod 16 condition.
4. Auditor: Yelle, Lloyd, Sato; Literature watch per §3.9.
