"""Catalog shortcut check for every curve of a fiber: minimal model, minimal quadratic twist and its conductor.

For each fiber (m, n) in the input CSV and each curve the routes use (pair curves uv, uw, vw; covering curves
e_plus, e_minus, e_tr, e_tr_m1; e2b; the covering-QC quotients of X_pm, X_puv, X_muv), it records the conductor,
the twist discriminant D of ellminimaltwist, the twist's conductor, and whether that conductor is small enough
for a catalog: Cremona's tables via PARI elldata (N <= 500000) or the LMFDB (N <= 299996953 at the last check).
A curve whose minimal twist is in a catalog can borrow catalog data (ranks, generators of the twist) and is
flagged for lookup. Resumable: one JSON line per fiber, finished fibers are skipped.

Usage: PYTHONPATH=src python3 tools/catalog_twist_check.py fibers.csv out.jsonl
"""
import csv
import json
import os
import sys

import covering_qc as cq
import lcert_census as lc
from fiber_curves import new_pari

CREMONA_MAX = 500_000
LMFDB_MAX = 299_996_953


def curve_record(pari, label, E):
    Em = pari.ellminimalmodel(E)
    N = int(pari.ellglobalred(Em)[0])
    D = int(pari.ellminimaltwist(Em))
    Et = pari.ellminimalmodel(pari.ellinit(pari.elltwist(Em, D))) if D != 1 else Em
    Nt = int(pari.ellglobalred(Et)[0])
    where = "cremona" if Nt <= CREMONA_MAX else "lmfdb" if Nt <= LMFDB_MAX else ""
    return {"curve": label, "ainvs": [str(x) for x in list(Em[:5])], "N": str(N), "twist_D": D,
            "twist_ainvs": [str(x) for x in list(Et[:5])], "twist_N": str(Nt), "catalog": where}


def fiber_curves(pari, m, n):
    out = []
    for c in lc.CURVES:
        out.append((c, lc.curve_for(pari, m, n, c)))
    for fam in cq.FAMILIES:
        cc, roots, _, _ = cq.curve_spec(m, n, fam)
        _, E1m, _, _, E2m, _ = cq.build_quotients(pari, cc, roots)
        out += [(f"{fam}_E1", E1m), (f"{fam}_E2", E2m)]
    return out


def main():
    src, dst = sys.argv[1], sys.argv[2]
    done = set()
    if os.path.exists(dst):
        with open(dst) as f:
            done = {(d["m"], d["n"]) for d in map(json.loads, f)}
    pari = new_pari()
    with open(src) as f:
        fibers = [(int(r["m"]), int(r["n"])) for r in csv.DictReader(f)]
    for m, n in fibers:
        if (m, n) in done:
            continue
        recs = [curve_record(pari, lab, E) for lab, E in fiber_curves(pari, m, n)]
        flagged = [x["curve"] for x in recs if x["catalog"]]
        with open(dst, "a") as f:
            f.write(json.dumps({"m": m, "n": n, "curves": recs, "flagged": flagged}) + "\n")
        print(m, n, "flagged:", flagged or "none", flush=True)


if __name__ == "__main__":
    main()
