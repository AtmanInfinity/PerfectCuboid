# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Tests for tools/make_site_figures.py."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "src")]

pytest.importorskip("matplotlib")
import make_site_figures as msf


def test_bands_count_every_m_in_the_status_tables_as_computed(tmp_path):
    """The bands chart once stopped at m = 250 and drew 201-300 as half not started."""
    status = tmp_path / "status.csv"
    rows = [f"{m},{n},cov_qc" for m, n in msf.fibers(201, 300)]
    status.write_text("m,n,settled_by\n" + "\n".join(rows) + "\n", encoding="utf-8")
    out = tmp_path / "bands.svg"
    msf.draw_bands([str(status)], str(out))
    svg = out.read_text(encoding="utf-8")
    total = len(msf.fibers(201, 300))
    assert f"of the {total:,} computed" in svg
