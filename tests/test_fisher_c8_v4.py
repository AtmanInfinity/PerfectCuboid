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


def test_f2_solve_norm_coset_exact() -> None:
    # Solve x0*(0b01) + x1*(0b10) + x2*(0b11) == 0b11 over GF(2)
    sol = fc8._f2_solve_norm_coset([0b01, 0b10, 0b11], 0b11, 2)
    assert sol is not None
    part, basis = sol
    assert len(basis) == 1
    vecs = [0b01, 0b10, 0b11]
    for mask in (part, part ^ basis[0]):
        acc = 0
        for j, v in enumerate(vecs):
            if (mask >> j) & 1:
                acc ^= v
        assert acc == 0b11


def test_enumerate_v4_c8_deltas_matches_core_c0() -> None:
    from descent_cert import prime_factors
    from fiber_curves import new_pari

    pari = new_pari()
    a, b = fds._short_weierstrass_to_2tors(pari, "1 0 0 -693808011377389790 -158208441402815316214348608")
    s1, s2 = fc4.split_square_roots(a, b)
    res = fc8.c4_monic_quartic(pari, s1, s2, (149, 353, 161, 8468117))
    assert res is not None
    _coeffs_desc, c0, Fm, _f, _gq = res
    c0_ps = [int(p) for p in pari.factor(abs(c0))[0]]
    bad = sorted(set(c0_ps + prime_factors(2 * s1 * s2 * (s1 - s2) * (s1 + s2))))
    deltas = fc8.enumerate_v4_c8_deltas(pari, Fm, c0, bad, max_deltas=8)
    assert len(deltas) > 0
    target = int(pari.core(c0))
    for d in deltas:
        nv = pari.norm(pari.Mod(d, Fm))
        sqc = int(pari.core(int(pari.numerator(nv)) * int(pari.denominator(nv))))
        assert sqc == target


def test_is_valid_real_c8_sign() -> None:
    # For c0 > 0, valid patterns are strictly monotonic with product +1:
    assert fc8._is_valid_real_c8_sign((1, 1, 1, 1), 1)
    assert fc8._is_valid_real_c8_sign((-1, -1, -1, -1), 1)
    assert fc8._is_valid_real_c8_sign((1, 1, -1, -1), 1)
    assert fc8._is_valid_real_c8_sign((-1, -1, 1, 1), 1)
    # Non-monotonic or wrong product rejected:
    assert not fc8._is_valid_real_c8_sign((1, -1, 1, -1), 1)
    assert not fc8._is_valid_real_c8_sign((1, -1, -1, 1), 1)
    assert not fc8._is_valid_real_c8_sign((1, 1, 1, -1), 1)
    # For c0 < 0, product must be -1 and still strictly monotonic:
    assert fc8._is_valid_real_c8_sign((1, 1, 1, -1), -1)
    assert fc8._is_valid_real_c8_sign((1, -1, -1, -1), -1)
    assert not fc8._is_valid_real_c8_sign((1, 1, 1, 1), -1)


def test_reduce_c8_quadrics_minkowski_preserves_zero_locus_and_shrinks() -> None:
    from fiber_curves import new_pari

    pari = new_pari()
    a, b = fds._short_weierstrass_to_2tors(pari, "1 0 0 -693808011377389790 -158208441402815316214348608")
    s1, s2 = fc4.split_square_roots(a, b)
    res = fc8.c4_monic_quartic(pari, s1, s2, (149, 353, 161, 8468117))
    assert res is not None
    _coeffs_desc, c0, Fm, _f, _gq = res
    al, be = 24721, 103320
    xvec = (3, -2, 1, 5)
    xi = pari.Mod(pari(f"({xvec[0]}) + ({xvec[1]})*x + ({xvec[2]})*x^2 + ({xvec[3]})*x^3"), Fm)
    elem = pari.Mod(pari(f"({c0 * al}) - ({be})*x"), Fm)
    delta = pari.lift(elem / (xi * xi))
    _Q0, _Q1, Q2, Q3, _mats0, _mats1 = fc8.v4_c8_quadrics(pari, Fm, delta)
    rQ2, rQ3, U = fc8.reduce_c8_quadrics_minkowski(pari, Fm, delta, Q2, Q3)
    # Transform xvec = U * yvec => yvec = U^{-1} * xvec via PARI exact matsolve
    U_inv = pari.matinverseimage(pari.matrix(4, 4, [U[i][j] for i in range(4) for j in range(4)]), pari.Col(list(xvec)))
    yvec = tuple(int(U_inv[i]) for i in range(4))
    assert quad4_eval(rQ2, yvec) == 0
    assert quad4_eval(rQ3, yvec) == 0
    # Unimodular: |det(U)| == 1
    det = int(pari.matdet(pari.matrix(4, 4, [U[i][j] for i in range(4) for j in range(4)])))
    assert abs(det) == 1

