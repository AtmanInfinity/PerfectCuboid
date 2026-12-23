"""R-029: the six test curves with 101 <= m <= 150 that need more than 10^9 terms (Cycle 18)."""
import csv
from pathlib import Path

from test_r020_counts import _r020_status

from fiber_status import summary

ROOT = Path(__file__).resolve().parent.parent
CENSUS = ROOT / "data/census"
LVALUES = ROOT / "data/lvalues"
EXTRA = [str(LVALUES / "lcert_c15_open_m101_150.csv"), str(LVALUES / "lcert_c18_large_m101_150.csv")]


def test_r029_counts_and_open_lists():
    base = _r020_status(extra_lcert=EXTRA)
    cond = _r020_status(extra_lcert=EXTRA, magma_descent=[str(CENSUS / "magma_descent_m101_150.csv")])
    assert summary(base) == {"fibers": 2542, "settled": 2423, "open": 119}
    assert summary(cond)["open"] == 109
    # the lists after R-029 (the current lists are checked in tests/test_r030_counts.py)
    for name, status in (("jobs/undecided_after_r029_m101_150.csv", base),
                         ("jobs/undecided_after_r029_conditional_m101_150.csv", cond)):
        with open(CENSUS / name, newline="") as f:
            listed = {(int(r["m"]), int(r["n"])) for r in csv.DictReader(f)}
        assert listed == {k for k, tests in status.items() if not tests}


def test_r029_rows():
    with open(LVALUES / "jobs/lcert_c18_large_jobs_m101_150.csv", newline="") as f:
        jobs = {(r["m"], r["n"], r["curve"]) for r in csv.DictReader(f)}
    with open(LVALUES / "lcert_c18_large_m101_150.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    assert {(r["m"], r["n"], r["curve"]) for r in rows} == jobs and len(rows) == 6
    assert {(r["m"], r["n"], r["curve"]) for r in rows if r["certified"] == "True"} == {
        ("127", "106", "e_minus"), ("149", "142", "e_plus")}
