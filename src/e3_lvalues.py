"""L-value test for E3 fibers.

For each fiber listed in an input census CSV (columns m, n, torsion, rank_lower, rank_upper,
conductor) that matches the chosen selection, compute L(E3, 1) numerically with PARI.

Why this settles rank: if L(E, 1) != 0 then E(Q) has rank 0. This is a theorem
(Gross-Zagier and Kolyvagin, with the modularity of elliptic curves over Q); it does not
depend on BSD or GRH. Here L(E, 1) is evaluated numerically to 38 significant digits
without certified interval error bounds, so results are tagged COMPUTATIONAL.

Consistency check recorded for every curve: the analytic order of Sha,
L(E,1) / (Omega * Tamagawa / torsion^2), which BSD predicts is a perfect square.

Selections:
  ambiguous  torsion 4, rank_lower 0, rank_upper > 0   (2-descent could not decide)
  rank0      torsion 4, rank_lower 0, rank_upper 0     (independent check of 2-descent)

    PYTHONPATH=src python3 src/e3_lvalues.py data/fiber_census_m101_150.csv ambiguous out.csv

Output is written row by row and the run resumes from an existing output file.
"""
import csv

from fiber_curves import conductor, l_value, new_pari, pair_curve, run_resumable

SELECT = {
    "ambiguous": lambda r: r["torsion"] == 4 and r["rank_lower"] == 0 and r["rank_upper"] > 0,
    "rank0": lambda r: r["torsion"] == 4 and r["rank_lower"] == 0 and r["rank_upper"] == 0,
}
FIELDS = ["m", "n", "conductor", "root_number", "torsion", "L1", "L1_zero", "sha_an", "seconds"]


def work(mn):
    pari = new_pari()
    E = pair_curve(pari, *mn, "vw")
    L, zero, dt = l_value(pari, E)
    sha = "" if zero else round(float(pari(L)) / float(pari.ellbsd(E)), 8)
    return {"m": mn[0], "n": mn[1], "conductor": conductor(pari, E), "root_number": int(pari.ellrootno(E)),
            "torsion": int(pari.elltors(E)[0]), "L1": L, "L1_zero": zero, "sha_an": sha, "seconds": round(dt, 2)}


def _prescreen_one(item):
    mn, effort, seconds = item
    from isogeny_rank import isogeny_rank_prescreen

    pari = new_pari()
    E = pari.ellminimalmodel(pair_curve(pari, *mn, "vw"))
    lo, _ = isogeny_rank_prescreen(pari, E, effort=effort, seconds=seconds)
    return mn, lo


if __name__ == "__main__":
    import argparse
    from concurrent.futures import ProcessPoolExecutor

    from fiber_curves import (
        add_run_control_args,
        apply_common_filters,
        default_processes,
    )

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("census_csv")
    ap.add_argument("selection", choices=sorted(SELECT))
    ap.add_argument("out_csv")
    ap.add_argument("--processes", type=int, default=0,
                    help="worker count (0 = auto from CPU and available RAM)")
    ap.add_argument("--open", dest="open_csv", default=None,
                    help="keep only fibers listed as open in this (m,n) or fiber_status CSV")
    ap.add_argument("--max-conductor", type=int, default=None,
                    help="skip curves whose conductor exceeds this bound")
    ap.add_argument("--prescreen", action="store_true",
                    help="drop curves with proved rank >= 1 (L(E,1)=0) before running ellL1")
    ap.add_argument("--prescreen-effort", type=int, default=1,
                    help="ellrank effort level for --prescreen (default: 1)")
    ap.add_argument("--deadline", type=int, default=None,
                    help="per-job deadline in seconds (passed to run_resumable)")
    add_run_control_args(ap)
    args = ap.parse_args()
    procs = default_processes(args.processes)
    with open(args.census_csv, newline="") as f:
        rows = [{k: int(v) for k, v in r.items()} for r in csv.DictReader(f)]
    chosen = [
        (r["m"], r["n"])
        for r in sorted(rows, key=lambda r: r["conductor"])
        if SELECT[args.selection](r)
        and (args.max_conductor is None or r["conductor"] <= args.max_conductor)
    ]
    chosen = apply_common_filters(chosen, open_csv=args.open_csv, m_range=args.m_range, limit=args.limit)
    if args.prescreen and chosen and not args.dry_run:
        with ProcessPoolExecutor(max_workers=procs) as ex:
            kept = [mn for mn, lo in ex.map(
                _prescreen_one, [(mn, args.prescreen_effort, 15) for mn in chosen]
            ) if lo < 1]
        print(f"prescreen (effort={args.prescreen_effort}, processes={procs}): "
              f"skipped {len(chosen) - len(kept)}/{len(chosen)} rank>=1 curves", flush=True)
        chosen = kept
    run_resumable(chosen, ("m", "n"), work, args.out_csv, FIELDS, processes=procs,
                  deadline=args.deadline,
                  time_budget=args.time_budget * 60 if args.time_budget is not None else None,
                  dry_run=args.dry_run, retry_failed=args.retry_failed)
