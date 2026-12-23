"""Tests for covering-curve certified L-value exclusions (Cycle 12 / R-018)."""
from __future__ import annotations

import csv
from fractions import Fraction
from pathlib import Path

import fiber_status
import lcert
import lcert_census
from fiber_curves import new_pari

ROOT = Path(__file__).resolve().parent.parent


def test_covering_lcert_csv_integrity() -> None:
    jobs = lcert_census.jobs_from(ROOT / "data/lvalues/jobs/covering_lcert_m101_150_jobs.csv")
    with (ROOT / "data/lvalues/covering_lcert_m101_150.csv").open(newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == len(jobs) == 31
    assert [(int(r["m"]), int(r["n"]), r["curve"]) for r in rows] == jobs

    with (ROOT / "data/census/covering_m101_150.csv").open(newline="") as f:
        cov = {(int(r["m"]), int(r["n"])): r for r in csv.DictReader(f)}

    cert = [r for r in rows if r["certified"] == "True"]
    assert len(cert) == 22
    for r in cert:
        m, n = int(r["m"]), int(r["n"])
        assert cov[(m, n)]["other_classes"] == "0"
        s_abs = abs(Fraction(r["S"]))
        err = Fraction(r["tail_bound"]) + Fraction(r["round_bound"])
        assert s_abs > err


def test_covering_lcert_pari_preconditions() -> None:
    """Verify exact conductor, root number +1, and expected torsion on non-retracted certified rows.

    Note (Cycle 14 erratum): the 20 e_tr rows in the historical R-018 CSV used the pre-Cycle-14
    untwisted model omitting sqfree(2UV); they are preserved unchanged for provenance, excluded
    by default in src/fiber_status.py, and re-certified in Cycle 14 (R-020). Here we verify the
    unaffected e_plus / e_minus rows directly against PARI 2.19.1.
    """
    with (ROOT / "data/lvalues/covering_lcert_m101_150.csv").open(newline="") as f:
        cert = [r for r in csv.DictReader(f) if r["certified"] == "True" and r["curve"] != "e_tr"]
    assert len(cert) == 2
    pari = new_pari()
    for r in cert:
        m, n, c = int(r["m"]), int(r["n"]), r["curve"]
        E = pari.ellminimalmodel(lcert_census.curve_for(pari, m, n, c))
        assert int(pari.ellglobalred(E)[0]) == int(r["conductor"])
        assert int(pari.ellrootno(E)) == 1
        assert int(pari.elltors(E)[0]) == lcert_census.EXPECTED_TORSION[c]


def test_covering_lcert_known_answer_small_fiber() -> None:
    """Small known-answer check: (2, 1) on 2UV-twisted e_tr has rank 0 and certifies L(E_tr, 1) > 0."""
    pari = new_pari()
    E = pari.ellminimalmodel(lcert_census.curve_for(pari, 2, 1, "e_tr"))
    assert int(pari.elltors(E)[0]) == 4
    r = lcert.certify(pari, E, first_tail=1.0)
    assert r["certified"] is True


def test_fiber_status_guards_covering_lcert(tmp_path: Path) -> None:
    """covering_<c>_Lcert must NOT settle a fiber unless covering data certifies other_classes == 0."""
    lcert_csv = tmp_path / "lcert.csv"
    lcert_csv.write_text(
        "m,n,curve,conductor,terms,S,tail_bound,round_bound,certified\n"
        "5,2,e_tr,100,10,3.0,1.0,0.001,True\n",
        encoding="utf-8",
    )
    cov_bad = tmp_path / "cov_bad.csv"
    cov_bad.write_text(
        "m,n,other_classes,excluded,excluded_by\n5,2,2,False,\n",
        encoding="utf-8",
    )
    cov_ok = tmp_path / "cov_ok.csv"
    cov_ok.write_text(
        "m,n,other_classes,excluded,excluded_by\n5,2,0,False,\n",
        encoding="utf-8",
    )
    st_bad = fiber_status.collect(5, 5, lcert=[str(lcert_csv)], covering=[str(cov_bad)])
    assert st_bad[(5, 2)] == []
    st_ok = fiber_status.collect(5, 5, lcert=[str(lcert_csv)], covering=[str(cov_ok)])
    assert st_ok[(5, 2)] == ["covering_e_tr_Lcert"]


def test_fiber_status_e2b_lcert_needs_no_covering_data(tmp_path: Path) -> None:
    """A certified L(E_2b, 1) != 0 settles its fiber on its own (rank 0 of E_2b is enough,
    docs/math/face-exclusion.md); an uncertified row does not."""
    lcert_csv = tmp_path / "lcert.csv"
    lcert_csv.write_text(
        "m,n,curve,conductor,terms,S,tail_bound,round_bound,certified\n"
        "5,2,e2b,100,10,3.0,1.0,0.001,True\n"
        "5,4,e2b,100,10,0.0,1.0,0.001,False\n",
        encoding="utf-8",
    )
    st = fiber_status.collect(5, 5, lcert=[str(lcert_csv)])
    assert st[(5, 2)] == ["e2b_Lcert"] and st[(5, 4)] == []
