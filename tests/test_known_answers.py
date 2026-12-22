"""Known-answer tests: the pipeline must reproduce published counts before any new count is trusted.

Peschmann [peschmann2026b] reports, for the 2,040 fibers with m <= 100, 359 fibers settled by
2-descent on E3 and 468 more by the L-value test. The stored tables must give exactly these numbers,
and a fixed sample of fibers is recomputed live so that the tables and the code cannot drift apart.
"""
import csv
import json
import random
from pathlib import Path

import pytest

from fiber_curves import fibers, new_pari, pair_curve

ROOT = Path(__file__).resolve().parent.parent
CENSUS = json.loads((ROOT / "data/census/fiber_census_m2_100.json").read_text(encoding="utf-8"))


def test_fiber_count_m_le_100():
    assert len(CENSUS) == len(list(fibers(2, 100))) == 2040


def test_peschmann_359_by_descent():
    assert sum(1 for t, lo, up, _ in CENSUS.values() if t == 4 and up == 0) == 359


def test_peschmann_468_by_l_values():
    with open(ROOT / "data/lvalues/e3_lcert_m2_150.csv", newline="") as f:
        cert = {(int(r["m"]), int(r["n"])) for r in csv.DictReader(f)
                if r["certified"] == "True" and int(r["m"]) <= 100}
    descent = {tuple(map(int, k.split(","))) for k, (t, lo, up, _) in CENSUS.items() if t == 4 and up == 0}
    assert len(cert) == 468
    assert not cert & descent


@pytest.mark.parametrize("mn", random.Random(100).sample(sorted(fibers(2, 100)), 12))
def test_stored_e3_rows_recompute(mn):
    """Torsion, conductor and rank bounds of E3 recomputed with the pipeline's own code."""
    pari = new_pari()
    E = pair_curve(pari, *mn, "vw")
    t, lo, up, N = CENSUS[f"{mn[0]},{mn[1]}"]
    assert int(pari.elltors(E)[0]) == t
    assert int(pari.ellglobalred(E)[0]) == N
    pari.setrand(1)
    r = pari.ellrank(E)
    assert int(r[0]) <= up and int(r[1]) >= lo  # bounds from a fresh run are consistent with the stored ones
