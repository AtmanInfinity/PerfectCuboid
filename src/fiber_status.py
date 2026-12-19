"""Per-fiber status: which tests settle each fiber, from all census and L-value files at once.

This is the single place where results are combined. Every count of settled or open fibers
(cycle reports, ledger records, summaries) comes from this table, not from ad hoc code.

Tests (arguments in docs/math/face-exclusion.md; curves in src/fiber_curves.py):
  e3_descent   E3 = E_VW: rank 0 by 2-descent, torsion 4 (E3 census file)
  e3_lvalue    L(E3, 1) != 0 (E3 L-value file)
  pair_<p>     pair curve E_UV, E_UW or E_VW: rank 0 by 2-descent, torsion 4 (pair census file)
  e2b_descent  E_2b: rank 0 by 2-descent (E_2 census file)
  pair_<p>_L   L(E_<p>, 1) != 0 (pair L-value files)
  pair_<p>_iso, e2b_iso   rank 0 by 2-descent on a curve isogenous to E_<p> or E_2b,
               with the torsion condition on the curve itself (isogeny-rank files, src/isogeny_rank.py)
  pair_<p>_Lcert   L(E_<p>, 1) != 0 certified by an explicit error bound (lcert files, src/lcert_census.py)
  covering_<c>     covering-class exclusion via 5-curve Selmer + good-prime sieve and rank-0
                   E_+, E_- (torsion 8) or E_tr (torsion 4) (docs/math/covering-exclusions.md)
  covering_<c>_Lcert  L(E_<c>, 1) != 0 certified by src/lcert_census.py on a fiber whose covering
                   data confirms other_classes == 0 (docs/math/covering-exclusions.md)

Inputs are passed as file paths; a missing file simply contributes nothing.

    PYTHONPATH=src python3 src/fiber_status.py M1 M2 OUT.csv --e3-census F --e3-lvalues F \\
        --pair-census F --e2-census F --pair-lvalues F [F ...] --isogeny-rank F [F ...] \\
        --lcert F [F ...] --covering F [F ...]
"""
import argparse
import csv
import json
import os

from fiber_curves import fibers


def _rows(path):
    if not path or not os.path.exists(path):
        return []
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def collect(m1, m2, e3_census=None, e3_lvalues=None, pair_census=None, e2_census=None, pair_lvalues=(),
            isogeny_rank=(), lcert=(), covering=()):
    """Map (m, n) -> sorted list of test names that settle the fiber."""
    tests = {mn: set() for mn in fibers(m1, m2)}

    def add(m, n, name):
        if (m, n) in tests:
            tests[(m, n)].add(name)

    if e3_census and os.path.exists(e3_census):
        with open(e3_census) as f:
            census = json.load(f)
        for k, (tors, lo, up, _) in census.items():
            if tors == 4 and lo == 0 and up == 0:
                add(*map(int, k.split(",")), "e3_descent")
    for r in _rows(e3_lvalues):
        if r["L1_zero"] == "False":
            add(int(r["m"]), int(r["n"]), "e3_lvalue")
    for r in _rows(pair_census):
        for p in r["excluded_by"].split():
            add(int(r["m"]), int(r["n"]), f"pair_{p}")
    for r in _rows(e2_census):
        if "e2b" in r["excluded_by"].split():
            add(int(r["m"]), int(r["n"]), "e2b_descent")
    for path in pair_lvalues:
        for r in _rows(path):
            if r["L1_zero"] == "False":
                add(int(r["m"]), int(r["n"]), f"pair_{r['pair']}_L")
    for path in isogeny_rank:
        for r in _rows(path):
            if r["rank0"] == "True":
                name = "e2b_iso" if r["curve"] == "e2b" else f"pair_{r['curve']}_iso"
                add(int(r["m"]), int(r["n"]), name)
    covering_ok = set()
    for path in covering:
        for r in _rows(path):
            mn = (int(r["m"]), int(r["n"]))
            if r.get("other_classes") == "0":
                covering_ok.add(mn)
            if r["excluded"] == "True":
                for c in r["excluded_by"].split():
                    add(mn[0], mn[1], f"covering_{c}")
    for path in lcert:
        for r in _rows(path):
            if r["certified"] == "True":
                m, n, c = int(r["m"]), int(r["n"]), r["curve"]
                if c in ("e_plus", "e_minus", "e_tr"):
                    if (m, n) in covering_ok:
                        add(m, n, f"covering_{c}_Lcert")
                else:
                    add(m, n, f"pair_{c}_Lcert")
    return {mn: sorted(t) for mn, t in tests.items()}


def summary(status):
    settled = sum(1 for t in status.values() if t)
    return {"fibers": len(status), "settled": settled, "open": len(status) - settled}


def main():
    a = argparse.ArgumentParser()
    a.add_argument("m1", type=int)
    a.add_argument("m2", type=int)
    a.add_argument("out")
    a.add_argument("--e3-census")
    a.add_argument("--e3-lvalues")
    a.add_argument("--pair-census")
    a.add_argument("--e2-census")
    a.add_argument("--pair-lvalues", nargs="*", default=[])
    a.add_argument("--isogeny-rank", nargs="*", default=[])
    a.add_argument("--lcert", nargs="*", default=[])
    a.add_argument("--covering", nargs="*", default=[])
    x = a.parse_args()
    status = collect(x.m1, x.m2, x.e3_census, x.e3_lvalues, x.pair_census, x.e2_census, x.pair_lvalues,
                     x.isogeny_rank, x.lcert, x.covering)
    with open(x.out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["m", "n", "settled_by"])
        for (m, n), t in sorted(status.items()):
            w.writerow([m, n, " ".join(t)])
    print(summary(status))


if __name__ == "__main__":
    main()
