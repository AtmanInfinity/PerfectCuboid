"""Cycle 30 (interim): E_VW rank 0 through its isogeny class settles 110 open fibers. (214, 13) counts after its
class-group certificate (2-division algebra Q x Q(i), h = 1, bnfcertify); the three other fibers whose only
bound 0 is on a curve with one rational 2-torsion point are not counted (docs/math/face-exclusion.md)."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = [ROOT / f"data/census/isogeny_rank_vw_c30a_{b}.csv" for b in ("m101_150", "m151_250", "m251_300")]
HELD = {(250, 167), (269, 2), (293, 24)}


def _rows():
    for p in FILES:
        with open(p, newline="") as f:
            yield from csv.DictReader(f)


def test_vw_rows_count_and_hold():
    rows = list(_rows())
    assert {r["curve"] for r in rows} == {"vw"}
    rank0 = {(int(r["m"]), int(r["n"])) for r in rows if r["rank0"] == "True"}
    assert len(rank0) == 110
    assert not rank0 & HELD
    assert not {(int(r["m"]), int(r["n"])) for r in rows} & HELD


def test_vw_bound_zero_is_on_a_full_two_torsion_curve():
    """Spot check (205, 44): E_VW has torsion 4 and some isogenous curve with three rational 2-torsion points has
    ellrank upper bound 0."""
    import sys
    sys.path.insert(0, str(ROOT / "src"))
    from fiber_curves import new_pari, rank_bounds
    m, n = 205, 44
    pari = new_pari(4 * 10**8, 38)
    E = pari.ellinit([0, -((m + n) ** 4 + (m - n) ** 4), 0, (m + n) ** 4 * (m - n) ** 4, 0])
    assert int(pari.elltors(E)[0]) == 4
    full = []
    for C in pari.ellisomat(E)[0]:
        Ci = pari.ellinit(C[0])
        if sum(int(pari.poldegree(g)) == 1 for g in pari.factor(pari.elldivpol(Ci, 2))[0]) == 3:
            full.append(rank_bounds(pari, Ci)[1])
    assert 0 in full


def test_vw_lcert_rows():
    """The fibers whose E_VW class bound used a curve with one rational 2-torsion point: certified L(E_VW, 1) != 0."""
    rows = []
    for b in ("m151_250", "m251_300"):
        with open(ROOT / f"data/lvalues/lcert_vw_c30_{b}.csv", newline="") as f:
            rows += list(csv.DictReader(f))
    assert {(int(r["m"]), int(r["n"])) for r in rows} == {(214, 13), (250, 167), (269, 2), (293, 24)}
    assert all(r["curve"] == "vw" and r["certified"] == "True" for r in rows)
