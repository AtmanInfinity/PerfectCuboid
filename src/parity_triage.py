"""Which open fibers can still be closed by a rank-0 argument, by root number (parity) and size.

For each open fiber (m, n) and each curve whose rank 0 would exclude it (the pair curves, the
covering curves and E_2b; docs/math/face-exclusion.md, docs/math/covering-exclusions.md), this
records the root number w, the rational torsion and the order the argument needs, the conductor,
the number of terms a certified L-value would need (src/lcert), and the BSD floor
Omega * prod(c_p) / |T|^2 (PARI's ellbsd).

Mathematics (docs/math/parity-triage.md):
- w = -1: by the p-parity theorem of T. and V. Dokchitser [dokchitser2010, Theorem 1.4], the
  2^infinity-Selmer corank is odd, so every 2^k-descent bound (and every p-descent bound) is at
  least 1, and L(E, 1) = 0. No finite descent and no L-value can prove rank 0 for such a curve.
- w = +1 with the required torsion: the rank-0 routes remain open. If rank E = 0, the conjecture
  of Birch and Swinnerton-Dyer predicts L(E, 1) = bsd_floor * |Sha| >= bsd_floor. The column
  best_abs_S (the smallest-error certified-sum estimate already computed, if any) compared with
  bsd_floor is a TRIAGE HINT ONLY: it rests on that conjecture and on the observed (not proved)
  accuracy of the short sum, and is never used to settle or to give up on a fiber.

    PYTHONPATH=src python3 src/parity_triage.py OPEN_FIBERS.csv OUT.csv [--lcert F ...] [--processes 2]

Resumable (src/fiber_curves.run_resumable). Exact PARI values; no randomness.
"""
import argparse
import csv
import os

from fiber_curves import new_pari, run_resumable
from fiber_status import LEGACY_UNTWISTED_ETR_LCERT
from lcert import terms_for
from lcert_census import CURVES, EXPECTED_TORSION, curve_for

FIELDS = ["m", "n", "curve", "root_number", "torsion", "required_torsion", "conductor", "terms_needed",
          "bsd_floor", "best_abs_S", "rank0_route"]


def best_sums(paths):
    """{(m, n, curve): |S|} from the sum with the most terms, skipping retracted legacy e_tr rows."""
    best = {}
    for path in paths:
        legacy = os.path.basename(path) in LEGACY_UNTWISTED_ETR_LCERT
        with open(path, newline="") as f:
            for r in csv.DictReader(f):
                if legacy and r["curve"] == "e_tr":
                    continue
                k = (int(r["m"]), int(r["n"]), r["curve"])
                if k not in best or int(r["terms"]) > best[k][0]:
                    best[k] = (int(r["terms"]), abs(float(r["S"])))
    return {k: v[1] for k, v in best.items()}


def work(job, sums=None, prescreen=False, prescreen_effort=1):
    m, n, curve = job
    pari = new_pari()
    E = pari.ellinit(pari.ellminimalmodel(curve_for(pari, m, n, curve)))
    w = int(pari.ellrootno(E))
    tors = int(pari.elltors(E)[0])
    N = int(pari.ellglobalred(E)[0])
    usable = w == 1 and tors == EXPECTED_TORSION[curve]
    if usable and prescreen:
        from isogeny_rank import isogeny_rank_prescreen
        lo, _ = isogeny_rank_prescreen(pari, E, effort=prescreen_effort)
        if lo >= 1:
            usable = False
    s = (sums or {}).get(job)
    return {"m": m, "n": n, "curve": curve, "root_number": w, "torsion": tors,
            "required_torsion": EXPECTED_TORSION[curve], "conductor": N, "terms_needed": terms_for(N, 1e-3),
            "bsd_floor": repr(float(pari.ellbsd(E))), "best_abs_S": "" if s is None else repr(s),
            "rank0_route": usable}


def main():
    from functools import partial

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
    ap.add_argument("--lcert", nargs="*", default=[])
    ap.add_argument("--processes", type=int, default=0,
                    help="worker count (0 = auto from CPU and available RAM)")
    ap.add_argument("--prescreen", action="store_true",
                    help="mark rank0_route=False when ellisomat+ellrank proves rank >= 1")
    ap.add_argument("--prescreen-effort", type=int, default=1,
                    help="ellrank effort level for --prescreen (default: 1)")
    ap.add_argument("--deadline", type=int, default=600,
                    help="per-job deadline in seconds (default: 600)")
    add_curve_filter_args(ap)
    add_run_control_args(ap)
    args = parse_args_with_config(ap)
    with open(args.fibers_csv, newline="") as f:
        fibs = [(int(r["m"]), int(r["n"])) for r in csv.DictReader(f)]
    jobs = apply_common_filters(
        [(m, n, c) for m, n in fibs for c in CURVES],
        m_range=args.m_range,
        only_curves=args.only_curves,
        exclude_curves=args.exclude_curves,
        limit=args.limit,
    )
    run_resumable(jobs, ("m", "n", "curve"),
                  partial(work, sums=best_sums(args.lcert), prescreen=args.prescreen,
                          prescreen_effort=args.prescreen_effort),
                  args.out_csv, FIELDS, processes=default_processes(args.processes),
                  progress=100, deadline=args.deadline,
                  **run_control_kwargs(args))


if __name__ == "__main__":
    main()
