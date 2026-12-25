"""Write the current fiber-status tables (m, n, settled_by) that the site figures are drawn from.

usage: python3 tools/build_status.py OUT_DIR

Writes status_m2_100.csv, status_m101_150.csv and status_m151_250.csv. The inputs of each range are
the ones its count tests use (tests/test_r037_counts.py, tests/test_r034_counts.py,
tests/test_r038_counts.py), so the figures and the tested counts cannot drift apart.
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests")]

from test_r020_counts import _r020_status
from test_r030_counts import EXTRA
from test_r034_counts import PROVED
from test_r036_counts import _status as _status_151_250
from test_r037_counts import status as _status_2_100


def write(status, path):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["m", "n", "settled_by"])
        for (m, n), tests in sorted(status.items()):
            w.writerow([m, n, " ".join(sorted(tests))])


def main(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    write(_status_2_100(), out / "status_m2_100.csv")
    write(_r020_status(extra_lcert=EXTRA, covering_qc_proved=PROVED), out / "status_m101_150.csv")
    write(_status_151_250((1, 2, 3, 4, 5, 6)), out / "status_m151_250.csv")


if __name__ == "__main__":
    main(*sys.argv[1:])
