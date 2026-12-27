# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Tests for the Sage-free cypari2 backend adapter (src/pari_descent_adapter.py)."""
from __future__ import annotations

from fractions import Fraction

import pytest

cypari2 = pytest.importorskip("cypari2")

from pari_descent_adapter import hilbert_bit, minimal_model_change, rational_conic_point


def test_rational_conic_point_soluble_and_obstructed():
    pari = cypari2.Pari()
    # 2x^2 + 3y^2 - 11z^2 = 0 has rational points (e.g. (2, 1, +-1))
    H_ok = [[2, 0, 0], [0, 3, 0], [0, 0, -11]]
    x, y, z = rational_conic_point(pari, H_ok)
    assert (x, y, z) != (0, 0, 0)
    assert 2 * x * x + 3 * y * y - 11 * z * z == 0

    # 3x^2 + 5y^2 - 7z^2 = 0 is obstructed at p = 3
    H_bad = [[3, 0, 0], [0, 5, 0], [0, 0, -7]]
    with pytest.raises(ArithmeticError, match="obstruction=3"):
        rational_conic_point(pari, H_bad)

    # Basis-vector shortcut
    H_basis = [[0, 1, 0], [1, 3, 0], [0, 0, -5]]
    assert rational_conic_point(pari, H_basis) == (Fraction(1), Fraction(0), Fraction(0))


def test_minimal_model_change_on_65_12_er():
    pari = cypari2.Pari()
    # (65, 12) trace curve reduced twist E_r: y^2 = x^3 - 25465440 x^2 - 202235731763521 x
    ainvs = (0, -25465440, 0, -202235731763521, 0)
    min_ainvs, urst = minimal_model_change(pari, ainvs)
    assert len(min_ainvs) == 5
    assert len(urst) == 4
    assert urst[0] != 0
    # Cross-check with PARI ellchangecurve
    E = pari.ellinit(list(ainvs))
    v = [pari(c.numerator) / pari(c.denominator) for c in urst]
    E2 = pari.ellchangecurve(E, v)
    for i in range(5):
        assert Fraction(int(pari.numerator(E2[i])), int(pari.denominator(E2[i]))) == min_ainvs[i]


def test_hilbert_bit_matches_reciprocity():
    pari = cypari2.Pari()
    for a, b in [(-1, -1), (2, 3), (5, 795795), (-1, 795795), (3, -7)]:
        places = ["real", 2, 3, 5, 7, 11, 13, 53]
        assert sum(hilbert_bit(pari, a, b, p) for p in places) % 2 == 0
