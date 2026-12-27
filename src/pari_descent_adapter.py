# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""PARI/GP (cypari2) backend adapter for exact rational descent helpers.

Provides Sage-free drop-in equivalents for the arithmetic primitives used by
explicit 4-descent and Cassels-Tate pairing implementations (such as
long-algorithms/elliptic-descent, MIT):

- ``rational_conic_point``: ternary quadratic-form solver via ``pari.qfsolve``
  with exact Hessian verification.
- ``minimal_model_change``: global minimal Weierstrass model and explicit
  ``[u, r, s, t]`` isomorphism via ``pari.ellminimalmodel``.
- ``hilbert_bit``: exact Hilbert symbol bit over ``R`` or ``Q_p`` (``0`` for
  ``+1``, ``1`` for ``-1``) matching ``pari.hilbert``.

All backend outputs are checked exactly over ``Q`` before being returned; a
backend failure raises rather than silently dropping a Selmer class.
"""
from __future__ import annotations

from collections.abc import Sequence
from fractions import Fraction

import sympy as sp


def _to_pari_q(pari, c):
    """Convert a Python int, Fraction, or SymPy Rational/Integer to PARI t_INT/t_FRAC."""
    if isinstance(c, Fraction):
        return pari(c.numerator) / pari(c.denominator)
    if isinstance(c, sp.Rational):
        return pari(int(c.p)) / pari(int(c.q))
    return pari(int(c))


def _from_pari_q(pari, c) -> Fraction:
    """Convert a PARI t_INT/t_FRAC to an exact Python Fraction."""
    return Fraction(int(pari.numerator(c)), int(pari.denominator(c)))


def _eval_ternary_quadratic(H: Sequence[Sequence[Fraction]], P: tuple[Fraction, Fraction, Fraction]) -> Fraction:
    """Exact value of P^T * H * P over Q."""
    total = Fraction(0)
    for i in range(3):
        for j in range(3):
            total += P[i] * H[i][j] * P[j]
    return total


def rational_conic_point(pari, H: Sequence[Sequence[int | Fraction]]) -> tuple[Fraction, Fraction, Fraction]:
    """Find a nonzero rational point P with P^T H P = 0 using PARI ``qfsolve``.

    Parameters
    ----------
    pari:
        A ``cypari2.Pari`` instance.
    H:
        A nonsingular symmetric 3x3 matrix over ``Q``.

    Raises
    ------
    ValueError
        If ``H`` is not 3x3, symmetric, or nonsingular.
    ArithmeticError
        If ``qfsolve`` reports a local obstruction or fails exact verification.
    """
    if len(H) != 3 or any(len(row) != 3 for row in H):
        raise ValueError("a 3x3 matrix is required")
    Hq = [[Fraction(c) if not isinstance(c, sp.Rational) else Fraction(int(c.p), int(c.q)) for c in row] for row in H]
    for i in range(3):
        for j in range(i + 1, 3):
            if Hq[i][j] != Hq[j][i]:
                raise ValueError("a symmetric ternary matrix is required")
    det = (
        Hq[0][0] * (Hq[1][1] * Hq[2][2] - Hq[1][2] * Hq[2][1])
        - Hq[0][1] * (Hq[1][0] * Hq[2][2] - Hq[1][2] * Hq[2][0])
        + Hq[0][2] * (Hq[1][0] * Hq[2][1] - Hq[1][1] * Hq[2][0])
    )
    if det == 0:
        raise ValueError("a nonsingular ternary quadratic form is required")

    for i in range(3):
        basis = tuple(Fraction(1 if i == j else 0) for j in range(3))
        if _eval_ternary_quadratic(Hq, basis) == 0:
            return basis

    flat = [_to_pari_q(pari, c) for row in Hq for c in row]
    G = pari.matrix(3, 3, flat)
    sol = pari.qfsolve(G)
    if sol.type() != "t_COL":
        raise ArithmeticError(f"qfsolve found no rational point (obstruction={sol})")
    P = tuple(_from_pari_q(pari, c) for c in sol)
    if len(P) != 3 or not any(P) or _eval_ternary_quadratic(Hq, P) != 0:
        raise ArithmeticError("qfsolve conic point failed exact verification")
    return P


def minimal_model_change(pari, ainvs: Sequence[int | Fraction]):
    """Compute a global minimal Weierstrass model and its ``[u, r, s, t]`` map.

    Returns ``(min_ainvs, urst)`` where both are exact tuples of ``Fraction``
    and ``urst`` transforms ``ainvs`` to ``min_ainvs`` via PARI's convention:
    ``x = u^2 x' + r``, ``y = u^3 y' + s u^2 x' + t``.
    """
    if len(ainvs) != 5:
        raise ValueError("expected 5 Weierstrass a-invariants")
    E = pari.ellinit([_to_pari_q(pari, a) for a in ainvs])
    F = pari.ellminimalmodel(E)
    v = pari("E -> my(v); ellminimalmodel(E, &v); v")(E)
    min_ainvs = tuple(_from_pari_q(pari, F[i]) for i in range(5))
    urst = tuple(_from_pari_q(pari, c) for c in v)
    return min_ainvs, urst


def hilbert_bit(pari, a: int | Fraction, b: int | Fraction, place: str | int) -> int:
    """Return the exact Hilbert symbol bit over ``place`` (``'real'`` or prime ``p``).

    Returns ``0`` for ``(a, b)_v = +1`` and ``1`` for ``(a, b)_v = -1``.
    """
    if a == 0 or b == 0:
        raise ValueError("Hilbert symbols require nonzero arguments")
    p_arg = 0 if place == "real" else int(place)
    h = int(pari.hilbert(_to_pari_q(pari, a), _to_pari_q(pari, b), p_arg))
    if h == 1:
        return 0
    if h == -1:
        return 1
    raise ArithmeticError(f"unexpected PARI hilbert symbol value: {h}")
