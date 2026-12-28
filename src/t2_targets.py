# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Bad-prime target sets for X = T^2 quadratic Chabauty, with the cycle-30 correction.

src/t2_qc.py:exact_t2_W_q (pinned by the R-019 record, so left unchanged) returns {0} at an odd prime
q | U^2 - V^2 with q prime to UVW, on the ground that R_A = 2Q + T_0 with T_0 in E^0(Q_q). That puts R_A
in the subgroup 2 Phi of the component group, not in E^0: on an I_n fibre with n >= 4 (component
group Z/n) the point can lie on an even component j != 0, where lambda_q / log q = -j(n - j)/n. A
sampled point shows it: fibre (107, 84), pair uv/vw, q = 17 (E_uv has I_4), T = 900054 gives
lambda_q(R_uv) - lambda_q(R_vw) = -log q, outside {0}. This is the failure that reports/cycles/cycle-14.md
recorded at the same fibre and prime.

Here that branch returns {a - b : a in E(n_A), b in E(n_B)}, with E(n) the values at the even components
of an I_n fibre ({0} for good or additive reduction, and for n = 2 also {0}, so nothing changes there).
Every other branch is the original's.
"""
from fractions import Fraction

from t2_qc import exact_t2_W_q as _exact_t2_W_q_r019
from t2_qc import plog


def _even_component_values(n: int) -> set[Fraction]:
    """lambda_q / log q on the even components j = 0, 2, 4, ... of an I_n fibre (j and n - j give the same value)."""
    if n <= 0:
        return {Fraction(0)}
    return {Fraction(-j * (n - j), n) for j in range(0, n + 1, 2)}


def exact_t2_W_q(pari, U, V, W, nameA, EAm, chA, nameB, EBm, chB, q, is_pythagorean=True):
    """exact_t2_W_q of src/t2_qc.py with the q | U^2 - V^2 branch corrected (module docstring)."""
    q = int(q)
    if (q != 2 and is_pythagorean and (U * U - V * V) % q == 0 and (U * V * W) % q != 0
            and int(pari.valuation(chA[0], q)) == 0 and int(pari.valuation(chB[0], q)) == 0):
        vals = []
        for Em in (EAm, EBm):
            kod = int(pari.elllocalred(Em, q)[1])
            vals.append(_even_component_values(kod - 4) if kod >= 5 else {Fraction(0)})
        return sorted({a - b for a in vals[0] for b in vals[1]})
    return _exact_t2_W_q_r019(pari, U, V, W, nameA, EAm, chA, nameB, EBm, chB, q, is_pythagorean=is_pythagorean)


def build_t2_targets(pari, U, V, W, nameA, EAm, chA, nameB, EBm, chB, p, prec, is_pythagorean=True):
    """build_t2_targets of src/t2_qc.py, with the corrected exact_t2_W_q."""
    prod = abs(2 * U * V * W * (U * U - V * V) * (W * W - U * U) * (W * W - V * V))
    primes = [int(q) for q in pari.factor(prod)[0] if int(q) != p]
    per_q = []
    for q in primes:
        wq = exact_t2_W_q(pari, U, V, W, nameA, EAm, chA, nameB, EBm, chB, q, is_pythagorean=is_pythagorean)
        if wq != [Fraction(0)]:
            logq = plog(pari, q, p, prec + 4)
            per_q.append((q, wq, [pari(f"{v.numerator}/{v.denominator}") * logq for v in wq]))
    targets = [pari(0) + pari(f"O({p}^{prec + 4})")]
    for _q, _wq, vals in per_q:
        targets = [t - v for t in targets for v in vals]
    return targets, [(q, wq) for q, wq, _ in per_q]
