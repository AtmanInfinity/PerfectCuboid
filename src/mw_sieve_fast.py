"""GP-batched Mordell-Weil sieve matching covering_qc.mw_sieve with identical output.

src/covering_qc.py is kept unchanged because R-019 pins it. This module keeps the exact
same algorithm, prime scoring, lift schedule, and survivor sets as covering_qc.mw_sieve
while moving the per-prime x-loop into a cached GP closure (eliminating per-x Python-PARI
crossings and Mod(...) string parsing), batching ellcard across all primes in one GP call,
caching reduced curve/generator data across lift passes, and skipping primes whose
(gcd(M1, d1), gcd(M2, d2)) did not increase since they were last applied.
"""
from __future__ import annotations

import math

from fiber_curves import sides
from qc_common import reduce_point

_GP_SIEVE: dict[tuple[int, str], object] = {}


def _gp(pari, name: str):
    key = (id(pari), name)
    fn = _GP_SIEVE.get(key)
    if fn is None:
        src = {
            "cards": "(E1,E2,ps)->vector(#ps,i,[ellcard(E1,ps[i]),ellcard(E2,ps[i])])",
            "img": (
                "(E1l,E2l,ell,s1,s2,c_l,r1_l,r2_l,r3_l,prod_r_l,"
                "r1m,iu1_2,iu1_3,su1_2,t1m,r2m,iu2_2,iu2_3,su2_2,t2m)->"
                "my(out=List(), cM=Mod(c_l,ell), r1M=Mod(r1_l,ell), r2M=Mod(r2_l,ell), r3M=Mod(r3_l,ell),"
                " prM=Mod(prod_r_l,ell), r1mM=Mod(r1m,ell), iu12=Mod(iu1_2,ell), iu13=Mod(iu1_3,ell),"
                " su12=Mod(su1_2,ell), t1mM=Mod(t1m,ell), r2mM=Mod(r2m,ell), iu22=Mod(iu2_2,ell),"
                " iu23=Mod(iu2_3,ell), su22=Mod(su2_2,ell), t2mM=Mod(t2m,ell),"
                " enc(Q)=if(#Q==1,-1,lift(Q[1])*ell+lift(Q[2])),"
                " to1(X,Y)=my(Xm=(X-r1mM)*iu12); [Xm, (Y-su12*Xm-t1mM)*iu13],"
                " to2(X,Y)=my(Xm=(X-r2mM)*iu22); [Xm, (Y-su22*Xm-t2mM)*iu23],"
                " f0,Q1,Q2,k1,k1n,k2,k2n,xM,x2,rhs,y,ix,ix2,ix3);"
                " if(kronecker(c_l,ell)==1,"
                "  Q2=ellmul(E2l,to2(Mod(0,ell),cM*prM*sqrt(cM)),s2);"
                "  listput(out,-1); listput(out,enc(Q2));"
                "  listput(out,-1); listput(out,enc(ellneg(E2l,Q2))));"
                " f0=(-c_l*prod_r_l)%ell;"
                " if(kronecker(f0,ell)==1,"
                "  Q1=ellmul(E1l,to1(Mod(0,ell),cM*sqrt(Mod(f0,ell))),s1);"
                "  listput(out,enc(Q1)); listput(out,-1);"
                "  listput(out,enc(ellneg(E1l,Q1))); listput(out,-1));"
                " for(x=1,(ell-1)\\2,"
                "  xM=Mod(x,ell); x2=xM*xM;"
                "  rhs=cM*(x2-r1M)*(x2-r2M)*(x2-r3M);"
                "  if(rhs==0,"
                "   Q1=ellmul(E1l,to1(cM*x2,Mod(0,ell)),s1);"
                "   Q2=ellmul(E2l,to2(-cM*prM/x2,Mod(0,ell)),s2);"
                "   listput(out,enc(Q1)); listput(out,enc(Q2));"
                "   next);"
                "  if(kronecker(lift(rhs),ell)!=1, next);"
                "  y=sqrt(rhs); ix=1/xM; ix2=ix*ix; ix3=ix2*ix;"
                "  Q1=ellmul(E1l,to1(cM*x2,cM*y),s1);"
                "  Q2=ellmul(E2l,to2(-cM*prM*ix2,cM*prM*y*ix3),s2);"
                "  k1=enc(Q1); k1n=enc(ellneg(E1l,Q1));"
                "  k2=enc(Q2); k2n=enc(ellneg(E2l,Q2));"
                "  listput(out,k1); listput(out,k2);"
                "  listput(out,k1); listput(out,k2n);"
                "  listput(out,k1n); listput(out,k2);"
                "  listput(out,k1n); listput(out,k2n));"
                " Vec(out)"
            ),
        }[name]
        fn = pari(src)
        _GP_SIEVE[key] = fn
    return fn


