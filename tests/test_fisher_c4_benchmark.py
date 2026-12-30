# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Tests for tools/fisher_c4_benchmark.py and data/benchmarks/c4_split_square_suite.json."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import fisher_c4_benchmark as fcb

NEEDS_RATPOINTS = pytest.mark.skipif(
    not __import__("fisher_four_descent_search").DEFAULT_RATPOINTS.is_file(),
    reason="ratpoints not found (set RATPOINTS or put it on PATH)")



def test_load_suite_schema() -> None:
    curves = fcb.load_suite(fcb.DEFAULT_SUITE)
    assert len(curves) >= 4
    ids = {c["id"] for c in curves}
    assert "pc_231_200_dual_rescue" in ids
    assert "pc_271_144_timeout_rescue" in ids
    for c in curves:
        assert isinstance(c.get("id"), str) and c["id"]
        assert c.get("model") in {"2tors", "weierstrass"}
        assert isinstance(c.get("expected_c4_hit"), bool)


@NEEDS_RATPOINTS
def test_run_suite_dual_2isogeny_curve() -> None:
    res = fcb.run_suite(ids={"pc_231_200_dual_rescue"}, bound=100000, max_seconds=10.0, processes=1)
    assert len(res) == 1
    assert res[0]["found"] is True
    assert res[0]["cs"] == [93361, 93361, 0, 0]
