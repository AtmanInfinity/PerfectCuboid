"""Known-answer tests for src/local_heights.py against Bianchi, arXiv:1904.04622, Example 6.3.

C: y^2 = x^6 + x^2 + 1, E1: y^2 = x^3 + x + 1 (496.a1), E2: y^2 = x^3 + x^2 + 1 (248.a1), Q1 = Q2 = (0, 1).
Bianchi: the local terms vanish for q != 2 (and q != p), W^1 = {0, log 2}, W^2 = {-log 2, -2 log 2}.
The rational points of C (Wetherell) must give values inside these sets.

Run: PYTHONPATH=src python3 -m pytest tests
"""
from fractions import Fraction

import pytest

from fiber_curves import new_pari
from local_heights import lambda_q


@pytest.fixture(scope="module")
def ex63():
    pari = new_pari(10**8, 38)
    return pari, pari.ellinit([0, 0, 0, 1, 1]), pari.ellinit([0, 1, 0, 0, 1])


def lam(pari, E, q, P):
    return Fraction(0) if list(P) == [0] else lambda_q(pari, E, q, P)


def w(pari, Ei, Ej, q, Pi, Pj, Q):
    """w_{q,i}(z) = lam(phi_i z + Q_i) + lam(phi_i z - Q_i) - 2 lam(phi_j z), as a multiple of log q."""
    return lam(pari, Ei, q, pari.elladd(Ei, Pi, Q)) + lam(pari, Ei, q, pari.ellsub(Ei, Pi, Q)) - 2 * lam(pari, Ej, q, Pj)


@pytest.mark.parametrize("x, y", [("1/2", "9/8"), ("-1/2", "9/8"), ("1/2", "-9/8"), ("-1/2", "-9/8")])
def test_bianchi_example_6_3_affine_points(ex63, x, y):
    pari, E1, E2 = ex63
    x, y = pari(x), pari(y)
    P1, P2 = [x**2, y], [1 / x**2, y / x**3]
    Q = [0, 1]
    for q, allowed1, allowed2 in ((2, {0, 1}, {-1, -2}), (31, {0}, {0})):
        assert w(pari, E1, E2, q, P1, P2, Q) in allowed1
        assert w(pari, E2, E1, q, P2, P1, Q) in allowed2


def test_bianchi_example_6_3_points_at_infinity_and_x0(ex63):
    pari, E1, E2 = ex63
    Q = [0, 1]
    # z = infinity: phi_1(z) = O, phi_2(z) = +-Q2 (excluded for i = 2)
    assert 2 * lam(pari, E1, 2, Q) - 2 * lam(pari, E2, 2, Q) in {0, 1}
    # z = (0, +-1): phi_1(z) = +-Q1 (excluded for i = 1), phi_2(z) = O
    assert 2 * lam(pari, E2, 2, Q) - 2 * lam(pari, E1, 2, Q) in {-1, -2}


def test_lambda_q_rejects_point_at_infinity(ex63):
    pari, E1, _ = ex63
    with pytest.raises(ValueError):
        lambda_q(pari, E1, 2, [0])


@pytest.mark.parametrize("coeffs, P", [([0, 0, 1, -1, 0], [0, 0]), ([0, 1, 1, 0, 0], [0, 0]), ([1, -1, 1, 0, 0], [0, 0])])
def test_local_heights_sum_to_global_padic_height(coeffs, P):
    """lambda_p + sum_q lambda_q = h_p on rank-one curves 37a1, 43a1, 53a1 (and multiples of P).

    Note: this check cannot see a rational rescaling of psi_n (it cancels by the product formula); the Bianchi tests above
    cover lambda_q on their own.
    """
    from fiber_curves import padic_height
    from local_heights import lambda_p_rational, plog

    pari, n = new_pari(10**8, 38), 12
    E = pari.ellinit(coeffs)
    N = int(pari.ellglobalred(E)[0])
    p = next(int(q) for q in pari.primes([5, 60]) if N % int(q) and int(pari.ellap(E, q)) % int(q))
    for k in (1, 2, 3):
        Pk = pari.ellmul(E, P, k)
        qs = {int(q) for q in pari.factor(N)[0]} | {int(q) for q in pari.factor(pari.denominator(Pk[0]))[0]}
        total = lambda_p_rational(pari, E, p, n, Pk) + sum(lambda_q(pari, E, q, Pk) * plog(pari, q, p, n) for q in qs if q != p)
        assert total == padic_height(pari, E, p, n, Pk)


