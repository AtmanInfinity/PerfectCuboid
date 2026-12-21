"""Formal review, R-019: the q = 17 counterexample on fiber (107,84), recomputed."""
import cypari2
pari = cypari2.Pari(); pari.allocatemem(10**9)
m, n, q, T = 107, 84, 17, 975
U, V, W = m*m-n*n, 2*m*n, m*m+n*n
print('U,V,W =', U, V, W, ' v17(U^2-V^2) =', int(pari.valuation(U*U-V*V, q)))
for name, d in (('U', U), ('V', V), ('W', W)):
    x = T*T + d*d; v = int(pari.valuation(x, q)); unit = x // q**v
    print(f'T^2+{name}^2: v17 = {v}, unit square mod 17: {bool(pari.issquare(pari.Mod(unit, q)))}')
prec = 40
sq = lambda x: pari(f'sqrt({x} + O({q}^{prec}))')
yU, yV, yW = sq(T*T+U*U), sq(T*T+V*V), sq(T*T+W*W)
for label, (d1, d2, ys) in {'E_UV': (U, V, (yU, yV)), 'E_VW': (V, W, (yV, yW))}.items():
    E0 = pari.ellinit([0, d1*d1 + d2*d2, 0, d1*d1*d2*d2, 0])
    Em = pari.ellminimalmodel(E0); ch = pari('(E)->ellminimalmodel(E,&v);v')(E0)
    P = pari.ellchangepoint([T*T, T*ys[0]*ys[1]], ch)
    a1, a2, a3, a4, a6 = [Em[i] for i in range(5)]
    X, Y = P[0], P[1]
    sing = (int(pari.valuation(X, q)) >= 0 and int(pari.valuation(3*X**2 + 2*a2*X + a4 - a1*Y, q)) > 0
            and int(pari.valuation(2*Y + a1*X + a3, q)) > 0)
    red = pari.elllocalred(Em, q)
    print(f'{label}: on curve {bool(pari.ellisoncurve(Em, P))}, Kodaira {red[1]}, Tamagawa {red[3]}, '
          f'reduces to the singular point: {sing}')
