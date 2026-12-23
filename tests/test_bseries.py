"""Tests for src/bseries.py: each envelope lemma against long exact expansions.

Every true coefficient up to K must respect the envelope that the operation computes from a short head
of N terms; an envelope one unit too strong must be caught.
"""

import math
import random
from fractions import Fraction

import pytest

from bseries import (
    BSeries,
    _env_min_from,
    compose_small,
    flog,
    head_vals,
    inv,
    log1p_coeff,
    recip_coeff,
    refit,
    sqrt1p_coeff,
)
from fiber_curves import new_pari

P, PREC, N, K = 7, 220, 12, 120


@pytest.fixture(scope="module")
def env():
    pari = new_pari(10**9, 38)
    rng = random.Random(1)

    def padic(a):
        return pari(a) + pari(f"O({P}^{PREC})")

    def rand_series(s, b, length):
        """Exact coefficients a_k = p^ceil(s k + b) * unit, so the true envelope is s k + b."""
        return [padic(P ** max(0, math.ceil(s * k + b)) * rng.choice([1, 2, 3, 4, 5, 6])) for k in range(length)]

    def ser(coeffs, var="T"):
        T = pari(var)
        return sum(coeffs[k] * T**k for k in range(K)) + pari(f"O({var}^{K})")

    return pari, rng, padic, rand_series, ser


def violations(pari, series_true, bs):
    bad = []
    for k, a in enumerate(series_true):
        if a == 0:
            continue
        v = int(pari.valuation(a, P))
        if int(pari.padicprec(a, P)) <= v:
            continue
        if v < bs.env(k):
            bad.append((k, v, float(bs.env(k))))
    return bad


def test_sum_and_product(env):
    pari, _, _, rand_series, _ = env
    f_full, g_full = rand_series(1, 0, K), rand_series(1, 1, K)
    f, g = BSeries(pari, P, f_full[:N], 1, 0), BSeries(pari, P, g_full[:N], 1, 1)
    assert not violations(pari, [f_full[k] + g_full[k] for k in range(K)], f + g)
    prod = [sum((f_full[i] * g_full[k - i] for i in range(k + 1)), pari(0)) for k in range(K)]
    assert not violations(pari, prod, f * g)


def test_unit_series_compositions(env):
    pari, rng, padic, rand_series, ser = env
    u_full = [padic(0)] + rand_series(1, 0, K)[1:]
    u, us = BSeries(pari, P, u_full[:N], 1, 0), ser(u_full)
    lg = pari.log(1 + us)
    assert not violations(pari, [lg.polcoef(k) for k in range(K)], u.compose_unit_series(log1p_coeff(pari, P)))
    rc = pari(1) / (1 + us)
    assert not violations(pari, [rc.polcoef(k) for k in range(K)], u.compose_unit_series(recip_coeff(pari), a_e=0))
    sq = pari.sqrt(1 + us)
    assert not violations(pari, [sq.polcoef(k) for k in range(K)], u.compose_unit_series(sqrt1p_coeff(pari, P), a_e=0))
    tt = pari("t")
    sig = sum(pari(rng.randint(-50, 50)) * tt**n for n in range(K)) + pari(f"O(t^{K})")
    comp = pari.subst(pari.truncate(sig), "t", us)
    assert not violations(pari, [comp.polcoef(k) for k in range(K)],
                          u.compose_unit_series(lambda n: sig.polcoef(n), a_e=0))


def test_inverse(env):
    pari, _, padic, rand_series, ser = env
    g_full = [padic(3)] + rand_series(1, 0, K)[1:]
    ig = pari(1) / ser(g_full)
    assert not violations(pari, [ig.polcoef(k) for k in range(K)], inv(BSeries(pari, P, g_full[:N], 1, 0)))


