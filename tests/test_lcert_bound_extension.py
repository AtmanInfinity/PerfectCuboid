"""Boundary and reference checks for the 8-billion-term extension."""
import math
import subprocess
import sys
from pathlib import Path

import pytest

import lcert
from fiber_curves import new_pari

HERE = Path(__file__).resolve().parent


def test_divisor_bound():
    # A maximum occurs at consecutive primes with non-increasing exponents.
    primes = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29)
    assert math.prod(primes) <= lcert.MAX_TERMS < math.prod(primes) * 31
    best = [1, 1]

    def visit(i, n, d, limit):
        if d > best[0]:
            best[:] = d, n
        if i == len(primes):
            return
        v = n
        for e in range(1, limit + 1):
            v *= primes[i]
            if v > lcert.MAX_TERMS:
                break
            visit(i + 1, v, d * (e + 1), e)

    visit(0, 1, 1, 64)
    assert best[0] == 2304
    assert 2304 * (math.isqrt(lcert.MAX_TERMS) + 1) < 2**31


def test_segmented_factorization_above_uint32(tmp_path):
    binary = tmp_path / "factor-test"
    subprocess.run(["gcc", "-O2", "-o", str(binary), str(HERE / "lcert_factor_harness.c"), "-lm"], check=True)
    subprocess.run([str(binary)], check=True)


@pytest.mark.parametrize("lo,hi", [(4294966000, 4294969000), (7140172000, 7140176000),
                                    (7999996000, 8000000000)])
def test_high_prime_counters_match_pari(lo, hi):
    pari = new_pari(10**8, 38)
    E = pari.ellinit([0, 1, 0, -14602503062690, 667842388162072])
    model = ",".join(str(int(x)) for x in pari.ellminimalmodel(E)[:5])
    ref = subprocess.run([sys.executable, str(Path(lcert.HERE) / "pari_chunk.py"), model, str(lo), str(hi)],
                         capture_output=True, text=True, check=True).stdout
    primes = list(map(int, pari.primes([lo, hi])))
    expected = [int(pari.ellap(E, p)) for p in primes]
    assert list(map(int, ref.split())) == expected
    sj = lcert.build_sjgen()
    if sj:
        head, tail = lcert.apgen_args(pari, E, lo, hi)
        out = subprocess.run([sj] + head[1:] + [str(lo), str(hi)] + tail,
                             capture_output=True, text=True, check=True).stdout
        assert list(map(int, out.split())) == expected


def test_sum_against_exact_dyadic():
    from fractions import Fraction
    pari = new_pari(10**8, 38)
    E = pari.ellinit([0, -1, 1, -10, -20])
    B, qd = 100, 2**62
    q, total = Fraction(qd, 2**63), Fraction(0)
    coeffs = pari.ellan(E, B)
    for n, a in enumerate(coeffs, 1):
        total += 2 * int(a) * q**n / n
    out, err, code = lcert.run_sum_pari(pari, E, 11, B, qd)
    assert code == 0, err
    s = Fraction(dict(line.split(" ", 1) for line in out.splitlines())["S"])
    assert abs(s - total) < Fraction(1, 10**16)


def test_chunk_fallback_matches_reference(monkeypatch, tmp_path):
    # Force the high-prime fallback on a small interval, without a multi-billion-term run.
    monkeypatch.setenv("TMPDIR", str(tmp_path))
    monkeypatch.setattr(lcert, "APGEN_MAX_P", 1000)
    monkeypatch.setattr(lcert, "CHUNK_PRIMES_SPAN", 2000)
    pari = new_pari(10**8, 38)
    E = pari.ellinit([0, -1, 1, -10, -20])
    qd, _ = lcert.bounds(pari, 11, 4000)
    calls = []
    original = subprocess.call

    def track(args, **kwargs):
        if any(str(a).endswith("pari_chunk.py") for a in args):
            calls.append(args)
        return original(args, **kwargs)

    monkeypatch.setattr(subprocess, "call", track)
    got = lcert.run_sum_apgen(pari, E, 11, 4000, qd, workers=2)
    assert calls and got is not None and got[2] == 0
    assert got[0] == lcert.run_sum_pari(pari, E, 11, 4000, qd)[0]
