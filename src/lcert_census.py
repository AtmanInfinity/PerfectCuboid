"""Certified L(E, 1) != 0 for pair and covering curves of undecided fibers (src/lcert).

Input: a triage CSV with columns m, n and one column per pair curve (uv, uw, vw) whose value starts
with LIVE, OR a jobs CSV with columns m, n, curve where curve is one of uv, uw, vw, e_plus,
e_minus, e_tr. For each curve the certified sum is computed; certified = True means L(E, 1) != 0
(hence rank 0 by modularity and Kolyvagin) AND the required rational torsion order holds (4 on
uv/uw/vw/e_tr; 8 on e_plus/e_minus). For covering curves (e_plus, e_minus, e_tr), excluding the
entire fiber also requires other_classes == 0 from src/covering_census.py
(docs/math/covering-exclusions.md).

Output: one CSV row per curve, written as computed; an interrupted run resumes.

    PYTHONPATH=src python3 src/lcert_census.py jobs.csv out.csv [--processes 4]
"""
import argparse
import csv

from covering_census import covering_ell_curve
from fiber_curves import new_pari, pair_curve, run_resumable
from lcert import certify

FIELDS = ["m", "n", "curve", "conductor", "terms", "S", "tail_bound", "round_bound", "certified"]
PAIR_CURVES = ("uv", "uw", "vw")
COVERING_CURVES = ("e_plus", "e_minus", "e_tr", "e_tr_m1")
CURVES = PAIR_CURVES + COVERING_CURVES
EXPECTED_TORSION = {"uv": 4, "uw": 4, "vw": 4, "e_tr": 4, "e_tr_m1": 4, "e_plus": 8, "e_minus": 8}
COST = {"vw": 0, "uw": 1, "e_tr": 2, "e_tr_m1": 2, "e_minus": 3, "e_plus": 4, "uv": 5}


def curve_for(pari, m, n, curve):
    if curve in PAIR_CURVES:
        return pair_curve(pari, m, n, curve)
    if curve in COVERING_CURVES:
        return covering_ell_curve(pari, m, n, curve)
    raise ValueError(f"unknown curve: {curve!r}")


def work(job):
    m, n, curve = job
    pari = new_pari()
    E = pari.ellminimalmodel(curve_for(pari, m, n, curve))
    tors = int(pari.elltors(E)[0])
    r = certify(pari, E, first_tail=1.0)
    certified = bool(r["certified"] and tors == EXPECTED_TORSION[curve])
    return {
        "m": m,
        "n": n,
        "curve": curve,
        "conductor": r["N"],
        "terms": r["B"],
        "S": repr(r["S"]),
        "tail_bound": repr(r["tail_bound"]),
        "round_bound": repr(r["round_bound"]),
        "certified": certified,
    }


def jobs_from(path):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    if rows and "curve" in rows[0]:
        jobs = [(int(r["m"]), int(r["n"]), r["curve"]) for r in rows]
        bad = [j for j in jobs if j[2] not in CURVES]
        if bad:
            raise ValueError(f"unknown curve in jobs list: {bad[:3]}")
        return jobs
    jobs = [(int(r["m"]), int(r["n"]), c) for r in rows for c in PAIR_CURVES if r[c].startswith("LIVE")]
    return sorted(jobs, key=lambda j: (COST[j[2]], j[0], j[1]))


def skip_settled(jobs, out_csv):
    """Jobs whose fiber has no certified curve in out_csv yet (finished jobs are kept: run_resumable skips them)."""
    import os
    if not os.path.exists(out_csv):
        return jobs
    with open(out_csv, newline="") as f:
        rows = list(csv.DictReader(f))
    done = {(int(r["m"]), int(r["n"]), r["curve"]) for r in rows}
    settled = {(int(r["m"]), int(r["n"])) for r in rows if r["certified"] == "True"}
    kept = [j for j in jobs if j in done or (j[0], j[1]) not in settled]
    print(f"skip-settled: {len(jobs) - len(kept)} curves of {len(settled)} already certified fibers skipped")
    return kept


def main():
    ap = argparse.ArgumentParser(description="Certified L(E, 1) != 0 census via src/lcert.")
    ap.add_argument("jobs_csv")
    ap.add_argument("out_csv")
    ap.add_argument("--processes", type=int, default=2)
    ap.add_argument("--skip-settled", action="store_true",
                    help="skip curves of fibers that already have a certified curve in out_csv "
                         "(saves time only; src/fiber_status.py decides what is excluded)")
    args = ap.parse_args()
    jobs = jobs_from(args.jobs_csv)
    if args.skip_settled:
        jobs = skip_settled(jobs, args.out_csv)
    run_resumable(
        jobs,
        ("m", "n", "curve"),
        work,
        args.out_csv,
        FIELDS,
        processes=args.processes,
        progress=10,
    )


if __name__ == "__main__":
    main()
