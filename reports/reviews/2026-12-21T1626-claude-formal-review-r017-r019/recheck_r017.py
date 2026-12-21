"""Independent recheck of R-017 rank-zero steps (formal review, 2026-12-21).

For each of the 423 fibers, build E_+, E_- and the trace curve E_tr from docs/math/covering-exclusions.md,
using the model the proof actually needs for E_tr: y^2 = (x+8)(x-(8-8k))(x-(8+8k)), k = W^2/(UV)
(scaled by (UV)^2 to integral roots), and Neon's coded model 0, -(U-V)^2, (U+V)^2 for comparison.
For each curve: torsion order and rank bounds from PARI ellrank over the whole isogeny class (ellisomat).
Writes one JSON line per fiber to the output file; resumable (skips fibers already written).
"""
import csv, json, sys, os
from fractions import Fraction
import cypari2
pari = cypari2.Pari(); pari.allocatemem(2 * 10**9); pari.default("nbthreads", 1)
pari("setrand(1)")

def sides(m, n): return m*m - n*n, 2*m*n, m*m + n*n

def curve(r):
    e1, e2, e3 = r
    return pari.ellminimalmodel(pari.ellinit([0, -(e1+e2+e3), 0, e1*e2+e1*e3+e2*e3, -e1*e2*e3]))

def info(E):
    tors = int(pari.elltors(E)[0])
    cls = list(pari("(E)->apply(c->ellinit(c), ellisomat(E,,1)[1])")(E))
    ups, los = [], []
    for c in cls:
        r = pari.ellrank(c)
        los.append(int(r[0])); ups.append(int(r[1]))
    return {"tors": tors, "class": len(cls), "lo": max(los), "up": min(ups),
            "N": str(pari.ellglobalred(E)[0])}

def main(src, out):
    done = set()
    if os.path.exists(out):
        for line in open(out):
            d = json.loads(line); done.add((d["m"], d["n"]))
    rows = list(csv.DictReader(open(src)))
    with open(out, "a") as f:
        for r in rows:
            m, n = int(r["m"]), int(r["n"])
            if (m, n) in done: continue
            U, V, W = sides(m, n); k = Fraction(W*W, U*V); c = (U*V)**2
            res = {"m": m, "n": n, "other_classes": int(r["other_classes"]), "neon_excluded_by": r["excluded_by"]}
            res["e_plus"] = info(curve((2*W*(U+V), -2*W*(U+V), W*W+(U+V)**2)))
            res["e_minus"] = info(curve((2*W*(U-V), -2*W*(U-V), W*W+(U-V)**2)))
            res["e_tr_proof"] = info(curve(tuple(int(c*x) for x in (Fraction(-8), 8-8*k, 8+8*k))))
            res["e_tr_coded"] = info(curve((0, -(U-V)**2, (U+V)**2)))
            f.write(json.dumps(res) + "\n"); f.flush()

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
