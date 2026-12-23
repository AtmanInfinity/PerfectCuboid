"""Exact rational coefficient audit, independently implemented truncated algebra."""
from fractions import Fraction as F
from math import comb,ceil
from random import Random
from cypari2 import Pari
from bseries import BSeries,refit,inv,shift,compose_small,log1p_coeff,recip_coeff,sqrt1p_coeff
P=Pari(); rng=Random(2941); K=38; N=7
def v(x,p):
    x=F(x)
    if not x: return 10**8
    a,b=abs(x.numerator),x.denominator; t=0
    while a%p==0: a//=p; t+=1
    while b%p==0: b//=p; t-=1
    return t
def floorlog(k,p):
    r=0
    while k>=p: k//=p; r+=1
    return r
def mul(a,b):
    return [sum((a[i]*b[k-i] for i in range(k+1)),F(0)) for k in range(K)]
def inverse(a):
    b=[1/a[0]]
    for k in range(1,K): b.append(-sum(a[i]*b[k-i] for i in range(1,k+1))/a[0])
    return b
def comp(a,u):
    result=[F(0)]*K; power=[F(1)]+[F(0)]*(K-1)
    for x in a:
        result=[r+x*z for r,z in zip(result,power)]; power=mul(power,u)
    return result
def gp(x):
    x=F(x); return P(f'{x.numerator}/{x.denominator}')
def bs(p,arr,s,b,e=0):
    return BSeries(P,p,list(map(gp,arr[:N])),s,b,e)
def check(label,p,arr,ob):
    for k,x in enumerate(arr):
        bound=ob.s*k+ob.b-ob.e*floorlog(max(1,k),p)
        if v(x,p)<bound: raise AssertionError((label,p,k,v(x,p),str(bound)))
    print(label,'p',p,'checked',K,'coefficients','envelope',ob.s,ob.b,ob.e)
for p in (5,11):
    for e in (0,1,2):
        s,b=F(1,2),F(-1,2)
        aa=[F(p)**ceil(s*k+b-e*floorlog(max(1,k),p))*rng.choice((1,2,3)) for k in range(K)]
        bb=[F(p)**ceil(s*k+b-e*floorlog(max(1,k),p))*rng.choice((1,2,3)) for k in range(K)]
        a,bv=bs(p,aa,s,b,e),bs(p,bb,s,b,e)
        check('sum',p,[x+y for x,y in zip(aa,bb)],a+bv)
        check('product',p,mul(aa,bb),a*bv)
    aa=[F(1)]+[F(p)**k*rng.choice((1,2,3)) for k in range(1,K)]
    a=bs(p,aa,1,0)
    check('inverse',p,inverse(aa),inv(a))
    check('refit',p,aa,refit(a,F(1,2)))
    u=aa[:]; u[0]=F(0); ub=bs(p,u,1,0)
    logc=[F(0)]+[F((-1)**(n+1),n) for n in range(1,K)]
    sqrtc=[F(1)]
    for n in range(1,K): sqrtc.append(sqrtc[-1]*F(3-2*n,2*n))
    for label,coeff,fn,ae in [('log',logc,log1p_coeff(P,p),1),
                              ('reciprocal',[F((-1)**n) for n in range(K)],recip_coeff(P),0),
                              ('sqrt',sqrtc,sqrt1p_coeff(P,p),0)]:
        check(label,p,comp(coeff,u),ub.compose_unit_series(fn,a_e=ae))
    # Shift a finite polynomial and compare the complete head against the omitted-tail bound.
    sh=shift(a,2,1)
    for n in range(N):
        full=sum((aa[k]*comb(k,n)*F(2)**(k-n)*p**n for k in range(n,K)),F(0))
        approx=sum((aa[k]*comb(k,n)*F(2)**(k-n)*p**n for k in range(n,N)),F(0))
        assert v(full-approx,p)>=sh.err[n]
    print('shift',p,'all',N,'omitted-tail errors bounded')
    # F(u)=1/(1+u) with u(0)=p and exact rational coefficients.
    u=[F(p),F(p)**2]+[F(0)]*(K-2)
    ub=bs(p,u,1,1)
    check('compose_small reciprocal',p,inverse([1+u[0]]+u[1:]),compose_small(ub,recip_coeff(P),a_e=0))
    true_log=[F(0)]+[F((-1)**(n+1),n)*F(p*p,1+p)**n for n in range(1,K)]
    check('compose_small log minus constant',p,true_log,compose_small(ub,log1p_coeff(P,p),drop_constant=True))
