"""Unit tests for Cycle 11 N01-N20 method kill-test suite (src/method_screen.py)."""
from __future__ import annotations

from method_screen import (
    check_n01_tropical_prevariety,
    check_n02_base_p_automaton,
    check_n06_transformation_algebra,
    check_n08_invariant_scan,
    check_n11_linear_matroid,
    check_n14_n17_real_obstruction,
    check_n15_groebner_buchberger,
    check_n18_invariant_subrings,
    check_n20_fp_density_entropy,
)


def test_n01_tropical_nonempty():
    res = check_n01_tropical_prevariety()
    assert res["global_rays_ok"] is True
    assert res["fiber_rays_ok"] is True
    assert res["zp_witnesses_checked"] >= 6


def test_n02_automata_infinite_branches():
    res = check_n02_base_p_automaton()
    for p in (2, 3, 5, 7, 11):
        assert res[p]["primitive_states"] > 0
        assert res[p]["hensel_infinite_branch"] is True


def test_n06_automorphisms_and_berggren():
    res = check_n06_transformation_algebra()
    assert res["p2_symmetry_orbit_size"] == 48
    assert res["p6_cuboid_aut_subgroup_order"] == 768
    assert res["berggren_noncommutative"] is True
    assert res["bricks_tested"] == 416
    assert res["berggren_preserved_euler_bricks"] == 0


def test_n08_invariant_scan_counts():
    res = check_n08_invariant_scan()
    assert res["total_fibers"] == 2542
    assert res["settled_fibers"] == 2414
    assert res["open_fibers"] == 128
    assert res["prime_pair_U_W_total"] > 0


def test_n11_matroid_uniform():
    res = check_n11_linear_matroid()
    assert res["fiber_matroid_is_U35"] is True
    assert res["global_matroid_rank"] == 4
    assert res["global_bases_of_35"] + res["global_nonbases_of_35"] == 35


def test_n14_n17_real_points_exist():
    res = check_n14_n17_real_obstruction()
    assert res["global_real_witnesses"] == 3
    assert res["global_max_residual"] < 1e-10
    assert res["fiber_real_witnesses"] == 4
    assert res["fiber_max_residual"] < 1e-10


def test_n15_groebner_already_reduced():
    res = check_n15_groebner_buchberger()
    assert res["global_leading_monomials_coprime"] is True
    assert res["fiber_leading_monomials_coprime"] is True
    assert res["buchberger_new_spolys_needed"] == 0


def test_n18_invariant_subrings_match_quotients():
    res = check_n18_invariant_subrings()
    assert res["distinct_elliptic_characters"] == 5
    assert res["stabilizer_sizes"] == [8, 8, 8, 8, 8]
    assert res["s3_characteristic_poly_ok"] is True


def test_n20_fp_density_within_weil():
    res = check_n20_fp_density_entropy()
    for info in res["fiber_3_4_5_fp_counts"].values():
        assert info["points"] > 0
        assert info["within_weil"] is True
    for info in res["global_fp_density"].values():
        assert info["hits"] > 0
        assert 0.0 < info["survival_fraction"] < 1.0
