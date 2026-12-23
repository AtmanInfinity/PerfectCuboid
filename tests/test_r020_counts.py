"""R-020: the fiber counts for 101 <= m <= 150 with the corrected trace curve (Cycle 14)."""
import csv
from pathlib import Path

from fiber_status import collect, summary

ROOT = Path(__file__).resolve().parent.parent
CENSUS = ROOT / "data/census"
LVALUES = ROOT / "data/lvalues"


def _r020_status(extra_lcert=(), **kw):
    return collect(
        101, 150,
        e3_census=str(CENSUS / "fiber_census_m101_150.json"),
        e3_lvalues=str(LVALUES / "e3_lvalues_ambiguous_m2_150.csv"),
        pair_census=str(CENSUS / "pair_census_m101_150.csv"),
        e2_census=str(CENSUS / "e2_census_undecided_m101_150.csv"),
        isogeny_rank=[str(CENSUS / "isogeny_rank_m101_150_complete.csv")],
        lcert=[
            str(LVALUES / "lcert_m101_150.csv"),
            str(LVALUES / "covering_lcert_m101_150.csv"),
            str(LVALUES / "covering_lcert_r019_m101_150.csv"),
            *extra_lcert,
        ],
        covering=[str(CENSUS / "covering_m101_150.csv"), str(CENSUS / "covering_etr_m101_150.csv")],
        **kw,
    )


def test_r020_counts():
    assert summary(_r020_status()) == {"fibers": 2542, "settled": 2414, "open": 128}


def test_open_lists_after_r025():
    """data/census/jobs/undecided_after_r025_m101_150.csv: open after R-020, R-021 and R-025
    (unconditional); undecided_after_r025_conditional_m101_150.csv: open if the Magma results of R-022
    are also accepted. The current lists are checked in tests/test_r029_counts.py."""
    base = _r020_status(extra_lcert=[str(LVALUES / "lcert_c15_open_m101_150.csv")])
    cond = _r020_status(extra_lcert=[str(LVALUES / "lcert_c15_open_m101_150.csv")],
                        magma_descent=[str(CENSUS / "magma_descent_m101_150.csv")])
    assert summary(base)["open"] == 121 and summary(cond)["open"] == 109
    for name, status in (("jobs/undecided_after_r025_m101_150.csv", base),
                         ("jobs/undecided_after_r025_conditional_m101_150.csv", cond)):
        with open(CENSUS / name, newline="") as f:
            listed = {(int(r["m"]), int(r["n"])) for r in csv.DictReader(f)}
        assert listed == {k for k, tests in status.items() if not tests}


def test_r020_uses_only_corrected_trace_curve():
    status = _r020_status()
    with open(CENSUS / "covering_etr_m101_150.csv", newline="") as f:
        etr = {(int(r["m"]), int(r["n"])): r for r in csv.DictReader(f)}
    assert len(etr) == 423
    for k, tests in status.items():
        if "covering_e_tr" in tests:
            assert etr[k]["e_tr_rank0"] == "True"
            assert etr[k]["e_tr_torsion"] == "4"
            assert etr[k]["other_classes"] == "0"
        assert "covering_e_tr_Lcert" not in tests
