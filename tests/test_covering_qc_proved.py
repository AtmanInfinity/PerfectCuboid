"""Covering-curve QC with proved root counts (src/covering_qc_proved.py)."""
import csv
import json
from pathlib import Path

import pytest

import covering_qc_proved as cqp

ROOT = Path(__file__).resolve().parent.parent
CENSUS = ROOT / "data/census"
SOURCES = [str(CENSUS / "covering_qc_m101_150.csv"), str(CENSUS / "covering_qc_r020_m101_150.csv")]
COVERING = str(CENSUS / "covering_m101_150.csv")
OPEN = str(CENSUS / "jobs/undecided_after_r030_m101_150.csv")


def test_sieve_bound():
    assert cqp.sieve_bound("929 947 167 2909 2963") == 5000
    assert cqp.sieve_bound("1999 6007") == 6008
    assert cqp.sieve_bound("") == 5000


def test_jobs_are_the_59_withdrawn_open_exclusions():
    jobs = cqp.jobs_from(SOURCES, COVERING, OPEN)
    assert len(jobs) == 59 and len({j[:2] for j in jobs}) == 59
    with open(OPEN, newline="") as f:
        opn = {(int(r["m"]), int(r["n"])) for r in csv.DictReader(f)}
    assert len(opn) == 114 and {j[:2] for j in jobs} <= opn
    m, n, fam, s = jobs[0]
    assert (m, n, fam) == (101, 4, "X_pm") and json.loads(s)["p"] == "11"


def test_jobs_refuse_a_fiber_without_other_classes_zero(tmp_path):
    cov = tmp_path / "covering.csv"
    with open(COVERING, newline="") as f, open(cov, "w", newline="") as g:
        r = csv.DictReader(f)
        w = csv.DictWriter(g, fieldnames=r.fieldnames)
        w.writeheader()
        for row in r:
            if (row["m"], row["n"]) == ("101", "4"):
                row["other_classes"] = "1"
            w.writerow(row)
    with pytest.raises(SystemExit, match="other_classes"):
        cqp.jobs_from(SOURCES, str(cov), OPEN)


def test_one_fiber_is_excluded_with_the_old_candidates():
    pytest.importorskip("cypari2")
    from fiber_curves import new_pari
    m, n, fam, s = cqp.jobs_from(SOURCES, COVERING, OPEN)[0]
    pari = new_pari(10**9, 38)
    row = cqp.prove(pari, m, n, fam, json.loads(s))
    assert row["excluded"] and row["final_surv"] == 0
    assert row["same_as_old"] and row["candidates"] == row["candidates_old"] == 84
    row_nc = cqp.prove(pari, m, n, fam, json.loads(s), compare=False)
    assert row_nc["candidates_old"] == "" and row_nc["same_as_old"] == ""
    for k in ("M1", "M2", "candidates", "final_surv", "excluded"):
        assert row_nc[k] == row[k]

