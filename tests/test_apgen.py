"""src/lcert/apgen.c against PARI's ellap (docs/math/certified-l-values.md, "Computing a_p")."""
import subprocess

import pytest

from fiber_curves import new_pari
from lcert import build_apgen, short_model_roots
from open_invariants import curve

CURVES = [(210, 193, "uw"), (109, 84, "e_minus"), (101, 4, "e_tr"), (144, 137, "uv"), (136, 135, "e_plus")]


@pytest.fixture(scope="module")
def pari():
    return new_pari(10**9, 38)


def apgen(pari, E, lo, hi, roots=True):
    Em = pari.ellminimalmodel(E)
    special = sorted({2, 3} | {int(p) for p in pari.factor(abs(int(Em[11])))[0]})
    r = short_model_roots(pari, Em) if roots else []
    args = [build_apgen(), *r, str(Em[9]), str(Em[10]), str(int(pari.elltors(Em)[0])), str(lo), str(hi)]
    for p in special:
        if lo <= p <= hi:
            args += [str(p), str(int(pari.ellap(Em, p)))]
    r = subprocess.run(args, capture_output=True, text=True, check=True)
    return [int(x) for x in r.stdout.split()]


def pari_ap(pari, E, lo, hi):
    f = pari("(E,a,b)->my(v=vectorsmall(primepi(b)-primepi(a-1)),i=0); forprime(p=a,b,v[i++]=ellap(E,p)); v")
    return [int(x) for x in f(E, lo, hi)]


@pytest.mark.parametrize("roots", [True, False])
@pytest.mark.parametrize("m,n,c", CURVES)
def test_all_primes_up_to_200000(pari, m, n, c, roots):
    """With the 2-torsion roots (#E mod 8 known) and without them (torsion congruence only)."""
    E = curve(pari, m, n, c)
    assert apgen(pari, E, 2, 200000, roots) == pari_ap(pari, E, 2, 200000)


def test_roots_found_for_all_test_curves(pari):
    for m, n, c in CURVES:
        assert short_model_roots(pari, pari.ellminimalmodel(curve(pari, m, n, c)))[0] == "-r"


@pytest.mark.slow
@pytest.mark.parametrize("lo", [10**8, 2 * 10**9, 4 * 10**9 - 3000])
def test_large_primes(pari, lo):
    for m, n, c in CURVES[:2]:
        E = curve(pari, m, n, c)
        assert apgen(pari, E, lo, lo + 3000) == pari_ap(pari, E, lo, lo + 3000)


def test_refuses_out_of_range():
    r = subprocess.run([build_apgen(), "1", "1", "4", "2", str(2**32)], capture_output=True, text=True, check=False)
    assert r.returncode == 2
