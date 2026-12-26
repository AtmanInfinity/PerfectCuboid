"""Known answers for the certified L-value sum (compared with PARI's ellL1 and with Cremona's tables)."""
import os

import pytest

from fiber_curves import new_pari, pair_curve
from lcert import certify, terms_for

# Cremona curves with root number +1. 11a1, 14a1, 15a1, 27a1, 36a1: rank 0. 389a1: rank 2, L(E,1) = 0.
CURVES = {"11a1": [0, -1, 1, -10, -20], "14a1": [1, 0, 1, 4, -6], "15a1": [1, 1, 1, -10, -10],
          "27a1": [0, 0, 1, 0, -7], "36a1": [0, 0, 0, 0, 1], "389a1": [0, 1, 1, -2, 0]}


@pytest.fixture(scope="module")
def pari():
    return new_pari(10**8, 38)


def test_11a1_published_value(pari):
    r = certify(pari, pari.ellinit(CURVES["11a1"]), tail=1e-15)
    assert abs(r["S"] - 0.25384186085591068434) < 1e-14 and r["certified"]


@pytest.mark.parametrize("label", ["14a1", "15a1", "27a1", "36a1"])
def test_agrees_with_pari(pari, label):
    E = pari.ellinit(CURVES[label])
    r = certify(pari, E, tail=1e-15)
    assert abs(r["S"] - float(pari.ellL1(E))) < 1e-12 and r["certified"]


def test_rank_two_is_not_certified(pari):
    r = certify(pari, pari.ellinit(CURVES["389a1"]), tail=1e-12)
    assert abs(r["S"]) < 1e-10 and not r["certified"]


def test_cuboid_pair_curve_agrees_with_pari(pari):
    """A pair curve E_UW from a cuboid fiber with root number +1 (moderate conductor)."""
    for m, n in [(7, 2), (8, 3), (9, 4), (11, 4), (12, 7), (13, 2)]:
        E = pair_curve(pari, m, n, "uw")
        if int(pari.ellrootno(E)) == 1:
            r = certify(pari, E, tail=1e-12)
            assert abs(r["S"] - float(pari.ellL1(E))) < 1e-9
            return
    pytest.skip("no root-number +1 curve in the sample")


def test_root_number_minus_one_rejected(pari):
    with pytest.raises(ValueError):
        certify(pari, pari.ellinit([0, 0, 1, -1, 0]))      # 37a1, root number -1


def test_terms_bound_meets_tail():
    import math
    for N in (11, 10**6, 10**12):
        B = terms_for(N, 1e-3)
        q = math.exp(-2 * math.pi / math.sqrt(N))
        assert 4 * q ** (B + 1) / (1 - q) <= 1e-3


def test_two_stage_matches_one_stage(pari):
    E = pari.ellinit(CURVES["15a1"])
    assert certify(pari, E, first_tail=1.0)["certified"]
    assert not certify(pari, pari.ellinit(CURVES["389a1"]), first_tail=1.0)["certified"]


def test_dyadic_q_brackets_q(pari):
    from fractions import Fraction

    from lcert import bounds
    for N in (11, 37, 953194622160):
        Qd, tail = bounds(pari, N, 50)
        q = float(pari(f"exp(-2*Pi/sqrt({N}))"))
        assert Fraction(Qd, 2**63) <= Fraction(q) + Fraction(1, 2**52) and Fraction(Qd + 1, 2**63) >= Fraction(q) - Fraction(1, 2**52)
        assert tail > 0


def test_program_refuses_bad_input():
    import subprocess

    from lcert import build
    for data in ("11 20 8 0\n", "11 20 8\n", "5 20 8 4611686018427387904\n",
                 "11 4000000001 8 4611686018427387904\n"):              # B above the 4 * 10^9 cap
        p = subprocess.run([build()], input=data, capture_output=True, text=True, check=False)
        assert p.returncode == 2
    p = subprocess.run([build()], input="11 4000000000 8 0\n", capture_output=True, text=True, check=False)
    assert "q must lie" in p.stderr                    # B = 4 * 10^9 passes the header check


def test_cap_matches_c_program():
    from lcert import MAX_TERMS
    assert MAX_TERMS == 4 * 10**9


def test_build_is_pinned_for_child_processes(monkeypatch):
    """A census parent builds once; children reuse that binary instead of reading the source again."""
    import os

    import lcert
    monkeypatch.delenv("LCERT_BINARY_APGEN", raising=False)
    path = lcert.build_apgen()
    assert os.environ["LCERT_BINARY_APGEN"] == path and os.path.basename(path).startswith("apgen-")
    monkeypatch.setitem(lcert._SOURCES, "apgen", b"not C at all")   # an edit after the snapshot
    assert lcert.build_apgen() == path


