"""R-038: certified L-values on 3 further fibers with 151 <= m <= 250 (sixth batch)."""
import csv
from pathlib import Path

from test_r036_counts import _status

ROOT = Path(__file__).resolve().parent.parent
CENSUS = ROOT / "data/census"
NEW = {(228, 109), (249, 100), (197, 166)}


def _fibers(path):
    with open(path, newline="") as f:
        return {(int(r["m"]), int(r["n"])) for r in csv.DictReader(f)}


def test_r038_counts_and_open_list():
    from fiber_status import summary
    status = _status((1, 2, 3, 4, 5, 6))
    assert summary(status) == {"fibers": 8125, "settled": 7583, "open": 542}
    assert {k for k, t in status.items() if not t} == _fibers(CENSUS / "jobs/undecided_after_r038_m151_250.csv")
    assert _fibers(CENSUS / "jobs/undecided_after_r036_m151_250.csv") - _fibers(CENSUS / "jobs/undecided_after_r038_m151_250.csv") == NEW
