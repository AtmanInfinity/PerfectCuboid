"""R-032: covering-curve QC with proved root counts on the fibers with 101 <= m <= 150 open after R-030."""
import csv
from pathlib import Path

from test_r020_counts import _r020_status
from test_r030_counts import EXTRA

from fiber_status import summary

ROOT = Path(__file__).resolve().parent.parent
CENSUS = ROOT / "data/census"
PROVED = [str(CENSUS / "covering_qc_proved_m101_150.csv")]
MAGMA = [str(CENSUS / "magma_descent_m101_150.csv")]


def _open(name):
    with open(CENSUS / name, newline="") as f:
        return {(int(r["m"]), int(r["n"])) for r in csv.DictReader(f)}


def test_r032_counts_and_open_lists():
    base = _r020_status(extra_lcert=EXTRA, covering_qc_proved=PROVED)
    cond = _r020_status(extra_lcert=EXTRA, covering_qc_proved=PROVED, magma_descent=MAGMA)
    assert summary(base) == {"fibers": 2542, "settled": 2487, "open": 55}
    assert summary(cond)["open"] == 50
    assert _open("jobs/undecided_after_r032_m101_150.csv") == {k for k, t in base.items() if not t}
    assert _open("jobs/undecided_after_r032_conditional_m101_150.csv") == {k for k, t in cond.items() if not t}
    new = {k for k, t in base.items() if any(x.startswith("covering_qc_proved_") for x in t)}
    assert len(new) == 59 and new <= _open("jobs/undecided_after_r030_m101_150.csv")


def test_r032_rows():
    with open(PROVED[0], newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 59 and all(r["excluded"] == "True" and r["final_surv"] == "0" for r in rows)
    assert all(r["note"] == "" for r in rows)
    differ = {(int(r["m"]), int(r["n"])) for r in rows if r["same_as_old"] != "True"}
    assert differ == {(113, 58), (121, 42), (124, 41), (131, 100)}