def test_chunked_counting_gives_the_same_sum(monkeypatch, tmp_path):
    """Chunks, two counting processes, and a resume from a partial cache change nothing in lcert.c's
    output; a leftover .part file is ignored, a changed or unrecorded chunk is counted again, and the cache
    is removed after a finished sum."""
    monkeypatch.setenv("TMPDIR", str(tmp_path))  # a private cache: a running census shares the default one
    import lcert
    from fiber_curves import new_pari
    from open_invariants import curve
    pari = new_pari(10**9, 38)
    E = pari.ellminimalmodel(curve(pari, 109, 84, "e_minus"))
    N = int(pari.ellglobalred(E)[0])
    B = 3_000_000
    Qd, _ = lcert.bounds(pari, N, B)
    whole = lcert.run_sum_apgen(pari, E, N, B, Qd, workers=1)           # one chunk: a single apgen
    assert whole is not None and whole[2] == 0
    monkeypatch.setattr(lcert, "CHUNK_PRIMES_SPAN", 500_000)
    assert len(lcert.ap_chunks(B)) == 6 and lcert.ap_chunks(B)[-1][1] == B
    assert lcert.run_sum_apgen(pari, E, N, B, Qd, workers=1) == whole
    assert lcert.run_sum_apgen(pari, E, N, B, Qd, workers=2) == whole
    # a run killed part way: four chunk files missing, one half-written .part file left behind
    import shutil
    monkeypatch.setattr(shutil, "rmtree", lambda *a, **k: None)
    assert lcert.run_sum_apgen(pari, E, N, B, Qd, workers=1) == whole
    monkeypatch.undo()
    monkeypatch.setenv("TMPDIR", str(tmp_path))
    monkeypatch.setattr(lcert, "CHUNK_PRIMES_SPAN", 500_000)
    head_dirs = os.listdir(os.path.join(os.environ.get("TMPDIR", "/tmp"), "lcert_ap_cache"))
    cache = [os.path.join(os.environ.get("TMPDIR", "/tmp"), "lcert_ap_cache", d) for d in head_dirs]
    cache = next(d for d in cache if len(os.listdir(d)) == 12)      # six chunks, each with its SHA-256
    files = sorted((f for f in os.listdir(cache) if f.endswith(".ap")), key=lambda f: int(f.split("_")[0]))
    for f in files[3:]:
        os.remove(os.path.join(cache, f))
        os.remove(os.path.join(cache, f + ".sha256"))
    with open(os.path.join(cache, files[3] + ".part"), "w") as f:
        f.write("1 2 3")
    # the review of 2026-12-23 changed one cached a_p within the Hasse bound and the sum changed with no
    # error; now a chunk whose bytes differ from its record, or that has none, is counted again
    with open(os.path.join(cache, files[0]), "r+b") as f:
        f.seek(5)
        byte = f.read(1)
        f.seek(5)
        f.write(bytes([byte[0] ^ 1]))
    os.remove(os.path.join(cache, files[1] + ".sha256"))
    real_call, calls = lcert.subprocess.call, []
    monkeypatch.setattr(lcert.subprocess, "call", lambda *a, **k: calls.append(1) or real_call(*a, **k))
    assert lcert.run_sum_apgen(pari, E, N, B, Qd, workers=2) == whole
    assert len(calls) == 5 and not os.path.exists(cache)


@pytest.mark.parametrize("label,a", [("571a1", [0, -1, 1, -929, -10595]), ("960d1", [0, -1, 0, -900, -10098])])
def test_nontrivial_sha_known_answer(pari, label, a):
    """Rank-0 curves whose Tate-Shafarevich group has order 4 (Cremona's tables): the sum certifies,
    agrees with PARI, and L(E, 1) / (Omega prod c_p / |T|^2) comes out as the square 4 (BSD)."""
    E = pari.ellinit(a)
    r = certify(pari, E, tail=1e-15)
    assert r["certified"] and abs(r["S"] - float(pari.ellL1(E))) < 1e-12
    assert abs(r["S"] / float(pari.ellbsd(E)) - 4) < 1e-12


def test_e2b_curve_agrees_with_pari(pari):
    """E_2b of a small fiber (torsion Z/2 x Z/8, so apgen's congruence mod 16 is used)."""
    from lcert_census import curve_for
    E = pari.ellminimalmodel(curve_for(pari, 6, 1, "e2b"))
    assert int(pari.ellrootno(E)) == 1 and int(pari.elltors(E)[0]) == 16
    r = certify(pari, E, tail=1e-9)
    assert r["certified"] and abs(r["S"] - float(pari.ellL1(E))) < 1e-7


def test_existing_cache_folder_is_made_private(tmp_path):
    """An existing cache folder of ours with a wider mode is narrowed to 700 (review of 2026-12-23)."""
    import os
    import stat

    from lcert import private_cache_dir
    d = tmp_path / "cache"
    d.mkdir(mode=0o755)
    os.chmod(d, 0o755)
    assert private_cache_dir(str(d)) == str(d)
    assert stat.S_IMODE(os.stat(d).st_mode) == 0o700


def test_lcert_workers_env_and_settled_cache(monkeypatch, tmp_path):
    """LCERT_WORKERS sets run_sum's worker count for B >= CHUNK; settled_fibers caches by file stat."""
    import lcert
    import lcert_census

    seen = []
    monkeypatch.setenv("LCERT_WORKERS", "4")
    monkeypatch.setattr(lcert, "run_sum_apgen", lambda p, E, N, B, Qd, workers=1: seen.append((B, workers)) or ("", "", 0))
    lcert.run_sum(None, None, 11, lcert.CHUNK - 1, 0)
    lcert.run_sum(None, None, 11, lcert.CHUNK, 0)
    assert seen == [(lcert.CHUNK - 1, 1), (lcert.CHUNK, 4)]

    csv_path = tmp_path / "out.csv"
    csv_path.write_text("m,n,certified\n1,2,True\n")
    s1 = lcert_census.settled_fibers(str(csv_path))
    s2 = lcert_census.settled_fibers(str(csv_path))
    assert s1 == {(1, 2)} and s2 is s1
    csv_path.write_text("m,n,certified\n1,2,True\n3,4,True\n")
    assert lcert_census.settled_fibers(str(csv_path)) == {(1, 2), (3, 4)}

