# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Tests for tools/sieve_projection_study.py."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import sieve_projection_study as sps


def test_exp1_single_fiber_345_mod_13() -> None:
    res = sps.exp1_single_fiber(3, 4, 5, 13)
    assert res["indep_pairs"] > 0
    assert res["common_lifts"] > 0
    assert res["common_lifts"] <= res["indep_pairs"]
    assert 0.0 < res["retention_ratio"] <= 1.0
    assert res["bits_lost"] is not None and res["bits_lost"] >= 0.0


def test_full_study_runs(tmp_path: Path) -> None:
    rep = sps.run_study(ROOT, tmp_path / "meta.sqlite")
    for k in (
        "exp1_projection_loss",
        "exp2_lift_levels",
        "exp3_method_overlap",
        "exp4_height_terms",
        "exp5_congruence_scan",
    ):
        assert k in rep
    assert "2-100" in rep["exp2_lift_levels"]
    assert "101-200" in rep["exp2_lift_levels"]
    assert rep["exp1_projection_loss"]["measurements"] > 0
