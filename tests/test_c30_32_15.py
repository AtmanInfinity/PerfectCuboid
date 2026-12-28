"""Cycle 30: (32, 15) by src/cross_qc.py mode cross_2b, recorded but not counted.

E_- with E_2b (docs/math/cross-2b-qc.md) leaves no sieve survivors at p = 83, but
the root counts come from truncated series without proved tail bounds, so the row is not counted (see
tools/build_status.py and tools/fiber_history.py).
"""
import csv
from pathlib import Path

CENSUS = Path(__file__).resolve().parent.parent / "data/census"


def _rows(name):
    with open(CENSUS / name, newline="") as f:
        return list(csv.DictReader(f))


def test_c30_32_15_cross_2b_row():
    rows = [r for r in _rows("cross_qc_e2b_c30_32_15_m2_100.csv") if r["excluded"] == "True"]
    assert [r["p"] for r in rows] == ["83"]
    assert all(r["mode"] == "cross_2b" and r["pair"] == "e_minus_e2b" and r["final_surv"] == "0" for r in rows)
    assert all(int(r["p"]) < int(r["sat_B"]) for r in rows)
    other = {(r["m"], r["n"]): r["other_classes"] for r in _rows("covering_m2_100.csv")}
    assert other[("32", "15")] == "0"
