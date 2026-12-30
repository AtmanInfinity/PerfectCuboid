# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Tests for src/fisher_c4_descent.py."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import fisher_c4_descent as fc4
import fisher_four_descent_search as fds

NEEDS_RATPOINTS = pytest.mark.skipif(
    not __import__("fisher_four_descent_search").DEFAULT_RATPOINTS.is_file(),
    reason="ratpoints not found (set RATPOINTS or put it on PATH)")



def test_split_square_roots_204_149() -> None:
    from fiber_curves import new_pari

    pari = new_pari()
    a, b = fds._short_weierstrass_to_2tors(pari, "1 0 0 -693808011377389790 -158208441402815316214348608")
    roots = fc4.split_square_roots(a, b)
    assert roots == (80207, 41377)


def test_pairings_for_d_204_149() -> None:
    pairings = fc4._pairings_for_d(149 * 353, 80207, 41377)
    assert (149, 353, 1, 149 * 353) in pairings
    assert len(pairings) == 4


def test_conic_locally_soluble_filters() -> None:
    from fiber_curves import new_pari

    pari = new_pari()
    # x^2 + y^2 = -z^2 is real-insoluble
    assert not fc4._conic_locally_soluble(1, 1, -1, [2, 3], pari)
    assert not fc4._conic_locally_soluble(1, 1, -1, [], pari)
    assert fc4._conic_locally_soluble(1, 1, 1, [], pari)
    # x^2 + y^2 = 3*z^2 is insoluble over Q_3 (x^2+y^2=0 mod 3 => 3|x,3|y => 9|3z^2 => 3|z)
    assert not fc4._conic_locally_soluble(1, 1, 3, [2, 3], pari)
    # x^2 + y^2 = 5*z^2 is soluble everywhere (1^2 + 2^2 = 5)
    assert fc4._conic_locally_soluble(1, 1, 5, [2, 5], pari)


@NEEDS_RATPOINTS
def test_search_c4_tuple_solves_204_149_54_digit() -> None:
    from fiber_curves import new_pari

    pari = new_pari()
    a, b = fds._short_weierstrass_to_2tors(pari, "1 0 0 -693808011377389790 -158208441402815316214348608")
    res = fc4.search_c4_tuple(pari, a, b, 80207, 41377, (149, 353, 161, 8468117), bound=120000, timeout=5.0)
    assert res is not None
    x, y, al, be = res
    assert len(str(abs(x.numerator))) == 54
    assert fds.verify_point_on_curve(a, b, x, y)
    assert fds.is_infinite_order(pari, a, b, x, y)
    assert (al, be) == (24721, 103320)


def test_auto_processes_positive() -> None:
    assert fc4._auto_processes(0) >= 1
    assert fc4._auto_processes(2) == 2


@NEEDS_RATPOINTS
def test_parallel_c4_solves_204_149_blind() -> None:
    from fiber_curves import new_pari

    pari = new_pari()
    a, b = fds._short_weierstrass_to_2tors(pari, "1 0 0 -693808011377389790 -158208441402815316214348608")
    pt = fc4.search_c4_split_square(pari, a, b, bound=150000, max_seconds=30.0, max_tuples=3000, processes=2)
    assert pt is not None
    assert len(str(abs(pt.x.numerator))) == 54
    assert fds.verify_point_on_curve(a, b, pt.x, pt.y)
    assert fds.is_infinite_order(pari, a, b, pt.x, pt.y)


@NEEDS_RATPOINTS
def test_c4_rescues_221_120_magma_timeout() -> None:
    """Clean-room C_4 finds the (221,120) generator where Magma 2.30-1 timed out at 299.5s."""
    from fiber_curves import new_pari

    pari = new_pari()
    curve_str = "1 0 0 -1167491828928491870 -482047489872953156414570700"
    a, b = fds._short_weierstrass_to_2tors(pari, curve_str)
    s1, s2 = fc4.split_square_roots(a, b)
    res = fc4.search_c4_tuple(pari, a, b, s1, s2, (206646, 13, 447733, 6), bound=50, timeout=5.0)
    assert res is not None
    x, y, al, be = res
    assert (al, be) == (5, 1)
    assert fds.verify_point_on_curve(a, b, x, y)
    assert fds.is_infinite_order(pari, a, b, x, y)


