"""Tests for covering-class exclusion pipeline (src/covering_census.py).

All algebraic identity tests run with Python standard library + PARI only (matching CI),
using exact integer/Gaussian-integer evaluation on grids exceeding polynomial degree.
"""
from __future__ import annotations

from fractions import Fraction

import pytest

from covering_census import (
    covering_curve_roots,
    evaluate_fiber,
    good_prime_image,
    verify_covering_classes,
)
from descent_cert import legendre
from fiber_curves import sides


def _eval_identities_over_rational_curves():
    """Verify exact identities on C_{U,V,W} using exact rational parametrizations.

    For any primitive triple (U, V, W) and rational t, set:
      yU = t, T = ... no: check directly in exact polynomial arithmetic over Z[i][T,U,V]
      by reducing yU^2 = T^2+U^2, yV^2 = T^2+V^2, yW^2 = T^2+W^2 using an 8-dimensional
      exact basis {1, yU, yV, yW, yU*yV, yU*yW, yV*yW, yU*yV*yW} over Q(i)!
    """
    # Exact arithmetic in the 8-dimensional Clifford/Kummer algebra
    # A = Q(i)[yU, yV, yW] / (yU^2 - (T^2+U^2), yV^2 - (T^2+V^2), yW^2 - (T^2+W^2))
    # evaluated at a grid of primitive Pythagorean triples (U, V, W) and integer T values.
    # Since every tested identity has total degree <= 12 in (T, U, V, W), vanishing on 15+
    # distinct T values across multiple primitive triples proves the polynomial identity over Q(i).
    def alg_mul(a, b, rU, rV, rW):
        out = [0] * 8
        for i in range(8):
            if a[i] == 0:
                continue
            for j in range(8):
                if b[j] == 0:
                    continue
                k = i ^ j
                common = i & j
                fac = 1
                if common & 1:
                    fac *= rU
                if common & 2:
                    fac *= rV
                if common & 4:
                    fac *= rW
                out[k] += a[i] * b[j] * fac
        return out

    def alg_add(a, b, sgn=1):
        return [x + sgn * y for x, y in zip(a, b)]

    def alg_scale(a, c):
        return [c * x for x in a]

    def const(c):
        return [c, 0, 0, 0, 0, 0, 0, 0]

    yU = [0, 1, 0, 0, 0, 0, 0, 0]
    yV = [0, 0, 1, 0, 0, 0, 0, 0]
    yW = [0, 0, 0, 0, 1, 0, 0, 0]

    def cmul(p, q):
        return (p[0] * q[0] - p[1] * q[1], p[0] * q[1] + p[1] * q[0])

    def cadd(p, q, sgn=1):
        return (p[0] + sgn * q[0], p[1] + sgn * q[1])

    def calg_mul(a, b, rU, rV, rW):
        out = [(0, 0)] * 8
        for i in range(8):
            if a[i] == (0, 0):
                continue
            for j in range(8):
                if b[j] == (0, 0):
                    continue
                k = i ^ j
                common = i & j
                fac = 1
                if common & 1:
                    fac *= rU
                if common & 2:
                    fac *= rV
                if common & 4:
                    fac *= rW
                prod = cmul(a[i], b[j])
                out[k] = cadd(out[k], (prod[0] * fac, prod[1] * fac))
        return out

    def calg_add(a, b, sgn=1):
        return [cadd(x, y, sgn) for x, y in zip(a, b)]

    def cconst(re, im=0):
        z = [(0, 0)] * 8
        z[0] = (re, im)
        return z

    cyU = [(0, 0)] * 8
    cyU[1] = (1, 0)
    cyV = [(0, 0)] * 8
    cyV[2] = (1, 0)
    cyW = [(0, 0)] * 8
    cyW[4] = (1, 0)

    for m, n in ((2, 1), (3, 2), (4, 1), (5, 2), (5, 4)):
        U, V, W = sides(m, n)
        for T in range(1, 16):
            rU, rV, rW = T * T + U * U, T * T + V * V, T * T + W * W

            # 1. Identity-class C_+ polynomial identity:
            #    R^2 == 2*(yU + yW)*(yV + yW)*(yU*yV - U*V)*(T^2 - U*V + yU*yV)
            yUyV = alg_mul(yU, yV, rU, rV, rW)
            f1 = alg_add(yUyV, const(U * V), -1)
            f2 = alg_add(yUyV, const(T * T - U * V), +1)
            R = alg_add(
                alg_mul(alg_add(yU, yV), f1, rU, rV, rW),
                alg_mul(yW, alg_add(yUyV, const(T * T - U * V)), rU, rV, rW),
            )
            lhs1 = alg_mul(R, R, rU, rV, rW)
            rhs1 = alg_scale(
                alg_mul(
                    alg_mul(alg_add(yU, yW), alg_add(yV, yW), rU, rV, rW),
                    alg_mul(f1, f2, rU, rV, rW),
                    rU, rV, rW,
                ),
                2,
            )
            assert lhs1 == rhs1

            # 2. Infinity-class E_0 / Q(i) master identity (exact Gaussian integers):
            #    S^2 == 2*(W*yU + U*yW)*(W*yV + V*yW)*W^4*((yW + T)^4 - (U + i*V)^4)
            WyU_UyW = calg_add(calg_mul(cconst(W), cyU, rU, rV, rW), calg_mul(cconst(U), cyW, rU, rV, rW))
            WyV_VyW = calg_add(calg_mul(cconst(W), cyV, rU, rV, rW), calg_mul(cconst(V), cyW, rU, rV, rW))
            N1 = calg_add(WyU_UyW, cconst(0, -V * T))
            N2 = calg_add(WyV_VyW, cconst(0, U * T))
            yW_T = calg_add(cyW, cconst(T))
            S = calg_mul(
                calg_mul(
                    calg_mul(yW_T, cconst(U, V), rU, rV, rW),
                    calg_mul(N1, N2, rU, rV, rW),
                    rU, rV, rW,
                ),
                cconst(1, -1),
                rU, rV, rW,
            )
            yW_T2 = calg_mul(yW_T, yW_T, rU, rV, rW)
            yW_T4 = calg_mul(yW_T2, yW_T2, rU, rV, rW)
            z_c = (U, V)
            z2 = cmul(z_c, z_c)
            z4 = cmul(z2, z2)
            diff4 = calg_add(yW_T4, cconst(z4[0], z4[1]), -1)
            lhs2 = calg_mul(S, S, rU, rV, rW)
            rhs2 = calg_mul(
                calg_mul(cconst(2 * W**4), calg_mul(WyU_UyW, WyV_VyW, rU, rV, rW), rU, rV, rW),
                diff4,
                rU, rV, rW,
            )
            assert lhs2 == rhs2

            # 3. E_B half-point coordinates:
            s0 = alg_scale(yW, U * V)
            s1 = alg_scale(yV, U * W)
            s2 = alg_scale(yU, V * W)
            xQB = alg_mul(alg_add(s0, s1), alg_add(s0, s2), rU, rV, rW)
            c12 = alg_add(alg_scale(yV, U), alg_scale(yU, V))
            c13 = alg_add(alg_scale(yW, U), alg_scale(yU, W))
            c23 = alg_add(alg_scale(yW, V), alg_scale(yV, W))
            assert xQB == alg_scale(alg_mul(c13, c23, rU, rV, rW), U * V)
            assert alg_add(xQB, const(U**4 * T * T)) == alg_scale(alg_mul(c23, c12, rU, rV, rW), U * W)
            assert alg_add(xQB, const(V**4 * T * T)) == alg_scale(alg_mul(c13, c12, rU, rV, rW), V * W)


