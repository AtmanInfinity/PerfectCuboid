"""R-035: the fibers with m <= 100 re-proved with this project's own tests (Cycle 20)."""
import csv
from collections import Counter
from pathlib import Path

from fiber_status import collect, summary

ROOT = Path(__file__).resolve().parent.parent
CENSUS = ROOT / "data/census"
LVALUES = ROOT / "data/lvalues"


def _fibers(path):
    with open(path, newline="") as f:
        return {(int(r["m"]), int(r["n"])) for r in csv.DictReader(f)}


def _status(with_new=True, lcert_batch=True):
    new = {}
    if with_new:
        new = {"pair_census": str(CENSUS / "pair_census_m2_100.csv"),
               "e2_census": str(CENSUS / "e2_census_m2_100.csv"),
               "isogeny_rank": [str(CENSUS / "isogeny_rank_m2_100.csv")],
               "covering": [str(CENSUS / "covering_m2_100.csv"), str(CENSUS / "covering_etr_m2_100.csv")]}
    lcert = [str(LVALUES / "e3_lcert_m2_150.csv")]
    if lcert_batch:
        lcert.append(str(LVALUES / "lcert_r035_batch1_m2_100.csv"))
    return collect(2, 100, e3_census=str(CENSUS / "fiber_census_m2_100.json"),
                   e3_lvalues=str(LVALUES / "e3_lvalues_ambiguous_m2_150.csv"), lcert=lcert, **new)


def test_r035_counts_and_lists():
    before = _status(with_new=False, lcert_batch=False)
    assert summary(before) == {"fibers": 2040, "settled": 827, "open": 1213}
    assert {k for k, t in before.items() if not t} == _fibers(CENSUS / "jobs/undecided_after_e3_m2_100.csv")
    quick = _status(lcert_batch=False)
    assert summary(quick) == {"fibers": 2040, "settled": 1961 - 38, "open": 79 + 38}
    status = _status()
    assert summary(status) == {"fibers": 2040, "settled": 1961, "open": 79}
    assert {k for k, t in status.items() if not t} == _fibers(CENSUS / "jobs/undecided_after_r035_m2_100.csv")


def test_r035_method_counts():
    status = _status(lcert_batch=False)
    todo = _fibers(CENSUS / "jobs/undecided_after_e3_m2_100.csv")
    first = Counter(min(status[k]) if status[k] else "none" for k in todo)
    assert sum(v for k, v in first.items() if k != "none") == 1096
    assert first["none"] == 117
    with open(CENSUS / "covering_m2_100.csv", newline="") as f:
        assert {r["other_classes"] for r in csv.DictReader(f)} == {"0"}
    assert len(_fibers(CENSUS / "jobs/undecided_after_isogeny_m2_100.csv")) == 351


def test_r035_lcert_rows():
    with open(LVALUES / "lcert_r035_batch1_m2_100.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    with open(LVALUES / "jobs/lcert_r035_jobs_m2_100.csv", newline="") as f:
        jobs = {(r["m"], r["n"], r["curve"]) for r in csv.DictReader(f)}
    assert len(jobs) == 214 and len(rows) == 182
    assert {(r["m"], r["n"], r["curve"]) for r in rows} <= jobs
    certified = [r for r in rows if r["certified"] == "True"]
    assert len(certified) == 39 and len({(r["m"], r["n"]) for r in certified}) == 38
    assert Counter(r["curve"] for r in certified) == {"e2b": 17, "uw": 12, "e_minus": 4, "e_plus": 3, "uv": 3}
