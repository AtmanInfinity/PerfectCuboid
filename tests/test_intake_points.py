# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""tools/intake_points.py maps points to the minimal model, rejects bad points and de-duplicates."""
from __future__ import annotations

import csv
import subprocess
import sys
from pathlib import Path

import cypari2

ROOT = Path(__file__).resolve().parent.parent
pari = cypari2.Pari()


def test_intake_maps_rejects_and_dedupes(tmp_path):
    # 37a1, minimal, rank 1 with generator (0, 0); moved to a non-minimal model by u = 1/2.
    e = pari.ellinit([0, 0, 1, -1, 0])
    v = [pari("1/2"), 1, 3, 5]
    e2 = pari.ellchangecurve(e, v)
    p2 = pari.ellchangepoint([0, 0], v)
    src = tmp_path / "in.csv"
    with src.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["curve", "x", "y"])
        w.writerow([" ".join(str(e2[i]) for i in range(5)), str(p2[0]), str(p2[1])])
        w.writerow(["0 0 1 -1 0", "0", "0"])
        w.writerow(["0 0 1 -1 0", "1", "1"])
    out = tmp_path / "out.csv"
    cmd = [sys.executable, str(ROOT / "tools/intake_points.py"), str(src), str(out)]
    r = subprocess.run(cmd, capture_output=True, text=True, check=False)
    assert r.returncode == 1 and "1 new points written, 1 left out" in r.stdout
    rows = list(csv.DictReader(out.open()))
    assert rows == [{"min_curve": "0 0 1 -1 0", "x": "0", "y": "0"}]
    r = subprocess.run(cmd, capture_output=True, text=True, check=False)
    assert "0 new points written" in r.stdout
