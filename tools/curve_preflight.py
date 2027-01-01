"""Cheap checks to run on a curve before any long search or certificate (docs/math/curve-triage-order.md).

For each curve (a1 a2 a3 a4 a6 per line, or a CSV with a column 'curve'), in the order that settles the
most for the least time:
  1. conductor and root number (rank parity; root number -1 rules out any proof of rank 0);
  2. minimal quadratic twist and whether a catalog holds it (Cremona <= 500000, LMFDB <= 299996953);
  3. PARI ellrank (2-descent with the Cassels-Tate pairing) on every curve of the isogeny class: a point on
     any member gives rank >= 1 for all of them, so L(E,1) = 0 and no rank-0 route or L-value certificate
     can succeed; the least upper bound over the class bounds the rank of all of them;
  4. the isogeny-invariant ratio from ellbsd over the class: the member with the largest value has the
     smallest predicted generator height, so point searches go there first.
Resumable: one JSON line per curve; curves already in the output are skipped.

Usage: python3 tools/curve_preflight.py curves.txt out.jsonl [effort]
"""
import json
import os
import sys

import cypari2

CREMONA_MAX = 500_000
LMFDB_MAX = 299_996_953


def read_curves(path):
    with open(path) as f:
        lines = [ln.strip() for ln in f if ln.strip() and not ln.startswith("#")]
    if lines and lines[0].split(",")[0] in ("curve", "m"):
        import csv
        with open(path) as f:
            return [r["curve"] for r in csv.DictReader(f)]
    return lines


def preflight(pari, key, effort):
    E = pari.ellminimalmodel(pari.ellinit([int(t) for t in key.split()]))
    N = int(pari.ellglobalred(E)[0])
    w = int(pari.ellrootno(E))
    D = int(pari.ellminimaltwist(E))
    Nt = N if D == 1 else int(pari.ellglobalred(pari.ellminimalmodel(pari.ellinit(pari.elltwist(E, D))))[0])
    catalog = "cremona" if Nt <= CREMONA_MAX else "lmfdb" if Nt <= LMFDB_MAX else ""
    members = []
    for row in pari.ellisomat(E)[0]:
        F = pari.ellminimalmodel(pari.ellinit(row[0]))
        r = pari.ellrank(F, effort)
        pts = [P for P in r[3] if int(pari.ellorder(F, P)) == 0]
        members.append({"ainvs": " ".join(str(x) for x in list(F[:5])), "lower": int(r[0]), "upper": int(r[1]),
                        "points": [[str(P[0]), str(P[1])] for P in pts], "bsd_ratio": float(pari.ellbsd(F))})
    best = max(members, key=lambda m: m["bsd_ratio"])
    return {"curve": key, "N": str(N), "root_number": w, "twist_D": D, "twist_N": str(Nt), "catalog": catalog,
            "class_size": len(members), "rank_lower": max(m["lower"] for m in members),
            "rank_upper": min(m["upper"] for m in members), "rank0_possible": w == 1 and not any(m["points"] for m in members),
            "easiest_search_curve": best["ainvs"], "members": members}


def main():
    src, dst = sys.argv[1], sys.argv[2]
    effort = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    done = set()
    if os.path.exists(dst):
        with open(dst) as f:
            done = {json.loads(ln)["curve"] for ln in f}
    pari = cypari2.Pari()
    pari.allocatemem(2 * 10**9)
    for key in read_curves(src):
        if key in done:
            continue
        rec = preflight(pari, key, effort)
        with open(dst, "a") as f:
            f.write(json.dumps(rec) + "\n")
        print(key, "w", rec["root_number"], "rank", rec["rank_lower"], "..", rec["rank_upper"],
              "rank0_possible", rec["rank0_possible"], "catalog", rec["catalog"] or "-", flush=True)


if __name__ == "__main__":
    main()
