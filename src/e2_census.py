"""Census of the curves E_2a and E_2b (elliptic quotients of the genus-2 curve of a fiber).

For each listed fiber, compute PARI's ellrank bounds, the torsion points and the conductor of
E_2a and E_2b (src/fiber_curves.py). A fiber is recorded as excluded when a curve has rank upper
bound 0 and no torsion point with X a nonzero rational square; the argument is in
docs/math/face-exclusion.md.

Output: one CSV row per fiber, written as computed; an interrupted run resumes.

    PYTHONPATH=src python3 src/e2_census.py fibers.csv out.csv
"""
from fiber_curves import (
    conductor,
    e2_curve,
    new_pari,
    rank_bounds,
    read_fibers,
    run_resumable,
)

TIMEOUT_S = 60
CURVES = ("e2a", "e2b")
FIELDS = ["m", "n"] + [f"{c}_{k}" for c in CURVES for k in
                       ("torsion", "rank_lower", "rank_upper", "conductor", "square_torsion_x")] + ["excluded_by"]


def torsion_points(pari, E):
    t = pari.elltors(E)
    pts = [[0]]
    for g, o in zip(list(t[2]), [int(o) for o in t[1]]):
        new = []
        for p in pts:
            q = p
            for _ in range(o):
                new.append(q)
                q = pari.elladd(E, q, g)
        pts = new
    return int(t[0]), pts


def work(mn, e2b_only=False):
    pari = new_pari()
    row = {"m": mn[0], "n": mn[1]}
    excluded = []
    for name in CURVES:
        if e2b_only and name == "e2a":
            for k in ("torsion", "rank_lower", "rank_upper", "conductor", "square_torsion_x"):
                row[f"{name}_{k}"] = ""
            continue
        E = e2_curve(pari, *mn, name)
        lo, up = rank_bounds(pari, E, TIMEOUT_S)
        order, pts = torsion_points(pari, E)
        sq = [str(P[0]) for P in pts if len(P) == 2 and P[0] != 0 and bool(pari.issquare(P[0]))]
        row.update({f"{name}_torsion": order, f"{name}_rank_lower": lo, f"{name}_rank_upper": up,
                    f"{name}_conductor": conductor(pari, E), f"{name}_square_torsion_x": " ".join(sq)})
        if up == 0 and not sq:
            excluded.append(name)
    row["excluded_by"] = " ".join(excluded)
    return row


if __name__ == "__main__":
    import argparse
    from functools import partial

    from fiber_curves import (
        add_run_control_args,
        apply_common_filters,
        default_processes,
    )

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("fibers_csv")
    ap.add_argument("out_csv")
    ap.add_argument("--processes", type=int, default=0,
                    help="worker count (0 = auto from CPU and available RAM)")
    ap.add_argument("--e2b-only", action="store_true",
                    help="skip e2a (which has 0 exclusions across m <= 250) and evaluate only e2b")
    ap.add_argument("--open", dest="open_csv", default=None,
                    help="keep only fibers listed as open in this (m,n) or fiber_status CSV")
    ap.add_argument("--deadline", type=int, default=None,
                    help="per-job deadline in seconds (passed to run_resumable)")
    add_run_control_args(ap)
    args = ap.parse_args()
    jobs = apply_common_filters(
        read_fibers(args.fibers_csv),
        open_csv=args.open_csv, m_range=args.m_range, limit=args.limit,
    )
    run_resumable(jobs, ("m", "n"), partial(work, e2b_only=args.e2b_only),
                  args.out_csv, FIELDS, processes=default_processes(args.processes),
                  deadline=args.deadline,
                  time_budget=args.time_budget * 60 if args.time_budget is not None else None,
                  dry_run=args.dry_run, retry_failed=args.retry_failed)
