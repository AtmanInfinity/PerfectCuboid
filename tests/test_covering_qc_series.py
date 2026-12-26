"""Tests for src/covering_qc_series.py on (101, 4) X_pm at p = 11.

One ordinary residue disk and one disk of a rational Weierstrass point: rho is built with a proved
envelope, every target gets a proved Strassmann bound and proved root classes, and the k pairs the sieve
uses equal the old code's (covering_qc), target by target.
"""

from fractions import Fraction

import pytest

import covering_qc_series as cs
from fiber_curves import new_pari


@pytest.fixture(scope="module")
def pari():
    return new_pari(10**9, 38)


def _check(res):
    assert res["targets"]
    for t in res["targets"]:
        assert t["bound"] is not None
        assert t["classes"] is not None, t["message"]
        assert t["same"], (t["k_proved"], t["k_old"])


def test_ordinary_disk(pari):
    cs.configure(pari, n_terms=18, prec=30)
    _check(cs.ordinary_disk(101, 4, "X_pm", 11, 2))


def test_weierstrass_disk(pari):
    cs.configure(pari, n_terms=40, prec=40)
    _check(cs.weierstrass_disk(101, 4, "X_pm", 11, 4))


def test_proved_candidates_and_sieve_on_101_4(pari):
    """With proved root counts the candidate set for the sieve is run_qc's, and the sieve ends at 0."""
    from covering_qc import CoveringQC, mw_sieve

    cs.pari = None                     # a fresh entry: run_qc_proved must take the caller's PARI instance
    qc = CoveringQC(pari, 101, 4, "X_pm", 11, prec=14, terms=18)
    M1o, M2o, old, _ = qc.run_qc(use_symmetry=True)
    seen = []                          # every disk must be built with the caller's generators
    real = cs.CoveringQC
    cs._DISK_QC.clear()
    cs.CoveringQC = lambda *a, **k: seen.append(k.get("gens")) or real(*a, **k)
    try:
        M1, M2, new, _ = cs.run_qc_proved(qc)
    finally:
        cs.CoveringQC = real
    assert seen and all(g is qc.G for g in seen)
    assert (M1, M2) == (M1o, M2o)
    assert new == old
    assert len(new) == 84
    assert not mw_sieve(qc, M1, M2, new)[2]


def test_k_needs_two_digits_of_the_quotient(pari):
    """Review of 2026-12-23: L(0) = 11 + O(11^2) and logG = 11 leave k mod 121 undetermined (1 or 12);
    refine_for_k must refuse rather than return one of them."""
    from bseries import BSeries
    cs.configure(pari)
    g = BSeries(pari, 11, [pari(0), pari(1)], 1, 0)
    L = BSeries(pari, 11, [pari(11) + pari("O(11^2)"), pari(0)], 10, 1)
    with pytest.raises(ValueError, match="not known mod p"):
        cs.refine_for_k(11, g, [L], [pari(11)], 0, 1)


def test_sigma_envelope_is_tiny_and_positive():
    eps = cs.sigma_envelope(11, 24)
    assert 0 < eps < Fraction(1, 10**10)


def test_k_needs_two_digits_of_log_g_too(pari):
    """Second review of 2026-12-23: L(0) = 11 + O(11^10) but logG = 11 + O(11^2) fits both 11 and 132,
    giving k = 1 or 111 mod 121; refine_for_k must refuse."""
    from bseries import BSeries
    cs.configure(pari)
    g = BSeries(pari, 11, [pari(0), pari(1)], 1, 0)
    L = BSeries(pari, 11, [pari(11) + pari("O(11^10)"), pari(0)], 10, 1)
    with pytest.raises(ValueError, match="not known mod p"):
        cs.refine_for_k(11, g, [L], [pari(11) + pari("O(11^2)")], 0, 1)


