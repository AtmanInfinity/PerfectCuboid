"""R-049, R-050 and R-051 (cycle 30, interim): the fibers settled by the cycle-30 covering-QC batches,
by rank 0 of E_VW through its isogeny class, and by the last three single exclusions."""
import csv
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CENSUS = ROOT / "data/census"
LVALUES = ROOT / "data/lvalues"


def _status():
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, str(ROOT / "tools/build_status.py"), tmp], check=True, cwd=ROOT)
        out = {}
        for path in Path(tmp).glob("status_m*.csv"):
            with open(path, newline="") as f:
                for r in csv.DictReader(f):
                    out[(int(r["m"]), int(r["n"]))] = set(r["settled_by"].split())
        return out


R052_BATCHES = ("c30h_", "c30i_", "c30j_", "c30k_")    # the closures of R-052, recorded later


def _fibers(pattern, key, base=CENSUS):
    out = set()
    for path in sorted(base.glob(pattern)):
        if any(b in path.name for b in R052_BATCHES):
            continue
        with open(path, newline="") as f:
            out |= {(int(r["m"]), int(r["n"])) for r in csv.DictReader(f) if r.get(key) == "True"}
    return out


def _open_lists():
    """The open lists as R-051 left them (kept under jobs/ once R-052 settled more)."""
    out = set()
    for name in ("jobs/undecided_after_r052_m101_150.csv", "jobs/undecided_after_r051_m151_250.csv",
                 "jobs/undecided_after_r051_m251_300.csv", "not_reproved_m2_100.csv"):
        with open(CENSUS / name, newline="") as f:
            out |= {(int(r["m"]), int(r["n"])) for r in csv.DictReader(f)}
    return out


def test_r049_covering_qc_batches():
    st = _status()
    c30 = _fibers("covering_qc_proved_c30*.csv", "excluded")
    assert len(c30) == 269
    assert all(any(t.startswith("covering_qc_proved") for t in st[k]) for k in c30)
    only = {k for k in c30 if all(t.startswith("covering_qc_proved") for t in st[k])}
    assert len(only) == 268                     # (131, 96) is also settled by cross QC (R-048)


def test_r050_vw_isogeny_class():
    st = _status()
    iso = _fibers("isogeny_rank_vw_c30a_*.csv", "rank0")
    lcert = _fibers("lcert_vw_c30_*.csv", "certified", base=LVALUES)
    assert len(iso) == 110 and lcert == {(214, 13), (250, 167), (269, 2), (293, 24)}
    vw = iso | lcert
    assert len(vw) == 113
    assert all(st[k] <= {"pair_vw_iso", "pair_vw_Lcert"} for k in vw)   # settled by no other test


def test_r051_single_exclusions():
    st = _status()
    assert st[(248, 153)] == {"pair_uv_Lcert"}
    assert "h_qc" in st[(199, 44)] and st[(199, 44)] == {"h_qc"}
    assert "covering_e_minus_Lcert" in st[(179, 146)]       # a second proof; settled before by t2 QC
    with open(CENSUS / "pair_census_m151_250.csv", newline="") as f:
        uv = {(int(r["m"]), int(r["n"])): r for r in csv.DictReader(f)}
    assert uv[(248, 153)]["uv_torsion"] == "4"                  # face exclusion needs torsion order 4
    with open(LVALUES / "lcert_c18_batch7_m151_250.csv", newline="") as f:
        rows = {(int(r["m"]), int(r["n"])): r for r in csv.DictReader(f)}
    assert rows[(248, 153)]["conductor"] == uv[(248, 153)]["uv_conductor"]
    with open(CENSUS / "covering_m151_250.csv", newline="") as f:
        cov = {(int(r["m"]), int(r["n"])): r for r in csv.DictReader(f)}
    assert cov[(179, 146)]["other_classes"] == "0"              # covering exclusion needs other_classes = 0


def test_census_and_open_lists_after_r051():
    st = _status()
    open_now = {k for k, v in st.items() if not v}
    r051 = _open_lists()
    assert len(st) == 18281 and len(r051) == 278
    assert open_now <= r051 and len(r051 - open_now) >= 56     # R-052 settled 56 of them; later results more
    assert not [k for k in r051 if k[0] <= 100]
