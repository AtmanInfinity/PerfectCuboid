"""R-023: the five factor curves on the fibers with 151 <= m <= 250 (Cycle 17)."""
import csv
from pathlib import Path

from fiber_status import collect, summary

ROOT = Path(__file__).resolve().parent.parent
CENSUS = ROOT / "data/census"


def test_r023_counts_open_list_and_r012():
    status = collect(151, 250, pair_census=str(CENSUS / "pair_census_m151_250.csv"),
                     e2_census=str(CENSUS / "e2_census_undecided_m151_250.csv"))
    assert summary(status) == {"fibers": 8125, "settled": 5023, "open": 3102}
    with open(CENSUS / "jobs/undecided_after_r023_m151_250.csv", newline="") as f:
        listed = {(int(r["m"]), int(r["n"])) for r in csv.DictReader(f)}
    assert listed == {k for k, t in status.items() if not t}
    with open(CENSUS / "e3_rank0_m151_250_pari_check.csv", newline="") as f:
        r012 = {(int(r["m"]), int(r["n"])) for r in csv.DictReader(f)}
    assert len(r012) == 127
    assert all("pair_vw" in status[k] for k in r012)
