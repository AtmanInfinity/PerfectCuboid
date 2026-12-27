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


def _prescreen_one(item):
    j, effort, seconds = item
    from isogeny_rank import isogeny_rank_prescreen

    m, n, pair = j
    pari = new_pari()
    E = pari.ellminimalmodel(pair_curve(pari, m, n, pair))
    lo, _ = isogeny_rank_prescreen(pari, E, effort=effort, seconds=seconds)
    return j, lo


if __name__ == "__main__":
    import argparse
    import os
    from concurrent.futures import ProcessPoolExecutor

    from fiber_curves import (
        add_curve_filter_args,
        add_run_control_args,
        apply_common_filters,
        default_processes,
        parse_args_with_config,
        run_control_kwargs,
    )

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("pair_census_csv")
    ap.add_argument("undecided_csv")
    ap.add_argument("out_csv")
    ap.add_argument("--processes", type=int, default=0,
                    help="worker count (0 = auto from CPU and available RAM)")
    ap.add_argument("--deadline", type=int, default=TIMEOUT_S,
                    help=f"per-job deadline in seconds (default: {TIMEOUT_S})")
    ap.add_argument("--skip-settled", action="store_true",
                    help="skip the other pair curve once one has L1_zero=False in out_csv")
    ap.add_argument("--cheapest-first", action="store_true",
                    help="order jobs by ascending conductor from pair_census_csv")
    ap.add_argument("--max-conductor", type=int, default=None,
                    help="skip curves whose conductor exceeds this bound")
    ap.add_argument("--open", dest="open_csv", default=None,
                    help="further restrict to fibers open in this (m,n) or fiber_status CSV")
    ap.add_argument("--prescreen", action="store_true",
                    help="drop curves with proved rank >= 1 (L(E,1)=0) before running ellL1")
    ap.add_argument("--prescreen-effort", type=int, default=1,
                    help="ellrank effort level for --prescreen (default: 1)")
    ap.add_argument("--memory-gb", type=float, default=None,
                    help="limit concurrent jobs by estimated RAM (~1.0 GB per PARI ellL1 worker)")
    add_curve_filter_args(ap)
    add_run_control_args(ap)
    args = parse_args_with_config(ap)
    procs = default_processes(args.processes, mem_per_worker_gb=1.0)
    undecided = set(apply_common_filters(read_fibers(args.undecided_csv), open_csv=args.open_csv, m_range=args.m_range))
    jobs = []
    conds = {}
    with open(args.pair_census_csv, newline="") as f:
        for r in csv.DictReader(f):
            mn = (int(r["m"]), int(r["n"]))
            if mn in undecided:
                for p in ("uw", "uv"):
                    if r[f"{p}_rank_lower"] == "0" and r[f"{p}_torsion"] == "4":
                        c = r.get(f"{p}_conductor", "")
                        cv = int(c) if c.isdigit() else 10**40
                        if args.max_conductor is not None and cv > args.max_conductor:
                            continue
                        j = (*mn, p)
                        jobs.append(j)
                        conds[j] = cv
    if args.cheapest_first:
        jobs.sort(key=lambda j: (conds[j], j))
    else:
        jobs.sort(key=lambda j: (j[2] != "uw", j[0], j[1]))  # smaller conductors (uw) first
    jobs = apply_common_filters(
        jobs, only_curves=args.only_curves, exclude_curves=args.exclude_curves, limit=args.limit,
    )
    if args.prescreen and jobs and not args.dry_run:
        with ProcessPoolExecutor(max_workers=procs) as ex:
            kept = [j for j, lo in ex.map(
                _prescreen_one, [(j, args.prescreen_effort, 15) for j in jobs]
            ) if lo < 1]
        print(f"prescreen (effort={args.prescreen_effort}, processes={procs}): "
              f"skipped {len(jobs) - len(kept)}/{len(jobs)} rank>=1 curves", flush=True)
        jobs = kept

    def _settled():
        if not os.path.exists(args.out_csv):
            return set()
        with open(args.out_csv, newline="") as f:
            return {(int(r["m"]), int(r["n"])) for r in csv.DictReader(f)
                    if r.get("L1_zero") in ("False", "false", "0")}

    def skip(job):
        if args.skip_settled and (job[0], job[1]) in _settled():
            return "fiber already has L(E,1) != 0"
        return None

    weight = (lambda _j: 1.0) if args.memory_gb else None
    run_resumable(jobs, ("m", "n", "pair"), work, args.out_csv, FIELDS, processes=procs,
                  progress=50, deadline=args.deadline, on_timeout=timed_out,
                  skip=skip if args.skip_settled else None, weight=weight, capacity=args.memory_gb,
                  **run_control_kwargs(args))
