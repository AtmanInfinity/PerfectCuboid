"""Certified L(E, 1) != 0 for factor curves of undecided fibers (src/lcert).

Input: a triage CSV with columns m, n and one column per curve (uv, uw, vw) whose value starts
with LIVE when that curve still could have rank 0 (torsion condition, root number +1, no point
found). For each live curve the certified sum is computed; certified = True means L(E, 1) != 0,
hence rank 0, and the fiber is excluded by the argument of docs/math/face-exclusion.md.

Output: one CSV row per curve, written as computed; an interrupted run resumes.

    PYTHONPATH=src python3 src/lcert_census.py triage.csv out.csv

A CSV with columns m, n, curve (for example a committed jobs list, or an earlier output) is taken
as the job list itself, so recorded runs can be repeated exactly.
"""
import csv
import sys

from fiber_curves import new_pari, pair_curve, run_resumable
from lcert import certify

FIELDS = ["m", "n", "curve", "conductor", "terms", "S", "tail_bound", "round_bound", "certified"]
CURVES = ("uv", "uw", "vw")
COST = {"vw": 0, "uw": 1, "uv": 2}   # conductor sizes ~1e10, ~1e12, ~1e14


def work(job):
    m, n, curve = job
    pari = new_pari()
    r = certify(pari, pair_curve(pari, m, n, curve), first_tail=1.0)
    return {"m": m, "n": n, "curve": curve, "conductor": r["N"], "terms": r["B"], "S": repr(r["S"]),
            "tail_bound": repr(r["tail_bound"]), "round_bound": repr(r["round_bound"]), "certified": r["certified"]}


def jobs_from(path):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    if rows and "curve" in rows[0]:
        jobs = [(int(r["m"]), int(r["n"]), r["curve"]) for r in rows]
        bad = [j for j in jobs if j[2] not in CURVES]
        if bad:
            raise ValueError(f"unknown curve in jobs list: {bad[:3]}")
    else:
        jobs = [(int(r["m"]), int(r["n"]), c) for r in rows for c in CURVES if r[c].startswith("LIVE")]
    return sorted(jobs, key=lambda j: (COST[j[2]], j[0], j[1]))     # cheap curves first


if __name__ == "__main__":
    run_resumable(jobs_from(sys.argv[1]), ("m", "n", "curve"), work, sys.argv[2], FIELDS, processes=2, progress=25)
