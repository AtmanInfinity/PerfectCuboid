"""Formal review, R-017: square-class identities tested at random points over finite fields."""
import random
def leg(a, p):
    a %= p; return 0 if a == 0 else (1 if pow(a, (p-1)//2, p) == 1 else -1)
def sqrtm(a, p):
    a %= p
    for x in range(p):
        if x*x % p == a: return x
random.seed(7)
bad = [0]*5; tested = 0
for p in [1009, 2003, 3001]:
    for _ in range(6000):
        m, n, T = random.randrange(2, p), random.randrange(1, p), random.randrange(1, p)
        U, V, W = (m*m-n*n) % p, (2*m*n) % p, (m*m+n*n) % p
        ys = [sqrtm(T*T+dd*dd, p) for dd in (U, V, W)]
        if any(v is None or v == 0 for v in ys) or 0 in (U, V, W): continue
        yU, yV, yW = [v*random.choice([1, -1]) % p for v in ys]
        a1, a2, a3 = T+yU, T+yV, T+yW; b12, b13, b23 = yU+yV, yU+yW, yV+yW
        c12, c13, c23 = U*yV+V*yU, U*yW+W*yU, V*yW+W*yV
        rels = [(a1*a2)*(a1*a3)*(a2*a3), (a1*b12)*(a1*b13)*(b12*b13), (a2*b12)*(a2*b23)*(b12*b23),
                (U*V*c13*c23)*2*U*V*(a1*b13)*(a2*b23), (U*W*c23*c12)*U*W*(U+V)*(V+W)*(a1*b12)*(a3*b23)]
        vals = [x % p for x in rels]
        if 0 in vals: continue
        tested += 1
        for i, x in enumerate(vals): bad[i] += leg(x, p) != 1
print('cross-curve relations: points', tested, 'failures', bad)
random.seed(1)
bad = {'C+': 0, 'C-': 0, 'prod': 0, 'D': 0}; tested = 0
for p in [1009, 2003, 4001]:
    inv = lambda x: pow(x, p-2, p)
    for _ in range(4000):
        T, U, V = (random.randrange(1, p) for _ in range(3))
        W2 = (U*U+V*V) % p; W = sqrtm(W2, p)
        if not W: continue
        ys = [sqrtm(T*T+U*U, p), sqrtm(T*T+V*V, p), sqrtm(T*T+W2, p)]
        if any(v is None or v == 0 for v in ys): continue
        yU, yV, yW = [v*random.choice([1, -1]) % p for v in ys]
        s = (U*yV-V*yU)*inv(W*T) % p; u = U*inv(W) % p; v = V*inv(W) % p; D = (u*u-v*v) % p
        dplus = 2*(yU+yW)*(yV+yW) % p
        if dplus == 0: continue
        a = (s*s-1)*(s*s-(u+v)**2) % p; b = (s*s-1)*(s*s-(u-v)**2) % p
        c = (s*s-(u+v)**2)*(s*s-(u-v)**2) % p; e = (s*s-1)*(s*s-D*D) % p
        if 0 in (a, b, c, e): continue
        tested += 1
        bad['C+'] += leg(a, p) != leg(dplus, p); bad['C-'] += leg(b, p) != leg(dplus, p)
        bad['prod'] += leg(c, p) != 1; bad['D'] += leg(e, p) != 1
print('C+/C- class identities: points', tested, 'failures', bad)