def _enc_pt(Q, ell: int) -> int:
    if len(Q) == 1:
        return -1
    return int(Q[0].lift()) * ell + int(Q[1].lift())


def mw_sieve_fast(qc, M1: int, M2: int, surv: set[tuple[int, int, int, int]],
                  ell_max: int = 5000, max_surv_lift: int = 40000):
    """Exact fast replacement for covering_qc.mw_sieve (same M1, M2, surv, and used list)."""
    pari = qc.pari
    c, roots = qc.c, qc.roots
    r1, r2, r3 = roots
    U, V, W = sides(qc.m, qc.n)
    bad = abs(2 * U * V * W * (U + V) * (U - V))
    u1, r_ch1, s_ch1, t_ch1 = (qc.ch1[j] for j in range(4))
    u2, r_ch2, s_ch2, t_ch2 = (qc.ch2[j] for j in range(4))

    primes_ell = [int(q) for q in pari.primes([3, ell_max]) if bad % int(q) != 0 and int(q) != qc.p]
    if primes_ell:
        card_vecs = _gp(pari, "cards")(qc.E1m, qc.E2m, pari(primes_ell))
        cards = {ell: (int(cv[0]), int(cv[1])) for ell, cv in zip(primes_ell, card_vecs)}
    else:
        cards = {}

    img_gp = _gp(pari, "img")
    ell_cache: dict[int, tuple] = {}
    last_gg: dict[int, tuple[int, int]] = {}

    def mod_frac(v, ell: int) -> int:
        return (int(pari.numerator(v)) % ell) * pow(int(pari.denominator(v)) % ell, -1, ell) % ell

    def get_ell_data(ell: int):
        data = ell_cache.get(ell)
        if data is None:
            E1l = pari.ellinit(qc.E1m, ell)
            E2l = pari.ellinit(qc.E2m, ell)
            d1 = int(pari.ellgroup(E1l)[0])
            d2 = int(pari.ellgroup(E2l)[0])
            G1r = reduce_point(pari, qc.G[1], ell)
            G2r = reduce_point(pari, qc.G[2], ell)
            T1r = [reduce_point(pari, T, ell) for T in qc.tors[1]]
            T2r = [reduce_point(pari, T, ell) for T in qc.tors[2]]
            u1m, r1m, s1m, t1m = mod_frac(u1, ell), mod_frac(r_ch1, ell), mod_frac(s_ch1, ell), mod_frac(t_ch1, ell)
            u2m, r2m, s2m, t2m = mod_frac(u2, ell), mod_frac(r_ch2, ell), mod_frac(s_ch2, ell), mod_frac(t_ch2, ell)
            params = (
                c % ell, r1 % ell, r2 % ell, r3 % ell, ((r1 % ell) * (r2 % ell) * (r3 % ell)) % ell,
                r1m, pow(u1m, -2, ell), pow(u1m, -3, ell), (s1m * u1m * u1m) % ell, t1m,
                r2m, pow(u2m, -2, ell), pow(u2m, -3, ell), (s2m * u2m * u2m) % ell, t2m,
            )
            data = (E1l, E2l, d1, d2, G1r, G2r, T1r, T2r, params)
            ell_cache[ell] = data
        return data

    def sieve_at_ell(ell: int, M1_cur: int, M2_cur: int, surv_cur: set):
        E1l, E2l, d1, d2, G1r, G2r, T1r, T2r, params = get_ell_data(ell)
        g1, g2 = math.gcd(M1_cur, d1), math.gcd(M2_cur, d2)
        if g1 * g2 <= 4:
            return surv_cur, False
        prev = last_gg.get(ell)
        if prev is not None and g1 <= prev[0] and g2 <= prev[1]:
            return surv_cur, False
        last_gg[ell] = (g1, g2)
        s1, s2 = d1 // g1, d2 // g2

        raw = img_gp(E1l, E2l, ell, s1, s2, *params)
        raw_ints = [int(v) for v in raw]
        img = set(zip(raw_ints[0::2], raw_ints[1::2]))

        G1p = pari.ellmul(E1l, G1r, s1)
        G2p = pari.ellmul(E2l, G2r, s2)
        T1p = [pari.ellmul(E1l, T, s1) for T in T1r]
        T2p = [pari.ellmul(E2l, T, s2) for T in T2r]

        cache1: dict[tuple[int, int], int] = {}
        for a1, t1, _, _ in surv_cur:
            key = (a1 % g1, t1)
            if key not in cache1:
                cache1[key] = _enc_pt(pari.elladd(E1l, pari.ellmul(E1l, G1p, key[0]), T1p[t1]), ell)
        cache2: dict[tuple[int, int], int] = {}
        for _, _, a2, t2 in surv_cur:
            key = (a2 % g2, t2)
            if key not in cache2:
                cache2[key] = _enc_pt(pari.elladd(E2l, pari.ellmul(E2l, G2p, key[0]), T2p[t2]), ell)

        new_surv = {tup for tup in surv_cur if (cache1[(tup[0] % g1, tup[1])], cache2[(tup[2] % g2, tup[3])]) in img}
        return new_surv, (len(new_surv) < len(surv_cur))

    def run_pass(M1_c: int, M2_c: int, surv_c: set, min_ratio: float = 0.15, max_primes: int = 40):
        scored = []
        for ell, (c1, c2) in cards.items():
            score = math.gcd(M1_c, c1) * math.gcd(M2_c, c2) / ell
            if score >= min_ratio:
                scored.append((score, ell))
        scored.sort(reverse=True)
        used = []
        for _, ell in scored[:max_primes]:
            before = len(surv_c)
            surv_c, changed = sieve_at_ell(ell, M1_c, M2_c, surv_c)
            if changed:
                used.append((ell, before, len(surv_c)))
            if not surv_c:
                return surv_c, used
        return surv_c, used

    all_used = []
    surv, used = run_pass(M1, M2, surv, min_ratio=0.15, max_primes=50)
    all_used.extend(used)
    if not surv:
        return M1, M2, surv, all_used

    for q1, q2 in ((2, 2), (3, 3), (2, 2), (5, 5), (2, 1), (1, 2), (7, 7), (3, 3), (11, 11)):
        if not surv:
            break
        if q1 >= qc.sat_B or q2 >= qc.sat_B:
            continue
        if len(surv) * q1 * q2 > max_surv_lift:
            continue
        M1_new, M2_new = M1 * q1, M2 * q2
        lifted = {
            (a1 + j1 * M1, t1, a2 + j2 * M2, t2)
            for (a1, t1, a2, t2) in surv
            for j1 in range(q1)
            for j2 in range(q2)
        }
        lifted, used = run_pass(M1_new, M2_new, lifted, min_ratio=0.35, max_primes=45)
        if not lifted or len(lifted) < len(surv):
            M1, M2, surv = M1_new, M2_new, lifted
            all_used.extend(used)
    return M1, M2, surv, all_used
