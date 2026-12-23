"""R-030: certified L-values on E_2b for the fibers with 101 <= m <= 150 open after R-029 (Cycle 18)."""
import csv
from pathlib import Path

from test_r020_counts import _r020_status

from fiber_status import summary

ROOT = Path(__file__).resolve().parent.parent
CENSUS = ROOT / "data/census"
LVALUES = ROOT / "data/lvalues"
EXTRA = [str(LVALUES / name) for name in
         ("lcert_c15_open_m101_150.csv", "lcert_c18_large_m101_150.csv", "lcert_c18_e2b_m101_150.csv")]
NEW = {(104, 31), (104, 81), (108, 37), (142, 65), (147, 4)}


def test_r030_counts_and_open_lists():
    base = _r020_status(extra_lcert=EXTRA)
    cond = _r020_status(extra_lcert=EXTRA, magma_descent=[str(CENSUS / "magma_descent_m101_150.csv")])
    assert summary(base) == {"fibers": 2542, "settled": 2428, "open": 114}
    assert summary(cond)["open"] == 104
    assert all(base[k] == ["e2b_Lcert"] for k in NEW)
    for name, status in (("jobs/undecided_after_r030_m101_150.csv", base),
                         ("jobs/undecided_after_r030_conditional_m101_150.csv", cond)):
        with open(CENSUS / name, newline="") as f:
            listed = {(int(r["m"]), int(r["n"])) for r in csv.DictReader(f)}
        assert listed == {k for k, tests in status.items() if not tests}


def test_r030_rows():
    with open(LVALUES / "jobs/lcert_c18_e2b_jobs_m101_150.csv", newline="") as f:
        jobs = {(r["m"], r["n"], r["curve"]) for r in csv.DictReader(f)}
    with open(LVALUES / "lcert_c18_e2b_m101_150.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    assert {(r["m"], r["n"], r["curve"]) for r in rows} == jobs and len(rows) == 6
    assert {(int(r["m"]), int(r["n"])) for r in rows if r["certified"] == "True"} == NEW
