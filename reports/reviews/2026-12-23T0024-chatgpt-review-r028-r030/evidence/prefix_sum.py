"""Independent direct coefficient recurrence and Decimal sum for 100,000 terms."""
import csv, math, decimal, json
from decimal import Decimal as D, localcontext
from cypari2 import Pari
import lcert
from fiber_curves import e2_curve
p=Pari();p.allocatemem(200000000,1000000000)
B=100000
spf=[0]*(B+1)
for i in range(2,math.isqrt(B)+1):
    if not spf[i]:
        for j in range(i*i,B+1,i):
            if not spf[j]: spf[j]=i
for i in range(2,B+1):
    if not spf[i]: spf[i]=i
with open('data/lvalues/lcert_c18_e2b_m101_150.csv') as f: rows=list(csv.DictReader(f))
with localcontext() as ctx:
    ctx.prec=65
    pi=D('3.1415926535897932384626433832795028841971693993751058209749445923')
    for row in rows:
        m,n=int(row['m']),int(row['n'])
        E=p.ellminimalmodel(e2_curve(p,m,n,'e2b')); N=int(p.ellglobalred(E)[0])
        q=(-2*pi/D(N).sqrt()).exp()
        ap={i:int(p.ellap(E,i)) for i in range(2,B+1) if spf[i]==i}
        a=[0]*(B+1); a[1]=1
        power=q; s=2*q
        for j in range(2,B+1):
            l=spf[j]; k=j//l
            a[j]=ap[l]*a[k]-(l*a[k//l] if k%l==0 and N%l else 0)
            power*=q
            s+=D(2*a[j])*power/D(j)
        qd,_=lcert.bounds(p,N,B)
        stdout,err,code=lcert.run_sum_pari(p,E,N,B,qd)
        ref=D(next(x.split()[1] for x in stdout.splitlines() if x.startswith('S ')))
        print(json.dumps(dict(m=m,n=n,B=B,independent_prefix=str(s),repo_prefix=str(ref),
                              difference=str(abs(s-ref)),exit=code)),flush=True)
