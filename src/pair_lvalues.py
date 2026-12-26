"""L(E,1) test on the (U,V) and (U,W) pair curves of undecided fibers.

For a fiber (m, n) and a pair curve E_AB (see src/pair_census.py) with torsion of order 4,
L(E_AB, 1) != 0 implies rank 0 (Gross-Zagier, Kolyvagin, modularity), and then the
face-exclusion argument (docs/math/face-exclusion.md) rules the fiber out. Values come from
PARI's ellL1 without interval certification, so results are computational.

Input: the pair census CSV and the list of fibers still undecided. A curve is tested only
if its 2-descent lower bound is 0 and its root number is +1 (root number -1 forces odd rank).

Output: one CSV row per (fiber, pair), written as computed; an interrupted run resumes.

    PYTHONPATH=src python3 src/pair_lvalues.py data/census/pair_census_m101_150.csv undecided.csv out.csv
"""
import csv

from fiber_curves import (
    conductor,
    l_value,
    new_pari,
    pair_curve,
    read_fibers,
    run_resumable,
)

TIMEOUT_S = 600
FIELDS = ["m", "n", "pair", "conductor", "root_number", "L1", "L1_zero", "seconds"]


def work(job):
    m, n, pair = job
    pari = new_pari(stack=800 * 10**6)
    E = pair_curve(pari, m, n, pair)
    row = {"m": m, "n": n, "pair": pair, "conductor": conductor(pari, E), "root_number": int(pari.ellrootno(E)),
           "L1": "", "L1_zero": "", "seconds": ""}
    if row["root_number"] == 1:
        L, zero, dt = l_value(pari, E)
        row.update({"L1": L, "L1_zero": str(zero), "seconds": f"{dt:.1f}"})
    return row


def timed_out(job, reason):
    m, n, pair = job
    return {"m": m, "n": n, "pair": pair, "conductor": "", "root_number": "", "L1": reason,
            "L1_zero": "", "seconds": TIMEOUT_S}


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("pair_census_csv")
    ap.add_argument("undecided_csv")
    ap.add_argument("out_csv")
    ap.add_argument("--processes", type=int, default=2)
    args = ap.parse_args()
    undecided = set(read_fibers(args.undecided_csv))
    jobs = []
    with open(args.pair_census_csv, newline="") as f:
        for r in csv.DictReader(f):
            mn = (int(r["m"]), int(r["n"]))
            if mn in undecided:
                jobs += [(*mn, p) for p in ("uw", "uv") if r[f"{p}_rank_lower"] == "0" and r[f"{p}_torsion"] == "4"]
    jobs.sort(key=lambda j: (j[2] != "uw", j[0], j[1]))  # smaller conductors (uw) first
    run_resumable(jobs, ("m", "n", "pair"), work, args.out_csv, FIELDS, processes=args.processes, progress=50,
                  deadline=TIMEOUT_S, on_timeout=timed_out)
