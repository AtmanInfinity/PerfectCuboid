"""R-024: isogenous curves on the fibers with 151 <= m <= 250 left open by R-023 (Cycle 17)."""
import csv
from pathlib import Path

from fiber_status import collect, summary

ROOT = Path(__file__).resolve().parent.parent
CENSUS = ROOT / "data/census"


def test_r024_counts_and_open_list():
    status = collect(151, 250, pair_census=str(CENSUS / "pair_census_m151_250.csv"),
                     e2_census=str(CENSUS / "e2_census_undecided_m151_250.csv"),
                     isogeny_rank=[str(CENSUS / "isogeny_rank_m151_250.csv")])
    assert summary(status) == {"fibers": 8125, "settled": 6013, "open": 2112}
    with open(CENSUS / "jobs/undecided_after_r024_m151_250.csv", newline="") as f:
        listed = {(int(r["m"]), int(r["n"])) for r in csv.DictReader(f)}
    assert listed == {k for k, t in status.items() if not t}
    with open(CENSUS / "isogeny_rank_m151_250.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 9306 and sum(r["rank0"] == "True" for r in rows) == 1074
