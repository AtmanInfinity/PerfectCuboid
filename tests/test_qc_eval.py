"""Unit tests for shared unpinned helpers in src/qc_eval.py."""

from __future__ import annotations

import pytest

from qc_eval import (
    cheapest_first_key,
    default_worker_count,
    eval_formal_log_qp,
    reduce_rational_t_qp,
    squarefree_part,
)


def test_cheapest_first_key_orders_by_v2_then_norm():
    fibers = [(151, 112), (154, 15), (153, 14), (152, 31)]
    assert sorted(fibers, key=cheapest_first_key) == [
        (153, 14),  # v2=2, 23605
        (154, 15),  # v2=2, 23941
        (152, 31),  # v2=4, 24065
        (151, 112),  # v2=5, 35345
    ]


def test_squarefree_part():
    assert squarefree_part(1) == 1
    assert squarefree_part(-1) == -1
    assert squarefree_part(12) == 3
    assert squarefree_part(-72) == -2
    assert squarefree_part(795795) == 795795
    with pytest.raises(ValueError):
        squarefree_part(0)


def test_default_worker_count():
    assert default_worker_count(1) == 1
    assert default_worker_count(0) >= 1
    assert default_worker_count(16, memory_gb=1.5, per_worker_gb=0.75) <= 2


def test_reduce_rational_t_qp_and_eval_formal_log_qp():
    cypari2 = pytest.importorskip("cypari2")
    pari = cypari2.Pari()
    t_frac = pari("12345678901234567890123456789 / 9876543210987654321")
    red = reduce_rational_t_qp(pari, t_frac, 19, 14)
    assert str(pari.type(red)) == "t_PADIC"

    # t_SER passes through untouched
    t_ser = pari("19*T + O(T^4)")
    assert str(pari.type(reduce_rational_t_qp(pari, t_ser, 19, 14))) == "t_SER"

    # eval_formal_log_qp matches exact subst mod p^(prec+4)
    L = pari("t + t^3/3 + t^5/5 + O(t^7)")
    t_small = pari("19/7")
    got = eval_formal_log_qp(pari, L, t_small, 19, 10, var="t")
    ref = pari.subst(pari.truncate(L), "t", t_small) + pari("O(19^14)")
    assert got == ref
