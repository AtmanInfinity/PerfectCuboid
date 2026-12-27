"""Claim E of docs/math/covering-qc-local-sets.md: the covering-QC bad-prime sets at q = 2, by exact
class splitting.

lambda_i n_i^2 = -min(v(A(X_i)), v(B(X_i))) with n_i = c_2(E_i), x([n]Q) = A/B (`ellxn`, B = psi_n^2) and
X_i = N_i(s)/D_i(s) a Moebius function of s = x^2 (Lemma A; only X_i enters, so any linear representation
of it may be used).

q2_classes splits 2^{-7} Z_2, away from the tail discs, into classes s0 + 2^L Z_2 on which every polynomial
that Delta_2 depends on has constant valuation (Taylor test: v(P(s0)) below every higher coefficient of
P(s0 + 2^L h)), or the smaller of v(A(X)), v(B(X)) is fixed and the other bounded below by it; the units of
s and of c prod(s - r_i) are fixed mod 8 (realisability, Hensel). Realised leaves give their value.

q2_tails checks the discs v(s - z) > thi (z in {0, r1, r2, r3}) and v(s) < -7 (in w = 1/s) whole, without
the realisability condition (so it gives a superset). At z = r_k both Q_i tend to O:
lambda_i = v(D_i) - v(A~_i)/n_i^2 there, and v(D_1) - v(D_2) is constant. A failing disc gives up its
outer annulus as an ordinary class and shrinks, up to a cap.
"""
import json
import sys
from fractions import Fraction

from covering_qc import build_quotients, curve_spec, exact_local_W_q
from covering_qc_localsets import is_sq, vq

sys.set_int_max_str_digits(0)

MAX_EXTRA_DEPTH = 40
CAP = 60


_CLASS_VALS = {}
LB_OK = (3, 4, 6, 7)   # A(X) and B(X): a lower bound of the valuation may suffice


def _class_vals(pari, polys, s0, L):
    """[(v(c_0), min_{j>=1} v(c_j), min_j v(c_j)) for P in polys, in order], c_j the coefficients of
    P(s0 + 2^L h) in h, v = ord_2 with 10^9 for 0 (and for an empty minimum). Stops after the first P
    that is neither of constant valuation (v(c_0) + need <= every other v(c_j); need = 3 for the first
    two, 1 after) nor in LB_OK, as the loop it replaced did; fails on a zero P."""
    f = _CLASS_VALS.get(id(pari))
    if f is None:
        f = _CLASS_VALS[id(pari)] = pari(
            "(PP,s0,L,need,lbok)->my(out=List());"
            " for(i=1,#PP, my(Q=Pol(subst(PP[i],'s,s0+2^L*'h),'h),d,v,r);"
            "  if(Q==0,error(\"q2: zero polynomial\")); d=poldegree(Q,'h);"
            "  v=vector(d+1,j,my(c=polcoef(Q,j-1,'h)); if(c==0,10^9,valuation(c,2)));"
            "  r=[v[1], if(d>=1,vecmin(v[2..d+1]),10^9), vecmin(v)]; listput(out,r);"
            "  if(!(r[1]<10^9 && r[2]>=r[1]+need[i]) && !lbok[i], break));"
            " Vec(out)")
    meta_key = ("meta", len(polys))
    meta = _CLASS_VALS.get(meta_key)
    if meta is None:
        need = [3 if i < 2 else 1 for i in range(len(polys))]
        lbok = [1 if i in LB_OK else 0 for i in range(len(polys))]
        meta = _CLASS_VALS[meta_key] = (need, lbok)
    need, lbok = meta
    return [(int(a), int(b), int(c)) for a, b, c in f(polys, s0, L, need, lbok)]


