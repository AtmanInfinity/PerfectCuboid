"""Tests for src/covering_qc_series.py on (101, 4) X_pm at p = 11.

One ordinary residue disk and one disk of a rational Weierstrass point: rho is built with a proved
envelope, every target gets a proved Strassmann bound and proved root classes, and the k pairs the sieve
uses equal the old code's (covering_qc), target by target.
"""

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