def test_exact_algebraic_identities():
    """Verify C_pm, E_0(Q(i)), Q_B, and C_pm <-> E_pm identities using exact rational arithmetic."""
    _eval_identities_over_rational_curves()

    # 4. C_pm <-> E_pm birational isomorphism in exact Fraction arithmetic:
    for m, n in ((2, 1), (3, 2), (4, 1)):
        U, V, W = sides(m, n)
        for R_pm in (U + V, U - V):
            for X_val in (Fraction(3), Fraction(7), Fraction(11, 2), Fraction(-5, 3)):
                denom = X_val * X_val - (2 * W * R_pm) ** 2
                if denom == 0:
                    continue
                Y2 = (X_val - 2 * W * R_pm) * (X_val + 2 * W * R_pm) * (X_val - (W * W + R_pm * R_pm))
                s2 = (4 * R_pm * R_pm * Y2) / (denom * denom)
                q = Fraction(R_pm, W) * (X_val - 2 * W * W) * (X_val - 2 * R_pm * R_pm) / denom
                assert q * q == (s2 - 1) * (s2 - Fraction(R_pm * R_pm, W * W))

    # 5. E_tr Q(i) quartic factorization: (lam^2 + z^2)(lam^2 - zbar^2) == lam^4 + 4i*u*v*lam^2 - 1
    for m, n in ((2, 1), (3, 2), (5, 2)):
        U, V, W = sides(m, n)
        u, v = Fraction(U, W), Fraction(V, W)
        z2_re, z2_im = u * u - v * v, 2 * u * v
        for lam in (Fraction(2), Fraction(3, 2), Fraction(5, 3), Fraction(7, 4)):
            l2 = lam * lam
            a_re, a_im = l2 + z2_re, z2_im
            b_re, b_im = l2 - z2_re, z2_im
            prod_re = a_re * b_re - a_im * b_im
            prod_im = a_re * b_im + a_im * b_re
            assert prod_re == l2 * l2 - 1
            assert prod_im == 4 * u * v * l2