def q2_classes(pari, mm, nn, fam):
    """Claim E at q = 2: exhaustive class splitting of the bounded region (see module docstring)."""
    spec = f"{mm},{nn},{fam}"
    P = lambda fr: pari(fr.numerator) / pari(fr.denominator)
    F = lambda x: Fraction(str(x))

    def v2p(x):
        return 10**9 if x == 0 else int(pari.valuation(x, 2))

    c, roots, (kA, kB), _ = curve_spec(int(mm), int(nn), fam)
    _, E1m, ch1, _, E2m, ch2 = build_quotients(pari, c, roots)
    rts = tuple(Fraction(int(r)) for r in roots)
    cc = Fraction(c)
    R = rts[0] * rts[1] * rts[2]
    u1, rr1, u2, rr2 = F(ch1[0]), F(ch1[1]), F(ch2[0]), F(ch2[1])
    ns = [int(pari.elllocalred(E, 2)[3]) for E in (E1m, E2m)]
    AB = [pari.ellxn(E, n_) for E, n_ in zip((E1m, E2m), ns)]
    vdiff = [vq(a - b, 2) for a in (Fraction(0),) + rts for b in (Fraction(0),) + rts if a != b]
    thi = max(v for v in vdiff if v < 10**8) + 7
    s = pari("s")
    G = P(cc) * (s - P(rts[0])) * (s - P(rts[1])) * (s - P(rts[2]))
    row = {"spec": spec, "n": ns, "thi": thi, "by_k": {}}
    for k in (kA, kB):
        i, j = [a for a in range(3) if a != k]
        # Moebius X_1(s) = N1/D1 and X_2(s) = N2/D2 on the minimal models
        e = cc * rts[k]
        K1 = (e - cc * rts[i]) * (e - cc * rts[j])
        N1 = (P(e) * (P(cc) * s - P(e)) + P(K1) - P(rr1) * (P(cc) * s - P(e)))
        D1 = P(u1 * u1) * (P(cc) * s - P(e))
        e_ = -cc * rts[i] * rts[j]
        K2 = (e_ + cc * rts[k] * rts[i]) * (e_ + cc * rts[k] * rts[j])
        den = -P(cc * R) - P(e_) * s
        N2 = (P(e_) - P(rr2)) * den + P(K2) * s
        D2 = P(u2 * u2) * den
        polys = [s, G]
        parts = []
        for (A, B), Nq, Dq, n_ in zip(AB, (N1, N2), (D1, D2), ns):
            dA, dB = int(pari.poldegree(A)), int(pari.poldegree(B))
            At = pari.substvec(A, ["x"], [Nq / Dq]) * Dq**dA
            Bt = pari.substvec(B, ["x"], [Nq / Dq]) * Dq**dB
            At, Bt = pari.simplify(At), pari.simplify(Bt)
            parts.append((At, Bt, Dq, dA, dB, n_))
            polys += [Dq, At, Bt]  # X = N/D itself does not enter lambda
        polys_gp = pari(polys)
        claimed = set(exact_local_W_q(pari, E1m, ch1, E2m, ch2, c, roots, k, 2))
        seen, outside, unresolved, leaves, tail_discs = set(), [], 0, 0, 0
        unres_list = []
        stack = [(Fraction(0), -7)]
        while stack:
            s0, L = stack.pop()
            # inside a tail disc around a special point: left to the tail argument
            zs = [z for z in (Fraction(0),) + rts if vq(s0 - z, 2) >= L > thi]
            if zs:
                tail_discs += 1
                continue
            if L > thi + MAX_EXTRA_DEPTH:
                unresolved += 1
                bad_idx = None
                for idx, Pp in enumerate(polys):
                    if pari.subst(Pp, "s", P(s0)) == 0 or v2p(pari.subst(Pp, "s", P(s0))) > L - 5:
                        bad_idx = idx
                        break
                unres_list.append([str(s0), L, bad_idx])
                continue
            ok = True
            vals = []
            # per polynomial, in one GP call: [v(c_0), min_{j>=1} v(c_j), min_j v(c_j)] of P(s0 + 2^L h),
            # with 10^9 for a zero coefficient or an empty minimum (the values the loop over
            # coefficients used to compute one call at a time; tests/test_covering_qc_q2.py)
            got = _class_vals(pari, polys_gp, P(s0), L)
            for idx, (v0, m1, mall) in enumerate(got):
                need = 3 if idx < 2 else 1
                const = v0 < 10**9 and m1 >= v0 + need
                if const:
                    vals.append(v0)
                elif idx in LB_OK:
                    vals.append(("lb", mall))  # A(X) or B(X): a lower bound may suffice, see below
                else:
                    ok = False
                    break
            # lambda_i * n_i^2 = -min(v(A(X)), v(B(X))) (= max(0, -v(A/B)) - v(B)), with
            # v(A(X)) = v(At) - dA v(D) and v(B(X)) = v(Bt) - dB v(D); the minimum is fixed on the
            # class if one term is fixed and the other is bounded below by it.
            mins = []
            if ok:
                for (At, Bt, Dq, dA, dB, n_), base in zip(parts, (2, 5)):
                    vD, vA, vB = vals[base], vals[base + 1], vals[base + 2]
                    a_fix, b_fix = not isinstance(vA, tuple), not isinstance(vB, tuple)
                    a = (vA if a_fix else vA[1]) - dA * vD
                    b = (vB if b_fix else vB[1]) - dB * vD
                    if a_fix and b_fix:
                        mins.append(min(a, b))
                    elif a_fix and b >= a:
                        mins.append(a)
                    elif b_fix and a >= b:
                        mins.append(b)
                    else:
                        ok = False
                        break
            if not ok:
                stack.append((s0, L + 1))
                stack.append((s0 + Fraction(2) ** L, L + 1))
                continue
            leaves += 1
            if vals[0] % 2 or (vals[1]) % 2 or not (is_sq(s0, 2) and is_sq(cc * (s0 - rts[0]) * (s0 - rts[1]) * (s0 - rts[2]), 2)):
                continue
            lam = [Fraction(-mn, p_[5] * p_[5]) for mn, p_ in zip(mins, parts)]
            d = lam[0] - lam[1]
            seen.add(d)
            if d not in claimed:
                outside.append([str(s0), L, str(d)])
        row["by_k"][str(k)] = {"leaves": leaves, "unresolved": unresolved, "tail_discs": tail_discs,
                                  "seen": sorted(map(str, seen)), "claimed": sorted(map(str, claimed)),
                                  "outside": outside[:10], "n_outside": len(outside),
                                  "unresolved_at": unres_list[:8]}
    return row


