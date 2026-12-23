"""Known answers for the certified L-value sum (compared with PARI's ellL1 and with Cremona's tables)."""
import pytest

from fiber_curves import new_pari, pair_curve
from lcert import certify, terms_for

# Cremona curves with root number +1. 11a1, 14a1, 15a1, 27a1, 36a1: rank 0. 389a1: rank 2, L(E,1) = 0.
CURVES = {"11a1": [0, -1, 1, -10, -20], "14a1": [1, 0, 1, 4, -6], "15a1": [1, 1, 1, -10, -10],
          "27a1": [0, 0, 1, 0, -7], "36a1": [0, 0, 0, 0, 1], "389a1": [0, 1, 1, -2, 0]}


@pytest.fixture(scope="module")
def pari():
    return new_pari(10**8, 38)


def test_11a1_published_value(pari):
    r = certify(pari, pari.ellinit(CURVES["11a1"]), tail=1e-15)
    assert abs(r["S"] - 0.25384186085591068434) < 1e-14 and r["certified"]


@pytest.mark.parametrize("label", ["14a1", "15a1", "27a1", "36a1"])
def test_agrees_with_pari(pari, label):
    E = pari.ellinit(CURVES[label])
    r = certify(pari, E, tail=1e-15)
    assert abs(r["S"] - float(pari.ellL1(E))) < 1e-12 and r["certified"]


def test_rank_two_is_not_certified(pari):
    r = certify(pari, pari.ellinit(CURVES["389a1"]), tail=1e-12)
    assert abs(r["S"]) < 1e-10 and not r["certified"]


def test_cuboid_pair_curve_agrees_with_pari(pari):
    """A pair curve E_UW from a cuboid fiber with root number +1 (moderate conductor)."""
    for m, n in [(7, 2), (8, 3), (9, 4), (11, 4), (12, 7), (13, 2)]:
        E = pair_curve(pari, m, n, "uw")
        if int(pari.ellrootno(E)) == 1:
            r = certify(pari, E, tail=1e-12)
            assert abs(r["S"] - float(pari.ellL1(E))) < 1e-9
            return
    pytest.skip("no root-number +1 curve in the sample")


def test_root_number_minus_one_rejected(pari):
    with pytest.raises(ValueError):
        certify(pari, pari.ellinit([0, 0, 1, -1, 0]))      # 37a1, root number -1


def test_terms_bound_meets_tail():
    import math
    for N in (11, 10**6, 10**12):
        B = terms_for(N, 1e-3)
        q = math.exp(-2 * math.pi / math.sqrt(N))
        assert 4 * q ** (B + 1) / (1 - q) <= 1e-3


def test_two_stage_matches_one_stage(pari):
    E = pari.ellinit(CURVES["15a1"])
    assert certify(pari, E, first_tail=1.0)["certified"]
    assert not certify(pari, pari.ellinit(CURVES["389a1"]), first_tail=1.0)["certified"]


def test_dyadic_q_brackets_q(pari):
    from fractions import Fraction

    from lcert import bounds
    for N in (11, 37, 953194622160):
        Qd, tail = bounds(pari, N, 50)
        q = float(pari(f"exp(-2*Pi/sqrt({N}))"))
        assert Fraction(Qd, 2**63) <= Fraction(q) + Fraction(1, 2**52) and Fraction(Qd + 1, 2**63) >= Fraction(q) - Fraction(1, 2**52)
        assert tail > 0


def test_program_refuses_bad_input():
    import subprocess

    from lcert import build
    for data in ("11 20 8 0\n", "11 20 8\n", "5 20 8 4611686018427387904\n",
                 "11 4000000001 8 4611686018427387904\n"):              # B above the 4 * 10^9 cap
        p = subprocess.run([build()], input=data, capture_output=True, text=True, check=False)
        assert p.returncode == 2
    p = subprocess.run([build()], input="11 4000000000 8 0\n", capture_output=True, text=True, check=False)
    assert "q must lie" in p.stderr                    # B = 4 * 10^9 passes the header check


def test_cap_matches_c_program():
    from lcert import MAX_TERMS
    assert MAX_TERMS == 4 * 10**9


def test_build_is_pinned_for_child_processes(monkeypatch):
    """A census parent builds once; children reuse that binary instead of reading the source again."""
    import os

    import lcert
    monkeypatch.delenv("LCERT_BINARY_APGEN", raising=False)
    path = lcert.build_apgen()
    assert os.environ["LCERT_BINARY_APGEN"] == path and os.path.basename(path).startswith("apgen-")
    monkeypatch.setitem(lcert._SOURCES, "apgen", b"not C at all")   # an edit after the snapshot
    assert lcert.build_apgen() == path


def test_two_counting_processes_give_the_same_sum():
    """Splitting the primes between two apgen processes changes nothing in lcert.c's output."""
    import lcert
    from fiber_curves import new_pari
    from open_invariants import curve
    pari = new_pari(10**9, 38)
    E = pari.ellminimalmodel(curve(pari, 109, 84, "e_minus"))
    N = int(pari.ellglobalred(E)[0])
    B = 3_000_000
    Qd, _ = lcert.bounds(pari, N, B)
    one = lcert.run_sum_apgen(pari, E, N, B, Qd, workers=1)
    two = lcert.run_sum_apgen(pari, E, N, B, Qd, workers=2)
    assert one is not None and one[2] == 0 and one == two
    assert 2 < lcert.balanced_split(B) < B