@pytest.mark.parametrize("coeffs, P", [([0, 0, 1, -1, 0], [0, 0]), ([0, 1, 1, 0, 0], [0, 0]), ([1, -1, 1, 0, 0], [0, 0])])
def test_sigma_function_local_height_matches(coeffs, P):
    """lambda_p from the p-adic sigma series (c = s2) equals the independently tested lambda_p_rational on kernel points.
    (c = -s2 was checked and does NOT match, so the sign convention is pinned.)"""
    from local_heights import lambda_p_kernel, lambda_p_rational

    pari, n = new_pari(10**8, 38), 12
    E = pari.ellinit(coeffs)
    N = int(pari.ellglobalred(E)[0])
    p = next(int(q) for q in pari.primes([5, 60]) if N % int(q) and int(pari.ellap(E, q)) % int(q))
    m = int(pari.lcm(pari.ellcard(E, p), pari.ellnonsingularmultiple(E, P)[1]))
    R = pari.ellmul(E, P, m)
    assert lambda_p_kernel(pari, E, p, n, -R[0] / R[1]) == lambda_p_rational(pari, E, p, n, R)


# --- local sets W_q: published table (Bianchi 2019 Prop. 2.4 + Table 1) vs direct q-adic sampling (two methods) ---

@pytest.mark.parametrize("coeffs, q, K, prec", [
    ([0, -1, 0, -4, 4], 2, 8, 200),    # I_1^*
    ([0, 0, 0, -4, 0], 2, 6, 60),      # I_2^*
    ([0, 0, 0, 4, 0], 2, 6, 60),       # I_3^*
    ([0, -1, 0, 0, -4], 2, 8, 200),    # III^*
    ([1, -1, 1, 4, 6], 3, 6, 60),      # I_1^* at 3
    ([0, 1, 0, 0, 1], 2, 7, 60),       # III (248a1, Bianchi Ex. 6.3)
    ([0, 0, 0, 1, 1], 2, 7, 60),       # II (496a1)
])
def test_w_table_equals_sampling(coeffs, q, K, prec):
    from local_heights import w_sample, w_set

    pari = new_pari(10**9, 38)
    E = pari.ellminimalmodel(pari.ellinit(coeffs))
    assert w_sample(pari, E, q, K, prec) == w_set(pari, E, q)


def test_w_set_bianchi_example_6_3():
    from local_heights import w_set

    pari = new_pari(10**8, 38)
    E1, E2 = pari.ellinit([0, 0, 0, 1, 1]), pari.ellinit([0, 1, 0, 0, 1])
    assert w_set(pari, E1, 2) == {0} and w_set(pari, E2, 2) == {Fraction(-1, 2), 0}
    assert w_set(pari, E1, 31) == {0} and w_set(pari, E2, 31) == {0}


@pytest.mark.parametrize("u", [2, 3])
def test_w_set_nonminimal_model_matches_sampling(u):
    """Lemma 6.4 shift for a non-minimal model x = u^2 x', checked by sampling (Bianchi Ex. 6.3 curve 248a1)."""
    from local_heights import w_sample, w_set

    pari = new_pari(10**9, 38)
    F = pari.ellchangecurve(pari.ellinit([0, 1, 0, 0, 1]), [pari(1) / u, 0, 0, 0])
    assert w_sample(pari, F, u, 6 if u == 2 else 4, 80) <= w_set(pari, F, u)


