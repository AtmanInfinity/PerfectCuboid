"""Tests for src/covering_qc_q2.py (Claim E: the covering-QC bad-prime sets at q = 2).

(101, 4) X_pm has good reduction at 2 on both quotients; (106, 39) X_puv has additive reduction (I*_m)
at 2 on one of them. On both, every class and every tail disc is resolved, and every value found lies in
exact_local_W_q's set.
"""

import pytest

import covering_qc_q2 as q2
from fiber_curves import new_pari


@pytest.fixture(scope="module")
def pari():
    return new_pari()


@pytest.mark.parametrize(("m", "n", "fam", "values"), [(101, 4, "X_pm", ["0"]), (106, 39, "X_puv", ["-2"])])
def test_q2_classes_resolved_and_inside(pari, m, n, fam, values):
    row = q2.q2_classes(pari, m, n, fam)
    for r in row["by_k"].values():
        assert r["unresolved"] == 0
        assert r["n_outside"] == 0
        assert r["seen"] == values


@pytest.mark.parametrize(("m", "n", "fam"), [(101, 4, "X_pm"), (106, 39, "X_puv")])
def test_q2_tails_constant_and_inside(pari, m, n, fam):
    row = q2.q2_tails(pari, m, n, fam)
    for r in row["by_k"].values():
        assert not r["failed"]
        assert not r["outside"]
