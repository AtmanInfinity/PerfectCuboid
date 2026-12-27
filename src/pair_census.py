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


def work(mn, stop_on_exclude=False, skip_vw=False):
    pari = new_pari()
    row = {"m": mn[0], "n": mn[1]}
    excluded, flag = [], []
    done = False
    for name in PAIRS:
        if (skip_vw and name == "vw") or (stop_on_exclude and done):
            for k in ("torsion", "rank_lower", "rank_upper", "conductor"):
                row[f"{name}_{k}"] = ""
            continue
        E = pair_curve(pari, *mn, name)
        lo, up = rank_bounds(pari, E, TIMEOUT_S)
        tors = int(pari.elltors(E)[0])
        row.update({f"{name}_torsion": tors, f"{name}_rank_lower": lo, f"{name}_rank_upper": up,
                    f"{name}_conductor": conductor(pari, E)})
        if up == 0:
            if tors == 4:
                excluded.append(name)
                done = True
            else:
                flag.append(name)
    row["excluded_by"] = " ".join(excluded)
    row["flag_extra_torsion"] = " ".join(flag)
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
    ap.add_argument("m1", type=int)
    ap.add_argument("m2", type=int)
    ap.add_argument("out_csv")
    ap.add_argument("fibers_csv", nargs="?")
    ap.add_argument("--processes", type=int, default=0,
                    help="worker count (0 = auto from CPU and available RAM)")
    ap.add_argument("--stop-on-exclude", action="store_true",
                    help="skip remaining pairs on a fiber once an earlier pair excludes it")
    ap.add_argument("--skip-vw", action="store_true",
                    help="skip vw (identical to e3_census.py)")
    ap.add_argument("--open", dest="open_csv", default=None,
                    help="keep only fibers listed as open in this (m,n) or fiber_status CSV")
    ap.add_argument("--deadline", type=int, default=None,
                    help="per-job deadline in seconds (passed to run_resumable)")
    add_run_control_args(ap)
    args = ap.parse_args()
    jobs = fibers(args.m1, args.m2)
    if args.fibers_csv:
        keep = set(read_fibers(args.fibers_csv))
        jobs = [j for j in jobs if j in keep]
    jobs = apply_common_filters(jobs, open_csv=args.open_csv, m_range=args.m_range, limit=args.limit)
    run_resumable(jobs, ("m", "n"),
                  partial(work, stop_on_exclude=args.stop_on_exclude, skip_vw=args.skip_vw),
                  args.out_csv, FIELDS, processes=default_processes(args.processes),
                  progress=250, deadline=args.deadline,
                  time_budget=args.time_budget * 60 if args.time_budget is not None else None,
                  dry_run=args.dry_run, retry_failed=args.retry_failed)
