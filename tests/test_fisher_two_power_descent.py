# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Tests for the draft Fisher 2-power-isogeny descent verifier."""
from __future__ import annotations

import pytest

cypari2 = pytest.importorskip("cypari2")

from fisher_two_power_descent import two_isogeny_selmer, verify_65_12_level1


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
