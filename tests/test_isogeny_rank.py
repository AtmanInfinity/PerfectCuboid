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


def test_candidates_include_e_vw(tmp_path):
    """E_VW (= E_3) meets the same face-exclusion condition as E_UV and E_UW, so it is a candidate too."""
    from isogeny_rank import candidates
    pair = tmp_path / "pair.csv"
    pair.write_text("m,n,uv_torsion,uv_rank_lower,uv_rank_upper,uv_conductor,uw_torsion,uw_rank_lower,uw_rank_upper,"
                    "uw_conductor,vw_torsion,vw_rank_lower,vw_rank_upper,vw_conductor,excluded_by,flag_extra_torsion\n"
                    "205,44,4,0,2,1,4,1,1,1,4,0,4,1,,\n206,1,8,0,2,1,4,0,0,1,4,0,0,1,,\n")
    e2 = tmp_path / "e2.csv"
    e2.write_text("m,n,e2b_square_torsion_x,e2b_rank_upper\n")
    assert candidates([(205, 44), (206, 1)], pair, e2) == [(205, 44, "uv"), (205, 44, "uw"), (205, 44, "vw")]


def test_e_vw_rank_zero_through_its_isogeny_class(pari):
    """(205, 44): 2-descent on E_VW itself bounds the rank by 4 only, but a curve isogenous to it has bound 0."""
    from fiber_curves import pair_curve
    E = pair_curve(pari, 205, 44, "vw")
    assert int(pari.elltors(E)[0]) == 4
    assert 0 in class_rank_bounds(pari, E)
