"""R-052 (cycle 30, interim): 56 fibers in 151-300 settled by proved covering QC (53) and proved
cross QC (3), with generators first found through the Magma calculator and checked in PARI."""
import csv
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CENSUS = ROOT / "data/census"
BATCHES = ("covering_qc_proved_c30h_186_29_m151_200.csv", "covering_qc_proved_c30i_m151_200.csv",
           "covering_qc_proved_c30j_m151_200.csv", "covering_qc_proved_c30k_m151_200.csv",
           "covering_qc_proved_c30k_m201_250.csv", "covering_qc_proved_c30k_m251_300.csv")
CROSS = "cross_qc_proved_c30k_m201_300.csv"


def _rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def _excluded(path):
    return {(int(r["m"]), int(r["n"])) for r in _rows(path) if r["excluded"] == "True"}


def _status():
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, str(ROOT / "tools/build_status.py"), tmp], check=True, cwd=ROOT)
        out = {}
        for path in Path(tmp).glob("status_m*.csv"):
            for r in _rows(path):
                out[(int(r["m"]), int(r["n"]))] = set(r["settled_by"].split())
        return out


def test_r052_counts_and_reruns():
    cov = set().union(*(_excluded(CENSUS / b) for b in BATCHES))
    cross = _excluded(CENSUS / CROSS)
    assert len(cov) == 53 and len(cross) == 3 and not cov & cross
    # the reruns from the committed generators and job rows reach the same verdicts
    assert _excluded(CENSUS / "jobs/rerun_c30k_covering_m151_300.csv") == cov
    assert _excluded(CENSUS / "jobs/rerun_c30k_cross_m201_300.csv") == cross
    for r in _rows(CENSUS / "jobs/rerun_c30k_covering_m151_300.csv"):
        assert r["final_surv"] == "0"
    before = set()
    for name in ("jobs/undecided_after_r051_m151_250.csv", "jobs/undecided_after_r051_m251_300.csv"):
        before |= {(int(r["m"]), int(r["n"])) for r in _rows(CENSUS / name)}
    assert cov | cross <= before                     # all 56 were open after R-051


def test_r052_generators_are_recorded():
    gens = _rows(CENSUS / "generators_c30k_m151_300.csv")
    assert len(gens) == 37
    assert all("calculator.magma-maths.org" in g["route"] for g in gens)   # the route of each point


def test_census_after_r052():
    st = _status()
    open_now = {k for k, v in st.items() if not v}
    assert len(st) == 18281 and len(open_now) <= 222          # 222 after R-052; later results close more
    lists = set()
    for name in ("open_fibers_m101_150.csv", "open_fibers_m151_250.csv", "open_fibers_m251_300.csv",
                 "not_reproved_m2_100.csv"):
        lists |= {(int(r["m"]), int(r["n"])) for r in _rows(CENSUS / name)}
    assert open_now == lists
