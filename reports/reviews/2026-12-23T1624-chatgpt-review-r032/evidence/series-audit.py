"""Deterministic rational controls for the series bounds, independent polynomial arithmetic."""
from fractions import Fraction as F
from decimal import Decimal as D,localcontext
from random import Random
from math import comb,floor
from cypari2 import Pari
from bseries import BSeries,compose_small,shift,flog
from covering_qc_series import sigma_envelope
P=Pari();rng=Random(32023)
def gp(x):return P(x.numerator)/P(x.denominator)
def mul(a,b,N):
 return [sum((a[i]*b[k-i] for i in range(max(0,k-len(b)+1),min(k+1,len(a)))),F(0)) for k in range(N)]
def vp(x,p):
 if not x:return 10**9
 a,b=x.numerator,x.denominator;v=0
 while a%p==0:a//=p;v+=1
 while b%p==0:b//=p;v-=1
 return v
for _ in range(100):
 p=rng.choice([5,7,11,19]);N=14;s=rng.choice([F(1,2),F(1),F(2)]);b=F(rng.randrange(-4,5));e=rng.randrange(4);K=rng.randrange(1,100)
 f=BSeries(P,p,[P(0)]*N,s,b,e)
 got=f.env_min_from(K)
 # Once s p^r (p-1) >= e, the block minima thereafter increase.
 L=max(10000,K+1000)
 exact=min(s*k+b-e*flog(p,k) for k in range(K,L+1))
 assert got==exact,(p,s,b,e,K,got,exact)
 # Exact finite polynomial u with zero constant, ord(u_k) >= k+1.
 u=[F(0)]+[F(rng.randrange(-8,9)*p**(k+1)) for k in range(1,N)]
 U=BSeries(P,p,[gp(x) for x in u],1,1)
 C=compose_small(U,lambda n: P(1) if n==0 else P(1)/n,a_e=1,n_avail=5)
 exact=[F(0)]*N;exact[0]=1;power=[F(1)]+[F(0)]*(N-1)
 for n in range(1,N):
  power=mul(power,u,N)
  exact=[x+y/n for x,y in zip(exact,power)]
 # Bound on omitted terms in each coefficient, including actual PARI precision.
 for k in range(N):
  diff=C.c[k]-gp(exact[k])
  if diff!=0: assert int(P.valuation(diff,p))>=floor(C.omitted_ord),(k,diff,C.omitted_ord)
 # Shift on a finite polynomial, checked by exact binomial expansion.
 G=BSeries(P,p,[gp(x) for x in u],1,1)
 a=rng.randrange(p*p);j=rng.randrange(3);H=shift(G,a,j)
 for k in range(N):
  q=sum((u[i]*comb(i,k)*a**(i-k)*p**(j*k) for i in range(k,N)),F(0))
  assert H.c[k]==gp(q),(k,H.c[k],q)
with localcontext() as ctx:
 ctx.prec=80
 for p in (5,7,11,19,43):
  for Dp in range(6,41):
   A=D(Dp)-D(1)/D(p-1)
   epsilon=1/(D(1).exp()*D(p).ln()*(D(p).ln()*A/2).exp())
   assert D(sigma_envelope(p,Dp).numerator)/D(sigma_envelope(p,Dp).denominator)>=epsilon
print('100 exact polynomial/shift/composition and envelope controls passed; 175 sigma-envelope inequalities checked')
