"""Consistency check of the Magma rank-0 results (R-022) on isogenous curves.

Rank is the same on every curve of a Q-isogeny class. For each curve that src/magma_descent.py
found to have rank bound 0, this runs the same Magma descent on every other curve of its isogeny
class (PARI ellisomat) and records the smallest bound per curve. A positive bound would not
contradict rank 0, but every bound must be consistent with it, and a bound of 0 on another model
confirms it along a different isogeny chain. Curves with no rational 2-torsion point are skipped.

    PYTHONPATH=src python3 tools/check_magma_isogenous.py data/census/jobs/magma_rank0_c15.csv OUT.csv

OUT.jsonl keeps each request's input and the calculator's full reply. Resumable.
"""
import argparse
import csv
import hashlib
import json
from functools import partial

from fiber_curves import new_pari, run_resumable
from magma_descent import call_magma, magma_code, parse
from open_invariants import curve

FIELDS = ["m", "n", "curve", "class_index", "a_invariants", "two_torsion_points", "bounds", "rank_bound",
          "reply_sha256", "status"]


def isogenous_models(pari, E):
    """Minimal models of the other curves in E's isogeny class, with their number of rational
    2-torsion points (excluding O)."""
    out = []
    for c in pari.ellisomat(E, 0, 1)[0]:
        F = pari.ellminimalmodel(pari.ellinit(c))
        if [int(x) for x in F[:5]] == [int(x) for x in E[:5]]:
            continue
        two_rank = sum(1 for d in [int(x) for x in pari.elltors(F)[1]] if d % 2 == 0)
        out.append((F, 2 ** two_rank - 1))
    return out


def work(job, archive):
    m, n, name, k = job
    pari = new_pari()
    F, npts = isogenous_models(pari, curve(pari, m, n, name))[k]
    a = [int(x) for x in F[:5]]
    row = {"m": m, "n": n, "curve": name, "class_index": k, "a_invariants": " ".join(map(str, a)),
           "two_torsion_points": npts}
    if npts == 0:
        return {**row, "status": "no 2-torsion"}
    code = magma_code(a)
    reply = call_magma(code)
    with open(archive, "a") as f:
        f.write(json.dumps({**{k2: row[k2] for k2 in ("m", "n", "curve", "class_index")},
                            "input": code, "reply": reply.decode()}) + "\n")
    _, bounds = parse(reply, expected=npts)
    return {**row, "bounds": " ".join(str(b) for _, b in bounds), "rank_bound": min(b for _, b in bounds),
            "reply_sha256": hashlib.sha256(reply).hexdigest(), "status": "ok"}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("jobs_csv")
    ap.add_argument("out_csv")
    args = ap.parse_args()
    pari = new_pari()
    with open(args.jobs_csv, newline="") as f:
        base = [(int(r["m"]), int(r["n"]), r["curve"]) for r in csv.DictReader(f)]
    jobs = [(m, n, c, k) for m, n, c in base for k in range(len(isogenous_models(pari, curve(pari, m, n, c))))]
    archive = args.out_csv.removesuffix(".csv") + ".jsonl"
    run_resumable(jobs, ("m", "n", "curve", "class_index"), partial(work, archive=archive), args.out_csv,
                  FIELDS, processes=1, progress=10, deadline=360, fail_fast=3)


if __name__ == "__main__":
    main()
