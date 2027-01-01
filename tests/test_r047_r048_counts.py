"""R-047 and R-048 (cycle 30, interim): the fibers that rest on the proved t2 / cross QC reruns, H-QC and Theta_4."""
import csv
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OLD = {"t2_qc", "t2_qc_c27", "cross_qc", "cross_qc_c27"}
NEW = {"t2_qc_proved", "cross_qc_proved", "h_qc"}


def _status():
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, str(ROOT / "tools/build_status.py"), tmp], check=True, cwd=ROOT)
        out = {}
        for path in Path(tmp).glob("status_m*.csv"):
            with open(path, newline="") as f:
                for r in csv.DictReader(f):
                    out[(int(r["m"]), int(r["n"]))] = set(r["settled_by"].split())
        return out


def test_r047_r048_fiber_counts():
    st = _status()
    tagged = {k for k, v in st.items() if v & NEW}
    low, high = {k for k in tagged if k[0] <= 100}, {k for k in tagged if k[0] > 100}
    assert len(low) == 23 and (32, 15) in low            # 22 t2/cross fibers and (32, 15) by h_qc
    assert st[(65, 12)] == {"covering_e_tr_theta4"}
    later = {(199, 44)}                                  # h_qc after R-048 was recorded; not part of R-048
    later |= {(210, 149), (289, 276), (298, 277)}        # cross_qc_proved rows of R-052
    # R-048's 311 fibers with m > 100 are tagged; later results add more tags, never remove them
    assert len(high - later) >= 311 and (246, 161) in high and later <= high
    assert not [k for k, v in st.items() if v and v <= OLD]  # nothing rests on the unproved root counts alone
    assert all(st[k] for k in st if k[0] <= 100)        # every fiber with m <= 100 settled
