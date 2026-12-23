"""src/ap_crosscheck.py: apgen agrees with Sagebrush and PARI on a small sample (skipped without Sagebrush)."""
import pytest

import ap_crosscheck as xc
from fiber_curves import new_pari
from open_invariants import curve

sagebrush_ap = pytest.importorskip("sagebrush.ap")


def test_small_sample_agrees():
    pari = new_pari(10**9, 38)
    windows = ((10**5, 10**5 + 3 * 10**4), (10**8, 10**8 + 5000))
    for m, n, name in [(109, 84, "e_minus"), (101, 4, "e_plus")]:
        rec = xc.check_curve(pari, sagebrush_ap.ap, curve(pari, m, n, name), windows, n_pari=100)
        assert rec["disagree"] == []
        assert rec["sagebrush_checked"] > 2000 and rec["pari_checked"] == 200


def test_a_planted_error_is_caught():
    pari = new_pari(10**9, 38)
    E = curve(pari, 109, 84, "e_minus")

    def wrong(a, p):
        v = sagebrush_ap.ap(a, p)
        return v + 2 if p == 100003 else v

    rec = xc.check_curve(pari, wrong, E, ((10**5, 10**5 + 100),), n_pari=0)
    assert rec["disagree"] == [{"p": 100003, "apgen": rec["disagree"][0]["apgen"], "sagebrush": rec["disagree"][0]["apgen"] + 2}]
