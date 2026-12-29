# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Tests for src/fisher_four_descent_search.py."""
from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import fisher_four_descent_search as fds


def test_map_stage1_point_exact() -> None:
    # E : y^2 = x(x^2 + 0*x - 25) = x^3 - 25x (congruent number curve for 5).
    # Point (-4, 6) has (-4)^3 - 25*(-4) = -64 + 100 = 36 = 6^2.
    # For xi1 = -1: w^2 = -u^4 + 25*v^4; (u, v, w) = (2, 1, 3) gives -16 + 25 = 9 = 3^2
    pt = fds.map_stage1_point(0, -25, -1, 2, 1, 3)
    assert pt == (Fraction(-4, 1), Fraction(-6, 1))
    assert fds.verify_point_on_curve(0, -25, pt[0], pt[1])


def test_quartic_from_bqf_product_exact() -> None:
    # (u^2 + 2u + 3)(4u^2 + 5u + 6) = 4u^4 + 13u^3 + 28u^2 + 27u + 18
    assert fds._quartic_from_bqf_product((1, 2, 3), (4, 5, 6)) == (18, 27, 28, 13, 4)


def test_search_curve_fisher_finds_congruent_number_5() -> None:
    from fiber_curves import new_pari

    pari = new_pari()
    pt = fds.search_curve_fisher(pari, 0, -25, xi1_candidates=[-1, 1, -5, 5], bound=50, max_seconds=10.0)
    assert pt is not None
    assert fds.verify_point_on_curve(0, -25, pt.x, pt.y)
    assert fds.is_infinite_order(pari, 0, -25, pt.x, pt.y)
