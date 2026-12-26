"""Tests for isogeny-rank prescreening and --open filtering in lcert_census and parity_triage."""
from __future__ import annotations

from pathlib import Path

import pytest

from fiber_curves import new_pari
from isogeny_rank import class_rank_bounds, isogeny_rank_prescreen
from lcert_census import curve_for, filter_open, prescreen_jobs, read_open_fibers
from parity_triage import work as triage_work


@pytest.fixture(scope="module")
def pari():
    return new_pari(10**8, 38)


def test_prescreen_catches_rank_ge_2_and_preserves_rank_0(pari) -> None:
    # From data/lvalues/lcert_c18_large_m151_250.csv:
    # (212, 135) e_plus has |S| ~ 1.65e-9 (non-certified); (212, 105) e_minus is certified rank 0.
    E_pos = pari.ellminimalmodel(curve_for(pari, 212, 135, "e_plus"))
    lo_pos, _ = isogeny_rank_prescreen(pari, E_pos, effort=1)
    assert lo_pos >= 1

    E_zero = pari.ellminimalmodel(curve_for(pari, 212, 105, "e_minus"))
    lo_zero, _ = isogeny_rank_prescreen(pari, E_zero, effort=1)
    assert lo_zero == 0


def test_stop_on_zero_agrees_with_full_class(pari) -> None:
    E = pari.ellinit([0, -1, 1, -10, -20])  # 11a1 (class size 3, rank 0)
    full = class_rank_bounds(pari, E, stop_on_zero=False)
    short = class_rank_bounds(pari, E, stop_on_zero=True)
    assert (0 in short) == (0 in full) is True
    assert len(short) <= len(full)


def test_open_filter_both_formats(tmp_path: Path) -> None:
    open_mn = tmp_path / "open.csv"
    open_mn.write_text("m,n\n212,135\n212,105\n", encoding="utf-8")
    assert read_open_fibers(open_mn) == {(212, 135), (212, 105)}

    status_csv = tmp_path / "status.csv"
    status_csv.write_text(
        "m,n,settled_by\n212,135,\n212,105,covering_e_minus_Lcert\n249,248,\n",
        encoding="utf-8",
    )
    assert read_open_fibers(status_csv) == {(212, 135), (249, 248)}

    out_csv = tmp_path / "out.csv"
    out_csv.write_text(
        "m,n,curve,conductor,terms,S,tail_bound,round_bound,certified\n"
        "212,105,e_minus,1,1,1,0,0,True\n",
        encoding="utf-8",
    )
    jobs = [(212, 135, "e_plus"), (212, 105, "e_minus"), (212, 105, "e_plus")]
    kept = filter_open(jobs, read_open_fibers(status_csv), out_csv)
    assert kept == [(212, 135, "e_plus"), (212, 105, "e_minus")]


def test_prescreen_jobs_skips_rank_ge_1(tmp_path: Path) -> None:
    out_csv = tmp_path / "out.csv"
    jobs = [(212, 135, "e_plus"), (212, 105, "e_minus")]
    kept = prescreen_jobs(jobs, out_csv, effort=1)
    assert kept == [(212, 105, "e_minus")]


def test_parity_triage_prescreen_flags_rank_ge_1() -> None:
    r_plain = triage_work((212, 135, "e_plus"), prescreen=False)
    r_screen = triage_work((212, 135, "e_plus"), prescreen=True)
    assert r_plain["rank0_route"] is True
    assert r_screen["rank0_route"] is False

    r_zero = triage_work((212, 105, "e_minus"), prescreen=True)
    assert r_zero["rank0_route"] is True
