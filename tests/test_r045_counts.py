"""R-045: 5 further fibers with m <= 100 re-proved by covering QC (Cycle 25)."""
import csv
import json
from pathlib import Path

from fiber_status import collect, summary

ROOT = Path(__file__).resolve().parent.parent
CENSUS = ROOT / "data/census"
LVALUES = ROOT / "data/lvalues"
QC_C24 = CENSUS / "covering_qc_proved_c24_m2_100.csv"
QC_C25 = CENSUS / "covering_qc_proved_c25_m2_100.csv"
LOCALSETS_C25 = CENSUS / "covering_qc_localsets_c25_m2_100.jsonl"
NEW = {(40, 1), (61, 14), (79, 58), (83, 54), (87, 28)}


def _fibers(path: Path) -> set[tuple[int, int]]:
    with open(path, newline="") as f:
        return {(int(r["m"]), int(r["n"])) for r in csv.DictReader(f)}


def status():
    """Status of fibers with m <= 100 after R-035, R-037, R-044, and R-045 (used by build_status.py)."""
    return collect(
        2,
        100,
        e3_census=str(CENSUS / "fiber_census_m2_100.json"),
        e3_lvalues=str(LVALUES / "e3_lvalues_ambiguous_m2_150.csv"),
        lcert=[
            str(LVALUES / "e3_lcert_m2_150.csv"),
            str(LVALUES / "lcert_r035_batch1_m2_100.csv"),
            str(LVALUES / "lcert_r037_batch2_m2_100.csv"),
        ],
        pair_census=str(CENSUS / "pair_census_m2_100.csv"),
        e2_census=str(CENSUS / "e2_census_m2_100.csv"),
        isogeny_rank=[str(CENSUS / "isogeny_rank_m2_100.csv")],
        covering=[str(CENSUS / "covering_m2_100.csv"), str(CENSUS / "covering_etr_m2_100.csv")],
        covering_qc_proved=[str(CENSUS / "covering_qc_proved_m2_100.csv"), str(QC_C24), str(QC_C25)],
    )


def test_r045_counts_and_open_list():
    st = status()
    assert summary(st) == {"fibers": 2040, "settled": 2016, "open": 24}
    open_now = {k for k, t in st.items() if not t}
    assert open_now == _fibers(CENSUS / "jobs/undecided_after_r045_m2_100.csv")
    before = _fibers(CENSUS / "jobs/undecided_after_r044_m2_100.csv")
    assert len(before) == 29 and before - open_now == NEW


def test_r045_localsets_and_rows():
    with open(CENSUS / "covering_m2_100.csv", newline="") as f:
        covering = {(int(r["m"]), int(r["n"])): r["other_classes"] for r in csv.DictReader(f)}
    with open(QC_C25, newline="") as f:
        excl = [r for r in csv.DictReader(f) if r["excluded"] == "True"]
    assert {(int(r["m"]), int(r["n"])) for r in excl} == NEW
    assert all(r["final_surv"] == "0" for r in excl)
    assert all(covering[(int(r["m"]), int(r["n"]))] == "0" for r in excl)
    with open(LOCALSETS_C25) as f:
        checks = [json.loads(line) for line in f if line.strip()]
    assert len(checks) == 108
    assert not any("error" in c or c.get("outside") for c in checks)
    assert {(c["m"], c["n"], c["family"]) for c in checks} == {
        (40, 1, "X_muv"),
        (61, 14, "X_puv"),
        (79, 58, "X_puv"),
        (83, 54, "X_puv"),
        (87, 28, "X_pm"),
    }
