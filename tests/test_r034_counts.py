"""R-034: covering-curve QC with proved root counts on ten fibers with 101 <= m <= 150 whose
quotients have rank 1 (on seven of them with no generator that PARI's ellrank finds); their points come from 4-descent
(Magma calculator) and ratpoints, and are checked and saturated here as ellrank's are."""
import csv
from pathlib import Path

from test_r020_counts import _r020_status
from test_r030_counts import EXTRA

from fiber_curves import new_pari
from fiber_status import summary

ROOT = Path(__file__).resolve().parent.parent
CENSUS = ROOT / "data/census"
PROVED = [str(CENSUS / "covering_qc_proved_m101_150.csv"), str(CENSUS / "covering_qc_proved_r034_m101_150.csv"),
          str(CENSUS / "covering_qc_proved_r034b_m101_150.csv")]
MAGMA = [str(CENSUS / "magma_descent_m101_150.csv")]
NEW = {(104, 3), (104, 23), (106, 3), (107, 84), (108, 89), (113, 24), (127, 46), (129, 128), (133, 118),
       (139, 88)}


def _rows(name):
    with open(CENSUS / name, newline="") as f:
        return list(csv.DictReader(f))


def _open(name):
    return {(int(r["m"]), int(r["n"])) for r in _rows(name)}


def test_r034_counts_and_open_lists():
    base = _r020_status(extra_lcert=EXTRA, covering_qc_proved=PROVED)
    cond = _r020_status(extra_lcert=EXTRA, covering_qc_proved=PROVED, magma_descent=MAGMA)
    assert summary(base) == {"fibers": 2542, "settled": 2497, "open": 45}
    assert summary(cond)["open"] == 41
    assert _open("jobs/undecided_after_r034_m101_150.csv") == {k for k, t in base.items() if not t}
    assert _open("jobs/undecided_after_r034_conditional_m101_150.csv") == {k for k, t in cond.items() if not t}
    assert _open("jobs/undecided_after_r032_m101_150.csv") - _open("jobs/undecided_after_r034_m101_150.csv") == NEW


def test_r034_rows():
    rows = _rows("covering_qc_proved_r034_m101_150.csv")
    assert all(r["excluded"] == "True" and r["final_surv"] == "0" and r["same_as_old"] == "True" for r in rows)
    cand = [r for r in _rows("covering_qc_proved_r034b_m101_150.csv") if r["excluded"] == "True"]
    assert all(r["final_surv"] == "0" for r in cand)
    assert {(int(r["m"]), int(r["n"])) for r in rows + cand} == NEW
    covering = {(int(r["m"]), int(r["n"])): r["other_classes"] for r in _rows("covering_m101_150.csv")}
    assert all(covering[k] == "0" for k in NEW)


def test_generators_are_points_of_infinite_order():
    pari = new_pari(10**8, 38)
    rows = _rows("generators_m101_150.csv")
    assert len(rows) == 11
    assert {(int(r["m"]), int(r["n"])) for r in rows} <= NEW
    for r in rows:
        E = pari.ellinit([int(a) for a in r["curve"].split()])
        P = [pari(r["x"]), pari(r["y"])]
        assert pari.ellisoncurve(E, P) and int(pari.ellorder(E, P)) == 0
        assert abs(float(pari.ellheight(E, P)) - float(r["height"])) < 1e-4
