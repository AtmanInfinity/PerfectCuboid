"""Tests for fast short-circuit modes in covering_census, e2_census, and pair_census."""
from __future__ import annotations

from covering_census import evaluate_etr_only, evaluate_fiber
from e2_census import work as e2_work
from pair_census import work as pair_work


def test_covering_census_fast_matches_full() -> None:
    for mn in ((2, 1), (3, 2), (88, 83)):
        full = evaluate_fiber(mn, seconds=15, fast=False)
        fast = evaluate_fiber(mn, seconds=15, fast=True)
        assert fast["excluded"] == full["excluded"]
        assert fast["other_classes"] == full["other_classes"]
        if not full["excluded"]:
            # Undecided fibers still get all 4 covering curves completely evaluated.
            for c in ("e_plus", "e_minus", "e_tr", "e_tr_m1"):
                assert fast[f"{c}_iso_size"] == full[f"{c}_iso_size"]
                assert fast[f"{c}_rank0"] == full[f"{c}_rank0"]
        else:
            assert fast["excluded_by"]
            assert set(fast["excluded_by"].split()).issubset(set(full["excluded_by"].split()))

    # Also verify --etr-only fast path agrees with full etr-only.
    etr_full = evaluate_etr_only((2, 1), seconds=15, fast=False)
    etr_fast = evaluate_etr_only((2, 1), seconds=15, fast=True)
    assert etr_fast["excluded"] == etr_full["excluded"]


def test_e2_census_e2b_only_matches_excluded() -> None:
    for mn in ((2, 1), (3, 2), (5, 2)):
        full = e2_work(mn, e2b_only=False)
        fast = e2_work(mn, e2b_only=True)
        assert fast["e2a_torsion"] == ""
        assert fast["e2a_rank_upper"] == ""
        for k in ("torsion", "rank_lower", "rank_upper", "conductor", "square_torsion_x"):
            assert fast[f"e2b_{k}"] == full[f"e2b_{k}"]
        assert ("e2b" in fast["excluded_by"].split()) == ("e2b" in full["excluded_by"].split())


def test_pair_census_stop_on_exclude_and_skip_vw() -> None:
    for mn in ((2, 1), (3, 2), (5, 2), (11, 2)):
        full = pair_work(mn, stop_on_exclude=False, skip_vw=False)
        fast = pair_work(mn, stop_on_exclude=True, skip_vw=False)
        assert bool(fast["excluded_by"]) == bool(full["excluded_by"])
        if not full["excluded_by"]:
            for p in ("uv", "uw", "vw"):
                assert fast[f"{p}_rank_upper"] == full[f"{p}_rank_upper"]

    no_vw = pair_work((11, 2), stop_on_exclude=False, skip_vw=True)
    assert no_vw["vw_torsion"] == ""
    assert no_vw["vw_rank_upper"] == ""
    assert no_vw["uv_torsion"] != ""
    assert no_vw["uw_torsion"] != ""
