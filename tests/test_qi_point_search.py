# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Tests for src/qi_point_search.py."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import qi_point_search as qps


def test_search_qi_finds_known_rational_point() -> None:
    # A: x0^2 + x1^2 - 5*x2^2 = 0, B: x0^2 - x1^2 + 3*x3^2 = 0
    # Solution: (x0, x1, x2, x3) = (1, 2, 1, 1) -> 1+4-5=0, 1-4+3=0
    A = ((2, 0, 0, 0), (0, 2, 0, 0), (0, 0, -10, 0), (0, 0, 0, 0))
    B = ((2, 0, 0, 0), (0, -2, 0, 0), (0, 0, 0, 0), (0, 0, 0, 6))
    pts = qps.search_qi_points_p3(A, B, bound=5, max_points=4)
    assert pts
    assert all(qps.is_on_qi(A, B, pt) for pt in pts)
    assert any(tuple(abs(v) for v in pt) == (1, 2, 1, 1) for pt in pts)


def test_search_qi_finds_nonunit_point() -> None:
    # Target point (3, 5, 2, 7):
    # A: x0^2 + x1^2 - 8*x2^2 - 2? Use simple linear combo:
    # x0^2 + x2^2 - x3^2 + 36 = 0 -> better homogeneous:
    # A: 9*x2^2 - 4*x0^2 = 0 (3*2 = 6), B: 49*x2^2 - 4*x3^2 = 0 -> both depend on x0, x3
    # Non-trivial: A: x0^2 + x1^2 + x2^2 - 38*x3^2/49? Use clean integer coeffs:
    # x0=3, x1=5, x2=2, x3=7 -> x0^2=9, x1^2=25, x2^2=4, x3^2=49
    # A: x0^2 + x1^2 + x2^2 - x3^2 + 11*x2^2? 9+25+4+44=82. Just:
    # A: x0^2 + 2*x1^2 - 14*x2^2 - x3^2? 9+50-56-49=-46.
    # A: x0^2 + x1^2 + 4*x2^2 - x3^2? 9+25+16-49=1.
    # A: 2*x0^2 + x1^2 + 3*x2^2 - x3^2? 18+25+12-49=6.
    # A: 2*x0^2 + x1^2 - 11*x2^2 - x3^2? 18+25-44-49=-50.
    # A: x0^2 + x1^2 + 3*x2^2 - x3^2 = 9+25+12-49 = -3.
    # Easy: A: x0^2 + x1^2 - 2*x2^2 - 26 -> homogeneous:
    # x0*x3 = 21, x1*x2 = 10 -> 10*(x0*x3) - 21*(x1*x2) = 0
    # x0^2 + x1^2 = 34, x2^2*10? Wait: x0^2 + x1^2 - 3*x2^2 - ... 34 = 49 - 15; 15 is not 4k
    # x0^2 + x2^2 = 13, x3^2 - x1^2 = 24. Just x0^2 + 4*x1^2 - x3^2 - 60: 9+100-49=60=15*x2^2!
    # A: x0^2 + 4*x1^2 - 15*x2^2 - x3^2 = 0 (9 + 100 - 60 - 49 = 0)
    # B: 10*x0*x3 - 21*x1*x2 = 0 (210 - 210 = 0)
    A = ((2, 0, 0, 0), (0, 8, 0, 0), (0, 0, -30, 0), (0, 0, 0, -2))
    B = ((0, 0, 0, 10), (0, 0, -21, 0), (0, -21, 0, 0), (10, 0, 0, 0))
    assert qps.is_on_qi(A, B, (3, 5, 2, 7))
    pts = qps.search_qi_points_p3(A, B, bound=8, max_points=4)
    assert any(pt in {(3, 5, 2, 7), (-3, -5, -2, -7)} for pt in pts)


def test_search_qi_empty_on_locally_insoluble() -> None:
    # A: x0^2 + x1^2 + x2^2 + x3^2 = 0 has no real nonzero points
    A = ((2, 0, 0, 0), (0, 2, 0, 0), (0, 0, 2, 0), (0, 0, 0, 2))
    B = ((2, 0, 0, 0), (0, -2, 0, 0), (0, 0, 2, 0), (0, 0, 0, -2))
    assert qps.search_qi_points_p3(A, B, bound=4, max_points=1) == []
