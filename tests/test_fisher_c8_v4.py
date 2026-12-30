# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Tests for src/fisher_c8_v4.py (biquadratic V_4 C_4 -> C_8 P^3 quadric intersection)."""
from __future__ import annotations

import sys
from math import isqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import fisher_c4_descent as fc4
import fisher_c8_v4 as fc8
import fisher_four_descent_search as fds
from fisher_2power_tower import quad4_eval


def test_c4_monic_quartic_is_v4_on_204_149() -> None:
    from fiber_curves import new_pari

    pari = new_pari()
    a, b = fds._short_weierstrass_to_2tors(pari, "1 0 0 -693808011377389790 -158208441402815316214348608")
    s1, s2 = fc4.split_square_roots(a, b)
    res = fc8.c4_monic_quartic(pari, s1, s2, (149, 353, 161, 8468117))
    assert res is not None
    coeffs_desc, _c0, Fm, _f, _gq = res
    al, be = 24721, 103320
    f_val = sum(coeffs_desc[i] * (al ** (4 - i)) * (be**i) for i in range(5))
    assert f_val > 0 and isqrt(f_val) ** 2 == f_val
    gal = pari.polgalois(Fm)
    assert int(gal[0]) == 4
    assert str(gal[3]) == "E(4) = 2[x]2"


def test_v4_c8_quadrics_round_trip_recovers_54_digit_204_149() -> None:
    from fiber_curves import new_pari

    pari = new_pari()
    a, b = fds._short_weierstrass_to_2tors(pari, "1 0 0 -693808011377389790 -158208441402815316214348608")
    s1, s2 = fc4.split_square_roots(a, b)
    res = fc8.c4_monic_quartic(pari, s1, s2, (149, 353, 161, 8468117))
    assert res is not None
    _coeffs_desc, c0, Fm, f, gq = res
    al, be = 24721, 103320
    xvec = (3, -2, 1, 5)
    xi = pari.Mod(pari(f"({xvec[0]}) + ({xvec[1]})*x + ({xvec[2]})*x^2 + ({xvec[3]})*x^3"), Fm)
    elem = pari.Mod(pari(f"({c0 * al}) - ({be})*x"), Fm)
    delta = pari.lift(elem / (xi * xi))
    _Q0, _Q1, Q2, Q3, mats0, mats1 = fc8.v4_c8_quadrics(pari, Fm, delta)
    assert quad4_eval(Q2, xvec) == 0
    assert quad4_eval(Q3, xvec) == 0
    hit = fc8.c8_verify_xvec(pari, a, b, s2, 161, 8468117, f, gq, c0, mats0, mats1, Q2, Q3, xvec)
    assert hit is not None
    x, y, al_rec, be_rec = hit
    assert (al_rec, be_rec) == (al, be)
    assert len(str(abs(x.numerator))) == 54
    assert fds.verify_point_on_curve(a, b, x, y)
    assert fds.is_infinite_order(pari, a, b, x, y)
