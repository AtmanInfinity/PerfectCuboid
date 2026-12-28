"""Cycle 30 (interim): the proved t2 QC rerun of every t2 exclusion counted in cycles 26-29."""
import csv
from pathlib import Path

CENSUS = Path(__file__).resolve().parent.parent / "data/census"


def _rows(name):
    with open(CENSUS / name, newline="") as f:
        return list(csv.DictReader(f))


def test_t2_proved_rows_all_excluded_and_disjoint():
    same, fixed = _rows("t2_qc_proved_c30_m2_300.csv"), _rows("t2_qc_proved_c30fix_m2_300.csv")
    assert (len(same), len(fixed)) == (281, 22)
    keys = [(r["m"], r["n"], r["pair"]) for r in same + fixed]
    assert len(keys) == len(set(keys))
    assert all(r["excluded"] == "True" and r["final_surv"] == "0" for r in same + fixed)


def test_t2_fixed_rows_are_the_ones_the_target_fix_changes():
    """Every fixed row has a pair curve with an I_n fibre (n >= 4) at an odd q | U^2 - V^2, prime to UVW."""
    from fiber_curves import new_pari, sides
    from t2_qc import t2_curve

    pari = new_pari(2 * 10**8)
    for r in _rows("t2_qc_proved_c30fix_m2_300.csv"):
        U, V, W = sides(int(r["m"]), int(r["n"]))
        hit = False
        for q in [int(x) for x in pari.factor(abs(U * U - V * V))[0]]:
            if q == 2 or (U * V * W) % q == 0:
                continue
            for nm in r["pair"].split("_"):
                _, E, _ = t2_curve(pari, U, V, W, nm)
                hit |= int(pari.elllocalred(E, q)[1]) >= 8
        assert hit, r