def test_symbolic_etr_resultants_optional():
    """Optional full symbolic SymPy check of E_tr Cases 3 and 4 resultants (skipped if sympy absent)."""
    sp = pytest.importorskip("sympy")
    lam, k, beta = sp.symbols("lam k beta", real=True)
    A0_num = 16 * (-k * (lam**4 - 1) / (2 * beta)) + 32 * lam
    B0_num = 16 * beta - 8 * k * (lam**2 - 1)
    D4 = (lam - 1) ** 4
    R_beta = 4 * beta**4 + 16 * lam**2 * beta**2 - k**2 * (lam**4 - 1) ** 2

    for sgn, rhs_fac, expected_tail in (
        (+1, 128 * k * (k - 2), k * lam**2 - 2 * lam**4 - 2),
        (-1, 128 * k * (k + 2), k * lam**2 + 2 * lam**4 + 2),
    ):
        expr = sp.expand((A0_num + sgn * 8 * k * (lam - 1) ** 2) ** 2 + B0_num**2 - rhs_fac * D4)
        num_b, _ = sp.fraction(sp.together(expr))
        rem_poly = sp.rem(num_b, R_beta, beta)
        core = sp.cancel(rem_poly / (128 * k * (lam - 1)))
        res = sp.factor(sp.resultant(core, R_beta, beta))
        q_rem = sp.simplify(
            res
            / (
                64
                * k**3
                * lam**2
                * (k - 2) ** (3 if sgn == 1 else 1)
                * (k + 2) ** (1 if sgn == 1 else 3)
                * (lam - 1) ** 8
                * (lam + 1) ** 4
                * (lam**2 + 1) ** 4
                * expected_tail
            )
        )
        assert q_rem == 1


