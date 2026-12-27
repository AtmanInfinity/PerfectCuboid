# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Unpinned fast wrapper for BiellipticQC using Q_p-reduced GP Horner evaluation.

Subclasses ``BiellipticQC`` from ``src/bielliptic_qc.py`` solely to replace
``pari.subst(pari.truncate(L/G), ...)`` in ``_lam_log`` with
``qc_eval.eval_formal_log_qp``, eliminating exact-integer/rational blowup without
touching ledger-pinned files.
"""

from __future__ import annotations

from bielliptic_qc import BiellipticQC, padic_zero, psi
from qc_eval import eval_formal_log_qp


class BiellipticQCFast(BiellipticQC):
    """``BiellipticQC`` with Q_p-reduced GP Horner evaluation in ``_lam_log``."""

    def _lam_log(self, i, P):
        pari, Ei = self.pari, self.E[i]
        m = int(pari.ellcard(Ei, self.p))
        if all(str(pari.type(pari(c))) in ("t_INT", "t_FRAC") for c in P):
            if int(pari.ellorder(Ei, P)) > 0:
                return self._lam_torsion(i, P), 0
            if pari(P[0]) != 0 and int(pari.valuation(P[0], self.p)) < 0:
                m = 1
            else:
                Ep = pari.ellinit(Ei, self.p)
                m = int(pari.ellorder(Ep, [pari.Mod(c, self.p) for c in P]))
            pz12 = padic_zero(pari, self.p, self.n + 12)
            P = [
                pari(c) if pari(c) == 0 else pari(c) + pz12 * (pari(self.p) ** min(0, int(pari.valuation(c, self.p))))
                for c in P
            ]
        R = pari.ellmul(Ei, P, m) if m > 1 else P
        L, G = self.S[i]
        z = eval_formal_log_qp(pari, L, -R[0] / R[1], self.p, self.n, var="t")
        ps = psi(pari, Ei, m, P)
        if str(pari.type(z)) == "t_SER" and int(pari.valuation(z, "T")) > 0:
            a, b = int(pari.valuation(z, "T")), int(pari.valuation(ps, "T"))
            if a != b:
                raise ValueError(f"singular orders differ (z: {a}, psi: {b}); formula does not apply")
            Ta = pari("T") ** a
            lam_r = -2 * (self._slog(z / Ta) - eval_formal_log_qp(pari, G, z, self.p, self.n, var="z"))
            return (lam_r + 2 * self._slog(ps / Ta)) / (m * m), z / m
        lam_r = -2 * (self._slog(z) - eval_formal_log_qp(pari, G, z, self.p, self.n, var="z"))
        return (lam_r + 2 * self._slog(ps)) / (m * m), z / m
