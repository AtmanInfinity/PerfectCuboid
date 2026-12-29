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



def test_soluble_twists_match_qfsolve():
    """The F_2 elimination in _soluble_twists gives exactly the xi for which every conic
    q(l, m) = xi z^2 has a rational point (checked against pari.qfsolve on each signed divisor)."""
    from fisher_2power_tower import solve_ternary_qf

    pari = new_pari(10**8, 38)
    forms = [(3, 1, -5), (7, 0, 2)]
    primes = [2, 3, 5, 7, 11]
    got = sorted(gs._soluble_twists(pari, forms, primes))
    want = []
    for bits in range(1 << (len(primes) + 1)):
        xi = (-1 if bits & 1 else 1)
        for i, p in enumerate(primes):
            if bits >> (i + 1) & 1:
                xi *= p
        if all(solve_ternary_qf(((2 * A, B, 0), (B, 2 * C, 0), (0, 0, -2 * xi)), pari) is not None
               for A, B, C in forms):
            want.append(xi)
    assert got == sorted(want) and got


KEY_2DESC = "0 1 0 -4304732874750120040 -1221223748106595073349097600"


def test_second_descent_prunes_classes_without_losing_the_generator():
    """A quotient curve of the cycle-30 census with full 2-torsion: the second descent leaves 54 of its
    165 2-isogeny classes, and the class of its known generator (found by the iso route) is among them."""
    pari = new_pari(10**9, 38)
    E = pari.ellinit([int(a) for a in KEY_2DESC.split()])
    full = gs.isogeny_quartics(pari, E, prune=False)
    kept = gs.isogeny_quartics(pari, E)
    assert len(full) == 165 and len(kept) == 54
    assert {nm for nm, _, _ in kept} <= {nm for nm, _, _ in full}
    P = [pari("1363658575744269915245/481211365636"), pari("32255274483590255370216495790875/333813437073499384")]
    assert pari.ellisoncurve(E, P)
    names = {nm for nm, _, _ in kept}
    classes = {}
    for name, e, side, a, b, d in gs._isogeny_classes(pari, E):
        if side == 0:
            classes.setdefault(e, []).append((name, a, b, d))
    for e, cl in classes.items():
        X = 4 * P[0] - e
        dp = gs._sqfree(pari, int(pari.numerator(X)) * int(pari.denominator(X)))
        a, b = cl[0][1], cl[0][2]
        tors = {1, gs._sqfree(pari, b)}
        tors |= {gs._sqfree(pari, -pari.polcoef(h, 0)) for h in pari.factor(pari(f"x^2+({a})*x+({b})"))[0]
                 if int(pari.poldegree(h)) == 1 and pari.polcoef(h, 0) != 0}
        tors = {gs._sqfree(pari, s * t) for s in tors for t in tors}
        if dp in tors:
            continue                                   # P lies in a torsion class here
        rep = [nm for nm, _, _, d in cl if gs._sqfree(pari, d * dp) in tors]
        assert rep and rep[0] in names


@pytest.mark.skipif(not os.path.exists(gs.DEFAULT_RATPOINTS) and not shutil.which("ratpoints"),
                    reason="ratpoints not built here")
def test_second_descent_quartics_find_a_generator_at_small_height(tmp_path):
    """The reduced second-descent quartics are small (at most 20 digits here, from up to 56) and one has
    a point below H = 1e4 that maps to a generator; the iso route needed H = 1e5 on this curve."""
    import queue

    pari = new_pari(10**9, 38)
    exe = gs.DEFAULT_RATPOINTS if os.path.exists(gs.DEFAULT_RATPOINTS) else shutil.which("ratpoints")
    E = pari.ellinit([int(a) for a in KEY_2DESC.split()])
    quartics = gs.second_descent_quartics(pari, E)
    assert max(len(str(abs(c))) for _, co, _ in quartics for c in co) <= 20
    t = gs.Table(str(tmp_path / "g.csv"))
    log = str(tmp_path / "log.jsonl")
    assert gs.ratpoints_search(pari, 1, 1, KEY_2DESC, 10**4, t, log, set(), exe, queue.Queue(), which="iso2")
    P = [pari(t.rows[0]["x"]), pari(t.rows[0]["y"])]
    assert pari.ellisoncurve(E, P) and int(pari.ellorder(E, P)) == 0
    assert "second 2-isogeny descent" in t.rows[0]["route"]
    assert abs(float(t.rows[0]["height"]) - 34.688763) < 1e-5


