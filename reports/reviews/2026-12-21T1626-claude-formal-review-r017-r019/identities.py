"""Formal review, R-017: exact checks of the polynomial identities in docs/math/covering-exclusions.md."""
import sympy as sp
T, yU, yV, yW, U, V, Wsym = sp.symbols('T y_U y_V y_W U V W')
sq = {yU: T**2+U**2, yV: T**2+V**2, yW: T**2+Wsym**2, Wsym: U**2+V**2}
gens = [yU, yV, yW, Wsym]
def red(e):
    """Reduce modulo y_i^2 = T^2 + d_i^2 and W^2 = U^2 + V^2."""
    p = sp.Poly(sp.expand(e), *gens); out = 0
    for mon, co in p.terms():
        t = co
        for g, a in zip(gens, mon):
            t *= sq[g]**(a//2) * g**(a % 2)
        out += t
    out = sp.expand(out)
    return out if out == sp.expand(e) else red(out)
W = Wsym; d = {'U': U, 'V': V, 'W': W}; y = {'U': yU, 'V': yV, 'W': yW}
ok = {}
for i, j in [('U', 'V'), ('U', 'W'), ('V', 'W')]:
    X = (T+y[i])*(T+y[j]); Y = X*(y[i]+y[j])
    ok[f'Q_{i}{j} lies on E_{i}{j}'] = red(Y**2 - X*(X+d[i]**2)*(X+d[j]**2)) == 0
    ok[f'X(Q_{i}{j})+{i}^2 = a_{i} b_{i}{j}'] = red(X + d[i]**2 - (T+y[i])*(y[i]+y[j])) == 0
    ok[f'X(Q_{i}{j})+{j}^2 = a_{j} b_{i}{j}'] = red(X + d[j]**2 - (T+y[j])*(y[i]+y[j])) == 0
XA = T**2 + yU*yV + yU*yW + yV*yW; YA = (yU+yV)*(yU+yW)*(yV+yW)
ok['Q_A lies on E_A'] = red(YA**2 - (XA+U**2)*(XA+V**2)*(XA+W**2)) == 0
ok['X_A+U^2=(yU+yV)(yU+yW)'] = red(XA+U**2 - (yU+yV)*(yU+yW)) == 0
ok['X_A+V^2=(yU+yV)(yV+yW)'] = red(XA+V**2 - (yU+yV)*(yV+yW)) == 0
ok['X_A+W^2=(yU+yW)(yV+yW)'] = red(XA+W**2 - (yU+yW)*(yV+yW)) == 0
I = sp.I
S = (1-I)*(yW+T)*(U+I*V)*(W*yU+U*yW-I*V*T)*(W*yV+V*yW+I*U*T)
ok['infinity identity S^2'] = red(S**2 - 2*(W*yU+U*yW)*(W*yV+V*yW)*W**4*((yW+T)**4-(U+I*V)**4)) == 0
R = (yU+yV)*(yU*yV-U*V) + yW*(yU*yV+T**2-U*V)
ok['R^2 identity'] = red(R**2 - 2*(yU+yW)*(yV+yW)*(yU*yV-U*V)*(T**2-U*V+yU*yV)) == 0
s = (U*yV - V*yU)/(W*T)
ok['C_+ quartic identity'] = red(sp.expand((s**2-1)*(s**2-((U+V)/W)**2)*T**4*W**4) - 4*U**2*V**2*(yU*yV-U*V)*(T**2-U*V+yU*yV)) == 0
# Trace map lands on y^2 = (x+8)(x-(8-8k))(x-(8+8k)) (the model the proof needs).
lam, w, k = sp.symbols('lambda w k')
x = (16*(1-I)*w + 8*(lam+1)**2 - 8*I*k*(lam**2-1))/(lam-1)**2
f = lambda Xv: (Xv+8)*(Xv-(8-8*k))*(Xv-(8+8*k))
quart = sp.Rational(1, 2)*k*(lam**4-1) + 2*I*lam**2
dx = sp.diff(x, lam) + sp.diff(x, w)*sp.diff(quart, lam)/(2*w)
def on_quartic(e):
    e = sp.together(sp.expand(e)); num, den = sp.fraction(e)
    num = sp.Poly(sp.expand(num), w); r = 0
    for (dd,), c in num.terms(): r += c*quart**(dd//2)*w**(dd % 2)
    return sp.simplify(sp.expand(r)/den)
ok['trace map lands on (x+8)(x-(8-8k))(x-(8+8k))'] = sp.simplify(on_quartic(sp.expand(((2-2*I)*w*dx)**2 - f(x)))) == 0
Xs, Ys, Rs, Ws = sp.symbols('X Y R W')
s2 = 2*Rs*Ys/(Xs**2-(2*Ws*Rs)**2); q2 = Rs*(Xs-2*Ws**2)*(Xs-2*Rs**2)/(Ws*(Xs**2-(2*Ws*Rs)**2))
Ecub = (Xs-2*Ws*Rs)*(Xs+2*Ws*Rs)*(Xs-(Ws**2+Rs**2))
num = sp.expand(sp.fraction(sp.together(q2**2 - (s2**2-1)*(s2**2-(Rs/Ws)**2)))[0]).subs(Ys**2, Ecub)
ok['E_pm -> C_pm map'] = sp.simplify(sp.expand(sp.expand(num).subs(Ys**4, Ecub**2))) == 0
for name, v in ok.items(): print(('PASS ' if v else 'FAIL ') + name)
