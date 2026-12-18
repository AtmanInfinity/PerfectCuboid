"""Fiber census for the elliptic quotient E3 (Peschmann, arXiv:2604.28072).

For every admissible fiber (m, n) -- coprime, m > n >= 1, m - n odd -- with M1 <= m <= M2,
build the curve

    E3:  y^2 = (V^2 w^2 + 4U^2)(W^2 w^2 + 4U^2),   U = m^2 - n^2, V = 2mn, W = m^2 + n^2,

take its minimal model, and record its rational torsion order, PARI's ellrank lower and
upper bounds, and its conductor. A fiber with torsion of order 4 and rank 0 contains no
perfect cuboid (Peschmann's torsion-intersection argument).

The rank upper bound comes from descent and does not depend on chance. The lower bound
comes from a randomized search for points; the seed is fixed so that reruns agree. Without
a fixed seed, a rerun can report a lower bound of 2 where an earlier run reported 0 (this
happened for 6 of 4,582 fibers; it never changes which fibers are ruled out).

Output: one CSV row per fiber, written as it is computed, so an interrupted run resumes
where it stopped.

    PYTHONPATH=src python3 src/e3_census.py 2 100 data/fiber_census_m2_100.csv

Requires PARI/GP through cypari2 (tested with cypari2 2.2.9 / PARI 2.17).
"""
import sys

from fiber_curves import (
    conductor,
    fibers,
    new_pari,
    pair_curve,
    rank_bounds,
    run_resumable,
)

TIMEOUT_S = 30  # per-curve limit for ellrank; a timeout is recorded as rank bounds -1, -1
FIELDS = ["m", "n", "torsion", "rank_lower", "rank_upper", "conductor"]


def work(mn):
    pari = new_pari()
    E = pair_curve(pari, *mn, "vw")  # E3 is the Jacobian of the (V, W) pair quartic
    lo, up = rank_bounds(pari, E, TIMEOUT_S)
    return {"m": mn[0], "n": mn[1], "torsion": int(pari.elltors(E)[0]), "rank_lower": lo,
            "rank_upper": up, "conductor": conductor(pari, E)}


if __name__ == "__main__":
    run_resumable(fibers(int(sys.argv[1]), int(sys.argv[2])), ("m", "n"), work, sys.argv[3], FIELDS, progress=500)