def q2_tails(pari, mm, nn, fam):
    """Claim E at q = 2: the tail discs around 0, the roots and infinity (see module docstring)."""
    spec = f"{mm},{nn},{fam}"
    P = lambda fr: pari(fr.numerator) / pari(fr.denominator)
    F = lambda x: Fraction(str(x))

    def v2p(x):
        return 10**9 if x == 0 else int(pari.valuation(x, 2))

    def taylor(Pp, var, center, L):
        Q = pari.Pol(pari.subst(Pp, var, center + pari(2) ** L * pari("h")), "h")
        cs = [v2p(pari.polcoef(Q, j, "h")) for j in range(int(pari.poldegree(Q, "h")) + 1)]
        const = cs[0] < 10**9 and all(c_ >= cs[0] + 1 for c_ in cs[1:])
        return (cs[0] if const else None), min(cs)

    c, roots, (kA, kB), _ = curve_spec(int(mm), int(nn), fam)
    _, E1m, ch1, _, E2m, ch2 = build_quotients(pari, c, roots)
    rts = tuple(Fraction(int(r)) for r in roots)
    cc = Fraction(c)
    R = rts[0] * rts[1] * rts[2]
    u1, rr1, u2, rr2 = F(ch1[0]), F(ch1[1]), F(ch2[0]), F(ch2[1])
    ns = [int(pari.elllocalred(E, 2)[3]) for E in (E1m, E2m)]
    AB = [pari.ellxn(E, n_) for E, n_ in zip((E1m, E2m), ns)]
    vdiff = [vq(a - b, 2) for a in (Fraction(0),) + rts for b in (Fraction(0),) + rts if a != b]
    thi = max(v for v in vdiff if v < 10**8) + 7
    row = {"spec": spec, "by_k": {}}
    for k in (kA, kB):
        i, j = [a for a in range(3) if a != k]
        claimed = set(exact_local_W_q(pari, E1m, ch1, E2m, ch2, c, roots, k, 2))

        def moebius(var, at_inf, k=k, i=i, j=j):
            s = pari(var) if not at_inf else 1 / pari(var)
            e = cc * rts[k]
            K1 = (e - cc * rts[i]) * (e - cc * rts[j])
            N1 = P(e) * (P(cc) * s - P(e)) + P(K1) - P(rr1) * (P(cc) * s - P(e))
            D1 = P(u1 * u1) * (P(cc) * s - P(e))
            e_ = -cc * rts[i] * rts[j]
            K2 = (e_ + cc * rts[k] * rts[i]) * (e_ + cc * rts[k] * rts[j])
            den = -P(cc * R) - P(e_) * s
            N2 = (P(e_) - P(rr2)) * den + P(K2) * s
            D2 = P(u2 * u2) * den
            if at_inf:  # common factor w: keeps X = N/D, makes N, D polynomials in w
                N1, D1, N2, D2 = (pari.simplify(x * pari(var)) for x in (N1, D1, N2, D2))
            parts = []
            for (A, B), Nq, Dq in zip(AB, (N1, N2), (D1, D2)):
                dA, dB = int(pari.poldegree(A)), int(pari.poldegree(B))
                At = pari.simplify(pari.substvec(A, ["x"], [Nq / Dq]) * Dq**dA)
                Bt = pari.simplify(pari.substvec(B, ["x"], [Nq / Dq]) * Dq**dB)
                parts.append((Dq, At, Bt, dA, dB))
            return parts

        def disc_value(parts, var, center, L, pole):
            """Delta_2 on the disc var in center + 2^L Z_2 if provably constant, else None."""
            lams = []
            for (Dq, At, Bt, dA, dB), n_ in zip(parts, ns):
                vA, lbA = taylor(At, var, center, L)
                vB, lbB = taylor(Bt, var, center, L)
                vD, lbD = taylor(Dq, var, center, L)
                if pole:
                    # D vanishes at the centre: v(D) >= lbD on the disc; need a < b there
                    if vA is None or vB is None or lbD <= vA - vB:
                        return None
                    lams.append(("pole", vA, n_))
                    continue
                if vD is None:
                    return None
                a = (vA if vA is not None else lbA) - dA * vD
                b = (vB if vB is not None else lbB) - dB * vD
                if vA is not None and vB is not None:
                    mn = min(a, b)
                elif vA is not None and b >= a:
                    mn = a
                elif vB is not None and a >= b:
                    mn = b
                else:
                    return None
                lams.append(Fraction(-mn, n_ * n_))
            if pole:
                # lambda_i = v(D_i) - v(A~_i)/n_i^2; v(D_1) - v(D_2) = v(lead D_1 / lead D_2)
                l1 = pari.pollead(parts[0][0], pari(var))
                l2 = pari.pollead(parts[1][0], pari(var))
                dd = v2p(l1) - v2p(l2)
                return Fraction(dd) - Fraction(lams[0][1], lams[0][2] ** 2) + Fraction(lams[1][1], lams[1][2] ** 2)
            return lams[0] - lams[1]

        seen, failed = set(), []
        for zi, z in enumerate((Fraction(0),) + rts + (None,)):
            at_inf = z is None
            var = "w" if at_inf else "s"
            parts = moebius(var, at_inf)
            centre = pari(0) if at_inf else P(z)
            L = 8 if at_inf else thi + 1
            pole = (not at_inf) and zi - 1 == k
            got = None
            while L <= (CAP if at_inf else thi + CAP):
                got = disc_value(parts, var, centre, L, pole)
                if got is not None:
                    break
                # the annulus v(var - centre) = L: an ordinary class, checked whole
                ann = disc_value(parts, var, centre + pari(2) ** L, L + 1, False)
                if ann is None:
                    failed.append([zi, L, "annulus"])
                    break
                seen.add(ann)
                L += 1
            if got is None:
                failed.append([zi, L, "disc"])
            else:
                seen.add(got)
        row["by_k"][str(k)] = {"seen": sorted(map(str, seen)), "claimed": sorted(map(str, claimed)),
                               "outside": sorted(map(str, seen - claimed)), "failed": failed}
    return row


def main(argv=None):
    import argparse

    from fiber_curves import new_pari

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("out")
    ap.add_argument("specs", nargs="+", help="m,n,family")
    a = ap.parse_args(argv)
    pari = new_pari(10**9, 38)
    with open(a.out, "a") as fh:
        for spec in a.specs:
            m, n, fam = spec.split(",")
            row = {"classes": q2_classes(pari, int(m), int(n), fam), "tails": q2_tails(pari, int(m), int(n), fam)}
            fh.write(json.dumps(row) + "\n")
            print(spec, flush=True)


if __name__ == "__main__":
    main()