def test_refit_and_compose_small(env):
    pari, rng, padic, rand_series, ser = env
    v_full = [padic(P * 2)] + rand_series(1, 0, K)[1:]
    vs = ser(v_full)
    vb = refit(BSeries(pari, P, v_full[:N], 1, 0), Fraction(1, 2))
    assert not violations(pari, v_full, vb)
    lg2 = pari.log(1 + vs)
    assert not violations(pari, [lg2.polcoef(k) for k in range(K)], compose_small(vb, log1p_coeff(pari, P)))
    tt = pari("t")
    sig = sum(pari(rng.randint(-50, 50)) * tt**n for n in range(K)) + pari(f"O(t^{K})")
    comp2 = pari.subst(pari.truncate(sig), "t", vs)
    assert not violations(pari, [comp2.polcoef(k) for k in range(K)],
                          compose_small(vb, lambda n: sig.polcoef(n) if n < K else pari(0), a_e=0))


def test_an_overclaimed_envelope_is_caught(env):
    pari, _, _, rand_series, _ = env
    f_full = rand_series(1, 0, K)
    over = BSeries(pari, P, f_full[:N], 1, 0)
    over.b += 1
    assert violations(pari, f_full, over)


# --- points raised by the review of 2026-12-23 (reports/reviews/2026-12-23T0939-chatgpt-review-r019-root-counts) ---

def test_shift_tail_error_is_attained():
    """f = 11^3 T^3 with only c_0..c_2 stored: shifting to a = 1, j = 1 leaves an omitted constant of
    ord exactly 3, so the claimed tail error must not exceed 3 (a bound one larger was not caught before)."""
    from bseries import shift
    pari = new_pari(10**8, 38)
    p = 11
    f = BSeries(pari, p, [pari(0)] * 3, 1, 0)
    h = shift(f, 1, 1)
    assert h.err[0] <= int(pari.valuation(pari(p) ** 3, p))


def test_compose_small_carries_the_omitted_error():
    """u = 11 + O(11^200): the first version returned 1/(1 + u) to 200 digits after summing about 60
    terms; the result must now carry the omitted terms' error, and agree with 1/12 to that precision."""
    pari = new_pari(10**8, 38)
    p = 11
    u = BSeries(pari, p, [pari(11) + pari("O(11^200)")] + [pari(0)] * 6, 1, 1)
    v = compose_small(u, recip_coeff(pari), a_e=0)
    known = int(pari.padicprec(v.c[0], p))
    assert known <= v.omitted_ord + 1
    assert int(pari.valuation(v.c[0] - pari(1) / 12, p)) >= known


def test_env_min_from_looks_past_any_window():
    """With e > 0 the envelope can dip at a power of p far beyond a fixed window of indices."""
    pari = new_pari(10**8, 38)
    f = BSeries(pari, 11, [pari(121)], Fraction(1, 10000), Fraction(1985, 1000), 1)
    windowed = min(f.env(k) for k in range(1, 401))
    assert f.env_min_from(1) <= f.env(1331) < windowed
    assert f.env_min_from(1) == min(f.env(k) for k in [1, 11, 121, 1331, 14641, 161051])


def test_head_vals_match_term_by_term(env):
    """head_vals (one GP call) gives int(valuation) for every nonzero entry and None for zeros, p-adic
    zeros O(p^k) and negative valuations included."""
    pari, rng, padic, _, _ = env
    c = [padic(0), pari(0), pari("1/49"), padic(P**3 * 2), pari(f"O({P}^5)"), pari("-14/3"), padic(P**200)]
    c += [padic(rng.randrange(1, 10**30)) for _ in range(30)]
    want = [None if a == 0 else int(pari.valuation(a, P)) for a in c]
    assert head_vals(pari, c, P) == want
    assert head_vals(pari, [], P) == []


def test_cached_env_min_from_matches_a_direct_scan():
    """_env_min_from against the minimum over k = K .. 20000 (the envelope only grows past that)."""
    for p in (5, 7, 11):
        for s, b, e in ((Fraction(1, 3), Fraction(-2), 1), (Fraction(1, 50), Fraction(0), 3), (Fraction(2), Fraction(1, 2), 0)):
            for K in (0, 1, 7, 30, 121):
                direct = min(s * k + b - e * flog(p, k) for k in range(K, 20000))
                assert _env_min_from(p, s, b, e, K) == direct, (p, s, b, e, K)