def test_good_prime_image_contains_boundary_signatures():
    """The T=0 (+,+,+) and T=inf (+,+,+) boundary signatures must always lie in good_prime_image."""
    U, V, W = sides(2, 1)  # (3, 4, 5)
    p = 11  # good odd prime: does not divide 2*3*4*5*7 = 840
    img = good_prime_image(U, V, W, p)
    d_t0 = (
        U * V, U * (U + V), U * W, U * (U + W), V * W, V * (V + W),
        (U + V) * (U + W), (V + U) * (V + W), 1, 1,
    )
    sig_t0 = tuple(0 if legendre(x % p, p) == 1 else 1 for x in d_t0)
    assert sig_t0 in img
    d_inf = (1, 1, 1, 1, 1, 1, 1, 1, 2 * U * V, U * W * (U + V) * (V + W))
    sig_inf = tuple(0 if legendre(x % p, p) == 1 else 1 for x in d_inf)
    assert sig_inf in img


def test_known_answer_covering_fibers():
    """Known-answer checks: positive exclusions, corrected E_tr, and Sha[2]-blocked (88,83)."""
    for m, n, expected in (
        (2, 1, {"e_plus", "e_minus", "e_tr"}),
        (3, 2, {"e_plus"}),
        (5, 2, {"e_minus", "e_tr"}),
        (7, 4, {"e_minus", "e_tr"}),
        (7, 2, {"e_tr"}),
    ):
        sieve = verify_covering_classes(m, n)
        assert sieve["other_classes"] == 0
        assert sieve["id_classes"] == 1
        assert sieve["inf_classes"] == 1
        row = evaluate_fiber((m, n), seconds=15)
        assert row["excluded"] is True
        assert set(row["excluded_by"].split()) == expected
        assert row["e_plus_torsion"] == 8
        assert row["e_minus_torsion"] == 8
        assert row["e_tr_torsion"] == 4
        assert row["e_tr_m1_torsion"] == 4

    # Known Sha[2]-blocked fiber from Cipollini [cipollini2026, Sec. 3]: sieve collapses to {id, inf},
    # but ordinary 2-descent leaves all four covering curves undecided -> must NOT falsely exclude.
    r88 = evaluate_fiber((88, 83), seconds=15)
    assert r88["other_classes"] == 0
    assert r88["id_classes"] == 1
    assert r88["inf_classes"] == 1
    assert r88["excluded"] is False


def test_etr_exact_isomorphism_and_antitrace_twist():
    """Verify E_tr minimal model matches E_k: y^2 = (x+8)(x-(8-8k))(x-(8+8k)) over Q,
    and E_tr^{(-1)} matches its exact (-1)-quadratic twist."""
    from covering_census import covering_ell_curve
    from fiber_curves import new_pari

    pari = new_pari()
    for m, n in ((2, 1), (3, 2), (5, 2), (101, 42)):
        U, V, W = sides(m, n)
        k = pari(W * W) / pari(U * V)
        e1, e2, e3 = pari(-8), 8 - 8 * k, 8 + 8 * k
        Ek = pari.ellminimalmodel(
            pari.ellinit([0, -(e1 + e2 + e3), 0, e1 * e2 + e1 * e3 + e2 * e3, -e1 * e2 * e3])
        )
        Etr = covering_ell_curve(pari, m, n, "e_tr")
        Etr_m1 = covering_ell_curve(pari, m, n, "e_tr_m1")
        Etr_tw = pari.ellminimalmodel(pari.ellinit(pari.elltwist(Etr, -4)))
        assert list(Ek[:5]) == list(Etr[:5])
        assert list(Etr_tw[:5]) == list(Etr_m1[:5])


def test_covering_curve_roots_distinct():
    """Roots of E_+, E_-, E_tr, and E_tr^{(-1)} are pairwise distinct for any primitive triple."""
    for m, n in ((2, 1), (3, 2), (101, 2)):
        for cname in ("e_plus", "e_minus", "e_tr", "e_tr_m1"):
            e1, e2, e3 = covering_curve_roots(m, n, cname)
            assert len({e1, e2, e3}) == 3
