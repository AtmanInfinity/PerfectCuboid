# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Model-independent wrapper around PARI's ``ellpadicheight``.

Guards against the model-dependence defect documented in
``docs/notes/software/pari-ellpadicheight-model.md`` by always mapping both the
elliptic curve ``E`` and point ``P`` to the global minimal Weierstrass model via
``pari.ellminimalmodel`` before calling ``pari.ellpadicheight``.
"""

from __future__ import annotations

from typing import Any


def minimal_model_and_point(pari: Any, E: Any, P: Any) -> tuple[Any, Any, Any]:
    """Return ``(E_min, P_min, urst)`` for curve ``E`` and point ``P``."""
    E_min = pari.ellminimalmodel(E)
    v = pari("E -> my(v); ellminimalmodel(E, &v); v")(E)
    P_min = pari.ellchangepoint(P, v)
    return E_min, P_min, v


def safe_padic_height(pari: Any, E: Any, P: Any, p: int, prec: int = 14) -> Any:
    """Compute ``ellpadicheight(E_min, p, prec, P_min)`` on the global minimal model."""
    E_min, P_min, _v = minimal_model_and_point(pari, E, P)
    return pari.ellpadicheight(E_min, p, prec, P_min)


def verify_height_model_invariance(pari: Any, E: Any, P: Any, p: int, prec: int = 14) -> dict[str, Any]:
    """Compare ``safe_padic_height`` on ``E`` vs an isomorphic rescaled model."""
    h_min = safe_padic_height(pari, E, P, p, prec=prec)
    # Apply [u=2, r=1, s=0, t=0] isomorphism and confirm safe_padic_height matches.
    u_chg = pari("[2, 1, 0, 0]")
    E_alt = pari.ellchangecurve(E, u_chg)
    P_alt = pari.ellchangepoint(P, u_chg)
    h_alt = safe_padic_height(pari, E_alt, P_alt, p, prec=prec)
    return {
        "p": p,
        "prec": prec,
        "invariant": bool(h_min == h_alt),
        "height_min": str(h_min),
        "height_alt": str(h_alt),
    }
