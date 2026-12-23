"""R-031: certified L-values on the fibers with 151 <= m <= 250 left open by R-028 (third batch, Cycle 18)."""
import csv
from pathlib import Path

from fiber_status import collect, summary

ROOT = Path(__file__).resolve().parent.parent
CENSUS = ROOT / "data/census"
LVALUES = ROOT / "data/lvalues"


def test_r031_counts_and_open_list():
    status = collect(151, 250, pair_census=str(CENSUS / "pair_census_m151_250.csv"),
                     e2_census=str(CENSUS / "e2_census_undecided_m151_250.csv"),
                     isogeny_rank=[str(CENSUS / "isogeny_rank_m151_250.csv")],
                     covering=[str(CENSUS / "covering_m151_250.csv"), str(CENSUS / "covering_etr_m151_250.csv")],
                     lcert=[str(LVALUES / f"lcert_c18_batch{i}_m151_250.csv") for i in (1, 2, 3)])
    assert summary(status) == {"fibers": 8125, "settled": 7570, "open": 555}
    with open(CENSUS / "jobs/undecided_after_r031_m151_250.csv", newline="") as f:
        listed = {(int(r["m"]), int(r["n"])) for r in csv.DictReader(f)}
    assert listed == {k for k, t in status.items() if not t}
    with open(CENSUS / "jobs/undecided_after_r028_m151_250.csv", newline="") as f:
        before = {(int(r["m"]), int(r["n"])) for r in csv.DictReader(f)}
    assert len(before) == 577 and listed < before
    with open(LVALUES / "lcert_c18_batch3_m151_250.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 81 and sum(r["certified"] == "True" for r in rows) == 22
    earlier = set()
    for i in (1, 2):
        with open(LVALUES / f"lcert_c18_batch{i}_m151_250.csv", newline="") as f:
            earlier |= {(r["m"], r["n"], r["curve"]) for r in csv.DictReader(f)}
    assert not earlier & {(r["m"], r["n"], r["curve"]) for r in rows}   # the batches do not overlap
