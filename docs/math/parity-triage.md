# Which open fibers a rank-0 argument can still close

Every exclusion used so far for 101 ≤ m ≤ 150 needs one curve E attached to the fiber with rank 0
and the right rational torsion (pair curves: [face-exclusion.md](face-exclusion.md); E_2b:
rank 0 alone, same note; covering curves: [covering-exclusions.md](covering-exclusions.md)).
Rank 0 has been proved in two ways: by descent (an upper bound 0 on the rank) or by
L(E, 1) ≠ 0 [certified-l-values.md](certified-l-values.md). This note says when neither can work,
and is the basis of `src/parity_triage.py`.

## Root number −1: no descent and no L-value can give rank 0

Let w(E) be the root number of E/Q, the sign in the functional equation of L(E, s).

1. If w(E) = −1, the functional equation gives L(E, 1) = −L(E, 1), so L(E, 1) = 0. The L-value
   route is closed.
2. For every prime p, the p^∞-Selmer rank of E (the corank of the p^∞-Selmer group, which is
   rank E(Q) plus the corank of the p-part of Sha) has the same parity as the analytic rank:
   this is the p-parity conjecture, proved for all elliptic curves over Q and all primes p by
   T. and V. Dokchitser [dokchitser2010, Theorem 1.4]. The analytic rank is odd when w(E) = −1,
   so the p^∞-Selmer rank is odd, hence at least 1.
3. A p^k-descent (2-descent, 4-descent, 8-descent, a 3-descent, and the Cassels–Tate pairing
   added to any of them) bounds rank E(Q) above by the rank of a finite Selmer group, which is at
   least the p^∞-Selmer rank. So every such bound is at least 1, for every p and k.

So for a curve with w(E) = −1, rank 0 could only hold if Sha(E) contained a copy of Q_p/Z_p for
every p, and no finite computation of these kinds can show it. Such a curve is dropped from the
rank-0 work queue; this is a theorem, not a failed run.

## Root number +1: what the numbers suggest (a hint, not a proof)

If w(E) = +1 and rank E(Q) = 0, the conjecture of Birch and Swinnerton-Dyer predicts
L(E, 1) = Ω · ∏c_p · |Sha| / |T|², with |Sha| ≥ 1 a square. So L(E, 1) would be at least the
"BSD floor" Ω · ∏c_p / |T|² (PARI's `ellbsd`). When a certified sum S, computed to an accuracy
much finer than this floor, is far smaller than it, the curve very likely has rank at least 2,
and more terms will not help. This is used only to order the work: it rests on the conjecture and
on the observed (unproved) accuracy of the short first-stage sum, and never settles or abandons a
fiber.

The short sum's accuracy was measured, not proved: on eight pair curves with conductor 10⁸ to
10¹⁰, the first-stage sum (rigorous tail bound 1) differed from a sum with tail bound 10⁻⁹ by
3 · 10⁻⁷ to 3 · 10⁻⁵ (Cycle 18). PARI's `ellanalyticrank` (numerical) gave analytic rank 2 on all
14 of the smallest-conductor curves checked.

## Consequences for the open fibers (Cycle 18)

`data/census/parity_triage_m101_150.csv` lists every curve of the 119 open fibers with
101 ≤ m ≤ 150 (eight curves each). The counts are in `reports/cycles/cycle-18.md`.
