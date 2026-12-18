#!/usr/bin/env python3
"""Independent directed-decimal intervals for selected central L sums.
PARI supplies exact conductor, sign and prime traces. Decimal exp/sqrt are correctly rounded.
"""
import os,json,math,csv
from pathlib import Path
from decimal import Decimal as D, Context, ROUND_FLOOR, ROUND_CEILING
from fractions import Fraction
from array import array
import cypari2
R=Path(os.environ['REPO']); O=Path(os.environ['OUTPUT'])
lo=Context(prec=45,rounding=ROUND_FLOOR); hi=Context(prec=45,rounding=ROUND_CEILING)
def cv(f,ctx): return ctx.divide(D(f.numerator),D(f.denominator))
def atan_bounds(n,k=50):
 s=sum((Fraction((-1)**j,(2*j+1)*n**(2*j+1)) for j in range(k)),Fraction(0))
 t=s+Fraction((-1)**k,(2*k+1)*n**(2*k+1))
 return min(s,t),max(s,t)
a,b=atan_bounds(5); c,d=atan_bounds(239)
pi_l=cv(16*a-4*d,lo); pi_h=cv(16*b-4*c,hi)
def qbounds(N):
 sl=lo.next_minus(lo.sqrt(D(N))); sh=hi.next_plus(hi.sqrt(D(N)))
 xl=lo.divide(lo.multiply(D(-2),pi_h),sl)
 xh=hi.divide(hi.multiply(D(-2),pi_l),sh)
 return lo.next_minus(lo.exp(xl)),hi.next_plus(hi.exp(xh))
P=cypari2.Pari(); P.allocatemem(256000000,1000000000)
def curve(m,n,c):
 u,v,w=m*m-n*n,2*m*n,m*m+n*n
 a,b={'uv':(u,v),'uw':(u,w),'vw':(v,w)}[c]
 return P.ellinit([0,-2*(a*a+b*b),0,(a*a-b*b)**2,0])
def calc(m,n,c,B):
 E=curve(m,n,c); N=int(P.ellglobalred(E)[0]); assert int(P.ellrootno(E))==1
 aps=P('(E,B)->my(v=vectorsmall(primepi(B)),i=0);forprime(p=2,B,v[i++]=ellap(E,p));v')(E,B)
 # sieve smallest prime factors
 sp=array('i',[0])*(B+1)
 for p in range(2,math.isqrt(B)+1):
  if sp[p]==0:
   for j in range(p*p,B+1,p):
    if sp[j]==0: sp[j]=p
 vals=array('q',[0])*(B+1); vals[1]=1
 k=0
 for j in range(2,B+1):
  p=sp[j]
  if p==0:
   p=j; k+=1; vals[j]=int(aps[k-1])
  else:
   t=j//p
   # a_j = a_p a_t - p a_{t/p} when p|t and p is good
   vals[j]=vals[p]*vals[t]-(p*vals[t//p] if t%p==0 and N%p else 0)
 ql,qh=qbounds(N); pl=ph=D(1); sl=sh=D(0)
 for j in range(1,B+1):
  pl=lo.multiply(pl,ql); ph=hi.multiply(ph,qh)
  v=2*vals[j]
  if v>=0:
   sl=lo.add(sl,lo.divide(lo.multiply(D(v),pl),D(j)))
   sh=hi.add(sh,hi.divide(hi.multiply(D(v),ph),D(j)))
  else:
   sl=lo.add(sl,lo.divide(lo.multiply(D(v),ph),D(j)))
   sh=hi.add(sh,hi.divide(hi.multiply(D(v),pl),D(j)))
 tail=hi.divide(hi.multiply(D(4),hi.multiply(ph,qh)),lo.subtract(D(1),qh))
 return N,sl,sh,tail
rows=[json.loads(s) for s in (O/'lcheck-core.jsonl').read_text().splitlines()][:40]
with (O/'interval-check.jsonl').open('w') as f:
 for i,r in enumerate(rows):
  N,sl,sh,tail=calc(r['m'],r['n'],r['curve'],r['B'])
  assert N==r['N']
  # Original S is printed as an 18-digit decimal then converted to float in lcheck.
  S=D(str(r['S'])); err=max(hi.subtract(S,sl).copy_abs(),hi.subtract(sh,S).copy_abs())
  result=dict(m=r['m'],n=r['n'],curve=r['curve'],N=N,B=r['B'],sum_lower=str(sl),sum_upper=str(sh),
    tail_upper=str(tail),recorded_S=str(S),absolute_difference_upper=str(err),
    within_reported_round_bound=err<=D(str(r['round'])),
    nonzero=(sl>tail or sh<tail.copy_negate()))
  f.write(json.dumps(result)+'\n'); f.flush()
  print(i+1,len(rows),flush=True)
