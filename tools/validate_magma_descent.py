"""Known-answer check of the Magma descent client (src/magma_descent.py) on LMFDB curves.

The curves in data/census/jobs/magma_validation_lmfdb.csv have full rational 2-torsion and a rank
recorded in the LMFDB [lmfdb2026]. Most are chosen so that PARI's ellrank (2-descent with the
Cassels pairing) cannot decide the rank: rank 0 with a Tate-Shafarevich group of order 16, and rank
1 with order 16. Ten rank-1 curves with order 4 are added. The descent bound must never be below
the LMFDB rank (soundness); for the rank-0 curves, a bound of 0 shows the method reaches the answer
where PARI cannot.

    PYTHONPATH=src python3 tools/validate_magma_descent.py data/census/jobs/magma_validation_lmfdb.csv OUT.csv

OUT.jsonl keeps each request's input and the calculator's full reply. Resumable.
"""
import argparse
import csv
import hashlib
import json
from functools import partial

from fiber_curves import run_resumable
from magma_descent import call_magma, magma_code, parse

FIELDS = ["label", "lmfdb_rank", "lmfdb_sha", "pari_upper", "magma_version", "bounds", "rank_bound",
          "sound", "reply_sha256", "status"]


def work(job, rows, archive):
    (label,) = job
    r = rows[label]
    a = [int(x) for x in r["ainvs"].split()]
    code = magma_code(a)
    reply = call_magma(code)
    with open(archive, "a") as f:
        f.write(json.dumps({"label": label, "input": code, "reply": reply.decode()}) + "\n")
    data, bounds = parse(reply)
    bound = min(b for _, b in bounds)
    return {"label": label, "lmfdb_rank": r["lmfdb_rank"], "lmfdb_sha": r["lmfdb_sha"],
            "pari_upper": r["pari_upper"], "magma_version": data["magma"]["version"],
            "bounds": " ".join(str(b) for _, b in bounds), "rank_bound": bound,
            "sound": bound >= int(r["lmfdb_rank"]), "reply_sha256": hashlib.sha256(reply).hexdigest(),
            "status": "ok"}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("curves_csv")
    ap.add_argument("out_csv")
    args = ap.parse_args()
    with open(args.curves_csv, newline="") as f:
        rows = {r["label"]: r for r in csv.DictReader(f)}
    archive = args.out_csv.removesuffix(".csv") + ".jsonl"
    run_resumable([(k,) for k in rows], ("label",), partial(work, rows=rows, archive=archive), args.out_csv,
                  FIELDS, processes=2, progress=5, deadline=360, fail_fast=3)


if __name__ == "__main__":
    main()
