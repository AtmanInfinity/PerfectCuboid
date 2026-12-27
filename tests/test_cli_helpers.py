# SPDX-FileCopyrightText: 2026 PerfectCuboid contributors
# SPDX-License-Identifier: Apache-2.0
"""Tests for shared CLI helpers and portable flag parity across pipeline scripts."""
import os
import subprocess
import sys
from pathlib import Path

from fiber_curves import default_processes, read_open_fibers

ROOT = Path(__file__).resolve().parents[1]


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


def test_pipeline_scripts_help_flags():
    expected = {
        "isogeny_rank.py": ("--processes", "--deadline", "--skip-settled", "--open"),
        "pair_census.py": ("--processes", "--deadline", "--open"),
        "e2_census.py": ("--processes", "--deadline", "--open"),
        "covering_census.py": ("--processes", "--deadline", "--open"),
        "pair_lvalues.py": (
            "--processes", "--deadline", "--skip-settled",
            "--cheapest-first", "--open", "--prescreen", "--memory-gb",
        ),
        "e3_lvalues.py": ("--processes", "--deadline", "--open", "--prescreen"),
        "lcert_census.py": (
            "--processes", "--deadline", "--skip-settled",
            "--cheapest-first", "--open", "--prescreen", "--memory-gb",
        ),
        "parity_triage.py": ("--processes", "--deadline", "--prescreen"),
        "magma_descent.py": ("--processes", "--deadline"),
    }
    env = dict(os.environ, PYTHONPATH=str(ROOT / "src"))
    for script, flags in expected.items():
        res = subprocess.run(
            [sys.executable, str(ROOT / "src" / script), "--help"],
            env=env, capture_output=True, text=True, check=True,
        )
        for flag in flags:
            assert flag in res.stdout, f"{script} missing {flag}"
