"""R-042: 49 further fibers with 151 <= m <= 250 excluded by proved covering-curve QC (Cycle 24)."""
import csv
import json
from pathlib import Path

from fiber_status import collect, summary

ROOT = Path(__file__).resolve().parent.parent
CENSUS = ROOT / "data/census"
LVALUES = ROOT / "data/lvalues"
QC_FILES = [
    CENSUS / "covering_qc_proved_m151_200.csv",
    CENSUS / "covering_qc_proved_m201_250.csv",
]
LOCALSETS = [
    (CENSUS / "covering_qc_localsets_m151_200.jsonl", QC_FILES[0]),
    (CENSUS / "covering_qc_localsets_m201_250.jsonl", QC_FILES[1]),
]


def _fibers(path: Path) -> set[tuple[int, int]]:
    with open(path, newline="") as f:
        return {(int(r["m"]), int(r["n"])) for r in csv.DictReader(f)}


def status():
    """Status of fibers with 151 <= m <= 250 after R-038 and R-042 (used by build_status.py)."""
    return collect(
        151,
        250,
        pair_census=str(CENSUS / "pair_census_m151_250.csv"),
        e2_census=str(CENSUS / "e2_census_undecided_m151_250.csv"),
        isogeny_rank=[str(CENSUS / "isogeny_rank_m151_250.csv")],
        covering=[
            str(CENSUS / "covering_m151_250.csv"),
            str(CENSUS / "covering_etr_m151_250.csv"),
        ],
        lcert=[str(LVALUES / f"lcert_c18_batch{i}_m151_250.csv") for i in (1, 2, 3, 4, 5, 6)],
        covering_qc_proved=[str(p) for p in QC_FILES],
    )


def test_r042_counts_and_open_list():
    st = status()
    assert summary(st) == {"fibers": 8125, "settled": 7632, "open": 493}
    open_now = {k for k, t in st.items() if not t}
    assert open_now == _fibers(CENSUS / "jobs/undecided_after_r042_m151_250.csv")
    before = _fibers(CENSUS / "jobs/undecided_after_r038_m151_250.csv")
    new = before - open_now
    assert len(before) == 542 and len(new) == 49
    assert sum(1 for m, _ in new if 151 <= m <= 200) == 28
    assert sum(1 for m, _ in new if 201 <= m <= 250) == 21
    assert sum(1 for m, _ in open_now if 151 <= m <= 200) == 210
    assert sum(1 for m, _ in open_now if 201 <= m <= 250) == 283


def test_r042_localsets_and_eligibility():
    with open(CENSUS / "covering_m151_250.csv", newline="") as f:
        covering = {(int(r["m"]), int(r["n"])): r["other_classes"] for r in csv.DictReader(f)}
    for ls_path, qc_path in LOCALSETS:
        with open(qc_path, newline="") as f:
            excl = [r for r in csv.DictReader(f) if r["excluded"] == "True"]
        assert excl
        assert all(r["final_surv"] == "0" for r in excl)
        assert all(covering[(int(r["m"]), int(r["n"]))] == "0" for r in excl)
        with open(ls_path) as f:
            checks = [json.loads(line) for line in f if line.strip()]
        assert not any("error" in c or c.get("outside") for c in checks)
        specs = {(int(r["m"]), int(r["n"]), r["family"]) for r in excl}
        assert {(c["m"], c["n"], c["family"]) for c in checks} == specs
