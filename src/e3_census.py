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

    python3 src/e3_census.py 2 100 data/fiber_census_m2_100.csv

Requires PARI/GP through cypari2 (tested with cypari2 2.2.9 / PARI 2.17).
"""
import csv
import os
import sys
import time
from math import gcd

import cypari2

pari = cypari2.Pari()
pari.allocatemem(2 * 10**9)

TIMEOUT_S = 30  # per-curve limit for ellrank; a timeout is recorded as rank bounds -1, -1


def e3(m: int, n: int):
    U, V, W = m * m - n * n, 2 * m * n, m * m + n * n
    c4, c2, c0 = V**2 * W**2, 4 * U**2 * (V**2 + W**2), 16 * U**4
    return pari.ellminimalmodel(pari(f"ellinit(ellfromeqn(y^2 - ({c4}*x^4 + {c2}*x^2 + {c0})))"))


def fibers(m1: int, m2: int):
    return [(m, n) for m in range(m1, m2 + 1) for n in range(1, m) if gcd(m, n) == 1 and (m - n) % 2 == 1]


def main(m1: int, m2: int, out: str) -> None:
    done = set()
    if os.path.exists(out):
        with open(out, newline="") as f:
            done = {(int(r["m"]), int(r["n"])) for r in csv.DictReader(f)}
    todo = [mn for mn in fibers(m1, m2) if mn not in done]
    print(f"{len(fibers(m1, m2))} admissible fibers, {len(done)} done, {len(todo)} to do", flush=True)
    fields = ["m", "n", "torsion", "rank_lower", "rank_upper", "conductor"]
    new = not os.path.exists(out)
    t0 = time.time()
    with open(out, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        if new:
            w.writeheader()
        for i, (m, n) in enumerate(todo):
            E = e3(m, n)
            pari.setrand(1)  # ellrank's point search is randomized; a fixed seed makes reruns identical
            r = pari(f"iferr(alarm({TIMEOUT_S}, ellrank({E})), e, [-1,-1])")
            w.writerow({"m": m, "n": n, "torsion": int(pari.elltors(E)[0]), "rank_lower": int(r[0]),
                        "rank_upper": int(r[1]), "conductor": int(pari.ellglobalred(E)[0])})
            f.flush()
            if i % 500 == 0:
                print(f"{i} {m},{n} {time.time() - t0:.0f}s", flush=True)
    print("finished", flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]), sys.argv[3])
