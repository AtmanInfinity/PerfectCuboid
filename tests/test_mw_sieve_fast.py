"""Equivalence tests for src/mw_sieve_fast.py against covering_qc.mw_sieve."""
import time

import pytest

from fiber_curves import new_pari


@pytest.fixture(scope="module")
def pari():
    return new_pari(10**9, 38)


@pytest.mark.parametrize("m,n,family,p,ell_max", [
    (101, 4, "X_pm", 11, 5000),
    (40, 1, "X_muv", 11, 5000),
])
def test_mw_sieve_fast_matches_reference(pari, m, n, family, p, ell_max):
    """mw_sieve_fast returns the exact same (M1, M2, surv, used) as covering_qc.mw_sieve."""
    import covering_qc as qc
    from mw_sieve_fast import mw_sieve_fast

    c, roots, _, _ = qc.curve_spec(m, n, family)
    _, E1m, _, _, E2m, _ = qc.build_quotients(pari, c, roots)
    pari.setrand(1)
    _, G1, _ = qc.find_saturated_generator(pari, E1m, max_effort=1, sat_B=100)
    _, G2, _ = qc.find_saturated_generator(pari, E2m, max_effort=1, sat_B=100)
    obj = qc.CoveringQC(pari, m, n, family, p, prec=14, terms=20, sat_B=100, gens={1: G1, 2: G2})
    M1, M2, cands, _ = obj.run_qc(use_symmetry=True)

    t0 = time.perf_counter()
    ref = qc.mw_sieve(obj, M1, M2, set(cands), ell_max=ell_max)
    t_ref = time.perf_counter() - t0
    t0 = time.perf_counter()
    fast = mw_sieve_fast(obj, M1, M2, set(cands), ell_max=ell_max)
    t_fast = time.perf_counter() - t0

    assert fast == ref
    assert t_fast <= t_ref + 0.5