@NEEDS_RATPOINTS
def test_c4_rescues_231_148_and_231_200_magma_timeouts() -> None:
    """Clean-room C_4 rescues (231,148) (Magma 299.3s timeout) and (231,200) (Magma 813.6s timeout)."""
    from fiber_curves import new_pari

    pari = new_pari()
    cases = [
        ("1 0 0 -1825142410744092944 -881586037526974321700597796", (33, 1, 1, 33), (0, 1)),
        ("1 0 0 -1963813061695766980 212911298495770461205414400", (5, 1, 1, 5), (1, 2)),
    ]
    for curve_str, cs, expected_ab in cases:
        a, b = fds._short_weierstrass_to_2tors(pari, curve_str)
        s1, s2 = fc4.split_square_roots(a, b)
        res = fc4.search_c4_tuple(pari, a, b, s1, s2, cs, bound=50, timeout=5.0)
        assert res is not None
        x, y, al, be = res
        assert (al, be) == expected_ab
        assert fds.verify_point_on_curve(a, b, x, y)
        assert fds.is_infinite_order(pari, a, b, x, y)


def test_strip_square_content_large_prime() -> None:
    """pari.core() strips p^2 content for primes p > 47 (95% of C_4 quartics)."""
    from fiber_curves import new_pari

    pari = new_pari()
    sq = 38293
    base = [3, -5, 7, 11, -13]
    scaled = [c * sq * sq for c in base]
    assert fc4._strip_square_content(scaled, pari=pari) == base


def test_iter_c4_candidates_deduplicates_involutions() -> None:
    """No tuple and its (u,v) -> (+/-u, +/-v) involution twin both appear."""
    from fiber_curves import new_pari

    pari = new_pari()
    a, b = fds._short_weierstrass_to_2tors(pari, "1 0 0 -693808011377389790 -158208441402815316214348608")
    s1, s2 = fc4.split_square_roots(a, b)
    d_cosets = fc4._d3_eq_1_cosets(s1 * s1, s2 * s2)
    for include_signs in (False, True):
        seen_orbits: set[tuple[int, int, int, int]] = set()
        count = 0
        for cs in fc4.iter_c4_candidates(s1, s2, d_cosets, pari, include_signs=include_signs):
            c1, c2, c3, c4 = cs
            orbit = min(
                (c1, c2, c3, c4),
                (c2, c1, c4, c3),
                (-c1, -c2, -c3, -c4),
                (-c2, -c1, -c4, -c3),
            )
            assert orbit not in seen_orbits
            seen_orbits.add(orbit)
            count += 1
            if count >= 200:
                break
        assert count > 0


@NEEDS_RATPOINTS
def test_dual_2isogeny_c4_rescues_231_200() -> None:
    """Dual 2-isogeny Pass 0 rescues (231,200) (d3 != 1) in < 2s vs Magma 181.3s."""
    from fiber_curves import new_pari

    pari = new_pari()
    curve_str = "1 0 0 -1963813061695766980 212911298495770461205414400"
    a, b = fds._short_weierstrass_to_2tors(pari, curve_str)
    s1, s2 = fc4.split_square_roots(a, b)
    pt = fc4.search_dual_c4_2isogeny(pari, a, b, s1, s2, bound=100000, max_seconds=5.0)
    assert pt is not None
    assert pt.cs == (1, 1, 0, 0)
    assert fds.verify_point_on_curve(a, b, pt.x, pt.y)
    assert fds.is_infinite_order(pari, a, b, pt.x, pt.y)


@NEEDS_RATPOINTS
def test_c4_rescues_271_144_magma_timeout() -> None:
    """Clean-room C_4 rescues (271,144) (height 90.45) in 6.34s where Magma timed out at 299.4s."""
    from fiber_curves import new_pari

    pari = new_pari()
    curve_str = "1 0 0 -1528763563807287540 -713763859083291648843988608"
    a, b = fds._short_weierstrass_to_2tors(pari, curve_str)
    s1, s2 = fc4.split_square_roots(a, b)
    res = fc4.search_c4_tuple(pari, a, b, s1, s2, (415, 1, 1, 415), bound=12000, timeout=5.0)
    assert res is not None
    x, y, al, be = res
    assert (al, be) == (-10580, 393)
    assert fds.verify_point_on_curve(a, b, x, y)
    assert fds.is_infinite_order(pari, a, b, x, y)


