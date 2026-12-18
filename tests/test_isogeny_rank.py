"""Known answers for the isogeny-class route (Cremona's tables / LMFDB)."""
import pytest

from fiber_curves import new_pari
from isogeny_rank import class_rank_bounds, isogeny_class

CURVES = {"11a1": [0, -1, 1, -10, -20], "15a1": [1, 1, 1, -10, -10], "37a1": [0, 0, 1, -1, 0],
          "14a1": [1, 0, 1, 4, -6], "389a1": [0, 1, 1, -2, 0]}


def ell(pari, label):
    return pari.ellinit(CURVES[label])


@pytest.fixture(scope="module")
def pari():
    return new_pari(10**8, 38)


@pytest.mark.parametrize("label,size", [("11a1", 3), ("15a1", 8), ("37a1", 1), ("14a1", 6)])
def test_isogeny_class_sizes(pari, label, size):
    assert len(isogeny_class(pari, ell(pari, label))) == size


def test_class_contains_curve_up_to_isomorphism(pari):
    E = ell(pari, "15a1")
    j = {str(Ec[12]) for Ec in isogeny_class(pari, E)}
    assert str(E[12]) in j


def test_rank_one_class_never_gives_zero(pari):
    assert 0 not in class_rank_bounds(pari, ell(pari, "37a1"))
    assert 0 not in class_rank_bounds(pari, ell(pari, "389a1"))


def test_rank_zero_class(pari):
    assert 0 in class_rank_bounds(pari, ell(pari, "11a1"))
