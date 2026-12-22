"""Independent exact-rational enclosure of q and the tail for the seven rows.
Usage: PYTHONPATH=repo/src python cert_bounds.py sample.csv output.json
Requires the project's lcert wrapper and cypari2 only to compare its bounds.
"""
import csv,json,math,sys
from fractions import Fraction as F
from decimal import Decimal,localcontext
from lcert import bounds
import cypari2
def atan_bounds(d,n=60):
    x=F(1,d)
    s=sum(((-1)**k*x**(2*k+1)/ (2*k+1) for k in range(n)),F(0))
    t=(-1)**n*x**(2*n+1)/(2*n+1)
    return min(s,s+t),max(s,s+t)
a,b=atan_bounds(5),atan_bounds(239)
pi_lo,pi_hi=16*a[0]-4*b[1],16*a[1]-4*b[0]
def expneg(x,n):
    return sum(((-x)**k/math.factorial(k) for k in range(n+1)),F(0))
def q_interval(N):
    scale=10**80
    z=math.isqrt(N*scale**2)
    sqrtlo,sqrthi=F(z,scale),F(z+1,scale)
    xl,xh=2*pi_lo/sqrthi,2*pi_hi/sqrtlo
    assert 0<xl<xh<1
    return expneg(xh,13),expneg(xl,12)
def pow_interval(x,n,bits=256):
    D=1<<bits
    lo=x.numerator*D//x.denominator
    hi=(x.numerator*D+x.denominator-1)//x.denominator
    a,b=D,D
    while n:
        if n&1:a,b=a*lo//D,(b*hi+D-1)//D
        lo,hi=lo*lo//D,(hi*hi+D-1)//D
        n//=2
    return F(a,D),F(b,D)
def dec(x):
    with localcontext() as c:
        c.prec=28
        return str(Decimal(x.numerator)/Decimal(x.denominator))
pari=cypari2.Pari()
out=[]
for r in csv.DictReader(open(sys.argv[1])):
    N,B=int(r['conductor']),int(r['terms'])
    lo,hi=q_interval(N); scale=2**63
    qdl,qdh=(lo*scale).__floor__(),(hi*scale).__floor__()
    assert qdl==qdh
    qd,tail=bounds(pari,N,B)
    assert qd==qdl
    qh=F(qd+1,scale)
    _,ph=pow_interval(qh,B+1)
    tail_hi=4*ph/(1-qh)
    qpowlo,_=pow_interval(F(qd,scale),B)
    rec=dict(m=int(r['m']),n=int(r['n']),curve=r['curve'],N=N,B=B,
             qd=qd,qd_exact=True,project_tail_covers_rational_upper=tail>=tail_hi,
             tail_upper=dec(tail_hi),project_tail=dec(tail),
             qd_power_B_lower=dec(qpowlo),project_S_exceeds_tail=abs(F(r['S']))>tail,
             project_tail_at_most_one=tail<=1)
    assert rec['project_tail_covers_rational_upper'] and rec['project_tail_at_most_one'] and qpowlo>F(1,2**200)
    out.append(rec)
json.dump(out,open(sys.argv[2],'w'),indent=2);print('Checked',len(out),'exact dyadic floors and tail enclosures')
