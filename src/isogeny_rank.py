"""Rank 0 by 2-descent on the isogeny class of a factor curve.

Rank is the same for isogenous curves, so if PARI's 2-descent gives rank upper bound 0 on any
curve isogenous to E, then E has rank 0. This often works when the 2-descent on E itself is
blocked (Sha[2] or 2-torsion effects), and takes about a second per curve.

Candidates: the pair curves E_UV, E_UW and E_VW (= E_3) with torsion of order 4, and E_2b with no torsion point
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


def class_rank_bounds(pari, E, seconds=TIMEOUT_S, stop_on_zero=False):
    """2-descent upper bounds on every curve of the isogeny class of E (-1 = timeout).

    When stop_on_zero=True, stop as soon as any isogenous curve achieves upper bound 0."""
    ups = []
    for Ec in isogeny_class(pari, E):
        up = rank_bounds(pari, Ec, seconds)[1]
        ups.append(up)
        if stop_on_zero and up == 0:
            break
    return ups


def isogeny_rank_prescreen(pari, E, effort=1, seconds=15):
    """Fast (lower, upper) rank bound across the Q-isogeny class of E with early exit.

    Stops as soon as any isogenous curve proves rank >= 1 (lower >= 1, implying L(E, 1) = 0)
    or rank == 0 (upper == 0). Returns (best_lower, best_upper), with -1 if no finite upper
    bound finished before timeout."""
    best_lo, best_hi = 0, None
    for Ec in isogeny_class(pari, E):
        lo, up = rank_bounds(pari, Ec, seconds, effort=effort)
        if lo >= 0 and lo > best_lo:
            best_lo = lo
        if up >= 0 and (best_hi is None or up < best_hi):
            best_hi = up
        if best_lo >= 1 or best_hi == 0:
            break
    return best_lo, -1 if best_hi is None else best_hi


def candidates(fibers, pair_census, e2_census):
    """(m, n, curve) for curves meeting the torsion condition and not already rank 0 by 2-descent."""
    want = set(fibers)
    out = []
    with open(pair_census, newline="") as f:
        for r in csv.DictReader(f):
            mn = (int(r["m"]), int(r["n"]))
            if mn in want:
                out += [(*mn, p) for p in ("uv", "uw", "vw") if r[f"{p}_torsion"] == "4" and r[f"{p}_rank_upper"] != "0"]
    with open(e2_census, newline="") as f:
        for r in csv.DictReader(f):
            mn = (int(r["m"]), int(r["n"]))
            if mn in want and not r["e2b_square_torsion_x"] and r["e2b_rank_upper"] != "0":
                out.append((*mn, "e2b"))
    return sorted(out)


def work(job, stop_on_zero=False):
    m, n, curve = job
    pari = new_pari()
    E = e2_curve(pari, m, n, "e2b") if curve == "e2b" else pair_curve(pari, m, n, curve)
    ups = class_rank_bounds(pari, E, stop_on_zero=stop_on_zero)
    return {"m": m, "n": n, "curve": curve, "class_size": len(ups), "upper_bounds": " ".join(map(str, ups)),
            "rank0": 0 in ups}


if __name__ == "__main__":
    import argparse
    import os
    from functools import partial

    from fiber_curves import (
        add_curve_filter_args,
        add_run_control_args,
        apply_common_filters,
        default_processes,
        parse_args_with_config,
        run_control_kwargs,
        write_open_fibers,
    )

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("fibers_csv")
    ap.add_argument("pair_census")
    ap.add_argument("e2_census")
    ap.add_argument("out_csv")
    ap.add_argument("--processes", type=int, default=0,
                    help="worker count (0 = auto from CPU and available RAM)")
    ap.add_argument("--stop-on-zero", action="store_true",
                    help="stop scanning an isogeny class once a curve reaches upper bound 0")
    ap.add_argument("--skip-settled", action="store_true",
                    help="skip remaining curves of fibers that already reached rank0=True in out_csv")
    ap.add_argument("--open", dest="open_csv", default=None,
                    help="keep only fibers listed as open in this (m,n) or fiber_status CSV")
    ap.add_argument("--deadline", type=int, default=None,
                    help="per-job deadline in seconds (passed to run_resumable)")
    ap.add_argument("--write-open", dest="write_open", default=None,
                    help="write still-open (m, n) fibers to this CSV after the run finishes")
    ap.add_argument("--write-settled", dest="write_settled", default=None,
                    help="write settled (m, n) fibers to this CSV after the run finishes")
    add_curve_filter_args(ap)
    add_run_control_args(ap)
    args = parse_args_with_config(ap)
    fibs = apply_common_filters(read_fibers(args.fibers_csv), open_csv=args.open_csv, m_range=args.m_range)
    jobs = apply_common_filters(
        candidates(fibs, args.pair_census, args.e2_census),
        only_curves=args.only_curves,
        exclude_curves=args.exclude_curves,
        limit=args.limit,
    )

    def _settled():
        if not os.path.exists(args.out_csv):
            return set()
        with open(args.out_csv, newline="") as f:
            return {(int(r["m"]), int(r["n"])) for r in csv.DictReader(f)
                    if r.get("rank0") in ("True", "true", "1")}

    def skip(job):
        if args.skip_settled and (job[0], job[1]) in _settled():
            return "fiber already proved rank 0"
        return None

    run_resumable(jobs, ("m", "n", "curve"), partial(work, stop_on_zero=args.stop_on_zero),
                  args.out_csv, FIELDS, processes=default_processes(args.processes), progress=100,
                  deadline=args.deadline, skip=skip if args.skip_settled else None,
                  **run_control_kwargs(args))
    if not args.dry_run:
        if args.write_open:
            still = set(fibs) - _settled()
            print(f"wrote {write_open_fibers(args.write_open, still)} open fibers to {args.write_open}")
        if args.write_settled:
            print(f"wrote {write_open_fibers(args.write_settled, _settled())} settled fibers to {args.write_settled}")
