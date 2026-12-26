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


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("census_csv")
    ap.add_argument("selection", choices=sorted(SELECT))
    ap.add_argument("out_csv")
    ap.add_argument("--processes", type=int, default=2)
    args = ap.parse_args()
    with open(args.census_csv, newline="") as f:
        rows = [{k: int(v) for k, v in r.items()} for r in csv.DictReader(f)]
    chosen = [(r["m"], r["n"]) for r in sorted(rows, key=lambda r: r["conductor"]) if SELECT[args.selection](r)]
    run_resumable(chosen, ("m", "n"), work, args.out_csv, FIELDS, processes=args.processes)
