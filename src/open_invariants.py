"""Invariants of every test curve on the fibers that are still open: the table that ranks next steps.

For each open fiber (m, n) and each curve whose rank 0 would exclude the fiber (docs/math/face-exclusion.md,
docs/math/covering-exclusions.md), this records the conductor, root number, rational torsion (and whether
it is the order the exclusion argument needs), and 2-descent rank bounds over the Q-isogeny class.
A curve with root number +1, the required torsion and conductor below 2^64 is a candidate for a
certified L-value (src/lcert); root number -1 means odd analytic rank, so no L-value can help.

    PYTHONPATH=src python3 src/open_invariants.py data/census/open_fibers_m101_150.csv OUT.csv [--processes 2]

With --jobs JOBS.csv (columns m, n, curve) and --effort K, it instead reruns PARI's ellrank with
search effort K (randomized, seed 1) on just those curves, to find points that settle "rank 0 or 2".

Resumable (src/fiber_curves.run_resumable): rows already in OUT.csv are skipped.
"""
import argparse
import csv

from covering_census import covering_ell_curve, isogeny_class_bounds
from fiber_curves import new_pari, pair_curve, rank_bounds, run_resumable

# curve -> rational torsion order the exclusion argument needs on that exact curve
REQUIRED_TORSION = {"uv": 4, "uw": 4, "vw": 4, "e_plus": 8, "e_minus": 8, "e_tr": 4, "e_tr_m1": 4}
CURVES = tuple(REQUIRED_TORSION)
FIELDS = ["m", "n", "curve", "required_torsion", "torsion", "conductor", "root_number",
          "iso_size", "rank_lower", "rank_upper", "lcert_candidate"]
SECONDS = 30
EFFORT_FIELDS = ["m", "n", "curve", "effort", "seconds_limit", "rank_lower", "rank_upper"]


def curve(pari, m, n, name):
    if name in ("uv", "uw", "vw"):
        return pair_curve(pari, m, n, name)
    return covering_ell_curve(pari, m, n, name)


def work(job):
    m, n, name = job
    pari = new_pari()
    E = curve(pari, m, n, name)
    tors = int(pari.elltors(E)[0])
    N = int(pari.ellglobalred(E)[0])
    w = int(pari.ellrootno(E))
    size, lows, ups = isogeny_class_bounds(pari, E, SECONDS)
    lo = max(lows)
    up = min((u for u in ups if u >= 0), default=-1)
    return {
        "m": m, "n": n, "curve": name, "required_torsion": REQUIRED_TORSION[name], "torsion": tors,
        "conductor": N, "root_number": w, "iso_size": size, "rank_lower": lo, "rank_upper": up,
        "lcert_candidate": bool(w == 1 and tors == REQUIRED_TORSION[name] and N < 2**64 and up != 0),
    }


def work_effort(job, effort, seconds):
    m, n, name = job
    pari = new_pari()
    lo, up = rank_bounds(pari, curve(pari, m, n, name), seconds=seconds, effort=effort)
    return {"m": m, "n": n, "curve": name, "effort": effort, "seconds_limit": seconds,
            "rank_lower": lo, "rank_upper": up}


def main():
    from fiber_curves import (
        add_curve_filter_args,
        add_run_control_args,
        apply_common_filters,
        default_processes,
        parse_args_with_config,
        run_control_kwargs,
    )

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("fibers_csv")
    ap.add_argument("out_csv")
    ap.add_argument("--processes", type=int, default=0,
                    help="worker count (0 = auto from CPU and available RAM)")
    ap.add_argument("--jobs", help="CSV with m, n, curve: rerun ellrank with --effort on these only")
    ap.add_argument("--effort", type=int, default=3)
    ap.add_argument("--seconds", type=int, default=600)
    ap.add_argument("--open", dest="open_csv", default=None,
                    help="keep only fibers listed as open in this (m,n) or fiber_status CSV")
    ap.add_argument("--deadline", type=int, default=None,
                    help="per-job deadline in seconds (passed to run_resumable)")
    add_curve_filter_args(ap)
    add_run_control_args(ap)
    args = parse_args_with_config(ap)
    procs = default_processes(args.processes)
    rck = run_control_kwargs(args)
    if args.jobs:
        from functools import partial
        with open(args.jobs, newline="") as f:
            jobs = [(int(r["m"]), int(r["n"]), r["curve"]) for r in csv.DictReader(f)]
        bad = [j for j in jobs if j[2] not in CURVES]
        if bad:
            raise ValueError(f"unknown curve in jobs list: {bad[:3]}")
        jobs = apply_common_filters(
            jobs, open_csv=args.open_csv, m_range=args.m_range,
            only_curves=args.only_curves, exclude_curves=args.exclude_curves, limit=args.limit,
        )
        run_resumable(jobs, ("m", "n", "curve"), partial(work_effort, effort=args.effort, seconds=args.seconds),
                      args.out_csv, EFFORT_FIELDS, processes=procs, progress=10,
                      deadline=args.deadline or (args.seconds + 120), **rck)
        return
    with open(args.fibers_csv, newline="") as f:
        fibs = [(int(r["m"]), int(r["n"])) for r in csv.DictReader(f)]
    jobs = apply_common_filters(
        [(m, n, c) for m, n in fibs for c in CURVES],
        open_csv=args.open_csv, m_range=args.m_range,
        only_curves=args.only_curves, exclude_curves=args.exclude_curves, limit=args.limit,
    )
    run_resumable(jobs, ("m", "n", "curve"), work, args.out_csv, FIELDS, processes=procs,
                  progress=50, deadline=args.deadline or (20 * SECONDS * 8), **rck)


if __name__ == "__main__":
    main()
