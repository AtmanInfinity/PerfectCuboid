# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Unpinned fast wrapper for CoveringQC using Q_p-reduced GP Horner evaluation.

Subclasses the ledger-pinned ``CoveringQC`` from ``src/covering_qc.py`` solely to
override ``_lam_log_min`` with ``qc_eval.eval_formal_log_qp``, eliminating the
degree-92 exact-integer/rational blowup in ``pari.subst(pari.truncate(L/G), ...)``
without altering any ledger-pinned checksum.
"""

from __future__ import annotations

from covering_qc import CoveringQC, psi
from qc_eval import eval_formal_log_qp


class CoveringQCFast(CoveringQC):
    """``CoveringQC`` with Q_p-reduced GP Horner evaluation in ``_lam_log_min``."""

    def _lam_log_min(self, i: int, Pm, m_use: int | None = None):
        pari, Em = self.pari, self.Em[i]
        m = m_use if m_use is not None else int(pari.ellcard(Em, self.p))
        R = pari.ellmul(Em, Pm, m) if m > 1 else Pm
        L, G = self.S[i]
        z = eval_formal_log_qp(pari, L, -R[0] / R[1], self.p, self.prec, var="t")
        ps = (2 * Pm[1] + Em[0] * Pm[0] + Em[2]) if m == 2 else psi(pari, Em, m, Pm)
        if str(pari.type(z)) == "t_SER" and int(pari.valuation(z, "T")) > 0:
            a, b = int(pari.valuation(z, "T")), int(pari.valuation(ps, "T"))
            if a != b:
                raise ValueError(f"singular orders differ: z={a}, psi={b}")
            Ta = pari("T") ** a
            lam_r = -2 * (self._slog(z / Ta) - eval_formal_log_qp(pari, G, z, self.p, self.prec, var="z"))
            return (lam_r + 2 * self._slog(ps / Ta)) / (m * m), z / m
        lam_r = -2 * (self._slog(z) - eval_formal_log_qp(pari, G, z, self.p, self.prec, var="z"))
        return (lam_r + 2 * self._slog(ps)) / (m * m), z / m
