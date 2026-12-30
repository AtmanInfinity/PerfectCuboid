"""Cycle 30 (interim): the census rows of the proved cross_qc rerun, the H-QC runs and the Theta_4 count."""
import csv
from pathlib import Path

CENSUS = Path(__file__).resolve().parent.parent / "data/census"


def _rows(name):
    with open(CENSUS / name, newline="") as f:
        return list(csv.DictReader(f))


def test_h_qc_rows_excluded_with_no_survivor():
    rows = _rows("h_qc_c30c_32_15_m2_100.csv") + _rows("h_qc_c30c_m151_200.csv") + _rows("h_qc_c30c_m201_250.csv")
    assert {(r["m"], r["n"]) for r in rows} == {("32", "15"), ("199", "44"), ("246", "161")}
    assert all(r["excluded"] == "True" and r["final_surv"] == "0" for r in rows)


def test_cross_proved_rows():
    rows = _rows("cross_qc_proved_c30_m2_300.csv")
    assert len(rows) == 31
    out = {(r["m"], r["n"], r["mode"]) for r in rows if r["excluded"] != "True"}
    assert out == {("32", "15", "cross_e2b"), ("131", "96", "cross")}
    assert all(r["final_surv"] == "0" for r in rows if r["excluded"] == "True")
    (retry,) = _rows("cross_qc_proved_c30_131_96_m101_150.csv")
    assert (retry["m"], retry["n"], retry["excluded"], retry["final_surv"]) == ("131", "96", "True", "0")


def test_2_100_complete_with_no_flag():
    """build_status: every fiber with m <= 100 settled; none rests only on the unproved t2/cross root counts."""
    import subprocess
    import sys
    import tempfile

    root = CENSUS.parent.parent
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, str(root / "tools/build_status.py"), tmp], check=True, cwd=root)
        flagged, open_ = 0, 0
        for path in Path(tmp).glob("status_m*.csv"):
            with open(path, newline="") as f:
                for r in csv.DictReader(f):
                    tags = set(r["settled_by"].split())
                    flagged += bool(tags) and tags <= {"t2_qc", "t2_qc_c27", "cross_qc", "cross_qc_c27"}
                    open_ += int(r["m"]) <= 100 and not tags
    assert (flagged, open_) == (0, 0)
