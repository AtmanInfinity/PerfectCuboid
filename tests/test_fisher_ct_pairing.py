# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Tests for Fisher Theorem 3.1 exact Cassels-Tate pairing on full 2-torsion curves."""

from __future__ import annotations

import pytest

cypari2 = pytest.importorskip("cypari2")

from fisher_ct_pairing import cassels_tate_matrix, fisher_ct_pair
from qc_eval import squarefree_part


@pytest.mark.parametrize("n", [17, 73, 82])
def test_congruent_number_rank0_sha2_proven(n: int) -> None:
    """Rank-0 curves E_n (n=17, 73, 82) with Sha[2]=(Z/2)^2 drop from rank<=2 to rank<=0."""
    pari = cypari2.Pari()
    res = cassels_tate_matrix(n, -n, 0, pari)
    mat = res["matrix"]
    assert res["selmer_dim"] == 4
    assert res["ct_rank"] == 2
    assert res["rank_upper_before_ct"] == 2
    assert res["rank_upper_after_ct"] == 0
    # Alternating and symmetric over F_2
    assert all(mat[i][i] == 0 for i in range(4))
    assert all(mat[i][j] == mat[j][i] for i in range(4) for j in range(4))


def test_congruent_number_34_rank2_zero_ct() -> None:
    """Rank-2 curve E_34 has identically zero Cassels-Tate pairing on Sel^(2)."""
    pari = cypari2.Pari()
    res = cassels_tate_matrix(34, -34, 0, pari)
    assert res["selmer_dim"] == 4
    assert res["ct_rank"] == 0
    assert res["rank_upper_after_ct"] == 2


def test_two_torsion_in_radical_and_65_12_er_twist() -> None:
    """Verify E[2] lies in the CT radical and Sel^(2) CT vanishes on (65, 12) E_r^(795795)."""
    pari = cypari2.Pari()
    e1, e2, e3 = 25322897995395, -5057628170595, 0
    alpha = (-1009239, 1009239, -1)
    for T in (
        (squarefree_part((e1 - e2) * (e1 - e3)), squarefree_part(e1 - e2), squarefree_part(e1 - e3)),
        (squarefree_part(e2 - e1), squarefree_part((e2 - e1) * (e2 - e3)), squarefree_part(e2 - e3)),
        (squarefree_part(e3 - e1), squarefree_part(e3 - e2), squarefree_part((e3 - e1) * (e3 - e2))),
    ):
        assert fisher_ct_pair(e1, e2, e3, alpha, T, pari).bit == 0

    res = cassels_tate_matrix(e1, e2, e3, pari)
    assert res["selmer_dim"] == 4
    assert res["ct_rank"] == 0
    assert res["rank_upper_after_ct"] == 2


@pytest.mark.parametrize(
    ("num", "den", "place", "expected"),
    [
        (3 * 2**20, 1, 2, False),  # unit part 3 is not 1 mod 8
        (2 * 3**20, 1, 3, False),  # unit part 2 is not a square mod 3
        (2**20, 1, 2, True),
        (-7, 1, 2, True),  # -7 = 1 mod 8
        (17 * 2**21, 1, 2, False),  # odd valuation
        (1, 4 * 5**2, 5, True),
        (7 * 11**18, 9, 11, False),  # 7 is not a square mod 11
        (5 * 11**18, 9, 11, True),  # 5 = 4^2 mod 11
        (-3, 1, "real", False),
    ],
)
def test_is_local_square_exact_at_high_valuation(num, den, place, expected) -> None:
    """The local square test is exact, also when the valuation exceeds any fixed precision."""
    import sympy as sp

    from fisher_ct_pairing import _is_local_square

    pari = cypari2.Pari()
    assert _is_local_square(sp.Rational(num, den), place, pari) is expected
    if place != "real" and int(place) != 2:
        # agrees with PARI at a precision well above the valuation
        p = int(place)
        prec = 2 * (abs(num).bit_length() + den.bit_length()) + 8
        ref = int(pari.issquare(pari(num) / pari(den) + pari(f"O({p}^{prec})"))) == 1
        assert ref is expected
