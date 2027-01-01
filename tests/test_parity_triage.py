"""data/census/parity_triage_m101_150.csv (src/parity_triage.py, docs/math/parity-triage.md, Cycle 18)."""
import csv
import random
from collections import defaultdict
from pathlib import Path

import pytest

from fiber_curves import new_pari
from lcert import MAX_TERMS
from lcert_census import CURVES, curve_for

ROOT = Path(__file__).resolve().parent.parent
TABLE = ROOT / "data/census/parity_triage_m101_150.csv"
NO_ROUTE = {(101, 4), (107, 28), (113, 58), (113, 80), (116, 37), (127, 46), (134, 49), (139, 28)}


def rows():
    with open(TABLE, newline="") as f:
        return list(csv.DictReader(f))


def by_fiber():
    out = defaultdict(list)
    for r in rows():
        out[(int(r["m"]), int(r["n"]))].append(r)
    return out


def test_covers_every_curve_of_every_open_fiber():
    with open(ROOT / "data/census/jobs/undecided_after_r029_m101_150.csv", newline="") as f:   # its input
        fibs = {(int(r["m"]), int(r["n"])) for r in csv.DictReader(f)}
    keys = [(int(r["m"]), int(r["n"]), r["curve"]) for r in rows()]
    assert len(keys) == len(set(keys)) == 8 * 119
    assert set(keys) == {(m, n, c) for m, n in fibs for c in CURVES}


def test_counts():
    fib = by_fiber()
    route = {k for k, rs in fib.items() if any(r["rank0_route"] == "True" for r in rs)}
    feasible = {k for k, rs in fib.items()
                if any(r["rank0_route"] == "True" and int(r["terms_needed"]) <= MAX_TERMS for r in rs)}
    assert set(fib) - route == NO_ROUTE
    assert len(route - feasible) == 23 and len(feasible) == 88     # with MAX_TERMS = 8e9 (was 24 and 87 at 4e9)
    # the eight fibers without a route have root number -1 on every curve (parity, not torsion)
    assert all(r["root_number"] == "-1" for k in NO_ROUTE for r in fib[k])


def test_rank0_route_column():
    for r in rows():
        assert (r["rank0_route"] == "True") == (r["root_number"] == "1" and r["torsion"] == r["required_torsion"])


@pytest.mark.parametrize("i", range(12))
def test_rows_recompute(i):
    r = random.Random(i).choice(rows())
    pari = new_pari(10**9, 38)
    E = pari.ellinit(pari.ellminimalmodel(curve_for(pari, int(r["m"]), int(r["n"]), r["curve"])))
    assert int(pari.ellrootno(E)) == int(r["root_number"])
    assert int(pari.elltors(E)[0]) == int(r["torsion"])
    assert int(pari.ellglobalred(E)[0]) == int(r["conductor"])
    assert abs(float(pari.ellbsd(E)) / float(r["bsd_floor"]) - 1) < 1e-12
