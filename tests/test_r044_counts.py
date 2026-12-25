"""R-044: 2 further fibers with m <= 100 re-proved by deeper primes in proved covering QC (Cycle 24)."""
import csv
import json
from pathlib import Path

from fiber_status import collect, summary

ROOT = Path(__file__).resolve().parent.parent
CENSUS = ROOT / "data/census"
LVALUES = ROOT / "data/lvalues"
QC_C24 = CENSUS / "covering_qc_proved_c24_m2_100.csv"
LOCALSETS_C24 = CENSUS / "covering_qc_localsets_c24_m2_100.jsonl"
NEW = {(64, 49), (67, 66)}


def _fibers(path: Path) -> set[tuple[int, int]]:
    with open(path, newline="") as f:
        return {(int(r["m"]), int(r["n"])) for r in csv.DictReader(f)}


def status():
    """Status of fibers with m <= 100 after R-035, R-037, and R-044 (used by build_status.py)."""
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
        covering_qc_proved=[str(CENSUS / "covering_qc_proved_m2_100.csv"), str(QC_C24)],
    )


def test_r044_counts_and_open_list():
    st = status()
    assert summary(st) == {"fibers": 2040, "settled": 2011, "open": 29}
    open_now = {k for k, t in st.items() if not t}
    assert open_now == _fibers(CENSUS / "jobs/undecided_after_r044_m2_100.csv")
    before = _fibers(CENSUS / "jobs/undecided_after_r037_m2_100.csv")
    assert len(before) == 31 and before - open_now == NEW


def test_r044_localsets_and_rows():
    with open(CENSUS / "covering_m2_100.csv", newline="") as f:
        covering = {(int(r["m"]), int(r["n"])): r["other_classes"] for r in csv.DictReader(f)}
    with open(QC_C24, newline="") as f:
        excl = [r for r in csv.DictReader(f) if r["excluded"] == "True"]
    assert {(int(r["m"]), int(r["n"])) for r in excl} == NEW
    assert all(r["final_surv"] == "0" for r in excl)
    assert all(covering[(int(r["m"]), int(r["n"]))] == "0" for r in excl)
    with open(LOCALSETS_C24) as f:
        checks = [json.loads(line) for line in f if line.strip()]
    assert len(checks) == 48
    assert not any("error" in c or c.get("outside") for c in checks)
    assert {(c["m"], c["n"], c["family"]) for c in checks} == {
        (64, 49, "X_puv"),
        (67, 66, "X_muv"),
    }
