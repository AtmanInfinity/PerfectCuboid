# SPDX-FileCopyrightText: 2027 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""R-054 (Cycle 31): 117 fibers in 101-300 settled since R-052 by proved t2 QC, proved cross QC,
proved covering QC and certified L-values, each backed by a committed row."""
import csv
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CENSUS = ROOT / "data/census"
LVALUES = ROOT / "data/lvalues"
AFTER_R052 = ("jobs/undecided_after_r052_m101_150.csv", "jobs/undecided_after_r052_m151_250.csv",
              "jobs/undecided_after_r052_m251_300.csv")


def _rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def _keys(rows):
    return {(int(r["m"]), int(r["n"])) for r in rows}


def _status():
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, str(ROOT / "tools/build_status.py"), tmp], check=True, cwd=ROOT)
        out = {}
        for path in Path(tmp).glob("status_m*.csv"):
            for r in _rows(path):
                out[(int(r["m"]), int(r["n"]))] = set(r["settled_by"].split())
        return out


def _backing():
    """Every fiber with an excluding proved QC row or a certified L-value row of Cycle 31."""
    out = {}
    for path in sorted(CENSUS.glob("*_qc_proved_c31*.csv")):
        if "not_excluded" in path.name:
            continue
        for r in _rows(path):
            if r["excluded"] == "True":
                assert r["final_surv"] == "0", (path.name, r["m"], r["n"])
                out.setdefault((int(r["m"]), int(r["n"])), set()).add(path.name)
    for path in sorted(LVALUES.glob("lcert*_c31*.csv")):
        if "crosscheck" in path.name:
            continue
        for r in _rows(path):
            if r["certified"] == "True":
                out.setdefault((int(r["m"]), int(r["n"])), set()).add(path.name)
    return out


def test_r054_closures_are_backed_by_committed_rows():
    st = _status()
    before = set()
    for name in AFTER_R052:
        before |= _keys(_rows(CENSUS / name))
    assert len(before) == 222
    closed = {k for k in before if st[k]}
    backing = _backing()
    assert len(closed) >= 117                        # 117 at R-054; later results close more
    r054 = {k for k in closed if k in backing}
    assert len(r054) == 117 and set(backing) == r054   # every Cycle 31 row settles a fiber open after R-052
    bands = Counter("101-200" if m <= 200 else "201-300" for m, _ in r054)
    assert bands == {"101-200": 29, "201-300": 88}


def test_r054_covering_rows_need_no_other_class():
    cov = {}
    for path in CENSUS.glob("covering_qc_proved_c31*.csv"):
        cov.update({(int(r["m"]), int(r["n"])): r for r in _rows(path) if r["excluded"] == "True"})
    assert len(cov) == 13
    census = {}
    for path in CENSUS.glob("covering_m*.csv"):
        for r in _rows(path):
            if "other_classes" in r:
                census[(int(r["m"]), int(r["n"]))] = r["other_classes"]
    assert all(census.get(k) == "0" for k in cov), sorted(k for k in cov if census.get(k) != "0")


def test_r054_covering_rerun_from_committed_rows():
    rerun = _rows(CENSUS / "jobs/rerun_c31_covering_m151_300.csv")
    assert all(r["excluded"] == "True" and r["final_surv"] == "0" for r in rerun)
    cov = set()
    for path in CENSUS.glob("covering_qc_proved_c31*.csv"):
        cov |= {(int(r["m"]), int(r["n"])) for r in _rows(path) if r["excluded"] == "True"}
    assert _keys(rerun) == cov and len(cov) == 13
