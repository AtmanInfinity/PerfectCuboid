"""R-037: 48 more fibers with m <= 100 re-proved: 5 by certified L-values (second batch) and 43 by
covering-curve quadratic Chabauty with proved root counts (Cycle 21)."""
import csv
import json
from pathlib import Path

from fiber_curves import new_pari
from fiber_status import collect, summary

ROOT = Path(__file__).resolve().parent.parent
CENSUS = ROOT / "data/census"
LVALUES = ROOT / "data/lvalues"
QC = CENSUS / "covering_qc_proved_m2_100.csv"


def _fibers(path):
    with open(path, newline="") as f:
        return {(int(r["m"]), int(r["n"])) for r in csv.DictReader(f)}


def status(lcert_batch2=True, qc=True):
    """The status of the fibers with m <= 100 after R-035, R-037 (also used by tools/build_status.py)."""
    lcert = [str(LVALUES / "e3_lcert_m2_150.csv"), str(LVALUES / "lcert_r035_batch1_m2_100.csv")]
    if lcert_batch2:
        lcert.append(str(LVALUES / "lcert_r037_batch2_m2_100.csv"))
    return collect(2, 100, e3_census=str(CENSUS / "fiber_census_m2_100.json"),
                   e3_lvalues=str(LVALUES / "e3_lvalues_ambiguous_m2_150.csv"), lcert=lcert,
                   pair_census=str(CENSUS / "pair_census_m2_100.csv"),
                   e2_census=str(CENSUS / "e2_census_m2_100.csv"),
                   isogeny_rank=[str(CENSUS / "isogeny_rank_m2_100.csv")],
                   covering=[str(CENSUS / "covering_m2_100.csv"), str(CENSUS / "covering_etr_m2_100.csv")],
                   covering_qc_proved=[str(QC)] if qc else [])


def test_r037_counts_and_lists():
    before = status(lcert_batch2=False, qc=False)
    assert summary(before) == {"fibers": 2040, "settled": 1961, "open": 79}
    assert {k for k, t in before.items() if not t} == _fibers(CENSUS / "jobs/undecided_after_r035_m2_100.csv")
    lv = status(qc=False)
    assert summary(lv)["settled"] == 1961 + 5
    now = status()
    assert summary(now) == {"fibers": 2040, "settled": 2009, "open": 31}
    assert {k for k, t in now.items() if not t} == _fibers(CENSUS / "jobs/undecided_after_r037_m2_100.csv")
    qc_only = {k for k, t in now.items() if t and not lv[k]}
    assert len(qc_only) == 43
    assert all(any(x.startswith("covering_qc_proved_") for x in now[k]) for k in qc_only)


def test_r037_rows():
    with open(QC, newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["excluded"] == "True"]
    assert all(r["final_surv"] == "0" for r in rows)
    with open(CENSUS / "covering_m2_100.csv", newline="") as f:
        covering = {(int(r["m"]), int(r["n"])): r["other_classes"] for r in csv.DictReader(f)}
    assert all(covering[(int(r["m"]), int(r["n"]))] == "0" for r in rows)
    with open(LVALUES / "lcert_r037_batch2_m2_100.csv", newline="") as f:
        lrows = list(csv.DictReader(f))
    assert len(lrows) == 8 and sum(r["certified"] == "True" for r in lrows) == 5


def test_r037_local_sets_and_generators():
    with open(CENSUS / "covering_qc_localsets_m2_100.jsonl") as f:
        checks = [json.loads(line) for line in f if line.strip()]
    assert not any("error" in c or c.get("outside") for c in checks)
    with open(QC, newline="") as f:
        excluded = {(int(r["m"]), int(r["n"]), r["family"]) for r in csv.DictReader(f)
                    if r["excluded"] == "True" and r["final_surv"] == "0"}
    assert {(c["m"], c["n"], c["family"]) for c in checks} == excluded
    pari = new_pari(10**8, 38)
    with open(CENSUS / "generators_m2_100.csv", newline="") as f:
        for r in csv.DictReader(f):
            E = pari.ellinit([int(a) for a in r["curve"].split()])
            P = [pari(r["x"]), pari(r["y"])]
            assert pari.ellisoncurve(E, P) and int(pari.ellorder(E, P)) == 0