def test_sigma_series_has_every_coefficient_compose_small_uses(pari):
    """Second review of 2026-12-23: a sigma series computed to too few terms and padded to NT passed
    wrong coefficients as known. With NT + 4 terms, the first NT - 1 coefficients of sigma/t agree with
    a much longer construction."""
    from covering_qc import CoveringQC
    from local_heights import sigma_series
    cs.configure(pari)
    qc = CoveringQC(pari, 101, 4, "X_pm", 11, prec=14, terms=18)
    Es, _ = cs.short_model(qc.E1m)
    S = pari("(L,G,N)->my(z=truncate(L)+O('t^N)); z/'t*exp(-subst(truncate(G),'z,z))")
    short = S(*sigma_series(pari, Es, 11, cs.PREC - 6, cs.NT + 4), cs.NT)
    long_ = S(*sigma_series(pari, Es, 11, cs.PREC - 6, cs.NT + 60), cs.NT + 56)
    for n in range(cs.NT - 1):
        d = short.polcoef(n) - long_.polcoef(n)
        assert d == 0 or int(pari.valuation(d, 11)) >= min(int(pari.padicprec(short.polcoef(n), 11)),
                                                           int(pari.padicprec(long_.polcoef(n), 11))), n


def test_sigma_envelope_is_exact_rational():
    eps = cs.sigma_envelope(11, 24)
    assert isinstance(eps, Fraction) and eps.numerator == 1


@pytest.mark.parametrize("m,n,family,p", [(101, 4, "X_pm", 11), (101, 56, "X_puv", 11), (113, 58, "X_pm", 43)])
def test_sigma_series_short_matches_sigma_series(pari, m, n, family, p):
    """The recursion for the Weierstrass function gives the same L and G as local_heights.sigma_series,
    coefficient by coefficient to their precision, on both quotients' short models."""
    from covering_qc import CoveringQC
    from local_heights import sigma_series
    cs.configure(pari)
    qc = CoveringQC(pari, m, n, family, p, prec=14, terms=1)
    for Em in (qc.E1m, qc.E2m):
        Es, _ = cs.short_model(Em)
        La, Ga = sigma_series(pari, Es, p, 24, 60)
        Lb, Gb = cs.sigma_series_short(Es, p, 24, 60)
        for A, B, var in ((La, Lb, "t"), (Ga, Gb, "z")):
            for k in range(58):
                a, b = pari.polcoef(A, k, var), pari.polcoef(B, k, var)
                d = a - b
                assert d == 0, (k, var, a, b)


