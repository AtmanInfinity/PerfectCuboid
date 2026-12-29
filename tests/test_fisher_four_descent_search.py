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


def test_map_dual_2isogeny_exact() -> None:
    # E : y^2 = x^3 - 25x  (a=0, b=-25), E' : Y^2 = X^3 + 100X.
    # Point (1, 10)? No: 1+100=101. Try X=5: 125+500=625=25^2 -> (5, 25) on E'.
    pt = fds.map_dual_2isogeny(0, -25, Fraction(5, 1), Fraction(25, 1))
    assert pt is not None
    assert pt == (Fraction(25, 4), Fraction(-75, 8))
    assert fds.verify_point_on_curve(0, -25, pt[0], pt[1])


def test_run_with_hard_timeout_interrupts() -> None:
    import time

    def _slow():
        time.sleep(5.0)
        return 1

    t0 = time.time()
    assert fds._run_with_hard_timeout(0.2, _slow) is None
    assert time.time() - t0 < 2.0


def test_bqf_real_represents_sign() -> None:
    assert fds._bqf_real_represents_sign((1, 0, 1), 1)
    assert not fds._bqf_real_represents_sign((1, 0, 1), -1)
    assert fds._bqf_real_represents_sign((-1, 0, -1), -1)
    assert not fds._bqf_real_represents_sign((-1, 0, -1), 1)
    assert fds._bqf_real_represents_sign((1, 0, -1), 1)
    assert fds._bqf_real_represents_sign((1, 0, -1), -1)


def test_reduce_quadric_intersection_lll_shrinks() -> None:
    from fiber_curves import new_pari

    pari = new_pari()
    A = ((2, 0, 0, 0), (0, 2, 0, 0), (0, 0, 2, 0), (0, 0, 0, 2))
    B = ((0, 0, 0, 2), (0, 0, -2, 0), (0, -2, 0, 0), (2, 0, 0, 0))
    # Scramble the pencil unimodularly to inflate coefficients
    A_big = tuple(tuple(13 * A[i][j] + 21 * B[i][j] for j in range(4)) for i in range(4))
    B_big = tuple(tuple(8 * A[i][j] + 13 * B[i][j] for j in range(4)) for i in range(4))
    assert fds._quad4_max_abs(A_big) >= 26
    rA, rB = fds.reduce_quadric_intersection_lll(A_big, B_big, pari)
    assert max(fds._quad4_max_abs(rA), fds._quad4_max_abs(rB)) < max(
        fds._quad4_max_abs(A_big), fds._quad4_max_abs(B_big)
    )
    assert max(fds._quad4_max_abs(rA), fds._quad4_max_abs(rB)) <= 4

