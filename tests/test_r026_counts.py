"""R-026: covering classes on the fibers with 151 <= m <= 250 left open by R-024 (Cycle 18)."""
import csv
from pathlib import Path

from fiber_status import collect, summary

ROOT = Path(__file__).resolve().parent.parent
CENSUS = ROOT / "data/census"
TRACE = ("e_tr_torsion", "e_tr_iso_upper", "e_tr_rank0", "e_tr_m1_torsion", "e_tr_m1_rank0")


def read(name):
    with open(CENSUS / name, newline="") as f:
        return {(int(r["m"]), int(r["n"])): r for r in csv.DictReader(f)}


def test_r026_counts_and_open_list():
    status = collect(151, 250, pair_census=str(CENSUS / "pair_census_m151_250.csv"),
                     e2_census=str(CENSUS / "e2_census_undecided_m151_250.csv"),
                     isogeny_rank=[str(CENSUS / "isogeny_rank_m151_250.csv")],
                     covering=[str(CENSUS / "covering_m151_250.csv"), str(CENSUS / "covering_etr_m151_250.csv")])
    assert summary(status) == {"fibers": 8125, "settled": 7431, "open": 694}
    assert set(read("jobs/undecided_after_r026_m151_250.csv")) == {k for k, t in status.items() if not t}


def test_two_trace_runs_agree_and_other_classes_vanish():
    main, etr = read("covering_m151_250.csv"), read("covering_etr_m151_250.csv")
    assert set(main) == set(etr) == set(read("jobs/undecided_after_r024_m151_250.csv"))
    assert all(main[k][c] == etr[k][c] for k in main for c in TRACE)
    assert all(r["other_classes"] == "0" for r in main.values())
