"""Three-curve census of fibers for the perfect cuboid problem.

For every admissible fiber with M1 <= m <= M2, compute PARI's ellrank bounds (fixed seed, time
limit), torsion order and conductor of the three pair curves E_UV, E_UW, E_VW
(src/fiber_curves.py). A fiber is recorded as excluded by a pair curve with rank upper bound 0 and
torsion of order 4; the argument is in docs/math/face-exclusion.md. Rank 0 with larger torsion is
flagged for a separate check.

Output: one CSV row per fiber, written as computed; an interrupted run resumes.

    PYTHONPATH=src python3 src/pair_census.py 101 150 data/census/pair_census_m101_150.csv

An optional fourth argument, a CSV with columns m, n, restricts the run to those fibers (for
example a random sample used to time a new range before running all of it).
"""
import sys

from fiber_curves import (
    PAIRS,
    conductor,
    fibers,
    new_pari,
    pair_curve,
    rank_bounds,
    read_fibers,
    run_resumable,
)

TIMEOUT_S = 60
FIELDS = ["m", "n"] + [f"{p}_{k}" for p in PAIRS for k in ("torsion", "rank_lower", "rank_upper", "conductor")] \
    + ["excluded_by", "flag_extra_torsion"]


def work(mn):
    pari = new_pari()
    row = {"m": mn[0], "n": mn[1]}
    excluded, flag = [], []
    for name in PAIRS:
        E = pair_curve(pari, *mn, name)
        lo, up = rank_bounds(pari, E, TIMEOUT_S)
        tors = int(pari.elltors(E)[0])
        row.update({f"{name}_torsion": tors, f"{name}_rank_lower": lo, f"{name}_rank_upper": up,
                    f"{name}_conductor": conductor(pari, E)})
        if up == 0:
            (excluded if tors == 4 else flag).append(name)
    row["excluded_by"] = " ".join(excluded)
    row["flag_extra_torsion"] = " ".join(flag)
    return row


if __name__ == "__main__":
    jobs = fibers(int(sys.argv[1]), int(sys.argv[2]))
    if len(sys.argv) > 4:
        keep = set(read_fibers(sys.argv[4]))
        jobs = [j for j in jobs if j in keep]
    run_resumable(jobs, ("m", "n"), work, sys.argv[3], FIELDS, processes=2, progress=250)
