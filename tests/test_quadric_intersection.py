"""Tests for src/quadric_intersection.py (minimisation and reduction of 4-coverings, [cfs2010])."""

from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

cypari2 = pytest.importorskip("cypari2")
import quadric_intersection as qi


@pytest.fixture(scope="module")
def pari():
    p = cypari2.Pari()
    p.allocatemem(10**9)
    return p


def _hess(coeffs):
    A = [[0] * 4 for _ in range(4)]
    for (i, j), c in coeffs.items():
        if i == j:
            A[i][i] += 2 * c
        else:
            A[i][j] += c
            A[j][i] += c
    return A


def _weierstrass_model(a, b):
    """y^2 = x^3 + a x + b embedded by (1 : x : y : x^2): x1^2 = x0 x3, x2^2 = x1 x3 + a x0 x1 + b x0^2."""
    return (_hess({(1, 1): 1, (0, 3): -1}),
            _hess({(2, 2): 1, (1, 3): -1, (0, 1): -a, (0, 0): -b}))


def _same_curve(pari, E1, E2):
    m = pari("(E) -> ellminimalmodel(E)[1..5]")
    return m(E1) == m(E2)


def test_invariants_and_jacobian_of_a_weierstrass_model(pari):
    A, B = _weierstrass_model(-7, 10)
    assert qi.levels(A, B, pari) == {}
    assert _same_curve(pari, qi.jacobian(A, B, pari), pari.ellinit([-7, 10]))
    # the invariants are those of the pencil quartic, and are SL2 x SL4 invariant
    N = [[1, 2, 0, 1], [0, 1, 3, 0], [0, 0, 1, 4], [1, 0, 0, 2]]
    M = [[2, 1], [1, 1]]
    A2, B2 = map(qi._intify, qi.transform(A, B, M, N))
    d = qi._det4(N)                                                # det M = 1
    I1, J1, _ = qi.invariants(A, B, pari)
    I2, J2, _ = qi.invariants(A2, B2, pari)
    assert (I2, J2) == (I1 * d ** 4, J1 * d ** 6)


def test_covariants_syzygy():
    import sympy as sp
    X, Z = sp.symbols("X Z")
    F = (3, -1, 4, 1, -5)
    g4, g6 = qi._g4_g6(F, X, Z)
    a, b, c, d, e = F
    f = a * X**4 + b * X**3 * Z + c * X**2 * Z**2 + d * X * Z**3 + e * Z**4
    I, J = qi.quartic_IJ(F)
    assert sp.expand(27 * g6**2 - (g4**3 - 48 * I * f**2 * g4 - 64 * J * f**3)) == 0


def test_minimise_and_reduce_a_disguised_model(pari):
    """A transformed copy of a Weierstrass model: minimisation removes every level, reduction shrinks it."""
    A, B = _weierstrass_model(0, -2)                               # y^2 = x^3 - 2, generator (3, 5)
    N = [[3, -7, 1, 5], [2, 9, -4, 1], [-6, 1, 8, -3], [5, -2, -9, 7]]
    A2, B2 = qi.primitive(*map(qi._intify, qi.transform(A, B, [[2, 1], [3, -1]], N)))
    assert qi.levels(A2, B2, pari)                                 # positive level somewhere
    A3, B3, Nm, left = qi.minimise(A2, B2, pari)
    assert left == {} and qi.levels(A3, B3, pari) == {}
    assert qi.is_integral(A3, B3)
    A4, B4, V = qi.reduce(A3, B3, pari)
    assert qi.size(A4, B4) <= 4 < qi.size(A2, B2)
    assert _same_curve(pari, qi.jacobian(A4, B4, pari), pari.ellinit([0, -2]))
    # a point of the reduced model, carried back through V and Nm, lies on the disguised model
    pts = qi.search(A4, B4, 12, pari)
    assert pts
    for x in pts:
        y = [sum(Fraction(V[i][j]) * x[j] for j in range(4)) for i in range(4)]
        z = [sum(Fraction(Nm[i][j]) * y[j] for j in range(4)) for i in range(4)]
        assert qi.evaluate(A3, y) == 0 and qi.evaluate(A2, z) == 0 and qi.evaluate(B2, z) == 0
    E = pari.ellinit([0, -2])
    gens, info = qi.generators(E, A2, B2, pari, bound=12)
    assert info["levels_left"] == {} and len(gens) == 1
    assert abs(float(pari.ellheight(E, gens[0])) - float(pari.ellheight(E, [3, 5]))) < 1e-9


def test_point_maps_to_the_jacobian(pari):
    A, B = _weierstrass_model(0, -2)
    q = qi.to_jacobian(A, B, [1, 3, 5, 9], pari)
    J = qi.jacobian(A, B, pari)
    assert q is not None and pari.ellisoncurve(J, q)
    E = pari.ellinit([0, -2])
    R = qi.to_curve(E, J, q, pari)
    # the composite C -> C2 -> E multiplies heights by 16
    assert abs(float(pari.ellheight(E, R)) - 16 * float(pari.ellheight(E, [3, 5]))) < 1e-9


@pytest.mark.slow
def test_bremner_cassels_generator_from_fishers_c4(pari):
    """Fisher [fisher2015, Section 6]: the 4-covering C_4 for y^2 = x^3 + 877 x gives its generator."""
    import fisher_2power_tower as ft
    Q1 = ((-4, -3), (10, -22), (29, 6))
    Q2 = ((-1, 2), (-16, -6), (6, -29))
    F2, G2 = ft.build_c4_from_L_param(-1, 1, 1, Q1, Q2)
    E = pari.ellinit([877, 0])
    gens, info = qi.generators(E, F2, G2, pari, bound=75)
    assert info["size_red"] <= 4 and info["levels_left"] == {}
    assert len(gens) == 1
    x = gens[0][0]
    assert x == pari("375494528127162193105504069942092792346201/6215987776871505425463220780697238044100")


def test_generator_of_a_congruent_number_curve_from_the_tower(pari):
    """y^2 = x^3 - 103^2 x (rank 1, generator of height 37.02): one C_3 of the tower holds it."""
    E = pari.ellinit([-(103**2), 0])
    found = []
    for _name, A, B in qi.tower_coverings(E, pari):
        gens, _info = qi.generators(E, A, B, pari, count=20000)
        if gens:
            found.append(float(pari.ellheight(E, gens[0])))
            break
    assert found and abs(found[0] - 37.0188312965) < 1e-6