@pytest.mark.parametrize("m,n,family,p", [(101, 4, "X_pm", 11), (83, 54, "X_puv", 19), (113, 58, "X_pm", 43)])
def test_divpol_vals_matches_elldivpol(pari, m, n, family, p):
    """The O(log m) division-polynomial recurrence agrees coefficient-for-coefficient with elldivpol+poly_at."""
    import covering_qc as qc
    from bseries import BSeries, padic_zero, sqrt1p_coeff

    cs.configure(pari, n_terms=18, prec=30)
    c, roots, _, _ = qc.curve_spec(m, n, family)
    _, E1m, _, _, _, _ = qc.build_quotients(pari, c, roots)
    Es, _ = cs.short_model(E1m)
    a4, a6 = Es[3], Es[4]
    fE = pari("x^3") + a4 * pari("x") + a6
    xe0 = next(
        cand for cand in range(1, p)
        if (val := int(pari.lift((cand**3 + a4 * cand + a6) + padic_zero(pari, p, 1))) % p) != 0
        and pow(val, (p - 1) // 2, p) == 1
    )
    fx = pari.subst(fE, "x", xe0 + p * pari("T"))
    f0 = pari.subst(fE, "x", xe0)
    y0 = pari.sqrt(pari(f0) + padic_zero(pari, p, cs.PREC))
    wc = [pari(0)] + [pari(fx.polcoef(k)) / f0 + padic_zero(pari, p, cs.PREC) for k in range(1, cs.N)]
    sy = BSeries(pari, p, wc, 1, 0).compose_unit_series(sqrt1p_coeff(pari, p), a_e=0).scale(y0)
    sx = BSeries(pari, p, [pari(xe0) + padic_zero(pari, p, cs.PREC), pari(p) + padic_zero(pari, p, cs.PREC)]
                 + [pari(0)] * (cs.N - 2), 1, 0)
    cs._CURVE_CACHE.clear()
    lam_new, lg_new = cs.lam_and_log(p, Es, sx, sy)
    lam_ref, lg_ref = cs._lam_and_log_divpol(p, Es, sx, sy)
    assert lam_new.c == lam_ref.c and lg_new.c == lg_ref.c
    assert lam_new.b == lam_ref.b and lg_new.b == lg_ref.b


def test_proved_matches_old_on_40_1(pari):
    """Target pre-filter, Hensel refine_for_k, and zero_digits verify_roots match run_qc on (40, 1) X_muv."""
    from covering_qc import (
        CoveringQC,
        build_quotients,
        curve_spec,
        find_saturated_generator,
    )
    c, roots, _, _ = curve_spec(40, 1, "X_muv")
    _, E1m, _, _, E2m, _ = build_quotients(pari, c, roots)
    pari.setrand(1)
    _, G1, _ = find_saturated_generator(pari, E1m, max_effort=1, sat_B=100)
    _, G2, _ = find_saturated_generator(pari, E2m, max_effort=1, sat_B=100)
    qc = CoveringQC(pari, 40, 1, "X_muv", 11, prec=14, terms=20, sat_B=100, gens={1: G1, 2: G2})
    M1o, M2o, old, _ = qc.run_qc(use_symmetry=True)
    M1, M2, new, _ = cs.run_qc_proved(qc)
    assert (M1, M2) == (M1o, M2o) and new == old


def test_collapsed_targets_match_uncollapsed(pari):
    """Target congruence collapsing gives identical k_pairs to uncollapsed per-target evaluation."""
    from covering_qc import build_quotients, curve_spec, find_saturated_generator

    cs.configure(pari, n_terms=24, prec=30)
    # 1. Exact collapsed vs uncollapsed comparison on (40, 1) X_muv p=11 (ordinary & Weierstrass)
    c, roots, _, _ = curve_spec(40, 1, "X_muv")
    _, E1m, _, _, E2m, _ = build_quotients(pari, c, roots)
    pari.setrand(1)
    _, G1, _ = find_saturated_generator(pari, E1m, max_effort=1, sat_B=100)
    _, G2, _ = find_saturated_generator(pari, E2m, max_effort=1, sat_B=100)
    gens = {1: G1, 2: G2}
    prev = cs.COMPARE
    try:
        cs.COMPARE = True
        ref_ord = cs.ordinary_disk(40, 1, "X_muv", 11, 2, gens=gens)
        cs.COMPARE = False
        got_ord = cs.ordinary_disk(40, 1, "X_muv", 11, 2, gens=gens)
    finally:
        cs.COMPARE = prev
    assert {p for t in got_ord["targets"] for p in t["k_pairs"]} == {
        p for t in ref_ord["targets"] for p in t["k_pairs"]
    }
    assert all(t["classes"] is not None and t["bound"] is not None for t in got_ord["targets"])

    # 2. Large Weierstrass disk (83, 54) X_puv p=19 x0=1 (82,944 targets)
    c2, roots2, _, _ = curve_spec(83, 54, "X_puv")
    _, E1m2, _, _, E2m2, _ = build_quotients(pari, c2, roots2)
    pari.setrand(1)
    _, G1b, _ = find_saturated_generator(pari, E1m2, max_effort=1, sat_B=100)
    _, G2b, _ = find_saturated_generator(pari, E2m2, max_effort=1, sat_B=100)
    try:
        cs.COMPARE = False
        res = cs.weierstrass_disk(83, 54, "X_puv", 19, 1, gens={1: G1b, 2: G2b})
    finally:
        cs.COMPARE = prev
    kp = {p for t in res["targets"] for p in t["k_pairs"]}
    assert all(t["classes"] is not None and t["bound"] is not None for t in res["targets"])
    assert len(kp) == 360


