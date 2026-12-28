# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Exact check of a Fisher Theta_4 certificate: rank 0 of a curve y^2 = x(x^2 + a x + b) by 8-descent.

Mathematics (Fisher, arXiv:1509.03234 [fisher2015], Thm 2.1, Lemma 2.2, Sections 5, 7, 9). Let
phi: E -> E' be the 2-isogeny with kernel T = (0, 0). With S_m, S'_m the filtrations of
Sel^(phi)(E) and Sel^(phi-hat)(E'), Theta_4 : S_4 x S'_4 -> F_2 has left kernel S_5 and right kernel
S'_5, and 2^n-descent gives rank E(Q) <= dim S_{2n-1} + dim S'_{2n} - dim E(Q)[phi] - dim E'(Q)[phi-hat].
For eta in S_4 and xi1 in S'_4 lifted to an everywhere locally soluble 4-covering C_4 (tower
C_4 -> C_3 -> C_2 -> C_1 of Section 5), Theta_4(eta, xi1) = sum_v (f(P_v), eta)_v, where f is a
Q-rational pushout form on C_4 (Section 7) and P_v in C_4(Q_v) with f(P_v) != 0.

The certificate (a JSON file) gives the tower, C_4 with its map to C_3, and the pushout form f. This
script checks, exactly (PARI/GP through cypari2):
  1. the curve is the census curve (reduced minimal models agree) and its torsion;
  2. the stage-1 and stage-2 identities xi1 f^2 + a f g + (b/xi1) g^2 = h^2, f(p1, p2) = xi2 p3^2,
     g(q1, q2) = xi2 q3^2, and that p1 - eps p2 is a square over L = Q(sqrt(D1));
  3. the conic parametrisation over L, C_4 = {Im(pi X_1) = Im(pi X_2) = 0} (Section 5), the change of
     coordinates to the reduced model, and that C_3's equations pull back into the ideal of C_4;
  4. for the pushout form: l is a tangent plane (through the vertex) of the cone F1 - eps1 F2 over
     L1 = Q(sqrt(-D1)), so div(l o r) = 2Z on C_4, and f * sc * (lam A) == (lam A + q)^2 mod I(C_4) with
     A = l o r; then div f = 2(div(lam A + q) - Z) and b = div(lam A + q) - Z lies in the class H + T
     (Thm 7.4), so f is a pushout form;
  5. the set of places that can contribute: v | 2 eta and primes with (eta/p) = -1 among the bad primes
     of C_4 (discriminant of its pencil quartic), the primes where f vanishes on C_4 mod p (3x3 minors of
     [f; Q1; Q2]) and p < 17 (at any other p, C_4 mod p is smooth and has a point off f = 0, so the
     local term is 0); eta > 0, so the real place gives 0;
  6. at each such p, Hensel-certified points (F(x) == 0 mod p^N, N > 2e with e the least valuation of
     a 2 x 2 Jacobian minor), the square class of f(x), and the Hilbert symbol (f(x), eta)_p; several
     points per prime must agree (the local term does not depend on the point).
It relies on eta in S_4, which holds because the repository's 4-descent bound for this curve is 2
(the Cassels-Tate pairing on Sel^(2) is zero): if Theta_2(eta, .) were non-zero, 4-descent would give 0.
If Theta_4(eta, xi1) != 0 then S_5 = 0 and dim S'_5 <= dim S'_2 - 1 = 2, so rank E(Q) = 0.

    PYTHONPATH=src python3 src/fisher_theta4.py CERT.json OUT.csv

