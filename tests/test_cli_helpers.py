# SPDX-FileCopyrightText: 2026 PerfectCuboid contributors
# SPDX-License-Identifier: Apache-2.0
"""Tests for shared CLI helpers, run-control options, and flag parity across pipeline scripts."""
import csv
import os
import subprocess
import sys
import time
from pathlib import Path

from fiber_curves import (
    apply_common_filters,
    default_processes,
    read_open_fibers,
    run_resumable,
    write_open_fibers,
)

ROOT = Path(__file__).resolve().parents[1]


def _slow_echo(job):
    time.sleep(0.05)
    return {"m": job[0], "n": job[1], "status": "ok"}


def test_default_processes_explicit_and_auto():
    assert default_processes(3) == 3
    auto = default_processes(0)
    assert 1 <= auto <= (os.cpu_count() or 1)


def test_read_open_fibers_both_formats(tmp_path):
    mn_csv = tmp_path / "mn.csv"
    mn_csv.write_text("m,n\n5,2\n7,4\n")
    assert read_open_fibers(mn_csv) == {(5, 2), (7, 4)}

    st_csv = tmp_path / "status.csv"
    st_csv.write_text("m,n,settled_by\n5,2,e3\n7,4,\n9,2, \n")
    assert read_open_fibers(st_csv) == {(7, 4), (9, 2)}


def test_apply_common_filters_and_write_open(tmp_path):
    open_csv = tmp_path / "open.csv"
    assert write_open_fibers(open_csv, [(7, 4), (5, 2), (7, 4), (11, 2)]) == 3
    jobs = [(5, 2, "uv"), (6, 1, "uv"), (7, 4, "uw"), (11, 2, "uv")]
    assert apply_common_filters(jobs, open_csv=open_csv, m_range=(5, 8), limit=1) == [(5, 2, "uv")]


def test_run_resumable_dry_run_retry_failed_and_time_budget(tmp_path, capsys):
    out = tmp_path / "out.csv"
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["m", "n", "status"])
        w.writeheader()
        w.writerow({"m": 5, "n": 2, "status": "ok"})
        w.writerow({"m": 7, "n": 4, "status": "timeout"})

    jobs = [(5, 2), (7, 4), (9, 2)]
    run_resumable(jobs, ("m", "n"), _slow_echo, str(out), ["m", "n", "status"], dry_run=True)
    assert "2 done, 1 to do" in capsys.readouterr().out

    run_resumable(
        jobs, ("m", "n"), _slow_echo, str(out), ["m", "n", "status"],
        dry_run=True, retry_failed=True,
    )
    assert "1 failed to retry" in capsys.readouterr().out

    run_resumable(
        jobs, ("m", "n"), _slow_echo, str(out), ["m", "n", "status"],
        processes=1, retry_failed=True, time_budget=0.0,
    )
    with open(out, newline="") as f:
        rows = list(csv.DictReader(f))
    assert rows == [{"m": "5", "n": "2", "status": "ok"}]


def test_pipeline_scripts_help_flags():
    ctrl = ("--time-budget", "--dry-run", "--retry-failed", "--m-range", "--limit")
    expected = {
        "isogeny_rank.py": ("--processes", "--deadline", "--skip-settled", "--open", "--write-open", *ctrl),
        "pair_census.py": ("--processes", "--deadline", "--open", *ctrl),
        "e2_census.py": ("--processes", "--deadline", "--open", *ctrl),
        "covering_census.py": ("--processes", "--deadline", "--open", "--write-open", *ctrl),
        "pair_lvalues.py": (
            "--processes", "--deadline", "--skip-settled",
            "--cheapest-first", "--max-conductor", "--open", "--prescreen", "--memory-gb", *ctrl,
        ),
        "e3_lvalues.py": ("--processes", "--deadline", "--max-conductor", "--open", "--prescreen", *ctrl),
        "lcert_census.py": (
            "--processes", "--deadline", "--skip-settled",
            "--cheapest-first", "--max-terms", "--open", "--prescreen", "--memory-gb", *ctrl,
        ),
        "parity_triage.py": ("--processes", "--deadline", "--prescreen", *ctrl),
        "magma_descent.py": ("--processes", "--deadline", *ctrl),
        "covering_qc_proved.py": ("--processes", "--deadline", "--skip-settled", "--memory-gb", *ctrl),
        "covering_qc_localsets.py": ("--processes", "--from-csv", "--limit"),
        "cross_qc.py": ("--processes", "--deadline", "--open", "--memory-gb", *ctrl),
        "open_invariants.py": ("--processes", "--deadline", "--open", *ctrl),
        "generator_search.py": ("--threads", "--open", "--time-budget"),
    }
    env = dict(os.environ, PYTHONPATH=str(ROOT / "src"))
    for script, flags in expected.items():
        res = subprocess.run(
            [sys.executable, str(ROOT / "src" / script), "--help"],
            env=env, capture_output=True, text=True, check=True,
        )
        for flag in flags:
            assert flag in res.stdout, f"{script} missing {flag}"
