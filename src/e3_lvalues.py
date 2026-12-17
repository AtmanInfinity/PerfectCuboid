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

    python3 src/e3_lvalues.py data/fiber_census_m101_150.csv ambiguous out.csv

Output is written row by row and the run resumes from an existing output file.
"""
import csv
import os
import sys
import time
from multiprocessing import Pool

SELECT = {
    "ambiguous": lambda r: r["torsion"] == 4 and r["rank_lower"] == 0 and r["rank_upper"] > 0,
    "rank0": lambda r: r["torsion"] == 4 and r["rank_lower"] == 0 and r["rank_upper"] == 0,
}
FIELDS = ["m", "n", "conductor", "root_number", "torsion", "L1", "L1_zero", "sha_an", "seconds"]


def work(mn):
    import cypari2
    pari = cypari2.Pari()
    pari.allocatemem(400 * 10**6)
    pari.set_real_precision(38)
    m, n = mn
    U, V, W = m * m - n * n, 2 * m * n, m * m + n * n
    E = pari(f"ellminimalmodel(ellinit(ellfromeqn(y^2-(({V}^2)*x^2+4*{U}^2)*(({W}^2)*x^2+4*{U}^2))))")
    t = time.time()
    L = pari.ellL1(E, 0)
    dt = time.time() - t
    Lf = float(str(L).replace(" E", "E"))
    zero = abs(Lf) < 1e-20
    sha = "" if zero else round(Lf / float(pari.ellbsd(E)), 8)
    return {"m": m, "n": n, "conductor": int(pari.ellglobalred(E)[0]), "root_number": int(pari.ellrootno(E)),
            "torsion": int(pari.elltors(E)[0]), "L1": str(L), "L1_zero": zero, "sha_an": sha,
            "seconds": round(dt, 2)}


def main(census: str, selection: str, out: str) -> None:
    with open(census, newline="") as f:
        rows = [{k: int(v) for k, v in r.items()} for r in csv.DictReader(f)]
    chosen = [(r["m"], r["n"]) for r in sorted(rows, key=lambda r: r["conductor"]) if SELECT[selection](r)]
    done = set()
    if os.path.exists(out):
        with open(out, newline="") as f:
            done = {(int(r["m"]), int(r["n"])) for r in csv.DictReader(f)}
    todo = [mn for mn in chosen if mn not in done]
    print(f"{len(chosen)} selected, {len(done)} done, {len(todo)} to do", flush=True)
    new = not os.path.exists(out)
    with open(out, "a", newline="") as f, Pool(2) as pool:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        for r in pool.imap_unordered(work, todo, chunksize=1):
            w.writerow(r)
            f.flush()
    print("finished", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