OUT.csv gets one row (m, n, curve, theta4, rank_bound, torsion, required_torsion, places, status);
OUT.jsonl the local points and symbols. The inputs in the certificate were found with Magma's online
calculator (conic point, model reduction); nothing here depends on Magma: every object is re-checked.
"""
import argparse
import csv
import json

from fiber_curves import new_pari
from open_invariants import REQUIRED_TORSION
from open_invariants import curve as census_curve

GP_LIB = [
    "fth_vars = [c, d, t, s, x, y, u, v, lam, mu, Z, al, be, X, Y, l, mm]",
    "fth_w = varlower(\"fth_w\")",
    ("fth_monos(V, n) = my(r = List()); if(#V == 1, return([V[1]^n])); for(i = 0, n, my(M = fth_monos(V[2..#V], n - i));"
    " for(j = 1, #M, listput(r, V[1]^i * M[j]))); Vec(r)"),
    "fth_coef(P, V, m) = my(Q = P); for(i = 1, #V, Q = polcoeff(Q, poldegree(m, V[i]), V[i])); Q",
    "fth_cvec(P, V, n) = my(M = fth_monos(V, n)); vector(#M, i, fth_coef(P, V, M[i]))",
    ("fth_inI(P, Fs, V, n) = my(M = fth_monos(V, n - 2), G = List()); for(j = 1, #Fs, for(i = 1, #M, listput(G, Fs[j] * M[i])));"
    " my(A = matconcat(vector(#G, i, fth_cvec(G[i], V, n)~)), b = fth_cvec(P, V, n)~, K = matker(matconcat([A, b])));"
    " for(i = 1, #K, if(K[#K[,i], i] != 0, return(1))); 0"),
    "fth_bq(f, A, B) = f[1]*A^2 + f[2]*A*B + f[3]*B^2",
    "fth_rp(P) = polcoeff(lift(P), 0, fth_w)",
    "fth_ip(P) = polcoeff(lift(P), 1, fth_w)",
    "fth_ev(P, pt) = substvec(P, [x, y, u, v], pt)",
    "fth_grad(P, pt) = vector(4, i, substvec(deriv(P, [x, y, u, v][i]), [x, y, u, v], pt))",
    ("fth_minor(Q1, Q2, pt, p) = my(g1 = fth_grad(Q1, pt), g2 = fth_grad(Q2, pt), best = [10^9, 0, 0]);"
    " for(i = 1, 4, for(j = i + 1, 4, my(dd = g1[i]*g2[j] - g1[j]*g2[i]); if(dd != 0, my(e = valuation(dd, p));"
    " if(e < best[1], best = [e, i, j])))); best"),
    ("fth_newton(Q1, Q2, pt, p, N, i, j) = my(x0 = pt, M = p^(N + 10)); for(it = 1, 80, my(F = [fth_ev(Q1, x0), fth_ev(Q2, x0)]);"
    " if(valuation(F[1], p) >= N + 5 && valuation(F[2], p) >= N + 5, break); my(g1 = fth_grad(Q1, x0), g2 = fth_grad(Q2, x0),"
    " J = [g1[i], g1[j]; g2[i], g2[j]], dx = -J^-1 * F~); x0[i] = lift(Mod(numerator(x0[i] + dx[1]), M) / Mod(denominator(x0[i] + dx[1]), M));"
    " x0[j] = lift(Mod(numerator(x0[j] + dx[2]), M) / Mod(denominator(x0[j] + dx[2]), M))); x0"),
    ("fth_henselok(Q1, Q2, pt, p) = my(b = fth_minor(Q1, Q2, pt, p)); b[1] < 10^9 && valuation(fth_ev(Q1, pt), p) > 2*b[1]"
    " && valuation(fth_ev(Q2, pt), p) > 2*b[1]"),
    "fth_pt(a, chart) = my(pt = vector(4), ii = 1); for(cc = 1, 4, if(cc == chart, pt[cc] = 1, pt[cc] = a[ii]; ii++)); pt",
    # the first lim points pt (chart coordinate 1, the others in [0, p^k - 1], in forvec's lexicographic order) with
    # Q1(pt) = Q2(pt) = 0 mod p^k and a Hensel-certified lift. A point mod p^k reduces to a point mod p, so for
    # k > 1 only the residue classes above the points mod p are visited, in the same order: same output, about
    # p^3 / #(points mod p) times fewer evaluations.
    ("fth_brute(Q1, Q2, p, k, chart, lim) = my(L = List(), q = p^k, S = Map(), S1 = Map(), S2 = Map());"
    " if(k > 1, forvec(b = vector(3, i, [0, p - 1]), my(pt = fth_pt(b, chart));"
    " if(fth_ev(Q1, pt) % p == 0 && fth_ev(Q2, pt) % p == 0, mapput(S, b, 1); mapput(S1, b[1], 1); mapput(S2, [b[1], b[2]], 1))));"
    " for(a1 = 0, q - 1, if(k > 1 && !mapisdefined(S1, a1 % p), next);"
    " for(a2 = 0, q - 1, if(k > 1 && !mapisdefined(S2, [a1 % p, a2 % p]), next);"
    " for(a3 = 0, q - 1, if(k > 1 && !mapisdefined(S, [a1 % p, a2 % p, a3 % p]), next);"
    " my(pt = fth_pt([a1, a2, a3], chart)); if(fth_ev(Q1, pt) % q == 0 && fth_ev(Q2, pt) % q == 0"
    " && fth_henselok(Q1, Q2, pt, p), listput(L, pt); if(#L >= lim, return(L)))))); L"),
    ("fth_res(Q1, Q2, p, lim) = my(L = List()); for(a = 0, 200, my(A1 = substvec(Q1, [x, v], [a, 1]), A2 = substvec(Q2, [x, v], [a, 1]),"
    " R = polresultant(A1, A2, u)); if(R == 0, next); my(rt = polrootsmod(R, p)); for(i = 1, #rt, my(yy = lift(rt[i]),"
    " g = gcd(Mod(1, p)*subst(A1, y, yy), Mod(1, p)*subst(A2, y, yy))); if(type(g) == \"t_POL\" && poldegree(g, u) >= 1,"
    " my(fu = factormod(lift(g), p)); for(k = 1, #fu~, if(poldegree(fu[k,1]) == 1, my(uu = lift(Mod(-polcoeff(fu[k,1], 0), p)"
    " / Mod(polcoeff(fu[k,1], 1), p)), pt = [a, yy, uu, 1]); if(fth_henselok(Q1, Q2, pt, p), listput(L, pt)))))); if(#L >= lim, break)); L"),
]


def load_lib(pari):
    for line in GP_LIB:
        pari(line)


def check(cert, pari, points_per_prime=4, precision=60):
    """Run every check; return (summary dict, list of local records). Raises AssertionError on failure."""
    load_lib(pari)
    P = pari
    a, b, D1, eta = cert["a"], cert["b"], cert["D1"], cert["eta"]
    xi1, xi2, xi3 = cert["xi1"], cert["xi2"], cert["xi3"]
    m, n = cert["fiber"]
    name = cert["curve"]
    # 1. curve
    E = P.ellinit([0, a, 0, b, 0])
    Ec = census_curve(P, m, n, name)
    mE = P.ellminimalmodel(E)[:5]
    mC = P.ellminimalmodel(Ec)[:5]
    assert [int(t) for t in mE] == [int(t) for t in mC], "certificate curve is not the census curve"
    tors = int(P.elltors(E)[0])
    # 2. stage identities
    f, g, h = cert["stage1"]["f"], cert["stage1"]["g"], cert["stage1"]["h"]
    P(f"fth_f = fth_bq({f}, l, mm); fth_g = fth_bq({g}, l, mm); fth_h = fth_bq({h}, l, mm)")
    assert b % xi1 == 0
    assert P(f"({xi1})*fth_f^2 + ({a})*fth_f*fth_g + ({b // xi1})*fth_g^2 - fth_h^2") == 0, "stage 1"
    p_, q_ = cert["stage2"]["p"], cert["stage2"]["q"]
    P(f"fth_p = [fth_bq({p_[0]}, c, d), fth_bq({p_[1]}, c, d), fth_bq({p_[2]}, c, d)]")
    P(f"fth_q = [fth_bq({q_[0]}, t, s), fth_bq({q_[1]}, t, s), fth_bq({q_[2]}, t, s)]")
    assert P(f"substvec(fth_f, [l, mm], [fth_p[1], fth_p[2]]) - ({xi2})*fth_p[3]^2") == 0, "stage 2 (p)"
    assert P(f"substvec(fth_g, [l, mm], [fth_q[1], fth_q[2]]) - ({xi2})*fth_q[3]^2") == 0, "stage 2 (q)"
    P(f"fth_F1 = fth_p[1] - ({xi3})*fth_q[1]; fth_F2 = fth_p[2] - ({xi3})*fth_q[2]; fth_V3 = [c, d, t, s]")
    # 3. conic over L, C_4 and its map
    P(f"fth_ML(z) = Mod(z, fth_w^2 - ({D1}))")
    P(f"fth_MI(z) = Mod(z, fth_w^2 + {D1})")
    ew = cert["eps_real"].replace("w", "fth_w")
    P(f"fth_eps = fth_ML({ew}); fth_Pe = fth_p[1] - fth_eps*fth_p[2]; fth_Qe = fth_q[1] - fth_eps*fth_q[2]")
    P("fth_k = polcoeff(polcoeff(fth_Pe, 2, c), 0, d); fth_gam = polcoeff(polcoeff(fth_Pe, 1, c), 1, d)/(2*fth_k)")
    assert P("fth_Pe - fth_k*(c + fth_gam*d)^2") == 0, "p1 - eps p2 is not a square"
    P(f"fth_alph = fth_k/({xi3})")
    Fm = cert["conic_param_L"].replace("w", "fth_w")
    P(f"fth_X = fth_ML(1)*{Fm}")
    assert P("simplify(substvec(fth_Qe, [t, s], [fth_X[1], fth_X[2]]) - fth_alph*fth_X[3]^2)") == 0, "conic parametrisation"
    pi = cert["pi_L"].replace("w", "fth_w")
    P(f"fth_pi = fth_ML({pi})")
    assert int(P("norm(fth_pi)")) == cert["xi4"], "N(pi) != xi4"
    P("fth_Y = vector(3, i, fth_pi*substvec(fth_X[i], [lam, mu], [x + fth_ML(fth_w)*y, u + fth_ML(fth_w)*v]))")
    P("fth_Draw = [fth_ip(fth_Y[1]), fth_ip(fth_Y[2])]")
    # c, d from Z = c + gam d and its conjugate
    P("fth_gi = polcoeff(lift(fth_gam), 1, fth_w); fth_gr = polcoeff(lift(fth_gam), 0, fth_w)")
    P("fth_dd = fth_ip(fth_Y[3])/fth_gi; fth_cc = fth_rp(fth_Y[3]) - fth_gr*fth_dd")
    P("fth_rraw = [fth_cc, fth_dd, fth_rp(fth_Y[1]), fth_rp(fth_Y[2])]")
    VD = "[x, y, u, v]"
    for Fi in ("fth_F1", "fth_F2"):
        assert P(f"fth_inI(substvec({Fi}, fth_V3, fth_rraw), fth_Draw, {VD}, 4)") == 1, "C_3 does not pull back to raw C_4"
    Bm = cert["B"]
    P(f"fth_B = {Bm}; fth_sub(Pl) = substvec(Pl, {VD}, (fth_B * {VD}~)~)")
    assert P("matdet(fth_B)") != 0
    C4 = cert["C4"]
    P(f"fth_C4 = {C4}; fth_Q1 = fth_C4[1]; fth_Q2 = fth_C4[2]")
    P("fth_r = vector(4, i, fth_sub(fth_rraw[i]))")
    for Fi in ("fth_Draw[1]", "fth_Draw[2]"):
        P(f"fth_tmp = fth_sub({Fi})")
        ok = P("my(A = matconcat([fth_cvec(fth_Q1, [x,y,u,v], 2)~, fth_cvec(fth_Q2, [x,y,u,v], 2)~, fth_cvec(fth_tmp, [x,y,u,v], 2)~]));"
               " matrank(A) == 2")
        assert ok == 1, "reduced C_4 is not the raw C_4"
    for Fi in ("fth_F1", "fth_F2"):
        assert P(f"fth_inI(substvec({Fi}, fth_V3, fth_r), fth_C4, {VD}, 4)") == 1, "C_3 does not pull back to C_4"
    # 4. pushout form
    e1 = cert["eps_imag"].replace("w", "fth_w")
    P(f"fth_e1 = fth_MI({e1})")
    assert P("(fth_q[1] - fth_e1*fth_q[2]) - polcoeff(polcoeff(fth_q[1] - fth_e1*fth_q[2], 2, t), 0, s)*(t + "
             "polcoeff(polcoeff(fth_q[1] - fth_e1*fth_q[2], 1, t), 1, s)/(2*polcoeff(polcoeff(fth_q[1] - fth_e1*fth_q[2], 2, t), 0, s))*s)^2") == 0
    P("fth_k1 = polcoeff(polcoeff(fth_q[1] - fth_e1*fth_q[2], 2, t), 0, s);"
      " fth_g1 = polcoeff(polcoeff(fth_q[1] - fth_e1*fth_q[2], 1, t), 1, s)/(2*fth_k1)")
    P("fth_cone = fth_F1 - fth_e1*fth_F2; fth_vI = [0, 0, -fth_g1, fth_MI(1)]")
    assert P("substvec(fth_cone, fth_V3, fth_vI)") == 0
    lI = cert["tangent_form_L1"].replace("w", "fth_w")
    P(f"fth_l = fth_MI(1)*({lI})")
    assert P("substvec(fth_l, fth_V3, fth_vI)") == 0, "tangent plane misses the vertex"
    # tangency: the cone restricted to {l = 0} has rank 1 (a double line through the vertex)
    P("fth_lc = vector(4, i, polcoeff(fth_l, 1, fth_V3[i])); fth_piv = 0; for(i = 1, 4, if(fth_lc[i] != 0, fth_piv = i))")
    P("fth_sol = vector(4, i, if(i == fth_piv, -sum(j = 1, 4, if(j != fth_piv, fth_lc[j]*fth_V3[j], 0))/fth_lc[fth_piv], fth_V3[i]))")
    P("fth_cr = substvec(fth_cone, fth_V3, fth_sol); fth_others = select(z -> z != fth_V3[fth_piv], fth_V3)")
    rk = P("matrank(matrix(3, 3, i, j, deriv(deriv(fth_cr, fth_others[i]), fth_others[j])))")
    assert int(rk) == 1, "l is not tangent to the cone"
    lam = cert["lambda_L1"].replace("w", "fth_w")
    q, sc, fp = cert["q"], cert["sc"], cert["f"]
    P(f"fth_A = substvec(fth_l, fth_V3, fth_r); fth_lA = fth_MI({lam})*fth_A; fth_qq = {q}; fth_f5 = {fp}; fth_sc = {sc}")
    assert P("type(fth_f5) == \"t_POL\" && #variables(fth_f5) <= 4") == 1
    P("fth_cert = lift(fth_f5*fth_sc*fth_lA - (fth_lA + fth_qq)^2)")
    assert P(f"fth_inI(fth_MI(1)*fth_cert, fth_C4, {VD}, 4)") == 1, "pushout certificate fails"
    # 5. places
    P("fth_H(Q) = matrix(4, 4, i, j, deriv(deriv(Q, [x,y,u,v][i]), [x,y,u,v][j]))")
    P("fth_qu = matdet(X*fth_H(fth_Q1) + Y*fth_H(fth_Q2)); fth_qu = fth_qu/content(fth_qu)")
    disc_primes = [int(z) for z in P("factor(poldisc(subst(fth_qu, Y, 1)))[,1]~")]
    P("fth_M3 = matconcat([fth_cvec(fth_f5, [x,y,u,v], 2)~, fth_cvec(fth_Q1, [x,y,u,v], 2)~, fth_cvec(fth_Q2, [x,y,u,v], 2)~]);"
      " fth_gg = 0; forsubset([10, 3], S, fth_gg = gcd(fth_gg, matdet(vecextract(fth_M3, Vec(S), [1, 2, 3]))))")
    f_primes = [int(z) for z in P("factor(fth_gg)[,1]~")]
    small = [2, 3, 5, 7, 11, 13]
    eta_primes = [int(z) for z in P(f"factor({eta})[,1]~")]
    assert eta > 0
    cand = sorted(p for p in set(disc_primes) | set(f_primes) | set(small) | set(eta_primes) if p > 1)
    places = [p for p in cand if p == 2 or eta % p == 0 or int(P.kronecker(eta, p)) == -1]
    # 6. local terms
    records, minus = [], 0
    for p in places:
        if p <= 13:
            pts = []
            for k in range(1, 5):
                for chart in range(1, 5):
                    pts += [list(z) for z in P(f"fth_brute(fth_Q1, fth_Q2, {p}, {k}, {chart}, 2)")]
                if len(pts) >= points_per_prime:
                    break
        else:
            pts = [list(z) for z in P(f"fth_res(fth_Q1, fth_Q2, {p}, {points_per_prime})")]
        assert pts, f"no certified point at {p}"
        syms = set()
        for pt in pts:
            pt = [int(z) for z in pt]
            e, i, j = [int(z) for z in P(f"fth_minor(fth_Q1, fth_Q2, {pt}, {p})")]
            xN = [int(z) for z in P(f"fth_newton(fth_Q1, fth_Q2, {pt}, {p}, {precision}, {i}, {j})")]
            N = min(int(P(f"valuation(fth_ev(fth_Q1, {xN}), {p})")), int(P(f"valuation(fth_ev(fth_Q2, {xN}), {p})")), precision)
            assert N > 2 * e, f"Hensel condition fails at {p}"
            fv = int(P(f"fth_ev(fth_f5, {xN})"))
            vf = int(P.valuation(fv, p)) if fv else 10**9
            margin = 3 if p == 2 else 1
            assert vf + margin <= N - e, f"precision too low at {p}"
            sym = int(P.hilbert(fv, eta, p))
            syms.add(sym)
            records.append({"p": p, "point": xN, "precision": N, "minor_valuation": e, "v_f": vf, "symbol": sym})
        assert len(syms) == 1, f"local term not constant at {p}"
        if syms.pop() == -1:
            minus += 1
    theta4 = minus % 2
    summary = {"m": m, "n": n, "curve": name, "theta4": theta4, "rank_bound": 0 if theta4 else "",
               "torsion": tors, "required_torsion": REQUIRED_TORSION[name], "places": " ".join(map(str, places)),
               "status": "ok"}
    return summary, records


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cert")
    ap.add_argument("out_csv")
    x = ap.parse_args()
    with open(x.cert) as fh:
        cert = json.load(fh)
    pari = new_pari(stack=2 * 10**9, stack_max=4 * 10**9)
    summary, records = check(cert, pari)
    with open(x.out_csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summary))
        w.writeheader()
        w.writerow(summary)
    with open(x.out_csv.rsplit(".", 1)[0] + ".jsonl", "w") as f:
        f.writelines(json.dumps(r) + "\n" for r in records)
    print(summary)


if __name__ == "__main__":
    main()