def test_claims_give_each_piece_of_work_to_one_run(tmp_path):
    """Two runs claim the same work through one directory: exactly one keeps it, the other is refused
    from then on, the winner's later claims return at once, and a stale claim can be taken over."""
    import threading

    d = str(tmp_path / "claims")
    a, b = gs.Claims(d, "A", settle=0.3), gs.Claims(d, "B", settle=0.3)
    res = {}
    ts = [threading.Thread(target=lambda c=c, n=n: res.__setitem__(n, c.claim("w1"))) for n, c in (("A", a), ("B", b))]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    assert sorted(res.values()) == [False, True]
    winner, loser = (a, b) if res["A"] else (b, a)
    assert winner.claim("w1") and not loser.claim("w1")
    assert loser.claim("w2") and not winner.claim("w2")
    late = gs.Claims(d, "C", settle=0.0, stale=0.0)          # every claim counts as stale for C
    assert late.claim("w1")


def test_table_imports_checked_points_from_shared_tables(tmp_path):
    """Table.sync copies another run's point into this table after checking and saturating it, and
    skips a row whose point is not on its curve."""
    pari = new_pari(10**8, 38)
    other = gs.Table(str(tmp_path / "other.csv"))
    assert other.add(pari, 37, 0, E37, [0, 0], "test route")
    with open(tmp_path / "bad.csv", "w") as f:
        f.write("m,n,curve,x,y,height,route\n1,1,0 1 1 -10 -20,1,1,0,bad\n")
    t = gs.Table(str(tmp_path / "mine.csv"), [str(tmp_path / "*.csv")], every=0.0)
    assert not t.has(E37)
    assert t.sync(pari) == 1
    assert t.has(E37) and not t.has("0 1 1 -10 -20")
    assert t.rows[0]["route"] == "test route"
    assert gs.Table(str(tmp_path / "mine.csv")).has(E37)


def test_tried_counts_other_runs_attempts_with_a_higher_bound(tmp_path):
    other = tmp_path / "other.jsonl"
    other.write_text(
        '{"curve": "1 0 0 -7 6", "route": "ratpoints iso0.0.2", "setting": 100000, "x": null}\n'
        '{"curve": "1 0 0 -7 6", "route": "magma", "setting": 10000000}\n'
        '{"curve": "1 0 0 -8 8", "route": "magma", "setting": 10000000, "error": "time limit"}\n'
        '{"curve": "1 0 0 -7 6", "route": "ratpoints 0.0", "setting": 1000\n')       # torn last line
    own = [{"curve": "1 0 0 -9 9", "route": "ratpoints 0.0", "setting": 1000000}]
    t = gs.Tried(own, [str(tmp_path / "*.jsonl")])
    assert ("1 0 0 -9 9", "ratpoints 0.0", 1000000) in t
    assert ("1 0 0 -7 6", "ratpoints iso0.0.2", 10000) in t           # lower bound: covered
    assert ("1 0 0 -7 6", "ratpoints iso0.0.2", 100000) in t
    assert ("1 0 0 -7 6", "ratpoints iso0.0.2", 1000000) not in t      # higher bound: still to do
    assert ("1 0 0 -7 6", "ratpoints 0.0", 1000) not in t              # the torn line is ignored
    assert ("1 0 0 -7 6", "magma", 10000000) in t
    assert ("1 0 0 -8 8", "magma", 10000000) not in t                 # an errored attempt does not count
    t.add(("1 0 0 -7 6", "ratpoints 0.0", 1000))
    assert ("1 0 0 -7 6", "ratpoints 0.0", 1000) in t
