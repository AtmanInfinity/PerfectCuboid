# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Clean-room biquadratic (V_4) C_4 -> C_8 descent via P^3 quadric intersection.

Every C_4 binary quartic F(alpha, beta) produced by src/fisher_c4_descent.py on our
split-square curves E : y^2 = x(x - s1^2)(x - s2^2) has Galois group V_4 = C_2 x C_2
(verified 5/5 on the high-height benchmark misses).

Writing the monic model Fm(T) = T^4 + c1*T^3 + c2*c0*T^2 + c3*c0^2*T + c4*c0^3 with
T = c0*alpha/beta and L = Q[theta]/(Fm(theta)), a point (alpha, beta) on C_4 satisfies

    c0*alpha - beta*theta = delta * (x0 + x1*theta + x2*theta^2 + x3*theta^3)^2

in L for some delta in L^x with N_{L/Q}(delta) in c0*(Q^x)^2. Expanding the RHS in the
power basis {1, theta, theta^2, theta^3} gives four 4x4 symmetric quadratic forms
Q0, Q1, Q2, Q3 over Q:

    Q2(x) = 0,   Q3(x) = 0          (C_8 curve in P^3, half the digit length of C_4)
    (alpha : beta) = (Q0(x) : -c0 * Q1(x)).

Zero Magma, zero GRH reliance for soundness (every recovered point is verified directly
on E(Q) and checked for infinite order via PARI).
"""
from __future__ import annotations

from fractions import Fraction
from math import gcd, isqrt

from fisher_2power_tower import Quad4, bqf_eval, parametrize_conic_abc, quad4_eval
from fisher_c4_descent import _lll_reduce_bqf_triple, _strip_square_content
from fisher_four_descent_search import (
    _bqf_square,
    is_infinite_order,
    verify_point_on_curve,
)


def _lcm(a: int, b: int) -> int:
    return abs(a * b) // gcd(a, b) if a and b else 0


def _rat_matrix_to_int(M: list[list[Fraction]]) -> Quad4:
    """Clear denominators and common content from a 4x4 symmetric matrix of Fractions."""
    den = 1
    for i in range(4):
        for j in range(4):
            den = _lcm(den, M[i][j].denominator)
    int_m = [[int(M[i][j] * den) for j in range(4)] for i in range(4)]
    g = 0
    for i in range(4):
        for j in range(4):
            g = gcd(g, abs(int_m[i][j]))
    if g > 1:
        if any((int_m[i][i] // g) % 2 != 0 for i in range(4)):
            g //= 2
        if g > 1:
            int_m = [[int_m[i][j] // g for j in range(4)] for i in range(4)]
    return tuple(tuple(row) for row in int_m)  # type: ignore[return-value]


def c4_monic_quartic(pari, s1: int, s2: int, cs: tuple[int, int, int, int]):
    """Build the reduced C_4 binary quartic and its monic polynomial Fm(x).

    Returns (coeffs_desc, c0, Fm, f, gq) where coeffs_desc = [c0, c1, c2, c3, c4]
    satisfies F(al, be) = sum(coeffs_desc[i] * al^(4-i) * be^i).
    """
    c1, c2, c3, c4 = cs
    A1, C1, D1 = (s2 + s1) * c3, (s2 - s1) * c4, 2 * s2 * c1
    A2, C2, D2 = (s2 - s1) * c3, (s2 + s1) * c4, 2 * s2 * c2
    par1 = parametrize_conic_abc(A1, 0, C1, pari, D=D1)
    if par1 is None:
        return None
    f1, g1, _ = _lll_reduce_bqf_triple(*par1, pari)
    f, gq, A_q, C_q, D_q = f1, g1, A2, C2, D2
    par2 = parametrize_conic_abc(A2, 0, C2, pari, D=D2)
    if par2 is not None:
        f2p, g2p, _ = _lll_reduce_bqf_triple(*par2, pari)
        if max(abs(c) for q in (f2p, g2p) for c in q) < max(abs(c) for q in (f1, g1) for c in q):
            f, gq, A_q, C_q, D_q = f2p, g2p, A1, C1, D1
    f2, g2 = _bqf_square(f), _bqf_square(gq)
    # _bqf_square returns ascending [be^4, al*be^3, ..., al^4]; reverse to descending.
    coeffs_desc = _strip_square_content([D_q * (A_q * f2[i] + C_q * g2[i]) for i in range(5)], pari=pari)[::-1]
    c0, c1q, c2q, c3q, c4q = coeffs_desc
    Fm = pari(f"x^4 + ({c1q})*x^3 + ({c2q * c0})*x^2 + ({c3q * c0 * c0})*x + ({c4q * c0 * c0 * c0})")
    return coeffs_desc, c0, Fm, f, gq


def v4_c8_quadrics(
    pari, Fm, delta
) -> tuple[Quad4, Quad4, Quad4, Quad4, list[list[Fraction]], list[list[Fraction]]]:
    """Expand delta * (x0 + x1*t + x2*t^2 + x3*t^3)^2 mod Fm into 4 doubled Gram matrices.

    Returns (Q0_int, Q1_int, Q2_int, Q3_int, mats0, mats1) where Q2_int(x) = Q3_int(x) = 0
    define the C_8 curve in P^3 and (al : be) = (Q0(x) : -c0 * Q1(x)) uses the exact
    unscaled rational coefficient matrices mats0, mats1.
    """
    mod_delta = pari.Mod(delta, Fm)
    basis = [pari.Mod(pari(f"x^{i}"), Fm) for i in range(4)]
    mats: list[list[list[Fraction]]] = [
        [[Fraction(0) for _ in range(4)] for _ in range(4)] for _ in range(4)
    ]
    for i in range(4):
        for j in range(i, 4):
            prod = pari.lift(mod_delta * basis[i] * basis[j])
            for k in range(4):
                c = Fraction(str(pari.polcoef(prod, k)))
                val = 2 * c
                mats[k][i][j] = val
                mats[k][j][i] = val
    return (
        _rat_matrix_to_int(mats[0]),
        _rat_matrix_to_int(mats[1]),
        _rat_matrix_to_int(mats[2]),
        _rat_matrix_to_int(mats[3]),
        mats[0],
        mats[1],
    )


def c8_recover_alpha_beta(
    mats0: list[list[Fraction]],
    mats1: list[list[Fraction]],
    c0: int,
    xvec: tuple[int, int, int, int],
) -> tuple[int, int] | None:
    """Recover primitive (alpha, beta) from a point xvec on Q2(x) = Q3(x) = 0."""
    q0 = Fraction(0)
    q1 = Fraction(0)
    for i in range(4):
        q0 += (mats0[i][i] / 2) * xvec[i] * xvec[i]
        q1 += (mats1[i][i] / 2) * xvec[i] * xvec[i]
        for j in range(i + 1, 4):
            q0 += mats0[i][j] * xvec[i] * xvec[j]
            q1 += mats1[i][j] * xvec[i] * xvec[j]
    if q1 == 0:
        return None
    ratio = q0 / (-c0 * q1)
    al, be = ratio.numerator, ratio.denominator
    g = gcd(abs(al), abs(be))
    if g > 1:
        al //= g
        be //= g
    return al, be


def c8_verify_xvec(
    pari,
    a: int,
    b: int,
    s2: int,
    c3: int,
    c4: int,
    f,
    gq,
    c0: int,
    mats0: list[list[Fraction]],
    mats1: list[list[Fraction]],
    Q2: Quad4,
    Q3: Quad4,
    xvec: tuple[int, int, int, int],
) -> tuple[Fraction, Fraction, int, int] | None:
    """Verify xvec on Q2 = Q3 = 0 and map to a verified infinite-order point on E(Q)."""
    if quad4_eval(Q2, xvec) != 0 or quad4_eval(Q3, xvec) != 0:
        return None
    ab = c8_recover_alpha_beta(mats0, mats1, c0, xvec)
    if ab is None:
        return None
    al, be = ab
    t3 = bqf_eval(f, al, be)
    t4 = bqf_eval(gq, al, be)
    u_num = c3 * t3 * t3 + c4 * t4 * t4
    v_num = c4 * t4 * t4 - c3 * t3 * t3
    if v_num == 0:
        return None
    u_over_v = Fraction(s2 * u_num, v_num)
    x = u_over_v * u_over_v
    y2 = x * (x * x + a * x + b)
    if y2 >= 0:
        rn, rd = isqrt(y2.numerator), isqrt(y2.denominator)
        if rn * rn == y2.numerator and rd * rd == y2.denominator:
            y = Fraction(rn, rd)
            if verify_point_on_curve(a, b, x, y) and is_infinite_order(pari, a, b, x, y):
                return x, y, al, be
    return None
