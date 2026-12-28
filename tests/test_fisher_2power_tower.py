# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Tests for Fisher 2-power-isogeny descent tower (arXiv:1509.03234)."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

cypari2 = pytest.importorskip("cypari2")
import fisher_2power_tower as ft


@pytest.fixture(scope="module")
def pari():
    return cypari2.Pari()


def test_fisher_ex1_stage1_and_c3(pari):
    """Fisher (2016) Section 10 Example 1: Stage 1 parametrization and C_3 non-singularity."""
    a_ex1 = 91502230365284038
    b_ex1 = 489792722057841784540058275212361
    ap_ex1 = -2 * a_ex1
    bp_ex1 = a_ex1 * a_ex1 - 4 * b_ex1
    s1 = ft.stage1_from_xi1(ap_ex1, bp_ex1, 15, pari)
    assert s1 is not None
    assert ft.bqf_compose_verify(15, ap_ex1, bp_ex1 // 15, s1.f, s1.g, s1.h)

    # Published C_3 from Fisher (2016) lines 1614-1631:
    p1 = (65928, 582550, 1159554)
    p2 = (13590, 429375, -202059)
    q1 = (819, 1717, 3725)
    q2 = (329, 717, 1510)
    A = ft.quad4_from_bqf_diff(p1, q1, xi=1)
    B = ft.quad4_from_bqf_diff(p2, q2, xi=1)
    assert ft.quad4_is_nonsingular(A, B)

    # Published pushout form lambda (lines 1640-1641) gives Legendre = -1 at odd bad primes:
    lam = (
        (2 * 522272234, -24659265, 0, 0),
        (-24659265, -2 * 17398450, 0, 0),
        (0, 0, -2 * 2641751, -5524559),
        (0, 0, -5524559, -2 * 9670688),
    )
    for p in (3, 5, 7, 11, 73, 28619):
        pt = ft.find_local_point_qi_fast(A, B, p, pari)
        assert pt is not None, f"expected local point mod {p}"
        assert int(pari.kronecker(ft.quad4_eval(lam, pt), p)) == -1


def test_fisher_ex2_d4_and_dual_quadric(pari):
    """Fisher (2016) Section 10 Example 2: D_4 nonsingularity and Theorem 5 dual quadric."""
    A = (
        (2 * 9055, 139619, 394387, 47027),
        (139619, -2 * 94269, -234422, 266438),
        (394387, -234422, 2 * 127750, -130775),
        (47027, 266438, -130775, -2 * 137150),
    )
    B = (
        (2 * 255171, -961185, 297383, 224191),
        (-961185, 2 * 152028, 461745, -59967),
        (297383, 461745, 2 * 370158, -350350),
        (224191, -59967, -350350, -2 * 198938),
    )
    assert ft.quad4_is_nonsingular(A, B)
    sol = ft.solve_dual_quadric_pushout(A, pari)
    assert sol is not None
    dual_A = ft.dual_quadric_matrix(A, pari)
    assert sum(dual_A[i][j] * sol[i] * sol[j] for i in range(4) for j in range(4)) == 0


def test_bremner_cassels_p877_stage4_c4():
    """Fisher (2016) Section 6: Bremner-Cassels p=877 C_4 from L=Q(i) conic parametrization."""
    Q1 = ((-4, -3), (10, -22), (29, 6))
    Q2 = ((-1, 2), (-16, -6), (6, -29))
    F2, G2 = ft.build_c4_from_L_param(-1, 1, 1, Q1, Q2)
    assert ft.quad4_is_nonsingular(F2, G2)
    # Published Bremner-Cassels solution (324, -385, 136, 145)
    pt = (324, -385, 136, 145)
    assert ft.quad4_eval(F2, pt) == 0
    assert ft.quad4_eval(G2, pt) == 0


def test_65_12_stage1_stage2_stage3(pari):
    """(65, 12) E_r^(795795): exact Stage 1 -> Stage 2 -> Stage 3 tower for xi1=58035741841."""
    g_tw = 795795
    a65, b65 = -25465440 * g_tw, -202235731763521 * g_tw * g_tw
    xi1 = 58035741841
    s1 = ft.stage1_from_xi1(a65, b65, xi1, pari)
    assert s1 is not None
    assert ft.bqf_compose_verify(xi1, a65, b65 // xi1, s1.f, s1.g, s1.h)
    s2 = ft.stage2_from_stage1(s1, -1099995, pari)
    assert s2 is not None
    # Exact algebraic relation p1 - eps*p2 = 5641*(c - eps*d)^2 with eps^2 = -xi1/5641^2
    assert s2.p1 == (5641, 0, -10288201)
    assert s2.p2 == (0, 11282, 0)
    assert s2.p3 == (5641, 0, 10288201)
    s3 = ft.stage3_from_stage2(s2, 1)
    assert ft.quad4_is_nonsingular(s3.A, s3.B)


def test_65_12_stage2_lll_reduction(pari):
    """(65, 12) E_r^(795795): content removal + LLL reduction shrinks 24-digit forms to <=9 digits."""
    import sympy as sp

    g_tw = 795795
    a65, b65 = -25465440 * g_tw, -202235731763521 * g_tw * g_tw
    s1 = ft.stage1_from_xi1(a65, b65, 58035741841, pari)
    assert s1 is not None
    xi2 = -5546174790
    s2 = ft.stage2_from_stage1(s1, xi2, pari)
    assert s2 is not None
    red = ft.reduce_stage2_forms(s2, pari, p_scale=(5641, 2521), q_scale=(2521, 5641))
    assert max(abs(c) for c in red.p1 + red.p2 + red.p3) < 10**8
    assert max(abs(c) for c in red.q1 + red.q2) < 10**9
    l, m = sp.symbols("l m")

    def _ev(q, u, v):
        return q[0] * u * u + q[1] * u * v + q[2] * v * v

    assert sp.expand(_ev(s1.f, _ev(red.p1, l, m), _ev(red.p2, l, m)) - xi2 * _ev(red.p3, l, m) ** 2) == 0
    assert sp.expand(_ev(s1.g, _ev(red.q1, l, m), _ev(red.q2, l, m)) - xi2 * _ev(red.q3, l, m) ** 2) == 0


def test_65_12_c3_xi3_minus6(pari):
    """(65, 12) E_r^(795795): C_3(-58035741841, -28441922, -6) is nonsingular and soluble at 3..257."""
    g_tw = 795795
    a65, b65 = -25465440 * g_tw, -202235731763521 * g_tw * g_tw
    s1 = ft.stage1_from_xi1(a65, b65, -58035741841, pari)
    assert s1 is not None
    s2 = ft.stage2_from_stage1(s1, -28441922, pari)
    assert s2 is not None
    red = ft.reduce_stage2_forms(s2, pari, p_scale=(2521, 5641), q_scale=(5641, 2521))
    s3 = ft.stage3_from_stage2(red, -6)
    assert ft.quad4_is_nonsingular(s3.A, s3.B)
    for p in (5, 7, 11, 13, 17, 53, 257):
        pt = ft.find_local_point_qi_fast(s3.A, s3.B, p, pari, max_tries=80)
        assert pt is not None, f"expected smooth point at p={p}"
    # p=3 zoomed change of variables c = 3*c', d = 1 dividing out 3:
    p1_z = (3 * red.p1[0], red.p1[1], red.p1[2] // 3)
    p2_z = (3 * red.p2[0], red.p2[1], red.p2[2] // 3)
    Az = ft.quad4_from_bqf_diff(p1_z, red.q1, xi=-2)
    Bz = ft.quad4_from_bqf_diff(p2_z, red.q2, xi=-2)
    assert ft.find_local_point_qi(Az, Bz, 3) is not None


@pytest.mark.slow
def test_65_12_stage4_conic_over_L(pari):
    """(65, 12) E_r^(795795): exact Stage 4 conic solution over L = Q(sqrt(58035741841))."""
    g_tw = 795795
    a65, b65 = -25465440 * g_tw, -202235731763521 * g_tw * g_tw
    s1 = ft.stage1_from_xi1(a65, b65, -58035741841, pari)
    assert s1 is not None
    s2 = ft.stage2_from_stage1(s1, -28441922, pari)
    assert s2 is not None
    red = ft.reduce_stage2_forms(s2, pari, p_scale=(2521, 5641), q_scale=(5641, 2521))

    dL = 58035741841
    y = pari.Mod(pari("y"), f"y^2 - {dL}")
    eps = y / 2521
    alpha = pari.Mod(pari("13769681/3 + (11/3)*y"), f"y^2 - {dL}")
    gamma = pari.Mod(pari("-39331/18220 + (1/18220)*y"), f"y^2 - {dL}")
    c_sym, d_sym = pari("c"), pari("d")
    lhs = (red.p1[0] * c_sym**2 + red.p1[1] * c_sym * d_sym + red.p1[2] * d_sym**2) - eps * (
        red.p2[0] * c_sym**2 + red.p2[1] * c_sym * d_sym + red.p2[2] * d_sym**2
    )
    assert (lhs - (-6 * alpha * (c_sym + gamma * d_sym) ** 2)) == 0

    L = pari.bnfinit(pari(f"y^2 - {dL}"), 1)
    rhs = pari.Mod(pari("-12425997597936 - (4313440594736/2521)*y"), f"y^2 - {dL}")
    rel = pari.rnfisnorminit(L, pari("x^2 - 23020921"))
    sol = pari.rnfisnorm(rel, rhs)
    assert int(sol[1]) == 1
    u0 = pari.polcoef(sol[0].lift(), 0)
    v0 = pari.polcoef(sol[0].lift(), 1) / (4 * 17 * 257)
    qA = pari.Mod(pari("3784021 - (242563/2521)*y"), f"y^2 - {dL}")
    qB = pari.Mod(pari("32551152 + (248204/2521)*y"), f"y^2 - {dL}")
    qC = pari.Mod(pari("-7326026 + (597946/2521)*y"), f"y^2 - {dL}")
    th0 = (u0 - qB * v0) / (2 * qA)
    ps0 = v0
    assert (qA * th0**2 + qB * th0 * ps0 + qC * ps0**2 - alpha) == 0
    # Only {2, 5, 13, 17, 53, 257} can contribute to Theta_4(-58035741841, 15051205).
    for p in (3, 7, 11, 2521, 5641):
        assert int(pari.kronecker(15051205, p)) == 1





def test_ct_pairing_real_place_uses_real_hilbert_symbol(pari):
    """The real place is passed to the Hilbert symbol as "real": (-1, -1)_inf = -1 gives bit 1."""
    assert ft.ct_pairing_from_local_values({"real": -1}, -1, pari) == 1
    assert ft.ct_pairing_from_local_values({"real": 1}, -1, pari) == 0
