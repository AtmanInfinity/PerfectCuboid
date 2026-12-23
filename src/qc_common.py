"""Building blocks shared by the quadratic Chabauty modules (covering_qc_series, cross_qc).

src/covering_qc.py and src/t2_qc.py keep their own copies: the R-019 record pins those files.
Tests: tests/test_qc_common.py (the same values as the copies they replace).
"""
from bseries import padic_zero


def reduce_point(pari, P, p):
    """P in E(Q) (a PARI point [x, y] or [0] on a model good at p) reduced mod p, as [Mod(x, p), Mod(y, p)],
    or [0] when P reduces to the point at infinity (a coordinate with negative valuation at p)."""
    if list(P) == [0]:
        return pari("[0]")
    if (P[0] != 0 and int(pari.valuation(P[0], p)) < 0) or (P[1] != 0 and int(pari.valuation(P[1], p)) < 0):
        return pari("[0]")
    o = padic_zero(pari, p, 1)
    return [pari.Mod(int(pari.lift(P[0] + o)) % p, p), pari.Mod(int(pari.lift(P[1] + o)) % p, p)]


def mw_tables(pari, Ep, G, tors, p):
    """For E_i over F_p (Ep[i], i = 1, 2), the generator G[i] and the torsion points tors[i] in E_i(Q):
    ord_G[i] = order of G[i] mod p, and pt_to_kt[i] = {str(k G + T_t mod p): [(k, t), ...]} over
    0 <= k < ord_G[i] and every t. Returns (red, ord_G, pt_to_kt), red(i, P) = reduce_point(P)."""
    def red(i, P):
        return reduce_point(pari, P, p)

    Gp = {i: red(i, G[i]) for i in (1, 2)}
    ord_G = {i: int(pari.ellorder(Ep[i], Gp[i])) for i in (1, 2)}
    tors_p = {i: [red(i, T) for T in tors[i]] for i in (1, 2)}
    pt_to_kt = {1: {}, 2: {}}
    for i in (1, 2):
        cur = pari("[0]")
        for k in range(ord_G[i]):
            for ti, tp in enumerate(tors_p[i]):
                pt_to_kt[i].setdefault(str(pari.elladd(Ep[i], cur, tp)), []).append((k, ti))
            cur = pari.elladd(Ep[i], cur, Gp[i])
    return red, ord_G, pt_to_kt
