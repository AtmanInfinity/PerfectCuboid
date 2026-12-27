# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Regression tests for tools/fiber_history.py across the real repo census files."""
from __future__ import annotations

import csv
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_fiber_history_summary_and_exports(tmp_path: Path):
    summary_path = tmp_path / "summary.json"
    open_path = tmp_path / "open_m2_100.csv"
    cond_path = tmp_path / "cond_m2_100.csv"
    jobs_path = tmp_path / "jobs_t2_m2_100.csv"
    r = subprocess.run(
        [
            sys.executable,
            str(ROOT / "tools" / "fiber_history.py"),
            "--repo-root", str(ROOT),
            "--band", "2-100",
            "--summary-json", str(summary_path),
            "--write-open", str(open_path),
            "--write-conditional", str(cond_path),
            "--write-jobs", "t2_qc", str(jobs_path),
            "--skip-tried",
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    assert "Scanned" in r.stdout
    data = json.loads(summary_path.read_text(encoding="utf-8"))
    # Exact band totals must stay aligned with the master-tuple census
    assert data["bands"]["2-100"]["total"] == 2040
    assert data["bands"]["101-200"]["total"] == 6116
    assert data["bands"]["201-300"]["total"] == 10125
    assert data["total_fibers"] == sum(b["total"] for b in data["bands"].values())
    assert "e3_descent" in data["methods"]
    assert data["methods"]["e3_descent"]["succeeded"] > 0
    assert "failure_features" in data
    assert "v2_V" in data["failure_features"]
    assert "m_plus_n_mod8" in data["failure_features"]
    assert isinstance(data["edges"], list)
    assert isinstance(data["complement_edges"], list)

    # Open CSV matches band summary count
    with open(open_path, newline="") as f:
        open_rows = list(csv.DictReader(f))
    assert len(open_rows) == data["bands"]["2-100"]["open"]

    # Conditional CSV matches band summary count
    with open(cond_path, newline="") as f:
        cond_rows = list(csv.DictReader(f))
    assert len(cond_rows) == data["bands"]["2-100"]["closed_cond"]

    # Jobs CSV is a valid subset of open rows
    with open(jobs_path, newline="") as f:
        job_rows = list(csv.DictReader(f))
    assert len(job_rows) <= len(open_rows)
