"""src/lcert/sjgen.c (smalljac) gives the same bytes as apgen.c for the a_p of census curves, so the
L-value sums may use either for any chunk of primes (AGENTS.md rule 2)."""
import subprocess

import pytest

import lcert
from fiber_curves import new_pari

CURVES = [  # quotient curves of the open-fiber census (full rational 2-torsion, large coefficients)
    [1, 0, 0, -2346620380469265, 18216153794500659598392],
    [0, 1, 0, -109013297027789960, 197098851196063243478400],
    [1, 0, 0, -534483111276790, -3476618647882928051008],
]
WINDOWS = [(2, 30_000), (lcert.SMALLJAC_FROM, lcert.SMALLJAC_FROM + 200_000), (2_000_000_000, 2_000_200_000),
           (3_999_800_000, 4_000_000_000)]


@pytest.fixture(scope="module")
def sjgen():
    exe = lcert.build_sjgen()
    if exe is None:
        pytest.skip("sjgen does not build here (no GMP or compiler)")
    return exe


@pytest.mark.parametrize("a", CURVES)
def test_sjgen_matches_apgen(sjgen, a):
    pari = new_pari(10**8, 38)
    E = pari.ellinit(a)
    for lo, hi in WINDOWS:
        head, tail = lcert.apgen_args(pari, E, lo, hi)
        span = [str(lo), str(hi)]
        ref = subprocess.run(head + span + tail, capture_output=True, text=True, check=True).stdout
        out = subprocess.run([sjgen] + head[1:] + span + tail, capture_output=True, text=True, check=True).stdout
        assert out == ref and len(ref.split()) > 1000, (a, lo)


def test_sjgen_refuses_missing_small_primes(sjgen):
    pari = new_pari(10**8, 38)
    head, _ = lcert.apgen_args(pari, pari.ellinit(CURVES[0]), 2, 100)
    r = subprocess.run([sjgen] + head[1:] + ["2", "100"], capture_output=True, text=True, check=False)
    assert r.returncode != 0                # a_2 and a_3 must be supplied, as for apgen
