"""Formal review, R-017: random p-adic points must have classes inside good_prime_image.
Run with PYTHONPATH pointing at the reviewed src/ (Neon's covering_census.py)."""
import random, csv, sys
import cypari2
from covering_census import good_prime_image
pari = cypari2.Pari(); pari.allocatemem(10**9)
random.seed(20261221)
rows = list(csv.DictReader(open(sys.argv[1])))
sample = random.sample(rows, 25); prec = 30
stats = {'points': 0, 'odd_valuation': 0, 'outside_image': 0}
for r in sample:
    m, n = int(r['m']), int(r['n']); U, V, W = m*m-n*n, 2*m*n, m*m+n*n
    for p in [int(x) for x in r['good_primes_used'].split()][:4]:
        img = good_prime_image(U, V, W, p)
        for _ in range(300):
            kind = random.choice(['unit', 'pos', 'neg'])
            u = random.randrange(1, p**6)
            while u % p == 0: u = random.randrange(1, p**6)
            e = random.randint(1, 3)
            Tq = pari(f'{u} + O({p}^{prec})') * (pari(p)**e if kind == 'pos' else (pari(p)**(-e) if kind == 'neg' else 1))
            ys = []
            for dd in (U, V, W):
                xx = Tq**2 + dd*dd
                if not pari.ispower(xx, 2): break
                ys.append(pari.sqrt(xx) * random.choice([1, -1]))
            if len(ys) < 3: continue
            yU, yV, yW = ys
            a1, a2, a3 = Tq+yU, Tq+yV, Tq+yW; b12, b13, b23 = yU+yV, yU+yW, yV+yW
            c12, c13, c23 = U*yV+V*yU, U*yW+W*yU, V*yW+W*yV
            vals = (a1*a2, a1*b12, a1*a3, a1*b13, a2*a3, a2*b23, b12*b13, b12*b23, U*V*c13*c23, U*W*c23*c12)
            bits = []; odd = False
            for xx in vals:
                v = int(pari.valuation(xx, p))
                if v % 2: odd = True; break
                bits.append(0 if pari.issquare(xx / pari(p)**v) else 1)
            stats['points'] += 1
            if odd: stats['odd_valuation'] += 1; continue
            stats['outside_image'] += tuple(bits) not in img
print(stats)
