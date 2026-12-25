"""R-036: certified L-values on the large curves with 151 <= m <= 250 (fifth batch, Cycle 20)."""
import csv
from pathlib import Path

from fiber_status import collect, summary

ROOT = Path(__file__).resolve().parent.parent
CENSUS = ROOT / "data/census"
LVALUES = ROOT / "data/lvalues"
NEW = {(239, 20), (213, 68), (217, 120), (222, 203), (238, 211), (244, 189)}


def _status(batches):
    return collect(151, 250, pair_census=str(CENSUS / "pair_census_m151_250.csv"),
                   e2_census=str(CENSUS / "e2_census_undecided_m151_250.csv"),
                   isogeny_rank=[str(CENSUS / "isogeny_rank_m151_250.csv")],
                   covering=[str(CENSUS / "covering_m151_250.csv"), str(CENSUS / "covering_etr_m151_250.csv")],
                   lcert=[str(LVALUES / f"lcert_c18_batch{i}_m151_250.csv") for i in batches])


def test_r036_counts_and_open_list():
    status = _status((1, 2, 3, 4, 5))
    assert summary(status) == {"fibers": 8125, "settled": 7580, "open": 545}
    with open(CENSUS / "jobs/undecided_after_r036_m151_250.csv", newline="") as f:
        listed = {(int(r["m"]), int(r["n"])) for r in csv.DictReader(f)}
    assert listed == {k for k, t in status.items() if not t}
    with open(CENSUS / "jobs/undecided_after_r033_m151_250.csv", newline="") as f:
        before = {(int(r["m"]), int(r["n"])) for r in csv.DictReader(f)}
    assert len(before) == 551 and before - listed == NEW


def test_r036_rows():
    with open(LVALUES / "lcert_c18_batch5_m151_250.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    with open(LVALUES / "jobs/lcert_c18_large_jobs_m151_250.csv", newline="") as f:
        jobs = {(r["m"], r["n"], r["curve"]) for r in csv.DictReader(f)}
    earlier = set()
    for i in (1, 2, 3, 4):
        with open(LVALUES / f"lcert_c18_batch{i}_m151_250.csv", newline="") as f:
            earlier |= {(r["m"], r["n"], r["curve"]) for r in csv.DictReader(f)}
    keys = {(r["m"], r["n"], r["curve"]) for r in rows}
    assert len(rows) == 56 and keys <= jobs and not keys & earlier
    assert {(int(r["m"]), int(r["n"])) for r in rows if r["certified"] == "True"} == NEW
