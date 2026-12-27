"""Shared unpinned evaluation and ordering helpers for QC and descent modules.

Avoids modifying ledger-pinned modules (`src/qc_common.py`, `src/fiber_curves.py`,
`src/descent_cert.py`, `src/t2_qc.py`) while eliminating duplicate helpers across
unpinned code.
"""

from __future__ import annotations

import math
from typing import Any

from bseries import padic_zero

_HORNER_CLOSURES: dict[int, Any] = {}


def _get_horner_closure(pari: Any) -> Any:
    """Return a cached GP closure evaluating a truncated polynomial by Horner's rule in Q_p."""
    key = id(pari)
    fn = _HORNER_CLOSURES.get(key)
    if fn is None:
        fn = pari(
            "(P, x, p, pr) -> my(cs=Vec(P), u=O(p^pr), acc=0); "
            "for(k=1, #cs, my(c=if(cs[k]==0, 0, cs[k]*(1+u))); acc = acc*x + c); acc"
        )
        _HORNER_CLOSURES[key] = fn
    return fn


def cheapest_first_key(mn: tuple[int, int]) -> tuple[int, int]:
    """Sort fibers by (v_2(2*m*n), m^2 + n^2) so low-conductance fibers run first."""
    m, n = mn
    k = 2 * m * n
    return ((k & -k).bit_length() - 1, m * m + n * n)


def squarefree_part(n: int) -> int:
    """Return the signed squarefree part of a nonzero integer n."""
    if n == 0:
        raise ValueError("squarefree_part(0) is undefined")
    sign = -1 if n < 0 else 1
    x = abs(n)
    out = 1
    while x % 2 == 0:
        x //= 2
        if x % 2 == 0:
            x //= 2
        else:
            out *= 2
    d = 3
    while d * d <= x:
        cnt = 0
        while x % d == 0:
            x //= d
            cnt ^= 1
        if cnt:
            out *= d
        d += 2
    if x > 1:
        out *= x
    return sign * out


def reduce_rational_t_qp(pari: Any, t_val: Any, p: int, prec: int) -> Any:
    """Reduce an exact rational (`t_INT`/`t_FRAC`) parameter t to Q_p mod p^(prec+4).

    Power-series (`t_SER`) and p-adic (`t_PADIC`) inputs are returned untouched.
    Prevents catastrophic rational coefficient blowup when substituting large-height
    generator coordinates into truncated formal-log polynomials.
    """
    if str(pari.type(t_val)) in ("t_INT", "t_FRAC"):
        return t_val + padic_zero(pari, p, prec + 4)
    return t_val


def eval_formal_log_qp(pari: Any, L: Any, t_val: Any, p: int, prec: int, var: str = "t") -> Any:
    """Evaluate a truncated formal-log series L at t_val safely via one GP Horner call.

    - For exact rational `t_val` (`t_INT`/`t_FRAC`), reduces into Q_p mod p^(prec+4) first.
    - For `t_SER`, keeps `t_val` as a power series with its existing `O(T^sp)` truncation
      so Horner's rule never builds degree-93*18 intermediate polynomials in `pari.subst`.
    """
    P = pari.truncate(L)
    ty = str(pari.type(t_val))
    if ty in ("t_INT", "t_FRAC"):
        x = t_val + padic_zero(pari, p, prec + 4)
    elif ty == "t_SER":
        # Convert exact integer/rational coefficients into Q_p once via Horner in GP
        x = t_val
    else:
        x = t_val
    return _get_horner_closure(pari)(P, x, p, prec + 4)


def default_worker_count(requested: int, memory_gb: float | None = None, per_worker_gb: float = 0.75) -> int:
    """Resolve --processes 0 against available CPU cores and optional RAM budget."""
    import os

    cpus = max(1, os.cpu_count() or 1)
    n = cpus if requested <= 0 else min(requested, cpus)
    if memory_gb is not None and memory_gb > 0:
        cap = max(1, math.floor(memory_gb / per_worker_gb))
        n = min(n, cap)
    return max(1, n)
