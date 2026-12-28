"""src/generator_search.py: the generator table (checks, saturation, no duplicates), the ratpoints
route on a curve with a known generator, and the job rows for covering_qc_proved.py --candidates."""
import os
import shutil

import pytest

import generator_search as gs
from fiber_curves import new_pari

E37 = "0 0 1 -1 0"          # 37a1, rank 1, generator (0, 0)


def test_table_checks_saturates_and_dedupes(tmp_path):
    pari = new_pari(10**8, 38)
    t = gs.Table(str(tmp_path / "g.csv"))
    E = pari.ellinit([0, 0, 1, -1, 0])
    P = pari.ellmul(E, [0, 0], 2)                     # not saturated: index 2
    assert t.add(pari, 1, 1, E37, P, "test")
    row = t.rows[0]
    Q = [pari(row["x"]), pari(row["y"])]
    assert abs(float(pari.ellheight(E, Q)) - float(pari.ellheight(E, [0, 0]))) < 1e-9
    assert not t.add(pari, 1, 1, E37, [0, 0], "again")   # one point per curve
    assert gs.Table(str(tmp_path / "g.csv")).has(E37)    # re-read from disk
    with pytest.raises(AssertionError):                  # torsion is refused
        gs.Table(str(tmp_path / "h.csv")).add(pari, 1, 1, "0 -1 1 -10 -20", [5, 5], "torsion")


@pytest.mark.skipif(not os.path.exists(gs.DEFAULT_RATPOINTS) and not shutil.which("ratpoints"),
                    reason="ratpoints not built here")
def test_ratpoints_route_finds_a_known_generator(tmp_path):
    pari = new_pari(10**8, 38)
    exe = gs.DEFAULT_RATPOINTS if os.path.exists(gs.DEFAULT_RATPOINTS) else shutil.which("ratpoints")
    t = gs.Table(str(tmp_path / "g.csv"))
    log = str(tmp_path / "log.jsonl")
    import queue
    assert gs.ratpoints_search(pari, 37, 0, E37, 100, t, log, set(), exe, queue.Queue())
    E = pari.ellinit([0, 0, 1, -1, 0])
    P = [pari(t.rows[0]["x"]), pari(t.rows[0]["y"])]
    assert pari.ellisoncurve(E, P) and int(pari.ellorder(E, P)) == 0
    assert all(r["curve"] == E37 for r in gs._jsonl(log))


@pytest.mark.skipif(not os.path.exists(gs.DEFAULT_RATPOINTS) and not shutil.which("ratpoints"),
                    reason="ratpoints not built here")
def test_isogeny_quartics_find_a_generator_the_basis_covers_miss(tmp_path):
    """A quotient curve of fiber (103,72): full 2-torsion and a Sha[2] bound s = 2, so Sel2 has
    dimension 5. The cycle-30 run searched the ell2cover basis covers to H = 1e6 with no point; one of
    the 2-isogeny descent quartics has one below H = 1e5."""
    import queue

    pari = new_pari(10**8, 38)
    exe = gs.DEFAULT_RATPOINTS if os.path.exists(gs.DEFAULT_RATPOINTS) else shutil.which("ratpoints")
    key = "1 0 0 -2671783394439950 19301525656689644327232"
    t = gs.Table(str(tmp_path / "g.csv"))
    log = str(tmp_path / "log.jsonl")
    assert gs.ratpoints_search(pari, 103, 72, key, 10**5, t, log, set(), exe, queue.Queue(), which="iso")
    E = pari.ellinit([int(a) for a in key.split()])
    P = [pari(t.rows[0]["x"]), pari(t.rows[0]["y"])]
    assert pari.ellisoncurve(E, P) and int(pari.ellorder(E, P)) == 0
    assert "2-isogeny descent quartic" in t.rows[0]["route"]
    names = [name for name, _, _ in gs.isogeny_quartics(pari, E)]
    assert len(names) == len(set(names)) and all(nm.startswith("iso") for nm in names)


def test_wanted_skips_solved_and_single_rank1():
    class T:
        def has(self, k):
            return k == "b"
    scanned = [{"m": 1, "n": 1, "curves": {"a": {"lo": 1, "hi": 1, "points": False},
                                           "b": {"lo": 1, "hi": 1, "points": False},
                                           "c": {"lo": 2, "hi": 2, "points": True}}},
               {"m": 2, "n": 1, "curves": {"d": {"lo": 1, "hi": 1, "points": False},
                                           "e": {"lo": 0, "hi": 2, "points": False}}}]
    assert gs.wanted(scanned, T()) == [(1, 1, "a")]


def test_rank_entry_tightens_via_ellisomat():
    """On (40, 1) X_muv, _rank_entry tightens bounds across the isogeny class to rank (1, 1)."""
    from covering_qc import build_quotients, curve_spec
    pari = new_pari(10**8, 38)
    c, roots, _, _ = curve_spec(40, 1, "X_muv")
    _, E1m, _, _, E2m, _ = build_quotients(pari, c, roots)
    for E in (E1m, E2m):
        entry = gs._rank_entry(pari, E)
        assert entry["lo"] == entry["hi"] == 1

