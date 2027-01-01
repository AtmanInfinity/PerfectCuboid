# Curve triage order

Before a long search or a certificate on an elliptic curve, run the cheap checks that can make it
unnecessary, in this order ([`tools/curve_preflight.py`](../../tools/curve_preflight.py) runs them).
Each rule below comes from effort that a cheaper check would have saved.

1. **Root number.** If it is −1, the 2^∞-Selmer rank is odd (the p-parity theorem for p = 2), so no
   descent can prove rank 0. Spend nothing on rank-0 routes for that curve.
2. **Catalog twist.** If the minimal quadratic twist has conductor within Cremona's tables or the
   LMFDB, look it up first ([`tools/catalog_twist_check.py`](../../tools/catalog_twist_check.py)).
3. **The whole isogeny class with `ellrank`.** Rank is an isogeny invariant. A non-torsion point on any
   member gives rank ≥ 1 for every member; then L(E, 1) = 0 (by Gross–Zagier–Kolyvagin, rank 0
   would follow from L(E, 1) ≠ 0), so a rank-0 proof or an L-value certificate cannot succeed. Run this
   before any L-value sum: on 2026-12-31 a 7.1 · 10⁹-term certificate for the curve `e_minus` of
   (199, 138) was prepared and started before this check showed a point on an isogenous curve.
4. **Search the easiest member of the class.** The product of the canonical height of a generator and
   `ellbsd` is the same across the class, so the member with the largest `ellbsd` has the smallest
   predicted generator. On 2026-12-31 it was about 8 times smaller than on the curve that the searches
   had been using for (190, 1) and (199, 138).
5. **Target the right quotients.** Covering quadratic Chabauty needs generators on the two rank-1
   quotients of one family. Points found on rank-2 quotients do not help it; list the rank-1 targets
   before sending out point searches (on 2026-12-31 most of about 100 new generators landed on rank-2
   quotients).
6. **Memory before Heegner points.** `ellheegner` keeps its coefficient table in memory; it overflowed a
   3 GB stack at conductor about 5 · 10¹⁴ (and `ellheegnertwist` 8 GB). Its memory grows roughly with
   √N, so it is out of reach for conductors near 10¹⁸ on one machine.
