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

    cs.configure(pari)
    qc = CoveringQC(pari, 101, 4, "X_pm", 11, prec=14, terms=18)
    M1o, M2o, old, _ = qc.run_qc(use_symmetry=True)
    M1, M2, new, _ = cs.run_qc_proved(qc)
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
