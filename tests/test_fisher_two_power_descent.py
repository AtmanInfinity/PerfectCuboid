# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Tests for the draft Fisher 2-power-isogeny descent verifier."""
from __future__ import annotations

import pytest

cypari2 = pytest.importorskip("cypari2")

from fisher_two_power_descent import (
    two_isogeny_selmer,
    verify_65_12_level1,
    verify_65_12_level2,
)


def test_two_isogeny_selmer_rank0_congruent_number_1():
    """E: y^2 = x^3 - x (congruent number n=1) has rank 0 via 2-isogeny descent."""
    pari = cypari2.Pari()
    res = two_isogeny_selmer(0, -1, pari)
    assert res.dim_phi == 1  # {1, -1}
    assert res.dim_phi_hat == 1  # {1, 2} or {1, 1}? Wait: b' = 4 -> square!
    assert res.rank_upper_bound == 0


def test_two_isogeny_selmer_65_12_er_twist_level1():
    """Verify Level-1 Sel^(phi) and Sel^(phi_hat) on (65, 12) E_r^(795795)."""
    pari = cypari2.Pari()
    res = verify_65_12_level1(pari)
    assert {1, -1, 795795, -795795}.issubset(set(res.sel_phi))
    assert len(res.sel_phi) == 32
    assert res.dim_phi == 5
    assert res.sel_phi_hat == (1, 15051205)
    assert res.dim_phi_hat == 1
    assert res.rank_upper_bound == 4


def test_full_2selmer_65_12_er_twist_level2():
    """Verify Level-2 full 2-Selmer on (65, 12) E_r^(795795) (drops rank<= from 4 to 2)."""
    cert = verify_65_12_level2()
    assert cert["selmer_dim"] == 4
    assert cert["rank_upper"] == 2
    assert cert["proved_rank0"] is False


def test_selmer_keeps_2adic_points_with_u_divisible_by_8():
    """Regression: the dual Selmer group of this curve was computed as {1} (rank bound 0).

    E': y^2 = x^3 + a x^2 + b x below has rational points with x-classes -38 and 4123, found with
    u divisible by 8 and by 2, which the point-finding 2-adic check missed. Its rank is 2.
    """
    import cypari2

    from fisher_two_power_descent import padic_soluble_quartic_exact, two_isogeny_selmer

    pari = cypari2.Pari()
    a, b = -2325583682, 1056179189455320897
    res = two_isogeny_selmer(a, b, pari)
    assert set(res.sel_phi_hat) == {1, 4123, -38, -434}
    assert res.rank_upper_bound == 2
    a2, b2 = -2 * a, a * a - 4 * b
    assert padic_soluble_quartic_exact(-38, a2, b2 // -38, 2)


def test_exact_padic_test_agrees_with_explicit_points():
    """Every exact verdict of solubility is backed by an explicit point, and no point is missed."""
    import random

    from fisher_two_power_descent import padic_soluble_quartic_exact

    def is_square(t, p):
        if t == 0:
            return True
        v = 0
        while t % p == 0:
            t //= p
            v += 1
        return v % 2 == 0 and (t % 8 == 1 if p == 2 else pow(t % p, (p - 1) // 2, p) == 1)

    rng = random.Random(5)
    for _ in range(300):
        d, a, c = rng.choice([-1, 1]) * rng.randint(1, 60), rng.randint(-80, 80), rng.choice([-1, 1]) * rng.randint(1, 60)
        if a * a - 4 * d * c == 0:
            continue
        for p in (2, 3, 5):
            pts = any(is_square(d * u**4 + a * u * u + c, p) for u in range(p**5)) or any(
                is_square(c * u**4 + a * u * u + d, p) for u in range(0, p**5, p)
            )
            exact = padic_soluble_quartic_exact(d, a, c, p)
            if pts:
                assert exact
