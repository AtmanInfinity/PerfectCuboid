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

## Running the search

These rules come from the same night's runs, reported by each agent that ran them.

7. **Raise limits only after triage.** Twelve eclib searches at second-descent limit 14 timed out
   on curves that the checks above would have set aside; triage the whole class before raising any
   limit.
8. **Keep every raw log, and read it even when the run times out.** `mwrank` prints each point of
   infinite order it finds (`Curve E Point [...]`, on its own model `[0, c, 0, d, 0]`) long before its
   final `Generator` lines; on four curves a run timed out after printing such points. Parse those
   lines and move them to the minimal model ([`tools/intake_points.py`](../../tools/intake_points.py)).
9. **Check independence before saturation.** Two points with height ratio 1.000000 (a height-matrix
   determinant near 10⁻³⁶) overflowed PARI in `ellsaturation`; check `matdet(ellheightmatrix)` first.
10. **Resume by content, not by position.** Callers listed the same candidates in different orders,
    so resuming by index skipped or repeated work. Key each finished item by a fingerprint of its input
    (the quartic's coefficients), and check known anchors when resuming.
11. **Cache with complete keys.** Cached generators and proved residue disks matched exactly on fixed
    controls and were much faster warm, but a cache is safe only when its key holds every input and
    the precision, and its lifetime is bounded.
12. **Stop processes by number.** `pkill -f` inside a shell command whose own text contains the
    pattern matches itself; record process ids and stop them by id.
13. **Cap each job's memory and keep jobs apart.** Give each long job its own process with a memory
    cap (`ulimit -v`) sized to the machine, so one overflow cannot end the others.
14. **List what is running before restarting anything.** On 2027-01-01 a memory-pressure notice
    ended one shared session, and the searches running in their own processes were taken for lost
    and started again; they had survived, and the copies ran beside them for two hours on four
    cores. Check the machine's list of running jobs first, and restart only what is gone.