def test_bianchi_example_6_3_rho_values_from_local_heights():
    """Theorem 6.1 (Remark 6.2 fix) evaluated with sigma-based lambda_p at p = 5 (ordinary for 496a1 and 248a1):
    rho_1 = log 2 at the affine rational points and at infinity; rho_2 in {-log 2, -2 log 2}. Bianchi: W^1 = {0, log 2},
    W^2 = {-log 2, -2 log 2}."""
    from fiber_curves import padic_height, padic_log
    from local_heights import lambda_p_point, log_p_point, sigma_series

    pari, n, p = new_pari(10**9, 38), 12, 5
    E = {1: pari.ellinit([0, 0, 0, 1, 1]), 2: pari.ellinit([0, 1, 0, 0, 1])}
    Q = [0, 1]
    s = {i: sigma_series(pari, E[i], p, n) for i in E}
    c = {1: None, 2: None}
    G1 = pari.ellrank(E[1])[3][0]
    c[1] = padic_height(pari, E[1], p, n, G1) / padic_log(pari, E[1], p, n, G1) ** 2
    c[2] = padic_height(pari, E[2], p, n, Q) / padic_log(pari, E[2], p, n, Q) ** 2
    hQ = {i: padic_height(pari, E[i], p, n, Q) for i in E}

    def lam(i, P):
        return lambda_p_point(pari, E[i], p, n, P, s[i])

    def L(i, P):
        return 0 if list(P) == [0] else log_p_point(pari, E[i], p, n, P)

    def rho(i, Pi, Pj):
        j = 3 - i
        A, B = pari.elladd(E[i], Pi, Q), pari.ellsub(E[i], Pi, Q)
        return 2 * lam(j, Pj) - lam(i, A) - lam(i, B) - 2 * c[j] * L(j, Pj) ** 2 + 2 * c[i] * L(i, Pi) ** 2 + 2 * hQ[i]

    log2 = pari.log(2 + pari(f"O({p}^{n})"))
    for xs, ys in (("1/2", "9/8"), ("-1/2", "-9/8")):
        x, y = pari(xs), pari(ys)
        P1, P2 = [x**2, y], [1 / x**2, y / x**3]
        assert (rho(1, P1, P2) - log2).valuation(p) >= n - 2
        assert (rho(2, P2, P1) + 2 * log2).valuation(p) >= n - 2
    assert (rho(1, [0], [0, 1]) - log2).valuation(p) >= n - 2          # z = infinity
    assert (rho(2, [0], [0, 1]) + log2).valuation(p) >= n - 2          # z = (0, 1)


def test_w_image_x_bianchi_example_6_3():
    """Sampled local images at q = 2 reproduce Bianchi's W^1 = {0, log 2}, W^2 = {-log 2, -2 log 2}; at q = 31 only 0."""
    from local_heights import w_image_x

    pari = new_pari(10**9, 38)
    assert w_image_x(pari, 0, 1, 1, 2, 1, K=5, J=4) == {0, 1}
    assert w_image_x(pari, 0, 1, 1, 2, 2, K=5, J=4) == {-1, -2}
    assert w_image_x(pari, 0, 1, 1, 31, 1, K=1, J=1) == {0}


def test_w_image_x_contains_trivial_point_values_cuboid_100_49():
    """Bin (100,49): at z = (0, +-UVW) the local term is w_{q,2} = 2 lam(Q2) - 2 lam(Q1), computed exactly (rational point,
    law at q) as -10, -3, -6, -6 for q = 2, 3, 5, 7. Q2 is a torsion point, so this exercises the quasi-parallelogram
    fallback. The sampled images must contain these values."""
    from fiber_curves import sides
    from local_heights import w_image_x

    pari = new_pari(10**9, 38)
    U, V, W = sides(100, 49)
    a4, a2, a0 = U*U + V*V + W*W, U*U*V*V + U*U*W*W + V*V*W*W, (U*V*W)**2
    for q, val in ((2, -10), (3, -3), (5, -6), (7, -6)):
        assert val in w_image_x(pari, a4, a2, a0, q, 2, K=1, J=0)


def test_sigma_series_matches_ref_on_general_models():
    """Fast Weierstrass P-recursion sigma_series equals _sigma_series_ref coefficient by coefficient."""
    from fiber_curves import e2_curve, pair_curve
    from local_heights import _sigma_series_ref, sigma_series

    pari = new_pari(10**8, 38)
    curves = [
        pari.ellminimalmodel(pair_curve(pari, 104, 23, "uv")),
        pari.ellminimalmodel(e2_curve(pari, 40, 1, "e2b")),
        pari.ellinit([1, -1, 1, -10, -20]),  # non-short [a1, a2, a3, a4, a6]
    ]
    for E in curves:
        L_ref, G_ref = _sigma_series_ref(pari, E, 11, 16, 48)
        L_new, G_new = sigma_series(pari, E, 11, 16, 48)
        assert L_new == L_ref
        assert G_new == G_ref

