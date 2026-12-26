"""Rank 0 by 2-descent on the isogeny class of a factor curve.

Rank is the same for isogenous curves, so if PARI's 2-descent gives rank upper bound 0 on any
curve isogenous to E, then E has rank 0. This often works when the 2-descent on E itself is
blocked (Sha[2] or 2-torsion effects), and takes about a second per curve.

Candidates: the pair curves E_UV, E_UW with torsion of order 4, and E_2b with no torsion point
whose X is a nonzero square (the exclusion conditions of docs/math/face-exclusion.md), on fibers
listed in the input file. The fiber condition (torsion, square X) is checked on the curve itself;
only the rank comes from the isogeny class.

Output: one CSV row per candidate curve, written as computed; an interrupted run resumes.

    PYTHONPATH=src python3 src/isogeny_rank.py fibers.csv pair_census.csv e2_census.csv out.csv
"""
import csv

from fiber_curves import (
    e2_curve,
    new_pari,
    pair_curve,
    rank_bounds,
    read_fibers,
    run_resumable,
)

TIMEOUT_S = 60
FIELDS = ["m", "n", "curve", "class_size", "upper_bounds", "rank0"]


def isogeny_class(pari, E):
    """All curves isogenous to E over Q (E included), as ell structures."""
    return list(pari("(E)->apply(c->ellinit(c), ellisomat(E,,1)[1])")(E))


def class_rank_bounds(pari, E, seconds=TIMEOUT_S):
    """2-descent upper bounds on every curve of the isogeny class of E (-1 = timeout)."""
    return [rank_bounds(pari, Ec, seconds)[1] for Ec in isogeny_class(pari, E)]


def candidates(fibers, pair_census, e2_census):
    """(m, n, curve) for curves meeting the torsion condition and not already rank 0 by 2-descent."""
    want = set(fibers)
    out = []
    with open(pair_census, newline="") as f:
        for r in csv.DictReader(f):
            mn = (int(r["m"]), int(r["n"]))
            if mn in want:
                out += [(*mn, p) for p in ("uv", "uw") if r[f"{p}_torsion"] == "4" and r[f"{p}_rank_upper"] != "0"]
    with open(e2_census, newline="") as f:
        for r in csv.DictReader(f):
            mn = (int(r["m"]), int(r["n"]))
            if mn in want and not r["e2b_square_torsion_x"] and r["e2b_rank_upper"] != "0":
                out.append((*mn, "e2b"))
    return sorted(out)


def work(job):
    m, n, curve = job
    pari = new_pari()
    E = e2_curve(pari, m, n, "e2b") if curve == "e2b" else pair_curve(pari, m, n, curve)
    ups = class_rank_bounds(pari, E)
    return {"m": m, "n": n, "curve": curve, "class_size": len(ups), "upper_bounds": " ".join(map(str, ups)),
            "rank0": 0 in ups}


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("fibers_csv")
    ap.add_argument("pair_census")
    ap.add_argument("e2_census")
    ap.add_argument("out_csv")
    ap.add_argument("--processes", type=int, default=2)
    args = ap.parse_args()
    jobs = candidates(read_fibers(args.fibers_csv), args.pair_census, args.e2_census)
    run_resumable(jobs, ("m", "n", "curve"), work, args.out_csv, FIELDS, processes=args.processes, progress=100)
